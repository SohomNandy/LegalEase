import json

with open("postman/legal_assistant.postman_collection.json", encoding="utf-8") as f:
    data = json.load(f)

def find_items(items):
    for it in items:
        if "item" in it:
            find_items(it["item"])
        else:
            name = it.get("name", "")
            if "#42" in name or "N1" in name or "#50" in name:
                print("===", name, "===")
                print(it.get("request", {}).get("body", {}).get("raw"))
                print()

find_items(data.get("item", []))
