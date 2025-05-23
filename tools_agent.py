import os
from dotenv import load_dotenv
from openai import AzureOpenAI
from tools import tools_registry
from utils import extract_json
from config import MODEL_CONFIG
import json


def tool_agent_loop(user_input):
    load_dotenv()

    # Establish client connection
    model_name = os.getenv("OPENAI_MODEL_NAME")
    client = AzureOpenAI(
    api_key = os.getenv("OPENAI_API_KEY"),  
    api_version = os.getenv("OPENAI_API_VERSION"),
    azure_endpoint = os.getenv("OPENAI_ENDPOINT")
    )

    def tool_selection_call(*args):
        """
        Uses the Azure OpenAI Chat API to generate a reply based on the conversation history.
        The engine parameter should match your Azure deployment name.
        """
        
        # Prepare a version of the tools_registry with string keys for the prompt
        tools_registry_for_prompt = {func.__name__: desc for func, desc in tools_registry.items()}
        
        system_prompt = f"""
                            You are an agentic AI assistant.
                            Your primary purpose is to carefully analyze the user's prompt and determine which of the available tools, if any, is most appropriate to fulfill the user's request.

                            Available tools:
                            {json.dumps(tools_registry_for_prompt, indent=4)}

                            Instructions for tool selection:
                            1. Read the user's prompt carefully to understand their intent.
                            2. For each available tool, consider its description to see if it matches the user's intent.
                            3. If you find a tool that is a good match, you will select it.
                            4. If multiple tools seem relevant, choose the one that is the most direct and appropriate for the prompt.
                            5. If no tool is suitable for the user's prompt, do not select any tool.

                            Output Format:
                            - Respond with a JSON string representing a Python dictionary.
                            - If a tool is selected, the dictionary should contain a single key-value pair, where the key is the exact string name of the selected tool (e.g., "search_tech_news") and the value is its description.
                            - If no tool is selected, respond with an empty JSON dictionary (e.g., {{}}).
                            
                            Example for selecting 'search_tech_news':
                            User prompt: "Tell me about the latest AI developments."
                            Your response: {json.dumps({"search_tech_news": tools_registry_for_prompt.get("search_tech_news", "Description not found")})}
                            
                            Example for selecting 'purchase_item':
                            User prompt: "I want to buy a book."
                            Your response: {json.dumps({"purchase_item": tools_registry_for_prompt.get("purchase_item", "Description not found")})}
                            
                            Example for no suitable tool:
                            User prompt: "What's the weather like?"
                            Your response: {{}}
                        """
                    
        chat_prompt = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_input}
            
            ]

        
        response = client.chat.completions.create(
            model=model_name, 
            messages= chat_prompt,
            temperature=0.0 # Set temperature to 0 for more deterministic tool selection
            )
        
        return response.choices[0].message.content

    selected_tool_info_str = tool_selection_call(user_input) # tools_registry is now part of the system prompt
    
    try:
        selected_tool_info = json.loads(selected_tool_info_str)
        if not isinstance(selected_tool_info, dict):
            # If the response is not a dict (e.g. LLM failed to follow instructions), return empty dict
            return {}
    except json.JSONDecodeError:
        # If the response is not valid JSON, return empty dict
        return {}
        
    return selected_tool_info
