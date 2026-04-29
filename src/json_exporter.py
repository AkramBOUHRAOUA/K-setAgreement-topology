# src/json_exporter.py
import json
import os

def save_tree_as_json(tree_dict, folder_name="json", filename="tree_result"):
    """
    Saves the tree dictionary into a JSON file within a specific folder.
    """
    # Create the directory if it doesn't exist
    if not os.path.exists(folder_name):
        os.makedirs(folder_name)
        print(f"[*] Created directory: {folder_name}")

    file_path = os.path.join(folder_name, f"{filename}.json")
    
    with open(file_path, 'w', encoding='utf-8') as f:
        json.dump(tree_dict, f, indent=4, ensure_ascii=False)
    
    print(f"[*] JSON data exported to: {file_path}")