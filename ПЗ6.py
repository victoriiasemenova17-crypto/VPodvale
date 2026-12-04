import json
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlencode, urlparse
from urllib.request import urlopen
import requests


#задача 1
def next_step(base, item_id):
    r = requests.get(f"{base.rstrip('/')}/programs/{item_id}", timeout=5)
    if r.status_code == 404:
        return None
    r.raise_for_status()
    for step in r.json().get("steps", []):
        if not step["done"]:
            return step["title"]
    return ""


#задача 2
def available_ids(base, section, phrase):
    query = urlencode({"section": section, "q": phrase})
    url = f"{base.rstrip('/')}/search?{query}"
    with urlopen(url, timeout=5) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    return sorted({item["id"] for item in data["items"] if item["available"]})


#задача 3
def totals_by_group(base):
    totals = {}
    seen = set()
    cursor = None
    while True:
        params = {"cursor": cursor} if cursor is not None else None
        r = requests.get(f"{base.rstrip('/')}/feed", params=params, timeout=5)
        r.raise_for_status()
        data = r.json()
        for item in data["items"]:
            if item["id"] not in seen:
                seen.add(item["id"])
                group = item["group"]
                totals[group] = totals.get(group, 0) + item["amount"]
        cursor = data["next_cursor"]
        if cursor is None:
            break
    return totals


#задача 4
def place_order(base, ref, text, key):
    r = requests.post(
        f"{base.rstrip('/')}/orders",
        json={"ref": ref, "text": text},
        headers={"Idempotency-Key": key},
        timeout=5,
    )
    if r.status_code in (200, 201):
        return r.json()["id"]
    if r.status_code == 409:
        raise ValueError("Idempotency-Key conflict")
    r.raise_for_status()


#задача 5
def compare_copy(base, key, old_tag):
    headers = {"If-None-Match": old_tag} if old_tag is not None else {}
    r = requests.head(f"{base.rstrip('/')}/assets/{key}", headers=headers, timeout=5)
    if r.status_code == 304:
        return ("SAME", old_tag)
    if r.status_code == 200:
        return ("NEW", r.headers.get("ETag"))
    if r.status_code == 404:
        return ("MISSING", None)
    if r.status_code == 403:
        return ("UNKNOWN", None)
    r.raise_for_status()


#задача 6
def release_state(base, run_id, sha):
    r = requests.get(f"{base.rstrip('/')}/runs/{run_id}", timeout=5)
    if r.status_code != 200:
        return "UNKNOWN"
    run = r.json()
    if run.get("head_sha") != sha:
        return "UNKNOWN"
    status = run.get("status")
    conclusion = run.get("conclusion")
    if status in ("queued", "in_progress") and conclusion is None:
        return "WAIT"
    if status == "completed" and conclusion in ("failure", "cancelled", "timed_out"):
        return "HOLD"
    if not (status == "completed" and conclusion == "success"):
        return "UNKNOWN"
    m = requests.get(
        f"{base.rstrip('/')}/api/v1/query",
        params={"query": 'up{job="radio"}'},
        timeout=5,
    )
    if m.status_code != 200:
        return "UNKNOWN"
    payload = m.json()
    data = payload.get("data")
    if (
        payload.get("status") != "success"
        or not isinstance(data, dict)
        or data.get("resultType") != "vector"
        or not isinstance(data.get("result"), list)
    ):
        return "UNKNOWN"
    states = {}
    for inst in ("radio-a", "radio-b"):
        rows = [
            row
            for row in data["result"]
            if isinstance(row, dict)
            and isinstance(row.get("metric"), dict)
            and row["metric"].get("instance") == inst
        ]
        if len(rows) == 1:
            val = rows[0].get("value")
            if isinstance(val, list) and len(val) == 2 and val[1] in ("0", "1"):
                states[inst] = val[1]
            else:
                states[inst] = None
        else:
            states[inst] = None
    if "0" in states.values():
        return "HOLD"
    if all(v == "1" for v in states.values()):
        return "READY"
    return "UNKNOWN"


if __name__ == "__main__":
    orders = {}
    SHA = "a1b2c3d4"

    class MockServer(BaseHTTPRequestHandler):
        def log_message(self, format, *args):
            pass

        def send_json(self, code, obj):
            body = json.dumps(obj).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            p = urlparse(self.path)
            qs = parse_qs(p.query)
            if p.path == "/programs/107":
                self.send_json(200, {"steps": [
                    {"title": "Сверить номер", "done": True},
                    {"title": "Проверить уровни микрофонов", "done": False},
                    {"title": "Записать результат", "done": False},
                ]})
            elif p.path == "/programs/999":
                self.send_response(404)
                self.end_headers()
            elif p.path == "/search":
                self.send_json(200, {"items": [
                    {"id": 19, "available": True},
                    {"id": 17, "available": False},
                    {"id": 18, "available": True},
                    {"id": 19, "available": True},
                ]})
            elif p.path == "/feed":
                cur = qs.get("cursor", [None])[0]
                if cur is None:
                    self.send_json(200, {
                        "items": [
                            {"id": 17, "group": "Утро", "amount": 4},
                            {"id": 18, "group": "Вечер", "amount": 6},
                        ],
                        "next_cursor": "p2",
                    })
                elif cur == "p2":
                    self.send_json(200, {"items": [], "next_cursor": "p3"})
                else:
                    self.send_json(200, {
                        "items": [
                            {"id": 18, "group": "Вечер", "amount": 6},
                            {"id": 19, "group": "Утро", "amount": 3},
                        ],
                        "next_cursor": None,
                    })
            elif p.path == "/runs/707":
                self.send_json(200, {"head_sha": SHA, "status": "completed", "conclusion": "success"})
            elif p.path == "/api/v1/query":
                self.send_json(200, {
                    "status": "success",
                    "data": {
                        "resultType": "vector",
                        "result": [
                            {"metric": {"instance": "radio-a"}, "value": [1, "1"]},
                            {"metric": {"instance": "radio-b"}, "value": [1, "1"]},
                        ],
                    },
                })

        def do_POST(self):
            body = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))))
            key = self.headers.get("Idempotency-Key")
            if key in orders:
                if orders[key]["body"] == body:
                    self.send_json(200, {"id": orders[key]["id"]})
                else:
                    self.send_json(409, {"error": "conflict"})
            else:
                orders[key] = {"id": 1207, "body": body}
                self.send_json(201, {"id": 1207})

        def do_HEAD(self):
            inm = self.headers.get("If-None-Match")
            if self.path == "/assets/jingle.ogg":
                if inm == '"radio-v2"':
                    self.send_response(304)
                    self.end_headers()
                else:
                    self.send_response(200)
                    self.send_header("ETag", '"radio-v2"')
                    self.end_headers()
            else:
                self.send_response(404)
                self.end_headers()




    server = HTTPServer(("127.0.0.1", 0), MockServer)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{server.server_address[1]}"

    print("1:", next_step(base, 107), next_step(base, 999))
    print("2:", available_ids(base, "Студия Б", "прямой эфир"))
    print("3:", totals_by_group(base))
    print("4:", place_order(base, 407, "Поставить заставку перед интервью", "order-407"))
    print("5:", compare_copy(base, "jingle.ogg", '"radio-v1"'), compare_copy(base, "jingle.ogg", '"radio-v2"'))
    print("6:", release_state(base, 707, SHA))

    server.shutdown()
