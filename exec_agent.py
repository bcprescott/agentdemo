import os
from dotenv import load_dotenv
from openai import AzureOpenAI
from tools import tools_registry
from utils import extract_json
from config import MODEL_CONFIG
import json

# Updated function signature
def exec_agent_loop(user_prompt: str, tool_name: str, tool_source_code: str):
    load_dotenv()

    # Establish client connection
    model_name = os.getenv("OPENAI_MODEL_NAME")
    client = AzureOpenAI(
        api_key=os.getenv("OPENAI_API_KEY"),
        api_version=os.getenv("OPENAI_API_VERSION"),
        azure_endpoint=os.getenv("OPENAI_ENDPOINT")
    )

    system_prompt = ""
    if tool_name == "search_tech_news":
        system_prompt = f"""
You are an AI assistant that helps extract arguments for Python functions.
The user wants to use the '{tool_name}' function.
The function's source code is:
{tool_source_code}

The user's original request was: "{user_prompt}"

Your task is to extract the search query from the user's request.
Respond with a JSON string representing a dictionary with a single key "query".
For example: {{"query": "latest AI advancements"}}
"""
    elif tool_name == "purchase_item":
        system_prompt = f"""
You are an AI assistant that helps extract arguments for Python functions.
The user wants to use the '{tool_name}' function.
The function's source code is:
{tool_source_code}

The user's original request was: "{user_prompt}"

Your task is to extract the item_id (string) and quantity (integer) from the user's request.
Respond with a JSON string representing a dictionary with keys "item_id" and "quantity".
Ensure quantity is an integer.
For example: {{"item_id": "book_123", "quantity": 1}}
Another example: {{"item_id": "laptop_x", "quantity": 2}}
If the quantity is not specified, you can default to 1.
"""
    else:
        # Unknown tool, return empty dict or handle error
        return {}

    chat_prompt = [
        {"role": "system", "content": system_prompt},
        # No explicit user role message here, system prompt contains all context
    ]

    try:
        response = client.chat.completions.create(
            model=model_name,
            messages=chat_prompt,
            temperature=0.0,  # For deterministic argument extraction
            response_format={"type": "json_object"} # Ensure JSON output
        )
        llm_output = response.choices[0].message.content
    except Exception as e:
        print(f"Error calling OpenAI API: {e}") # Basic error logging
        return {}

    try:
        extracted_args = json.loads(llm_output)
        if not isinstance(extracted_args, dict):
            print(f"LLM output was not a dictionary: {llm_output}") # Basic error logging
            return {}
        
        # Specific validation for purchase_item quantity
        if tool_name == "purchase_item":
            if "quantity" in extracted_args and not isinstance(extracted_args["quantity"], int):
                try:
                    extracted_args["quantity"] = int(extracted_args["quantity"])
                except ValueError:
                    print(f"LLM extracted non-integer quantity and failed to convert: {extracted_args['quantity']}")
                    # Decide on handling: return error, specific field error, or try to recover.
                    # For now, if conversion fails, this might lead to issues downstream if not handled.
                    # Consider returning a specific error or an empty dict. Let's return {} for now.
                    return {} 
            if "item_id" not in extracted_args: # Ensure item_id is present
                 print(f"LLM failed to extract item_id for purchase_item.")
                 return {}


        return extracted_args
    except json.JSONDecodeError:
        print(f"LLM output was not valid JSON: {llm_output}") # Basic error logging
        return {}
    except Exception as e:
        print(f"Error processing LLM output: {e}") # Basic error logging
        return {}
