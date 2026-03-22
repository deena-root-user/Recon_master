# Recon Master

Recon Master is a comprehensive Bug Bounty Reconnaissance Agent that helps security researchers and pentesters automate the initial phases of web application penetration testing. The tool crawls domains and subdomains, extracts endpoints, JavaScript files, forms, and parameters, and intelligently classifies them based on potential vulnerabilities.

It features both a **Command Line Interface (CLI)** and a **Web User Interface** for ease of use.

## Features
- **Subdomain Enumeration**: Discovers subdomains related to the target domain.
- **Deep Web Crawling**: Crawls through the main domain and discovered subdomains.
- **Asset Extraction**: Gathers endpoints, JS files, form actions, API routes, and parameter names.
- **Vulnerability Parameter Classification**: Analyzes gathered parameters to classify them into potential attack vectors such as:
  - Cross-Site Scripting (XSS)
  - SQL Injection (SQLi)
  - Insecure Direct Object Reference (IDOR)
  - Server-Side Request Forgery (SSRF)
  - Unrestricted File Upload
  - Open Redirect
  - Command Injection (CMDi)
- **Web UI & CLI**: Run it easily in your terminal or manage scans through a responsive web interface.

## Setup Details

### Prerequisites
Make sure you have Python 3.x installed. 

### Installation
1. Navigate to the tool's directory:
```bash
cd recon_agent
```

2. Install the required dependencies using pip:
```bash
pip install -r requirements.txt
```

*(Optional but recommended)* It is best practice to use a virtual environment:
```bash
python -m venv venv
# On Windows
venv\Scripts\activate
# On Linux/macOS
source venv/bin/activate

pip install -r requirements.txt
```

## Usage

### 1. Web UI (Flask App)
To launch the tool with its Web Interface, run the following command:
```bash
python app.py
```
After starting the server, open your web browser and navigate to `http://localhost:5000` or `http://127.0.0.1:5000`. You can start scans, monitor progress, and download the results directly from the UI.

### 2. Command Line Interface (CLI)
To run Recon Master directly from your terminal, use `main.py`:
```bash
python main.py -d example.com [options]
```

**Options:**
- `-d, --domain` (Required): Target domain (e.g., example.com)
- `-t, --threads`: Number of threads for crawling (default: 10)
- `-m, --max-pages`: Maximum number of pages to crawl (default: 200)
- `-o, --output`: Output directory where results will be saved (default: recon_output)

**Example:**
```bash
python main.py -d test.com -t 20 -m 500 -o scan_results
```

## Output Artifacts
Once a scan is completed, Recon Master will generate several `.txt` artifacts inside the specified output directory (by default `recon_output/`). These files include:
- `subdomains.txt`: List of discovered subdomains.
- `urls_all.txt`: All discovered URLs.
- `api_endpoints.txt`: URLs that look like API endpoints.
- `js_files.txt`: Discovered JavaScript files.
- `forms.txt` and `inputs.txt`: Exctracted HTML forms and inputs.
- `parameters.txt`: All URL parameters discovered.
- `xss_params.txt`, `sqli_params.txt`, `idor_params.txt`, etc.: Potential vulnerability targets based on parameter naming conventions.
