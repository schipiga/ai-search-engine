import os
import openai
import json
import helix


oai = openai.OpenAI()
hlx = helix.Client(local=True)

SYSTEM_PROMPT = """
You are a data extractor.
You will be given unstructured text about various software tools. Your task is to extract relevant information about each tool and return it in a strict JSON format based on the provided schema.
If any value is null of cannot be determined you should return empty string or false or 0 depending on the type. Do not return null.
"""

SCHEMA = """
{
    "name": String (name of the tool),
    "license": String,
    "slot": String (Must be one of: Language, Database, Cache, Message_Broker, Web_Framework, Observability),
    "is_soc2": Boolean,
    "is_gdpr": Boolean,
    "is_free": Boolean,
    "stars": Integer,
    "maturity_score": Float (Range: 0.0 to 1.0),
    "is_distributed": Boolean,
    "cloud_native": Boolean,
    "api_paradigm": String,
}
"""

MODEL = "gpt-4.1-mini"


def load_raw_data():
    file_path = os.path.join(os.path.dirname(__file__), '..', 'data', 'tools_unstructured_info.txt')
    delimiter = "\n\n"

    with open(file_path, "r") as f:
        return f.read().split(delimiter)


def parse_tool_data(text_chunk):    
    user_prompt = f"""
    Schema:
    {SCHEMA}

    Text to parse:
    {text_chunk}
    """

    response = oai.chat.completions.create( # NOTE: Using the sync call for simplicity
        model=MODEL,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt}
        ],
        response_format={"type": "json_object"}
    )

    return json.loads(response.choices[0].message.content)


def upsert_to_helix(tool):
    return hlx.query("UpsertTool", tool)


def main():
    tools = load_raw_data()

    for tool in tools: # NOTE: in prod should be processed through workers pool
        parsed_tool = parse_tool_data(tool)
        upserted_tool = upsert_to_helix(parsed_tool)
        print(json.dumps(upserted_tool, indent=2))


if __name__ == "__main__":
    main()
