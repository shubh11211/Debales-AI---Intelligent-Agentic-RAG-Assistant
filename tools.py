"""
tools.py – Tavily Search API ka use karke internet se live data nikaalne ke liye.
Iska use tab hota hai jab query Debales AI ke baare mein nahi hoti.
"""

import os
from langchain_community.tools.tavily_search import TavilySearchResults
from dotenv import load_dotenv

# .env se keys load karne ke liye
load_dotenv()

def get_web_search_tool():
    """
    Tavily Search tool ko initialize karta hai.
    Ensure karein ki aapne .env mein TAVILY_API_KEY daali hai.
    """
    api_key = os.getenv("TAVILY_API_KEY")
    
    if not api_key:
        print("[WARN] TAVILY_API_KEY nahi mili. Web search kaam nahi karega.")
        return None

    # k=3 ka matlab hai top 3 sabse relevant results nikaalna
    tool = TavilySearchResults(k=3)
    return tool

# Agent is variable ko use karega call karne ke liye
web_search = get_web_search_tool()

def invoke_web_search(query: str) -> str:
    """
    Ye function agent.py se call hota hai.
    Ye internet se data laakar ek string format mein return karta hai.
    """
    if not web_search:
        return "Search tool is not configured. Please check your API key."
    
    try:
        # Live search execute karna 
        results = web_search.invoke({"query": query})
        
        # Results ko readable format mein convert karna
        formatted_results = []
        for res in results:
            content = res.get("content", "No content found")
            url = res.get("url", "#")
            formatted_results.append(f"Source: {url}\nContent: {content}")
            
        return "\n\n---\n\n".join(formatted_results)
    
    except Exception as e:
        return f"Error during web search: {str(e)}"