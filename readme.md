# Agentic AI Tech News Researcher Demo

This project demonstrates a sample agentic workflow using Azure OpenAI for Large Language Models (LLMs). The primary use case is an AI agent that researches technology news. It takes a user's question about a specific technology topic, uses a (currently mock) web search tool to find relevant articles, and then summarizes the findings to answer the user's query.

# Primary Scripts

## main.py
Serves as the primary entry point for the application. It receives the user's prompt, orchestrates the sequence of calls to various specialized agents (tool selection, argument extraction, and summarization), and prints the final result.

## tools_agent.py
This agent is responsible for selecting the most appropriate tool(s) to address the user's prompt. It is provided with a list of available tools and their descriptions (e.g., `search_tech_news` for finding technology articles, or `purchase_item` for simulating a purchase). Based on the user's input, it decides which tool, if any, is suitable.

## exec_agent.py
After a tool is selected, this agent's role is to determine the specific arguments needed to execute that tool. For instance, if `search_tech_news` is chosen, it extracts the search query from the user's prompt. If `purchase_item` were selected, it would extract the item ID and quantity.

## summary_agent.py
This agent takes the output from the executed tool(s) (e.g., the list of articles from `search_tech_news`) and the user's original prompt. It then synthesizes this information into a coherent, natural language summary that directly answers the user's question.

# Helper Scripts

## config.py
Contains configuration details for connecting to Azure OpenAI services, such as API keys, endpoints, and model deployment names. It also may include parameters like temperature for LLM responses.

## tools.py
This file defines the actual Python functions that the agent can use (the "tools").
Currently available tools include:
*   `search_tech_news(query: str)`: This tool is designed to find recent technology news articles based on a user's search query. In the current version, it returns mock data to simulate search results.
*   `purchase_item(item_id: str, quantity: int)`: An example of another type of tool, this function simulates purchasing an item.

# How to Run

1.  Ensure your Azure OpenAI credentials and model details are correctly set up in a `.env` file (refer to `config.py` if it loads from environment variables).
2.  Install the required Python packages:
    ```bash
    pip install -r requirements.txt
    ```
3.  Run the main script from your terminal:
    ```bash
    python main.py
    ```
4.  You will be prompted to enter your question.

## Example Usage

```bash
python main.py
Prompt: Tell me about the latest AI developments.
```

**Expected Output (will vary based on mock data):**

The script will first indicate that `search_tech_news` was selected. Then, it will show the (mock) arguments extracted for the tool. Finally, it will print a summary, for example:

```
Selected tool(s): search_tech_news
Determining arguments for search_tech_news...
Executing search_tech_news with arguments: {'query': 'latest AI developments'}
Output from search_tech_news: Result 1: AI in Healthcare shows promise... Result 2: New AI model released by XYZ Corp...

Generating summary...

Summary:
Based on the latest information, recent AI developments include promising applications in healthcare and the release of a new AI model by XYZ Corp.
```
