from tavily import TavilyClient
import os
from dotenv import load_dotenv
import time
from requests.exceptions import ConnectionError, Timeout, RequestException

load_dotenv()


# https://www.tavily.com/ 
# Signup and login, On dashboard- > under api keys you will see the default key.
# Use that or click on + to create new one. Then save it in .env file

client = TavilyClient(
    api_key=os.getenv("TAVILY_API_KEY")
)

# test it
#################################
# response = client.search(
    # query="Best hotels in Dubai"
# )

# print(response)

####################################


def tavily_search(query, max_retries=3, timeout=30):
    """
    Search using Tavily with retry logic and timeout handling.
    
    Args:
        query: Search query string
        max_retries: Number of retry attempts (default: 3)
        timeout: Request timeout in seconds (default: 30)
    
    Returns:
        Formatted search results string
    """
    last_error = None
    
    for attempt in range(max_retries):
        try:
            response = client.search(
                query=query,
                max_results=5,
                timeout=timeout
            )

            results = []

            for i, r in enumerate(response["results"], 1):
                title   = r.get("title", "Unknown")
                url     = r.get("url", "")
                snippet = r.get("content", "").strip()
                # Keep only the first 300 characters to avoid wall-of-text
                if len(snippet) > 300:
                    snippet = snippet[:300].rsplit(" ", 1)[0] + "..."

                results.append(f"{i}. **{title}**\n   {url}\n   {snippet}")

            return "\n\n".join(results)
            
        except (ConnectionError, Timeout, RequestException) as e:
            last_error = e
            if attempt < max_retries - 1:
                # Exponential backoff: 1s, 2s, 4s
                wait_time = 2 ** attempt
                print(f"Tavily API error (attempt {attempt + 1}/{max_retries}): {str(e)}")
                print(f"Retrying in {wait_time} seconds...")
                time.sleep(wait_time)
            else:
                print(f"Tavily API failed after {max_retries} attempts")
        
        except Exception as e:
            # For unexpected errors, return a helpful message
            return f"Error searching hotels: {str(e)}. Please try again."
    
    # All retries failed
    return f"Unable to fetch hotel results after {max_retries} attempts. The search service may be temporarily unavailable. Error: {str(last_error)}"
    
    
    
