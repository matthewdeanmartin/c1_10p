"""Local owner UI. Only the native window can authorize publication."""
import contextlib
import io
import secrets
import subprocess
import sys
import tempfile
import threading
import tkinter as tk
import webbrowser
from concurrent.futures import ThreadPoolExecutor
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from tkinter import messagebox, simpledialog, ttk
from tkinter.scrolledtext import ScrolledText

import site_gate as gate


class Preview:
    def __init__(self, receipt):
        gate.reviewed_pages(receipt)
        token = "/" + secrets.token_hex(24) + "/"
        self.tmp = tempfile.TemporaryDirectory()
        folder = self.tmp.name

        class Static(SimpleHTTPRequestHandler):
            def __init__(self, *args):
                super().__init__(*args, directory=folder)

            def send_head(self):
                if self.headers.get("Host") != host or not self.path.startswith(token):
                    self.send_error(404)
                    return
                self.path = "/" + self.path[len(token):]
                return super().send_head()

            def list_directory(self, path):
                self.send_error(404)

            def end_headers(self):
                self.send_header("Cache-Control", "no-store")
                self.send_header("Referrer-Policy", "no-referrer")
                self.send_header("X-Frame-Options", "DENY")
                super().end_headers()

            def log_message(self, *args):
                pass

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Static)
        host = f"127.0.0.1:{self.server.server_port}"
        self.url = "http://" + host + token
        try:
            subprocess.run(["hugo", "--config", "hugo.toml,preview.toml", "--baseURL", self.url,
                            "--destination", folder, "--panicOnWarning"],
                           check=True, cwd=gate.ROOT, stdout=subprocess.PIPE)
            gate.reviewed_pages(receipt)
        except BaseException:
            self.server.server_close()
            self.tmp.cleanup()
            raise
        threading.Thread(target=self.server.serve_forever, daemon=True).start()

    def close(self):
        self.server.shutdown()
        self.server.server_close()
        self.tmp.cleanup()


def run(action, receipt, skip):
    output = io.StringIO()
    with contextlib.redirect_stdout(output):
        try:
            if action == "Review":
                receipt, changed = gate.review(None, desktop=True)
                return output.getvalue(), receipt, changed
            if action == "Requests":
                result = subprocess.run([sys.executable, "-X", "utf8", "-B", str(gate.ROOT / "tools/inbox.py")],
                                        capture_output=True, encoding="utf-8")
                return result.stdout + result.stderr, None, False
            if action != "Publish" or receipt is None:
                raise ValueError("Review first.")
            gate.publish(None, expected=receipt,
                         approve=lambda _, answer: answer == "publish" or (answer == "skip" and skip))
            return output.getvalue(), None, False
        except subprocess.CalledProcessError as error:
            return (f"{output.getvalue()}\n{error.cmd[0]} failed (exit {error.returncode}). "
                    "Check the terminal for details and inspect git status before retrying.", None, False)
        except (Exception, SystemExit) as error:
            return f"{output.getvalue()}\nStopped. {error}", None, False


class Desk:
    def __init__(self, root):
        self.root = root
        root.title("C1-10P  /  Private review")
        root.geometry("1020x700")
        root.minsize(720, 470)
        root.configure(background="#f0f4f5")
        self.pool = ThreadPoolExecutor(max_workers=1)
        self.receipt = self.preview = None
        self.busy = False
        bar = tk.Frame(root, bg="#133844", padx=22, pady=16)
        bar.pack(fill="x")
        tk.Label(bar, text="C1-10P   /   Private review", bg="#133844", fg="white",
                 font=("Segoe UI", 17, "bold")).pack(side="left")
        tk.Label(bar, text="OWNER ONLY", bg="#133844", fg="#9de1d2",
                 font=("Segoe UI", 10, "bold")).pack(side="right")
        controls = ttk.Frame(root, padding=12)
        controls.pack(fill="x")
        self.buttons = {}
        for name, label in [("Review", "Fetch & review"), ("Preview", "Preview in browser"),
                            ("Requests", "Private requests"), ("Publish", "Publish…")]:
            button = ttk.Button(controls, text=label, padding=(12, 7), command=lambda n=name: self.click(n))
            button.pack(side="right" if name == "Publish" else "left", padx=4)
            self.buttons[name] = button
        self.status = tk.StringVar(value="Fetch drafts to see the changes, or open the private request list.")
        tk.Label(root, textvariable=self.status, bg="#f0f4f5", anchor="w", padx=18,
                 font=("Segoe UI", 10)).pack(fill="x", pady=(0, 10))
        self.text = ScrolledText(root, wrap="word", font=("Consolas", 11), relief="flat",
                                 padx=16, pady=14, fg="#173544", state="disabled")
        self.text.pack(fill="both", expand=True, padx=16, pady=(0, 16))
        for tag, color in [("+", "#ddf6e6"), ("-", "#ffe5e1"), ("@", "#e0effa")]:
            self.text.tag_config(tag, background=color)
        self.enable(False)
        root.protocol("WM_DELETE_WINDOW", self.close)

    def enable(self, changed):
        for name, button in self.buttons.items():
            active = not self.busy and (name in ("Review", "Requests") or
                                        name == "Preview" and self.receipt or name == "Publish" and changed)
            button.configure(state="normal" if active else "disabled")

    def stop_preview(self):
        if self.preview:
            self.preview.close()
            self.preview = None

    def close(self):
        if self.busy:
            self.status.set("Please wait for the current operation to finish.")
            return
        self.stop_preview()
        self.pool.shutdown()
        self.root.destroy()

    def click(self, action):
        skip = False
        if action == "Preview":
            try:
                if not self.preview:
                    self.preview = Preview(self.receipt)
                webbrowser.open(self.preview.url)
            except (Exception, SystemExit) as error:
                messagebox.showerror("Cannot preview", str(error))
            return
        if action == "Publish":
            if not gate.words(gate.PRIVATE_WORDS):
                skip = messagebox.askyesno("No custom private words",
                    "Only built-in checks are active. Continue this time without a custom list?", default="no")
                if not skip:
                    return
            if simpledialog.askstring("Publish to the public repository",
                    "This commits and pushes the reviewed pages to GitHub.\nType publish to confirm.") != "publish":
                return
        self.stop_preview()
        self.busy = True
        self.enable(False)
        self.status.set({"Review": "Fetching drafts and checking the build…", "Requests": "Fetching requests…",
                         "Publish": "Rechecking approval and publishing…"}[action])
        future = self.pool.submit(run, action, self.receipt, skip)
        self.root.after(80, self.finish, future, action)

    def finish(self, future, action):
        if not future.done():
            self.root.after(80, self.finish, future, action)
            return
        report, self.receipt, changed = future.result()
        self.text.configure(state="normal")
        self.text.delete("1.0", "end")
        for line in report.splitlines(keepends=True):
            self.text.insert("end", line, line[:1] if action == "Review" else "")
        self.text.configure(state="disabled")
        self.text.yview_moveto(0)
        if report.startswith("Stopped.") or "\nStopped." in report:
            self.text.yview_moveto(1)
        self.status.set(("Read the diff and preview before publishing." if changed else "No changes.") if self.receipt
                        else "Private requests • Read only" if action == "Requests" else "See the result below.")
        self.busy = False
        self.enable(changed)


if __name__ == "__main__":
    window = tk.Tk()
    Desk(window)
    window.mainloop()
