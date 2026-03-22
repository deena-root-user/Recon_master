import requests
import re
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
import concurrent.futures
from form_extractor import extract_forms
from param_extractor import extract_params_from_url
from js_parser import extract_endpoints_from_js

class Crawler:
    def __init__(self, main_domain, subdomains, max_threads=10):
        self.main_domain = main_domain
        self.allowed_domains = set(subdomains)
        self.allowed_domains.add(main_domain)
        
        self.urls_all = set()
        self.urls_with_params = set()
        self.urls_without_params = set()
        self.js_files = set()
        self.api_endpoints = set()
        self.forms_data = [] 
        self.inputs = set()
        self.all_parameters = set()
        
        self.visited = set()
        self.to_visit = set()
        
        # Seed crawler safely
        for d in self.allowed_domains:
            if d: # Prevent empty strings
                self.to_visit.add(f"http://{d}")
                self.to_visit.add(f"https://{d}")
            
        self.max_threads = max_threads

    def is_allowed_domain(self, url):
        try:
            domain = urlparse(url).netloc.split(':')[0]
            # Ensure it's not maliciously returning empty or a completely different external host
            if not domain:
                return False
            return domain in self.allowed_domains or domain.endswith('.' + self.main_domain)
        except Exception:
            return False

    def crawl_page(self, url):
        if url in self.visited:
            return []
        
        self.visited.add(url)
        new_urls = set()
        
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 ReconAgent/2.0',
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8'
            }
            response = requests.get(url, headers=headers, timeout=10, allow_redirects=True, stream=True)
            
            # Use stream to only fetch content type without downloading giant binaries
            content_type = response.headers.get('Content-Type', '')
            
            if 'text/html' in content_type:
                text = response.text
                soup = BeautifulSoup(text, "html.parser")
                
                # Deeper extraction: A, LINK, IFRAME, AREA, EMBED
                for tag in soup.find_all(['a', 'link', 'iframe', 'area', 'embed'], href=True):
                    full_url = urljoin(url, tag['href']).split('#')[0]
                    if self.is_allowed_domain(full_url):
                        new_urls.add(full_url)
                        
                # Script and Media Extraction
                for tag in soup.find_all(['script', 'img', 'video', 'source'], src=True):
                    src_url = urljoin(url, tag['src']).split('#')[0]
                    if self.is_allowed_domain(src_url):
                        if tag.name == 'script' or src_url.endswith('.js'):
                            self.js_files.add(src_url)
                        else:
                            new_urls.add(src_url)
                            
                # Fallback Regex over the raw HTML body to catch anything JS/HTML missed
                # e.g. paths embedded in generic strings
                path_pattern = re.compile(r'(?:"|\')((?:http[s]?://[a-zA-Z0-9_\-\.]+)?/[a-zA-Z0-9_\-\./\?=&]+)(?:"|\')')
                for match in path_pattern.findall(text):
                    full_url = urljoin(url, match).split('#')[0]
                    if self.is_allowed_domain(full_url):
                        if full_url.endswith('.js'):
                            self.js_files.add(full_url)
                        else:
                            new_urls.add(full_url)
                        
                forms_list, inputs_list = extract_forms(text, url)
                for f in forms_list:
                    self.forms_data.append(f"Action: {f['action']} | Method: {f['method']} | Inputs: {f['inputs']}")
                    for inp in f['inputs']:
                        self.all_parameters.add(inp['name'])
                        
                for i in inputs_list:
                    self.inputs.add(i)

            elif 'javascript' in content_type or url.endswith('.js'):
                self.js_files.add(url)

        except requests.RequestException:
            pass # Soft fail connection errors gracefully
        except Exception:
            pass # Ignore random parsing errors
            
        return list(new_urls)

    def run(self, max_pages=100):
        pages_crawled = 0
        
        print(f"[*] Starting deep crawl with {self.max_threads} threads. Max pages: {max_pages}")
        
        while self.to_visit and pages_crawled < max_pages:
            current_batch = list(self.to_visit)[:self.max_threads * 2]
            self.to_visit.difference_update(current_batch)
            
            with concurrent.futures.ThreadPoolExecutor(max_workers=self.max_threads) as executor:
                results = executor.map(self.crawl_page, current_batch)
                
            for result in results:
                for url in result:
                    if url not in self.visited:
                        self.to_visit.add(url)
                        
            pages_crawled += len(current_batch)
            if pages_crawled % 50 == 0 or not self.to_visit:
                print(f"[*] Crawled {min(pages_crawled, max_pages)} pages...")

        for url in self.visited:
            self.urls_all.add(url)
            params = extract_params_from_url(url)
            if params:
                self.urls_with_params.add(url)
                self.all_parameters.update(params)
            else:
                self.urls_without_params.add(url)
                
        if self.js_files:
            print(f"[*] Parsing {len(self.js_files)} JavaScript files found...")
            js_urls = list(self.js_files)
            with concurrent.futures.ThreadPoolExecutor(max_workers=self.max_threads) as executor:
                js_results = executor.map(extract_endpoints_from_js, js_urls)
                
            for eps, params in js_results:
                self.api_endpoints.update(eps)
                self.all_parameters.update(params)
            
        return {
            "urls_all": list(self.urls_all),
            "urls_with_params": list(self.urls_with_params),
            "urls_without_params": list(self.urls_without_params),
            "js_files": list(self.js_files),
            "api_endpoints": list(self.api_endpoints),
            "forms": self.forms_data,
            "inputs": list(self.inputs),
            "parameters": list(self.all_parameters)
        }
