import os

def setup_output_dir(dir_name="recon_output"):
    """Creates the output directory if it does not exist."""
    if not os.path.exists(dir_name):
        os.makedirs(dir_name)

def save_to_file(file_name, data, dir_name="recon_output"):
    """Saves a list of data to a specific file inside the output directory, eliminating duplicates."""
    if not data:
        return
        
    unique_data = sorted(list(set(data)))
    file_path = os.path.join(dir_name, file_name)
    
    with open(file_path, "w", encoding="utf-8") as f:
        for item in unique_data:
            f.write(f"{item}\n")
    print(f"[*] Saved {len(unique_data)} items to {file_path}")
