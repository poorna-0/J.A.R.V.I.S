from duckduckgo_search import DDGS

class WebSearch:
    def __init__(self):
        pass

    def search(self, query: str, max_results=3):
        """
        Searches DDG and returns a list of results.
        """
        try:
            results = DDGS().text(query, max_results=max_results)
            if not results:
                return "No results found."
            
            summary = ""
            for res in results:
                summary += f"- {res['title']}: {res['body']}\n"
            
            return summary
        except Exception as e:
            return f"Search Error: {str(e)}"
