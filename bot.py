import os, time, hmac, hashlib, requests
from flask import Flask, jsonify, render_template_string

app = Flask(__name__)
API_KEY = os.environ.get("DELTA_API_KEY", "").strip()
API_SECRET = os.environ.get("DELTA_API_SECRET", "").strip()
BASE_URL = "https://cdn-ind.testnet.deltaex.org"

def fetch_delta():
    if not API_KEY or not API_SECRET:
        return {"balance": 0.0, "status": "ERROR: API_KEY or SECRET missing in Render Environment!"}
    ts = str(int(time.time()))
    path = "/v2/wallet/balances"
    sig = hmac.new(API_SECRET.encode(), ("GET" + ts + path).encode(), hashlib.sha256).hexdigest()
    headers = {"api-key": API_KEY, "timestamp": ts, "signature": sig}
    try:
        r = requests.get(BASE_URL + path, headers=headers, timeout=6).json()
        if r.get("success") and r.get("result"):
            bal = sum(float(w.get("balance", 0)) for w in r["result"])
            return {"balance": bal, "status": "CONNECTED & ACTIVE (DEMO)"}
        return {"balance": 0.0, "status": f"DELTA MSG: {r}"}
    except Exception as e:
        return {"balance": 0.0, "status": f"NET ERROR: {str(e)}"}

HTML = """
<!DOCTYPE html><html><head><meta name="viewport" content="width=device-width,initial-scale=1">
<title>ALAI QUANT - DELTA DEMO</title>
<style>body{background:#0b0f19;color:#fff;font-family:sans-serif;padding:16px}
.card{background:#131a2a;padding:16px;border-radius:12px;margin-bottom:12px;border:1px solid #1f293d}
.green{color:#10b981;font-weight:bold;word-break:break-word}</style>
<script>
function upd(){fetch('/api/status').then(r=>r.json()).then(d=>{
document.getElementById('bal').innerText='$'+d.balance.toFixed(2);
document.getElementById('st').innerText=d.status;
});}
window.onload=upd; setInterval(upd,4000);
</script></head><body>
<h2>ALAI QUANT - DELTA DEMO</h2>
<div class="card"><div>DEMO WALLET BALANCE</div><h1 id="bal" class="green">$0.00</h1></div>
<div class="card"><div>ENGINE STATUS</div><p id="st" class="green">Checking Delta API...</p></div>
</body></html>
"""

@app.route("/")
def home(): return render_template_string(HTML)

@app.route("/api/status")
def status(): return jsonify(fetch_delta())

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 10000)))
