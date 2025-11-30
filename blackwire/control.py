import subprocess
import tkinter as tk
from tkinter import ttk

from . import config


def get_service_status() -> str:
    """
    Return systemd user service status for blackwire.service.
    Possible values: 'active', 'inactive', 'failed', 'activating', etc.
    """
    try:
        result = subprocess.run(
            ["systemctl", "--user", "is-active", "blackwire.service"],
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            text=True,
            check=False,
        )
        return result.stdout.strip() or "unknown"
    except Exception:
        return "unknown"


class BlackWireControl(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Black Wire")
        self.configure(padx=12, pady=12)
        self.resizable(False, False)

        # Basic styling
        self.style = ttk.Style(self)
        try:
            self.style.theme_use("clam")
        except Exception:
            pass

        title = ttk.Label(
            self,
            text=f"Black Wire control (port {config.PORT})",
            font=("sans", 10, "bold"),
        )
        title.grid(row=0, column=0, columnspan=1, pady=(0, 4), sticky="w")

        # Status label
        self.status_label = ttk.Label(
            self,
            text="Status: ...",
            font=("sans", 9),
        )
        self.status_label.grid(row=1, column=0, columnspan=1, pady=(0, 10), sticky="w")

        # Buttons
        btn_pair = ttk.Button(self, text="Open Pair Page", command=self.open_pair)
        btn_pair.grid(row=2, column=0, sticky="ew", pady=2)

        self.btn_restart = ttk.Button(
            self, text="Restart Server", command=self.restart_server
        )
        self.btn_restart.grid(row=3, column=0, sticky="ew", pady=2)

        btn_quit = ttk.Button(self, text="Quit", command=self.quit_app)
        btn_quit.grid(row=4, column=0, sticky="ew", pady=(6, 0))

        self.columnconfigure(0, weight=1)

        # Kick off periodic status updates
        self.update_status()

    def open_pair(self):
        subprocess.Popen(
            ["xdg-open", f"http://localhost:{config.PORT}/pair"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )

    def restart_server(self):
        # Optionally disable button briefly
        self.btn_restart.configure(state="disabled")
        subprocess.Popen(
            ["systemctl", "--user", "restart", "blackwire.service"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        # Re-check status soon after restart
        self.after(1500, self.update_status)
        self.after(2000, lambda: self.btn_restart.configure(state="normal"))

    def quit_app(self):
        self.destroy()

    def update_status(self):
        status = get_service_status()

        if status == "active":
            text = "Status: Running"
            fg = "#059669"  # green-ish
        elif status in ("inactive", "failed"):
            text = f"Status: {status.capitalize()}"
            fg = "#b91c1c"  # red-ish
        elif status == "activating":
            text = "Status: Starting..."
            fg = "#d97706"  # orange-ish
        else:
            text = f"Status: {status}"
            fg = "#4b5563"  # muted gray

        # ttk.Label doesn't support foreground directly in all themes, but this
        # works with clam and most defaults.
        self.status_label.configure(text=text, foreground=fg)

        # Poll again in 2 seconds
        self.after(2000, self.update_status)


def main():
    app = BlackWireControl()
    app.mainloop()


if __name__ == "__main__":
    main()
