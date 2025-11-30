# 🖱️ BlackWire

![Version](https://img.shields.io/badge/version-0.1.0-blue)
![License](https://img.shields.io/badge/license-MIT-green)
![Systemd](https://img.shields.io/badge/systemd-enabled-orange)
![Python](https://img.shields.io/badge/python-3.10%2B-blue)

### *Turn your phone into a remote touchpad + keyboard for your Ubuntu machine.*

Because sometimes standing up to touch your laptop is simply
**unacceptable**.

------------------------------------------------------------------------

![BlackWire Demo](assets/image.png)

## 🚀 What is BlackWire?

BlackWire is a lightweight remote-control utility for Ubuntu that:

-   Lets you use your **phone as a wireless trackpad + keyboard**\
-   Secures access with **one-time QR pairing**\
-   Auto-detects your local IP\
-   Auto-starts at login using **systemd**\
-   Includes a small **GUI control window**\
-   Works perfectly on **iPhone & Android**\
-   Can be installed as a **.deb package** like a real app

**In short:**\
It turns your phone into a laptop remote. Smooth, simple, secure.

------------------------------------------------------------------------

## ✨ Features

-   📱 Phone-friendly touchpad UI\
-   ⌨️ On-screen keyboard\
-   🔐 One-time QR pairing\
-   🚀 Lag-free mouse movement\
-   🧩 Auto-detect server IP\
-   🧠 Auto-start via systemd\
-   🖥️ Control window (status + restart)\
-   📦 .deb packaging support\
-   🐍 100% Python (Flask + pynput + Tkinter)

------------------------------------------------------------------------

## 📦 Installation (from source)

Clone the project:

``` bash
git clone https://github.com/<your-name>/BlackWire.git
cd BlackWire
```

Install:

``` bash
pip3 install --user .
```

Run:

``` bash
blackwire
```

Open pairing page:

    http://localhost:5000/pair

Scan the QR with your phone → paired → control your Ubuntu machine.

------------------------------------------------------------------------

## ⚙️ Auto-start on Login (Recommended)

Enable the systemd user service:

``` bash
systemctl --user enable --now blackwire.service
```

Check status:

``` bash
systemctl --user status blackwire.service
```

Restart service:

``` bash
systemctl --user restart blackwire.service
```

Stop:

``` bash
systemctl --user stop blackwire.service
```

------------------------------------------------------------------------

## 🖥️ Control Window

Launch:

``` bash
blackwire-control
```

It provides:

-   Service status (Running / Inactive / Failed)\
-   Restart button\
-   Open Pair Page\
-   Quit

A `.desktop` launcher is included so you can pin it to your dock.

------------------------------------------------------------------------

## 📡 How Pairing Works

-   BlackWire generates a one-time pairing token\
-   Laptop shows a QR code\
-   Your phone opens `/pair-token/<token>`\
-   The server whitelists your phone's IP\
-   Only this phone can control your machine\
-   If Wi-Fi changes, just re-pair\
-   All communication stays inside your LAN

------------------------------------------------------------------------

## 📦 Building a .deb (Optional)

Install build tools:

``` bash
sudo apt install dh-python debhelper python3-stdeb
```

Build:

``` bash
python3 setup.py --command-packages=stdeb.command bdist_deb
```

Install:

``` bash
sudo apt install ./deb_dist/python3-blackwire_*.deb
```

Remove:

``` bash
sudo apt remove python3-blackwire
```

------------------------------------------------------------------------

## 🧩 Tech Stack

-   Python 3\
-   Flask\
-   pynput\
-   qrcode\
-   Tkinter\
-   systemd (user services)\
-   HTML + CSS + JavaScript

------------------------------------------------------------------------

## 🙃 Why the Name?

Because it's *wireless*, but it sounds like something mysterious and
dangerous.\
Also because naming things is hard.

------------------------------------------------------------------------

## 🧑‍💻 Contributing

Issues, PRs, and feature ideas are welcome.\
Break something? That's on you --- but we still appreciate the
enthusiasm.

------------------------------------------------------------------------

## 📄 License

MIT License.\
Feel free to copy, hack, fork, and modify --- just don't blame us if
your cat uses your phone to mess with your desktop.

------------------------------------------------------------------------

## ⭐ Like it?

-   Star it ⭐\
-   Fork it 🍴\
-   Share it 🔗\
-   Or ignore it 😄

------------------------------------------------------------------------
