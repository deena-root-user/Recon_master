import requests

def enumerate_subdomains(domain):
    """
    Enumerates subdomains using crt.sh API.
    Returns a deduplicated list of discovered subdomains.
    """
    subdomains = set()
    print(f"[*] Enumerating subdomains for {domain} using crt.sh...")
    url = f"https://crt.sh/?q=%25.{domain}&output=json"
    
    try:
        response = requests.get(url, timeout=20)
        if response.status_code == 200:
            data = response.json()
            for entry in data:
                name_value = entry.get('name_value', '')
                if '\n' in name_value:
                    for sub in name_value.split('\n'):
                        subdomains.add(sub.strip().lower())
                else:
                    subdomains.add(name_value.strip().lower())
    except Exception as e:
        print(f"[-] Error enumerating subdomains from crt.sh: {e}")

    # Remove cross-domain wildcards
    clean_subdomains = {sub for sub in subdomains if not sub.startswith('*')}
    print(f"[+] Found {len(clean_subdomains)} subdomains.")
    return list(clean_subdomains)
