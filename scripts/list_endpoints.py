import json

with open("postman/legal_assistant.postman_collection.json", encoding="utf-8") as f:
    data = json.load(f)

endpoints = []

def recurse(items, folder=""):
    for it in items:
        if "item" in it:
            subfolder = f"{folder}/{it['name']}" if folder else it['name']
            recurse(it["item"], subfolder)
        else:
            name = it.get("name")
            req = it.get("request", {})
            method = req.get("method")
            url = req.get("url", {})
            if isinstance(url, dict):
                path_parts = url.get("path", [])
                path = "/" + "/".join(path_parts) if isinstance(path_parts, list) else url.get("raw", "")
            else:
                path = str(url).replace("{{baseUrl}}", "").replace("http://127.0.0.1:8000", "").replace("http://localhost:8000", "")
                if not path.startswith("/"):
                    path = "/" + path
            # replace variables like :id or {id}
            body = req.get("body", {}).get("raw", "")
            endpoints.append({
                "folder": folder,
                "name": name,
                "method": method,
                "path": path,
                "body": body
            })

recurse(data.get("item", []))
print(f"Total endpoints in collection: {len(endpoints)}")
for i, ep in enumerate(endpoints, 1):
    print(f"{i:2d}. [{ep['folder']}] {ep['method']:6s} {ep['path']}")
