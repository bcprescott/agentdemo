import os 
import subprocess
import requests
from config import MODEL_CONFIG
import json # Moved to top for proper import and use in JSONDecodeError

def purchase_item(item_id: str, quantity: int) -> str:
    """Simulate purchasing an item."""
    # Replace this with your actual purchasing logic.
    return f"Purchased {quantity} of item {item_id}"

def search_tech_news(query: str) -> str:
    """Searches for recent technology news articles based on a query using NewsData.io. Returns a list of titles and descriptions."""
    api_key = MODEL_CONFIG.get("NEWSDATA_API_KEY")

    if not api_key:
        return "NewsData.io API key not configured. Please set the NEWSDATA_API_KEY environment variable."

    params = {
        "apikey": api_key,
        "qInTitle": query, 
        "language": "en",
        "category": "technology" # Added category to focus results, good addition.
    }
    
    api_url = "https://newsdata.io/api/1/news"

    try:
        response = requests.get(api_url, params=params, timeout=10) # 10s timeout
        
        if response.status_code != 200:
            return f"Error fetching news: NewsData.io API request failed with status code {response.status_code}. Response: {response.text}"

        data = response.json()
        articles = data.get("results", [])
        
        if not articles or data.get("totalResults", 0) == 0:
            return f"No tech news articles found for your query: '{query}'"

        formatted_articles = []
        # Limit to top 3 articles as per previous implementation (subtask allows 3-5)
        for article in articles[:3]: 
            title = article.get("title", "No title available")
            description = article.get("description", "No description available")
            if description is None: # Ensure description is not None
                description = "No description available."
            
            formatted_articles.append(f"Title: {title}\nDescription: {description}")
        
        if not formatted_articles: # Should not happen if articles list was not empty, but as a safeguard
             return f"No tech news articles found with usable titles/descriptions for your query: '{query}'"

        return "\n\n".join(formatted_articles)

    except requests.exceptions.RequestException as e: # Handles network errors, timeouts
        return f"Error fetching news: A network error occurred: {e}"
    except json.JSONDecodeError: # Correctly referenced
        return f"Error fetching news: Could not decode JSON response from NewsData.io."
    except Exception as e: 
        return f"An unexpected error occurred while fetching news: {e}"


# Function registry: maps function names to their implementations.
tools_registry = {
    purchase_item: "Helps users purchase something.",
    search_tech_news: "Searches for recent technology news articles based on a query. Returns a list of titles and snippets.",
}