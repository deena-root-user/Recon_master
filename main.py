import argparse
import sys
from subdomain_enum import enumerate_subdomains
from crawler import Crawler
from vuln_param_classifier import classify_url_by_params
from param_extractor import extract_params_from_url
from utils import setup_output_dir, save_to_file

def main():
    parser = argparse.ArgumentParser(description="Bug Bounty Recon Agent")
    parser.add_argument("-d", "--domain", required=True, help="Target domain (e.g., example.com)")
    parser.add_argument("-t", "--threads", type=int, default=10, help="Number of threads for crawling")
    parser.add_argument("-m", "--max-pages", type=int, default=200, help="Maximum number of pages to crawl")
    parser.add_argument("-o", "--output", default="recon_output", help="Output directory")
    
    args = parser.parse_args()
    domain = args.domain
    out_dir = args.output
    
    print(f"========== BUG BOUNTY RECON AGENT ==========")
    print(f"Target: {domain}")
    print(f"Threads: {args.threads}")
    print(f"Max Pages: {args.max_pages}")
    print(f"Output Dir: {out_dir}/")
    print(f"============================================")
    
    setup_output_dir(out_dir)
    
    # 1. Subdomain Enum
    subdomains = enumerate_subdomains(domain)
    save_to_file("subdomains.txt", subdomains, out_dir)
    
    # 2. Crawling
    print(f"\n[*] Starting crawler on {domain} and {len(subdomains)} subdomains...")
    crawler = Crawler(main_domain=domain, subdomains=subdomains, max_threads=args.threads)
    results = crawler.run(max_pages=args.max_pages)
    
    # 3. Save common results
    print("\n[*] Saving results...")
    save_to_file("urls_all.txt", results["urls_all"], out_dir)
    save_to_file("urls_with_params.txt", results["urls_with_params"], out_dir)
    save_to_file("urls_without_params.txt", results["urls_without_params"], out_dir)
    save_to_file("js_files.txt", results["js_files"], out_dir)
    save_to_file("api_endpoints.txt", results["api_endpoints"], out_dir)
    save_to_file("forms.txt", results["forms"], out_dir)
    save_to_file("inputs.txt", results["inputs"], out_dir)
    save_to_file("parameters.txt", results["parameters"], out_dir)
    
    # 4. Classify Vulnerable Params
    print("\n[*] Classifying parameters for potential vulnerabilities...")
    vuln_collections = {
        "xss": set(),
        "sqli": set(),
        "idor": set(),
        "ssrf": set(),
        "upload": set(),
        "redirect": set(),
        "cmdi": set()
    }
    
    for url in results["urls_with_params"]:
        params = extract_params_from_url(url)
        categories = classify_url_by_params(url, params)
        for cat in categories:
            if cat in vuln_collections:
                vuln_collections[cat].add(url)
                
    save_to_file("xss_params.txt", list(vuln_collections["xss"]), out_dir)
    save_to_file("sqli_params.txt", list(vuln_collections["sqli"]), out_dir)
    save_to_file("idor_params.txt", list(vuln_collections["idor"]), out_dir)
    
    # Optional extensions based on classifications
    if vuln_collections["ssrf"]:
        save_to_file("ssrf_params.txt", list(vuln_collections["ssrf"]), out_dir)
    if vuln_collections["upload"]:
        save_to_file("upload_params.txt", list(vuln_collections["upload"]), out_dir)
    if vuln_collections["redirect"]:
        save_to_file("redirect_params.txt", list(vuln_collections["redirect"]), out_dir)
    if vuln_collections["cmdi"]:
        save_to_file("cmdi_params.txt", list(vuln_collections["cmdi"]), out_dir)
        
    print("\n[+] Reconnaissance completed successfully!")
    print(f"[+] Look inside '{out_dir}/' for the generated artifacts.")

if __name__ == "__main__":
    main()
