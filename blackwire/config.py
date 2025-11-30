# config.py — central config for Black Wire

# Server
PORT = 5000  # Flask port

# Pairing
PAIR_TOKEN_BYTES = 16  # length used for secrets.token_urlsafe
QR_BOX_SIZE = 6        # QR "pixel" size
QR_BORDER = 2          # QR border thickness

# Touchpad behaviour
TOUCHPAD_SPEED = 1.2   # higher = faster cursor movement
