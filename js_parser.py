import re
import requests

def extract_endpoints_from_js(js_url):
    """
    Downloads JS file and uses regex to extract probable API endpoints and parameters.
    Returns limits of endpoints and parameters.
    """
    endpoints = set()
    parameters = set()
    
    try:
        headers = {'User-Agent': 'Mozilla/5.0 ReconAgent'}
        response = requests.get(js_url, headers=headers, timeout=10)
        
        if response.status_code == 200:
            content = response.text
            
            # Simple regex to find relative endpoints e.g., /api/v1/something
            endpoint_pattern = re.compile(r'(?:"|\')(/api/[a-zA-Z0-9_/?=&-]+)(?:"|\')')
            for ep in endpoint_pattern.findall(content):
                endpoints.add(ep)
                
            # Pattern to find other endpoints like /users/xxx
            path_pattern = re.compile(r'(?:"|\')(/[a-zA-Z0-9_\-\./]+)(?:"|\')')
            for p in path_pattern.findall(content):
                if len(p) > 2 and not p.endswith('.js') and not p.endswith('.css'):
                    endpoints.add(p)
                    
            # Extract possible variables starting with ? or &
            param_pattern = re.compile(r'(?:\?|&)([a-zA-Z0-9_]+)=')
            for p in param_pattern.findall(content):
                parameters.add(p)
                
    except Exception:
        pass
        
    return list(endpoints), list(parameters)
