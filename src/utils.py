import json, os

def save_metadata(meta, path="indexes/metadata.json"):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path,'w',encoding='utf-8') as f:
        json.dump(meta, f, ensure_ascii=False, indent=2)

def export_citation(item):
    return f"{item['title'] or item['filename']} — {item['filename']} — chunk {item['id']}"