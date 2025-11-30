import os
import io
import base64
import secrets
import socket   # <--- add this
from flask import Flask, request, jsonify, send_from_directory, redirect, url_for
from pynput.keyboard import Controller as KeyController, Key
from pynput.mouse import Controller as MouseController, Button
import qrcode


app = Flask(__name__)

# -------- CONFIG: EDIT THESE --------
BASE_DIR = os.path.expanduser("/home/joeyyoel")  # <- change to your username
def get_local_ip():
    """
    Try to detect the LAN IP automatically.
    This opens a dummy UDP connection to 8.8.8.8 (Google DNS)
    just to discover which local IP is used.
    """
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
    except Exception:
        ip = "127.0.0.1"
    finally:
        s.close()
    return ip

# -----------------------------------

keyboard = KeyController()
mouse = MouseController()

# One random token per server run
PAIR_TOKEN = secrets.token_urlsafe(16)
paired_ips = set()  # stores IPs that are allowed


def safe_join(path):
    full = os.path.abspath(os.path.join(BASE_DIR, path))
    if not full.startswith(BASE_DIR):
        raise ValueError("Invalid path")
    return full


@app.before_request
def access_control():
    # Allow pairing routes to everyone
    if request.path.startswith("/pair"):
        return

    # Always allow laptop itself
    if request.remote_addr in ("127.0.0.1", "::1"):
        return

    # Allow paired phones
    if request.remote_addr in paired_ips:
        return

    return jsonify({"error": "not_paired", "your_ip": request.remote_addr}), 403


# ----------------- Pairing routes -----------------

@app.route("/pair")
def pair_page():
    # Only open /pair from the laptop for safety
    if request.remote_addr not in ("127.0.0.1", "::1"):
        return "Pairing page can only be opened from the laptop itself.", 403

    server_ip = get_local_ip()
    pair_url = f"http://{server_ip}:5000/pair-token/{PAIR_TOKEN}"
    print("Pairing URL:", pair_url)  # optional: helpful debug in terminal

    # Generate QR code as inline PNG
    qr = qrcode.QRCode(box_size=6, border=2)
    qr.add_data(pair_url)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")

    buf = io.BytesIO()
    img.save(buf, format="PNG")
    b64 = base64.b64encode(buf.getvalue()).decode("ascii")

    return f"""
    <!DOCTYPE html>
    <html>
    <head>
      <meta charset="utf-8">
      <title>Pair Phone</title>
      <style>
        body {{ font-family: sans-serif; text-align: center; margin-top: 40px; }}
        img {{ border: 1px solid #ccc; }}
        code {{ background: #f5f5f5; padding: 3px 5px; border-radius: 4px; }}
      </style>
    </head>
    <body>
      <h2>Scan this QR with your phone</h2>
      <p>Make sure your phone is on the same Wi-Fi.</p>
      <img src="data:image/png;base64,{b64}" alt="QR Code"><br><br>
      <p>If scanning doesn't open, you can manually open:<br>
      <code>{pair_url}</code></p>
    </body>
    </html>
    """


@app.route("/pair-token/<token>")
def pair_token_route(token):
    if token != PAIR_TOKEN:
        return "Invalid or expired pairing link.", 400

    ip = request.remote_addr
    paired_ips.add(ip)

    # After pairing, redirect straight to the main UI
    return redirect(url_for("index"))


# ----------------- Main UI -----------------

@app.route("/")
def index():
    return send_from_directory(".", "blackwireClient.html")


# ----------------- Mouse & keyboard -----------------

@app.route("/mouse/move", methods=["POST"])
def mouse_move():
    data = request.json or {}
    dx = float(data.get("dx", 0))
    dy = float(data.get("dy", 0))
    x, y = mouse.position
    mouse.position = (x + dx, y + dy)
    return jsonify({"status": "ok", "position": mouse.position})


@app.route("/mouse/click", methods=["POST"])
def mouse_click():
    button = (request.json or {}).get("button", "left")
    btn = Button.left if button == "left" else Button.right
    mouse.click(btn)
    return jsonify({"status": "ok"})


@app.route("/key/press", methods=["POST"])
def key_press():
    data = request.json or {}
    key_name = data.get("key")

    if not key_name:
        return jsonify({"error": "no key provided"}), 400

    # Map some special keys
    specials = {
        "ENTER": Key.enter,
        "BACKSPACE": Key.backspace,
        "SPACE": Key.space,
        "TAB": Key.tab,
        "ESC": Key.esc,
        "UP": Key.up,
        "DOWN": Key.down,
        "LEFT": Key.left,
        "RIGHT": Key.right,
    }

    k = specials.get(key_name.upper(), None)

    try:
        if k is not None:
            keyboard.press(k)
            keyboard.release(k)
        else:
            # Use the string directly for normal characters (a, b, 1, etc.)
            keyboard.press(key_name)
            keyboard.release(key_name)
    except Exception as e:
        return jsonify({"error": str(e)}), 400

    return jsonify({"status": "ok", "key": key_name})


# ----------------- Files (within BASE_DIR) -----------------

@app.route("/files/list")
def list_files():
    rel = request.args.get("path", "")
    try:
        path = safe_join(rel)
    except ValueError:
        return jsonify({"error": "invalid path"}), 400

    items = []
    for name in os.listdir(path):
        full = os.path.join(path, name)
        items.append({
            "name": name,
            "is_dir": os.path.isdir(full)
        })
    return jsonify({"path": path, "items": items})


@app.route("/files/delete", methods=["POST"])
def delete_file():
    rel = (request.json or {}).get("path", "")
    try:
        path = safe_join(rel)
    except ValueError:
        return jsonify({"error": "invalid path"}), 400

    if os.path.isdir(path):
        return jsonify({"error": "won't delete directories in this demo"}), 400

    if not os.path.exists(path):
        return jsonify({"error": "not found"}), 404

    os.remove(path)
    return jsonify({"status": "deleted", "path": path})


if __name__ == "__main__":
    ip = get_local_ip()
    print("Local IP detected:", ip)
    print("Open pairing page on laptop:  http://localhost:5000/pair")
    print("After pairing, use on phone:  http://%s:5000/" % ip)
    print("PAIR_TOKEN:", PAIR_TOKEN)
    app.run(host="0.0.0.0", port=5000)

