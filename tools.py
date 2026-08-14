from langchain.tools import tool
import requests
from bs4 import BeautifulSoup
from tavily import TavilyClient
import os
from dotenv import load_dotenv
from rich import print
load_dotenv()


def make_web_search_tool(tavily_api_key: str = None):
    """
    Factory that builds the web_search tool bound to a specific Tavily API key.
    If no key is passed, falls back to TAVILY_API_KEY from the environment/.env
    (this keeps local CLI usage working exactly as before).
    """
    api_key = tavily_api_key or os.getenv("TAVILY_API_KEY")
    tavily = TavilyClient(api_key=api_key)

    @tool
    def web_search(query: str) -> str:
        """Search the web for recent and reliable information on a topic . Returns Titles , URLs and snippets."""
        results = tavily.search(query=query, max_results=5)

        out = []

        for r in results['results']:
            out.append(
                f"Title: {r['title']}\nURL: {r['url']}\nSnippet: {r['content'][:300]}\n"
            )

        return "\n----\n".join(out)

    return web_search


@tool
def scrape_url(url: str) -> str:
    """Scrape and return clean text content from a given URL for deeper reading."""
    try:
        resp = requests.get(url, timeout=8, headers={"User-Agent": "Mozilla/5.0"})
        soup = BeautifulSoup(resp.text, "html.parser")
        for tag in soup(["script", "style", "nav", "footer"]):
            tag.decompose()
        return soup.get_text(separator=" ", strip=True)[:3000]
    except Exception as e:
        return f"Could not scrape URL: {str(e)}"
