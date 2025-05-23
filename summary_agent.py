import os
from dotenv import load_dotenv
from openai import AzureOpenAI
from tools import tools_registry
from utils import extract_json
from config import MODEL_CONFIG
import json

# Signature uses user_original_prompt, tool_results_history_list
def summary_agent_loop(user_original_prompt: str, tool_results_history_list: list):
    load_dotenv()

    # Establish client connection
    model_name = os.getenv("OPENAI_MODEL_NAME")
    client = AzureOpenAI(
        api_key=os.getenv("OPENAI_API_KEY"),
        api_version=os.getenv("OPENAI_API_VERSION"),
        azure_endpoint=os.getenv("OPENAI_ENDPOINT")
    )

    # Extract search_tech_news output
    search_news_output = ""
    if tool_results_history_list:
        for item in tool_results_history_list:
            if isinstance(item, dict) and item.get("tool") == "search_tech_news" and "output" in item:
                search_news_output = item["output"]
                break # Use the first relevant output found
    
    if not search_news_output:
        # If no relevant tool output, it's hard to generate a meaningful summary.
        # The LLM will be instructed to state this based on the prompt.
        search_news_output = "No information was found from the search_tech_news tool."

    # Construct the system prompt
    system_prompt = f"""
You are an AI assistant specialized in summarizing information.
Your task is to generate a concise, natural language summary based *only* on the provided tool output, directly addressing the user's original question.

User's Original Prompt:
"{user_original_prompt}"

Information from the 'search_tech_news' tool:
"{search_news_output}"

Instructions for Generating the Summary:
1.  Carefully read the User's Original Prompt to understand what the user is asking.
2.  Use *only* the "Information from the 'search_tech_news' tool" provided above as the basis for your summary. Do not add any information not present in this tool output. Do not make up facts or details.
3.  Your summary should directly answer the user's question.
4.  If the provided information is insufficient to answer the user's prompt, clearly state this. For example: "Based on the provided information, I cannot answer your question about [specific topic from prompt]." or "The search results did not contain specific details about [specific topic from prompt]."
5.  Be objective and stick to the facts presented in the tool output.
6.  The summary should be in natural language, clear, and easy to understand.

Respond with the summary string directly.
"""

    chat_prompt = [
        {"role": "system", "content": system_prompt}
        # The user's original prompt is already part of the system prompt,
        # so an additional user message here might be redundant or confusing for this task.
    ]

    try:
        response = client.chat.completions.create(
            model=model_name,
            messages=chat_prompt,
            temperature=0.0 # For more factual and less creative summaries
        )
        summary = response.choices[0].message.content
    except Exception as e:
        print(f"Error calling OpenAI API for summary: {e}") # Basic error logging
        # Fallback response in case of API error
        summary = "I apologize, but I encountered an error while trying to generate the summary."
    
    return summary
