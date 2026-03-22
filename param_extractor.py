from urllib.parse import urlparse, parse_qs

def extract_params_from_url(url):
    """Returns a list of parameter names from a given URL's query string."""
    try:
        parsed = urlparse(url)
        query_params = parse_qs(parsed.query)
        return list(query_params.keys())
    except Exception:
        return []
