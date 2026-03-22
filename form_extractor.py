from bs4 import BeautifulSoup
from urllib.parse import urljoin

def extract_forms(html, url):
    """
    Parses HTML, returns:
    1. A list of formatted string representations of forms (action, method, inputs).
    2. A list of all identified input field names/types.
    """
    forms_list = []
    inputs_list = []
    
    try:
        soup = BeautifulSoup(html, "html.parser")
        forms = soup.find_all("form")
        for form in forms:
            action = form.get("action")
            method = form.get("method", "get").lower()
            action_url = urljoin(url, action) if action else url
            
            inputs = form.find_all(["input", "textarea", "select"])
            form_inputs = []
            
            for inp in inputs:
                inp_name = inp.get("name")
                inp_type = inp.get("type", "text") if inp.name == "input" else inp.name
                if inp_name:
                    form_inputs.append({"name": inp_name, "type": inp_type})
                    inputs_list.append(f"{inp_name} ({inp_type})")
                    
            forms_list.append({
                "action": action_url,
                "method": method,
                "inputs": form_inputs
            })
    except Exception:
        pass
        
    return forms_list, inputs_list
