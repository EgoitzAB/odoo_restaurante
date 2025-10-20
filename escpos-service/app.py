import os
from flask import Flask, request, jsonify
from flask_cors import CORS
from printer import EscposNetworkPrinter, safe_print
from renderers import print_header, print_items, print_totals, print_footer

app = Flask(__name__)
# Permitir llamadas desde Odoo en navegador (configura orígenes vía env)
origins = os.getenv("CORS_ALLOW_ORIGIN", "*").split(",")
CORS(app, resources={r"/*": {"origins": [o.strip() for o in origins if o.strip()]}})

SERVICE_TOKEN = os.getenv("SERVICE_TOKEN", "").strip()  # opcional

def auth_ok(req):
    if not SERVICE_TOKEN:
        return True
    return req.headers.get("Authorization", "").replace("Bearer ", "") == SERVICE_TOKEN

@app.post("/print")
def print_ticket():
    if not auth_ok(request):
        return jsonify({"error": "unauthorized"}), 401

    data = request.get_json(force=True, silent=True) or {}
    host = data.get("printer_host") or os.getenv("PRINTER_HOST")
    port = int(data.get("printer_port") or os.getenv("PRINTER_PORT", "9100"))
    timeout = int(data.get("timeout", 10))
    if not host:
        return jsonify({"error": "printer_host requerido"}), 400

    encoding = data.get("encoding", "cp858")
    cut = bool(data.get("cut", True))
    pulse = bool(data.get("open_drawer", False))
    copies = int(data.get("copies", 1))
    profile = data.get("profile")

    header = data.get("header", {})
    items = data.get("items", [])
    totals = data.get("totals", {})
    footer = data.get("footer", {})
    currency = data.get("currency", "€")

    try:
        for _ in range(max(1, copies)):
            with EscposNetworkPrinter(host, port=port, timeout=timeout, profile=profile) as p:
                p.hw("INIT")
                p.charcode(encoding)
                p.set(align="left", text_type="A", width=1, height=1, density=5)

                print_header(p, header)

                if data.get("order_meta"):
                    meta = data["order_meta"]
                    p.set(align="left")
                    for k, v in meta.items():
                        p.text(f"{k}: {v}\n")
                    p.text("\n")

                print_items(p, items, currency=currency, show_qty=True)
                print_totals(p, totals, currency=currency)
                print_footer(p, footer)

                if pulse:
                    safe_print(p.cashdraw, 2)

                if cut:
                    safe_print(p.cut)
                else:
                    p.text("\n\n")

        return jsonify({"ok": True})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.get("/health")
def health():
    return jsonify({"status": "ok"})
