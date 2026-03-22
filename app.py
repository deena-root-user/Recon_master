from flask import Flask, render_template, request, jsonify, send_from_directory
import threading
import os
import json
from urllib.parse import urlparse
from subdomain_enum import enumerate_subdomains
from crawler import Crawler
from param_extractor import extract_params_from_url
from vuln_param_classifier import classify_url_by_params
from utils import setup_output_dir, save_to_file

app = Flask(__name__)

# Global state to track scanner
scanner_status = {
    "is_running": False,
    "progress": "Idle",
    "domain": "",
    "results_ready": False
}

def sanitize_domain(domain_input):
    """Strips protocols and trailing paths to return just the clean domain/host."""
    domain = domain_input.strip()
    if not domain.startswith("http://") and not domain.startswith("https://"):
        domain = "http://" + domain
    parsed = urlparse(domain)
    clean_domain = parsed.netloc.split(':')[0]
    return clean_domain

def run_scan(raw_domain, threads, max_pages):
    global scanner_status
    scanner_status["is_running"] = True
    
    # Strip any http:// or extranious characters typed by the user
    domain = sanitize_domain(raw_domain)
    
    scanner_status["domain"] = domain
    scanner_status["results_ready"] = False
    
    out_dir = "recon_output"
    setup_output_dir(out_dir)
    
    try:
        scanner_status["progress"] = "Enumerating Subdomains..."
        subdomains = enumerate_subdomains(domain)
        save_to_file("subdomains.txt", subdomains, out_dir)
        
        scanner_status["progress"] = "Crawling Target and Subdomains..."
        crawler = Crawler(main_domain=domain, subdomains=subdomains, max_threads=threads)
        results = crawler.run(max_pages=max_pages)
        
        scanner_status["progress"] = "Saving Base Results..."
        save_to_file("urls_all.txt", results["urls_all"], out_dir)
        save_to_file("urls_with_params.txt", results["urls_with_params"], out_dir)
        save_to_file("urls_without_params.txt", results["urls_without_params"], out_dir)
        save_to_file("js_files.txt", results["js_files"], out_dir)
        save_to_file("api_endpoints.txt", results["api_endpoints"], out_dir)
        save_to_file("forms.txt", results["forms"], out_dir)
        save_to_file("inputs.txt", results["inputs"], out_dir)
        save_to_file("parameters.txt", results["parameters"], out_dir)
        
        scanner_status["progress"] = "Classifying Vulnerabilities..."
        vuln_collections = {
            "xss": set(), "sqli": set(), "idor": set(),
            "ssrf": set(), "upload": set(), "redirect": set(), "cmdi": set()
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
        if vuln_collections["ssrf"]: save_to_file("ssrf_params.txt", list(vuln_collections["ssrf"]), out_dir)
        if vuln_collections["upload"]: save_to_file("upload_params.txt", list(vuln_collections["upload"]), out_dir)
        if vuln_collections["redirect"]: save_to_file("redirect_params.txt", list(vuln_collections["redirect"]), out_dir)
        if vuln_collections["cmdi"]: save_to_file("cmdi_params.txt", list(vuln_collections["cmdi"]), out_dir)
            
        scanner_status["progress"] = "Finished!"
        scanner_status["is_running"] = False
        scanner_status["results_ready"] = True
    except Exception as e:
        scanner_status["progress"] = f"Error: {str(e)}"
        scanner_status["is_running"] = False

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/api/scan", methods=["POST"])
def start_scan():
    global scanner_status
    if scanner_status["is_running"]:
        return jsonify({"status": "error", "message": "Scan already in progress."})
        
    data = request.json
    domain_input = data.get("domain")
    threads = int(data.get("threads", 10))
    max_pages = int(data.get("max_pages", 200))
    
    if not domain_input:
        return jsonify({"status": "error", "message": "Domain is required."})
        
    thread = threading.Thread(target=run_scan, args=(domain_input, threads, max_pages))
    thread.daemon = True
    thread.start()
    
    return jsonify({"status": "success", "message": "Scan started."})

@app.route("/api/status")
def get_status():
    return jsonify(scanner_status)

@app.route("/api/results")
def get_results():
    if not os.path.exists("recon_output"):
        return jsonify({"files": {}})
        
    files_data = {}
    for filename in os.listdir("recon_output"):
        if filename.endswith(".txt"):
            with open(os.path.join("recon_output", filename), "r", encoding="utf-8") as f:
                lines = f.read().splitlines()
                # Exclude completely empty files to avoid blank tabs
                if lines:
                    files_data[filename] = lines
    return jsonify({"files": files_data})

@app.route("/api/download/<filename>")
def download_file(filename):
    """Serves the requested file from the recon_output directory as an attachment."""
    out_dir = os.path.join(os.getcwd(), "recon_output")
    # Basic directory traversal security
    if not filename.endswith(".txt") or ".." in filename or "/" in filename or "\\" in filename:
        return jsonify({"status": "error", "message": "Invalid file format."}), 400
        
    if os.path.exists(os.path.join(out_dir, filename)):
        return send_from_directory(out_dir, filename, as_attachment=True)
    return jsonify({"status": "error", "message": "File not found."}), 404

if __name__ == "__main__":
    app.run(debug=True, port=5000)
