import os, time, hmac, hashlib, threading, requests
from flask import Flask, jsonify, render_template_string

app = Flask(__name__)
API_KEY = os.environ.get("DELTA_API_KEY", "").strip()
API_SECRET = os.environ.get("DELTA_API_SECRET", "").strip()
BASE_URL = "https://cdn-ind.testnet.deltaex.org"

state = {"balance": 0.0, "status": "Starting...", "last_order": "None", "logs": []}

def delta_req(method, path, body=""):
    ts = str(int(time.time()))
    sig = hmac.new(API_SECRET.encode(), (method + ts + path + body).encode(), hashlib.sha256).hexdigest()
    headers = {"api-key": API_KEY, "timestamp": ts, "signature": sig, "Content-Type": "application/json"}
    try:
        if method == "GET":
            return requests.get(BASE_URL + path, headers=headers, timeout=5).json()
        return requests.post(BASE_URL + path, headers=headers, data=body, timeout=5).json()
    except Exception as e:
        return {"error": str(e)}

def worker():
    while True:
        if API_KEY and API_SECRET:
            res = delta_req("GET", "/v2/wallet/balances")
            if res.get("success") and res.get("result"):
                for w in res["result"]:
                    if w.get("asset_symbol") in ["USD", "USDT", "DETO"]:
                        state["balance"] = float(w.get("balance", 0))
                state["status"] = "CONNECTED & ACTIVE (DEMO)"
            else:
                state["status"] = f"API Check: {res}"
        time.sleep(5)

threading.Thread(target=worker, daemon=True).start()

HTML = """
<!DOCTYPE html><html><head><meta name="viewport" content="width=device-width,initial-scale=1">
<title>ALAI QUANT - DELTA DEMO</title>
<style>body{background:#0b0f19;color:#fff;font-family:sans-serif;padding:16px}
.card{background:#131a2a;padding:16px;border-radius:12px;margin-bottom:12px;border:1px solid #1f293d}
.green{color:#10b981;font-weight:bold}</style>
<script>setInterval(()=>fetch('/api/status').then(r=>r.json()).then(d=>{
document.getElementById('bal').innerText='$'+d.balance.toFixed(2);
document.getElementById('st').innerText=d.status;
}),2000);</script></head><body>
<h2>ALAI QUANT - DELTA DEMO</h2>
<div class="card"><div>DEMO WALLET BALANCE</div><h1 id="bal" class="green">$0.00</h1></div>
<div class="card"><div>ENGINE STATUS</div><p id="st" class="green">Connecting...</p></div>
</body></html>
"""

@app.route("/")
def home(): return render_template_string(HTML)

@app.route("/api/status")
def status(): return jsonify(state)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 10000)))
