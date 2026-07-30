import requests
import os
from dotenv import load_dotenv

load_dotenv()
TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")

def search_web(query, num_results=3):
    """Perform a web search and return summarized results."""
    try:
        from tavily import TavilyClient
        import os

        client = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))
        results = client.search(query=query, max_results=num_results)

        snippets = []
        for r in results["results"]:
            snippets.append({
                "title": r.get("title"),
                "url": r.get("url"),
                "content": r.get("content", "")[:500]
            })
        return snippets

    except Exception as e:
        print("Tavily error:", e)
        return []