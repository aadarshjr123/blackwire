import io
import webbrowser
import base64
import secrets
import socket
import os
from flask import (
    Flask,
    request,
    jsonify,
    render_template,
    redirect,
    url_for,
)
from pynput.keyboard import Controller as KeyController, Key
from pynput.mouse import Controller as MouseController, Button
import qrcode
from . import config

BASE_DIR = os.path.dirname(__file__)

app = Flask(
    __name__,
    template_folder=os.path.join(BASE_DIR, "templates"),
    static_folder=os.path.join(BASE_DIR, "static"),
)

# --- Devices we control ---
keyboard = KeyController()
mouse = MouseController()

# --- Pairing state (in-memory) ---
PAIR_TOKEN = secrets.token_urlsafe(config.PAIR_TOKEN_BYTES)
paired_ips = set()  # IPs that are allowed to control


def print_ascii_qr(data: str):
    """Print a QR code as ASCII blocks in the terminal."""
    qr = qrcode.QRCode(
        box_size=config.QR_BOX_SIZE,
        border=config.QR_BORDER,
    )
    qr.add_data(data)
    qr.make(fit=True)
    matrix = qr.get_matrix()
    for row in matrix:
        line = "".join("██" if cell else "  " for cell in row)
        print(line)


def ensure_first_run_pair_page(ip: str):
    """
    On very first run, open the /pair page in the default browser,
    and write a flag file so we don't do it again.
    """
    config_dir = os.path.join(os.path.expanduser("~"), ".config", "blackwire")
    flag_file = os.path.join(config_dir, "first_run_done")

    if os.path.exists(flag_file):
        return

    try:
        os.makedirs(config_dir, exist_ok=True)
        url = f"http://localhost:{config.PORT}/pair"
        webbrowser.open(url)
        with open(flag_file, "w") as f:
            f.write("ok\n")
    except Exception as e:
        # If anything fails, just fail silently; server will still run
        print("First-run pair page error:", e)


def get_local_ip() -> str:
    """
    Detect the LAN IP (Wi-Fi IP) so we can build a usable URL in the QR code.
    """
    import socket as _socket

    s = _socket.socket(_socket.AF_INET, _socket.SOCK_DGRAM)
    try:
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
    except Exception:
        ip = "127.0.0.1"
    finally:
        s.close()
    return ip


@app.before_request
def access_control():
    """
    Security middleware:
    - /pair* routes are always allowed (for onboarding).
    - localhost (laptop itself) always allowed.
    - After pairing, the phone's IP is added to paired_ips and allowed.
    """
    path = request.path

    # Allow pairing endpoints
    if path.startswith("/pair"):
        return

    # Always allow laptop itself
    if request.remote_addr in ("127.0.0.1", "::1"):
        return

    # Allow previously paired phones
    if request.remote_addr in paired_ips:
        return

    # Block everyone else
    return jsonify({"error": "not_paired", "your_ip": request.remote_addr}), 403


# ----------------- Pairing routes -----------------


@app.route("/pair")
def pair_page():
    """
    Show a QR code on the laptop that the phone can scan to pair.
    Only accessible from localhost for safety.
    """
    if request.remote_addr not in ("127.0.0.1", "::1"):
        return "Pairing page can only be opened from the laptop itself.", 403

    server_ip = get_local_ip()
    pair_path = url_for("pair_token_route", token=PAIR_TOKEN)
    pair_url = f"http://{server_ip}:5000{pair_path}"

    # Generate QR code as inline PNG
    qr = qrcode.QRCode(
    box_size=config.QR_BOX_SIZE,
    border=config.QR_BORDER,
    )
    qr.add_data(pair_url)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")

    buf = io.BytesIO()
    img.save(buf, format="PNG")
    b64 = base64.b64encode(buf.getvalue()).decode("ascii")
    qr_data_url = f"data:image/png;base64,{b64}"

    return render_template("pair.html", qr_data_url=qr_data_url, pair_url=pair_url, server_ip=server_ip)


@app.route("/pair-token/<token>")
def pair_token_route(token: str):
    """
    Called when the phone opens the link encoded in the QR.
    If token matches, we remember that phone's IP.
    """
    if token != PAIR_TOKEN:
        return "Invalid or expired pairing link.", 400

    ip = request.remote_addr
    paired_ips.add(ip)
    print(f"Paired new device: {ip}")

    return redirect(url_for("index"))


# ----------------- Main UI -----------------


@app.route("/")
def index():

    return render_template("index.html", touchpad_speed=config.TOUCHPAD_SPEED)

# ----------------- Mouse & keyboard APIs -----------------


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
    data = request.json or {}
    button = data.get("button", "left")
    btn = Button.left if button == "left" else Button.right
    mouse.click(btn)
    return jsonify({"status": "ok"})


@app.route("/key/press", methods=["POST"])
def key_press():
    data = request.json or {}
    key_name = data.get("key")

    if not key_name:
        return jsonify({"error": "no key provided"}), 400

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

    k = specials.get(key_name.upper())

    try:
        if k is not None:
            keyboard.press(k)
            keyboard.release(k)
        else:
            # normal characters
            keyboard.press(key_name)
            keyboard.release(key_name)
    except Exception as e:
        return jsonify({"error": str(e)}), 400

    return jsonify({"status": "ok", "key": key_name})

def main():
    ip = get_local_ip()
    print("Local IP detected:", ip)
    print(f"Open pairing page on laptop:  http://localhost:{config.PORT}/pair")
    print("After pairing, use on phone:  http://%s:%d/" % (ip, config.PORT))
    print("PAIR_TOKEN:", PAIR_TOKEN)

    pair_url = f"http://{ip}:{config.PORT}/pair-token/{PAIR_TOKEN}"
    print("\nScan this QR from your phone (terminal view):\n")
    print_ascii_qr(pair_url)
    print()

    # Only on very first run, open /pair automatically
    ensure_first_run_pair_page(ip)

    app.run(host="0.0.0.0", port=config.PORT)



if __name__ == "__main__":
    main()


