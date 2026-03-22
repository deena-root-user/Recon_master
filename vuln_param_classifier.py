# Common parameter names targeted for specific vulnerabilities
VULN_PARAMS = {
    'xss': ['q', 's', 'search', 'lang', 'keyword', 'query', 'page', 'keywords', 'year', 'view', 'email', 'type', 'name', 'p', 'callback', 'jsonp', 'api_key', 'api'],
    'sqli': ['id', 'user', 'account', 'number', 'order', 'sort', 'category', 'page', 'type', 'view', 'item', 'query', 'search'],
    'idor': ['id', 'user', 'account', 'number', 'order', 'profile', 'doc', 'report', 'invoice', 'key'],
    'ssrf': ['url', 'dest', 'path', 'continue', 'window', 'next', 'data', 'reference', 'site', 'html', 'val', 'validate', 'domain', 'callback', 'return', 'page', 'feed', 'host', 'port', 'to', 'out', 'view', 'dir'],
    'upload': ['file', 'document', 'avatar', 'image', 'photo', 'upload', 'pdf', 'img', 'receipt'],
    'redirect': ['next', 'url', 'target', 'rurl', 'dest', 'destination', 'redir', 'redirect_uri', 'redirect_url', 'redirect', 'view', 'loginto', 'image_url', 'return', 'returnTo', 'return_to', 'checkout_url', 'continue', 'return_path'],
    'cmdi': ['cmd', 'exec', 'command', 'execute', 'ping', 'query', 'jump', 'code', 'reg', 'do', 'func', 'arg', 'option', 'load', 'process', 'step', 'read', 'function', 'req', 'feature', 'exe', 'module', 'payload', 'run', 'print']
}

def classify_url_by_params(url, params):
    """
    Takes a URL and a list of parameters it contains.
    Returns a list of vulnerability categories that the URL is a potential testing point for.
    """
    categories = set()
    for p in params:
        p_lower = p.lower()
        for cat, param_list in VULN_PARAMS.items():
            if p_lower in param_list:
                categories.add(cat)
                
    return list(categories)
