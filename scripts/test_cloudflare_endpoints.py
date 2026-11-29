import json
import urllib.request
import urllib.error
import ssl
import time

ssl_context = ssl._create_unverified_context()

BASE_URL = "https://legalease.sohomnandy9.workers.dev"

with open("postman/legal_assistant.postman_collection.json", encoding="utf-8") as f:
    collection = json.load(f)

endpoints = []

def recurse(items, folder=""):
    for it in items:
        if "item" in it:
            sub = f"{folder}/{it['name']}" if folder else it['name']
            recurse(it["item"], sub)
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
            
            # replace placeholders
            path = path.replace("{{base_url}}", "").replace("{{receipt_id}}", "rcpt_test_123").replace("{{metadata_id}}", "meta_test_123")
            if not path.startswith("/"):
                path = "/" + path

            body = ""
            c_type = "application/json"
            b_obj = req.get("body", {})
            if b_obj.get("mode") == "urlencoded":
                c_type = "application/x-www-form-urlencoded"
                pairs = [f"{u['key']}={u['value']}" for u in b_obj.get("urlencoded", [])]
                body = "&".join(pairs)
            elif b_obj.get("raw"):
                body = b_obj.get("raw")

            endpoints.append({
                "folder": folder,
                "name": name,
                "method": method,
                "path": path,
                "body": body,
                "content_type": c_type
            })

recurse(collection.get("item", []))

print(f"Testing {len(endpoints)} endpoints on Cloudflare: {BASE_URL}...\n")

passed = 0
failed = 0
results = []

for i, ep in enumerate(endpoints, 1):
    clean_path = ep["path"].replace("//", "/")
    if not clean_path.startswith("/"):
        clean_path = "/" + clean_path
    url = BASE_URL.rstrip("/") + clean_path
    method = ep["method"]
    headers = {"Content-Type": ep.get("content_type", "application/json"), "User-Agent": "LegalEase-QA-Tester/1.0"}
    data = ep["body"].encode("utf-8") if ep["body"] and method in ["POST", "PUT"] else None
    
    # expected status from name
    is_negative = "Negative" in ep["folder"] or ep["name"].startswith("N")
    expected_status = 200
    if "422" in ep["name"] or "Empty" in ep["name"] or "Unsupported" in ep["name"] or "No Consent" in ep["name"] or "No Confirm" in ep["name"]:
        expected_status = 422
    elif "404" in ep["name"] or "Unknown" in ep["name"]:
        expected_status = 404
    elif "201" in ep["name"] or "Receipt Generate" in ep["name"] or "Record Metadata" in ep["name"]:
        expected_status = 201
    elif "Bootstrap" in ep["name"]:
        expected_status = 202

    start = time.time()
    status_code = None
    res_text = ""
    error_msg = None
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    
    try:
        with urllib.request.urlopen(req, timeout=15, context=ssl_context) as resp:
            status_code = resp.status
            res_text = resp.read().decode("utf-8", errors="replace")
    except urllib.error.HTTPError as e:
        status_code = e.code
        res_text = e.read().decode("utf-8", errors="replace")
    except Exception as e:
        error_msg = str(e)
    
    elapsed = int((time.time() - start) * 1000)

    # Check match
    is_pass = False
    if status_code is not None:
        if expected_status == 200 and 200 <= status_code < 300:
            is_pass = True
        elif expected_status == 201 and status_code == 201:
            is_pass = True
        elif expected_status == 202 and status_code in [202, 409]:
            is_pass = True
        elif expected_status == 404 and status_code == 404:
            is_pass = True
        elif expected_status == 422 and status_code == 422:
            is_pass = True
        elif is_negative and status_code in [400, 404, 422]:
            is_pass = True
        else:
            is_pass = (status_code == expected_status)
    
    if is_pass:
        passed += 1
        tag = "PASS"
    else:
        failed += 1
        tag = "FAIL"
    
    err_info = f" ({error_msg})" if error_msg else ""
    print(f"[{tag}] #{i:2d} {method:6s} {clean_path:42s} -> HTTP {status_code}{err_info} ({elapsed}ms) - {ep['name']}")
    results.append({
        "num": i,
        "name": ep["name"],
        "folder": ep["folder"],
        "method": method,
        "path": ep["path"],
        "status": status_code,
        "expected": expected_status,
        "elapsed_ms": elapsed,
        "passed": is_pass
    })

print(f"\n==========================================")
print(f"TOTAL: {len(endpoints)} | PASSED: {passed} | FAILED: {failed}")
print(f"==========================================")

with open("scripts/cloudflare_test_results.json", "w", encoding="utf-8") as f:
    json.dump(results, f, indent=2)
