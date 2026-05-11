import os
import json
import pandas as pd
from helix import Client
from catboost import CatBoostRanker
import openai

# 1. Setup
db = Client(local=True)
ranker = CatBoostRanker().load_model(os.path.join(
    os.path.dirname(__file__), '..', 'model', 'ranker.cbm'))
client = openai.OpenAI()

SYSTEM_PROMPT = """
You are an assistant that helps interpret user queries for a software tool recommendation engine.
You should analyze the user query and understand which slots (categories) of software are required to user in order to implement the project.
Given a user query, your task is to extract:
1. Relevant Slots: Identify which of the following slots are mentioned or implied in the query:
   - Language
   - Database
   - Cache
   - Message_Broker
   - Web_Framework
   - Observability
2. Metadata Filters: Extract any specific requirements related to license type, cost (free or not), and GDPR compliance.
"""

def interpret_user_intent(query):
    """Uses LLM to extract slots and metadata filters."""
    prompt = f"""
    Analyze the user query: "{query}"
    Available Slots: [Language, Database, Cache, Message_Broker, Web_Framework, Observability]
    Extract JSON: {{ "slots": [], "license": string or null, "is_free": bool or null, "is_gdpr": bool or null }}
    """
    response = client.chat.completions.create(
        model="gpt-4.1-mini",
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": prompt}
        ],
        response_format={"type": "json_object"}
    )
    return json.loads(response.choices[0].message.content)

def search_stack(user_query):
    # Step A: Interpret Intent
    intent = interpret_user_intent(user_query)
    final_stack = {}
    
    # Step B: Process each slot identified by the LLM
    # If no slots specified, we loop through all 6 by default
    target_slots = intent['slots'] if intent['slots'] else [
        "Language", "Database", "Cache", "Message_Broker", "Web_Framework", "Observability"
    ]

    for slot in target_slots:
        # Step C: Query HelixDB (Hybrid Vector + Metadata Search)
        # We fetch top 10 candidates per slot to give CatBoost room to work
        candidates = db.query("FilterTools", {
            "slot": slot,
            "is_free": intent['is_free'],
            "is_gdpr": intent['is_gdpr'],
        })[0]['results']

        if not candidates:
            continue

        # Step D: Rerank with CatBoost
        # Convert Helix nodes to DataFrame for the ranker
        item_data = [c for c in candidates]
        df_candidates = pd.DataFrame(item_data)
        
        # Apply the LLM-extracted filters as a 'soft' boost or hard filter
        if intent['is_free'] is not None:
            df_candidates = df_candidates[df_candidates['is_free'] == intent['is_free']]
        if intent['is_gdpr'] is not None:
            df_candidates = df_candidates[df_candidates['is_gdpr'] == intent['is_gdpr']]

        if df_candidates.empty:
            continue

        # Predict scores
        # Note: CatBoost features must match training order
        features = ['license', 'slot', 'is_soc2', 'is_gdpr', 'is_free', 
                    'stars', 'maturity_score', 'is_distributed', 
                    'cloud_native', 'api_paradigm']
        
        df_candidates['score'] = ranker.predict(df_candidates[features])
        
        # Step E: Get Top 2
        top_2 = df_candidates.sort_values(by='score', ascending=False).head(2)
        final_stack[slot] = top_2[['name', 'stars', 'license']].to_dict(orient='records')

    return final_stack

# --- EXECUTION ---
user_request = "Give a stack for high load web application free but with gdpr"
stack_results = search_stack(user_request)

print(f"\n--- Recommended Stack for: '{user_request}' ---")
for slot, tools in stack_results.items():
    print(f"\n[{slot}]")
    for i, tool in enumerate(tools, 1):
        print(f"  {i}. {tool['name']} ({tool['stars']} stars) - {tool['license']}")
