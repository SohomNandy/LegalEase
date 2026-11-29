import json

with open("postman/legal_assistant.postman_collection.json", encoding="utf-8") as f:
    data = json.load(f)

def inspect_req(items):
    for it in items:
        if "item" in it:
            inspect_req(it["item"])
        else:
            if "#42" in it.get("name", ""):
                print(json.dumps(it, indent=2))

inspect_req(data.get("item", []))
