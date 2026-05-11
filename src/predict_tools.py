import os
import json
import pandas as pd
import helix
import catboost
import openai


RANKER_MODEL_PATH = os.path.join(
    os.path.dirname(__file__), '..', 'model', 'ranker.cbm')
LLM_MODEL = "gpt-4.1-mini"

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

hlx = helix.Client(local=True)
ranker = catboost.CatBoostRanker().load_model(RANKER_MODEL_PATH)
oai = openai.OpenAI()


def interpret_user_intent(query):
    prompt = f"""
    Analyze the user query: "{query}"
    Available Slots: [Language, Database, Cache, Message_Broker, Web_Framework, Observability]
    Extract JSON: {{ "slots": [], "license": string or null, "is_free": bool or null, "is_gdpr": bool or null }}
    """

    response = oai.chat.completions.create(
        model=LLM_MODEL,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": prompt}
        ],
        response_format={"type": "json_object"}
    )

    return json.loads(response.choices[0].message.content)


def search_stack(intent):
    final_stack = {}
    target_slots = intent['slots']
    features = ['license', 'slot', 'is_soc2', 'is_gdpr', 'is_free', 
                'stars', 'maturity_score', 'is_distributed', 
                'cloud_native', 'api_paradigm']

    for slot in target_slots:
        candidates = hlx.query("FilterTools", {
            "slot": slot,
            "is_free": intent['is_free'],
            "is_gdpr": intent['is_gdpr'],
        })[0]['results']

        if not candidates:
            continue

        df_candidates = pd.DataFrame(candidates)

        if intent['is_free'] is not None:
            df_candidates = df_candidates[df_candidates['is_free'] == intent['is_free']]
        if intent['is_gdpr'] is not None:
            df_candidates = df_candidates[df_candidates['is_gdpr'] == intent['is_gdpr']]

        if df_candidates.empty:
            continue

        df_candidates['score'] = ranker.predict(df_candidates[features])

        top_2 = df_candidates.sort_values(by='score', ascending=False).head(2)
        final_stack[slot] = top_2[['name', 'stars', 'license']].to_dict(orient='records')

    return final_stack


def print_recommendations(stack_results, user_request):
    print(f"\n--- Recommended Stack for: '{user_request}' ---")
    for slot, tools in stack_results.items():
        print(f"\n[{slot}]")
        for i, tool in enumerate(tools, 1):
            print(f"  {i}. {tool['name']} ({tool['stars']} stars) - {tool['license']}")


def main():
    user_request = "Give a stack for high load web application free but with gdpr"

    intent = interpret_user_intent(user_request)
    stack_results = search_stack(intent)
    print_recommendations(stack_results, user_request)


if __name__ == "__main__":
    main()
