import os
import requests

def search_fact_checks(query):
    api_key = os.getenv("GOOGLE_FACTCHECK_API_KEY", "").strip()
    if not api_key:
        return [], "Google Fact Check API key not configured. Add GOOGLE_FACTCHECK_API_KEY to your .env file to enable this search."
    try:
        response = requests.get(
            "https://factchecktools.googleapis.com/v1alpha1/claims:search",
            params={"query": query, "key": api_key, "pageSize": 5},
            timeout=15
        )
        response.raise_for_status()
        data = response.json()
        matches = []
        for claim in data.get("claims", []):
            for review in claim.get("claimReview", []):
                matches.append({
                    "text": claim.get("text", ""),
                    "publisher": review.get("publisher", {}).get("name", "Fact-check publisher"),
                    "rating": review.get("textualRating", "Rating not supplied"),
                    "url": review.get("url", "")
                })
        return matches, "Search completed."
    except requests.RequestException as exc:
        return [], f"Fact-check search could not be completed: {exc}"
