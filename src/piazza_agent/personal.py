import sys, os, json, secrets, threading, time, subprocess, signal, webbrowser, fcntl
from pathlib import Path
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from urllib.parse import parse_qs
from html import escape as e
from urllib.request import urlopen
from .bridge import execute, valid

base = Path(__file__).resolve().parent
root = Path.home() / ".config/mcp-piazza/personal"
cookie = root.parent / "cookies.json"
pending = root / "pending"
token = "/" + secrets.token_urlsafe(32)
lock = threading.Lock()
session = {}
draft = {}
proc = None
state = "Ready"
notice = ""
wanted = False
retry = 0


def save(path, data):
    tmp = path.with_suffix(".new")
    tmp.write_text(json.dumps(data))
    tmp.replace(path)


def openpage():
    subprocess.Popen(["/usr/bin/open", origin + token])


def stop():
    global proc, state, wanted
    wanted = False
    if proc and proc.poll() is None:
        proc.terminate()
        try:
            proc.wait(4)
        except subprocess.TimeoutExpired:
            proc.kill()
    proc = None
    state = "Stopped"


def tick():
    global state
    if draft and draft["expires"] < time.time():
        draft.clear()
    if pending.exists() and not draft and session:
        try:
            d = json.loads(pending.read_text())
            if (
                session
                and d["uid"] == session["uid"]
                and time.time() < d["expires"] <= time.time() + 600
            ):
                stage(d)
                openpage()
        finally:
            pending.unlink(missing_ok=True)


def monitor():
    while True:
        time.sleep(2)
        with lock:
            try:
                tick()
            except Exception:
                pass


def course(nid):
    return next(c for c in session["courses"] if c["id"] == nid)


def stage(d):
    c = course(d["course"])
    if draft or not valid(d, c) or c["name"] != d["label"]:
        raise ValueError()
    draft.update(
        {k: d[k] for k in ("course", "label", "folder", "title", "body", "expires")},
        ticket=secrets.token_urlsafe(),
    )


def submit(ticket):
    if not draft or draft["ticket"] != ticket or draft["expires"] <= time.time():
        raise ValueError()
    d = draft.copy()
    draft.clear()
    return execute(dict(session, **d, op="publish"))["receipt"]


def form(op, label, fields=""):
    return f'<form method=post action="{token}"><input type=hidden name=op value="{op}">{fields}<button>{label}</button></form>'


def page(msg="", extra=""):
    out = """<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>Piazza for Agent</title>
<style>body{background:#f2f5f9;color:#182a44;font:16px/1.55 system-ui;margin:48px auto;padding:0 20px;max-width:740px;overflow-wrap:anywhere}section{background:white;border:1px solid #dee5ee;padding:24px;border-radius:18px;margin:16px 0}h1,h2,h3,p{margin:0 0 14px}small,a{color:#336292}button,input,select,textarea{max-width:100%;font:inherit;border-radius:9px;padding:9px 14px;border:1px solid #ccd6e1;background:white;margin:4px 4px 4px 0;box-sizing:border-box}textarea,input{width:100%}button{background:#165a99;color:white;border:none;cursor:pointer;text-align:left}button:hover{background:#113b66}pre{font:inherit;white-space:pre-wrap;word-break:break-word}aside{background:#fff2d6;padding:14px;border-radius:12px}details{margin:14px 0}summary{cursor:pointer}form{margin:0}input[type=checkbox]{width:auto}b{color:#a94711}</style>"""
    out += f'<small>Piazza for Agent　 /　{e(state)}　 ·　 <a href="{token}">Refresh</a></small><h1>Piazza</h1>'
    if msg or notice:
        out += "<aside>" + e(msg or notice) + "</aside>"
    if not session:
        return (
            out
            + """<section><h2>Sign in to Piazza</h2><p>Your password is sent to Piazza. Your session is stored on this Mac and shared with the local MCP server.</p>"""
            + form(
                "login",
                "Sign in",
                '<input type=email name=email placeholder="Piazza email" required><input type=password name=password placeholder="Password" required>',
            )
            + "<details><summary>Use a signed-in browser (supports school SSO)</summary><p>This reads Piazza cookies from local browsers. macOS may request Keychain access.</p>"
            + form("browser", "Use browser session")
            + "</details></section>"
            + form("quit", "Stop local service")
        )
    out += f'<p>Signed in as　{e(str(session["name"]))}</p>'
    if draft:
        d = draft
        out += f"""<section><h2>Review question before publishing</h2><b>Named post · Visible to the whole class · May notify classmates and instructors</b><p>{e(d["label"])}　 /　{e(d["course"])}　 /　{e(d["folder"])}</p><h3>{e(d["title"])}</h3><pre>{e(d["body"])}</pre><small>Expires at {time.strftime("%H:%M:%S",time.localtime(d["expires"]))}</small>"""
        hidden = f'<input type=hidden name=ticket value="{d["ticket"]}">'
        out += (
            form("cancel", "Cancel draft", hidden)
            + form(
                "send",
                "Confirm and publish",
                hidden
                + "<label><input required type=checkbox name=agree value=yes>I reviewed the content and audience</label>",
            )
            + "</section>"
        )
    if extra:
        out += "<section>" + extra + "</section>"
    opts = "".join(
        f'<option value="{e(c["id"])}">{e(c["name"])}</option>'
        for c in session["courses"]
    )
    out += (
        "<section><h2>My courses</h2>"
        + form(
            "feed",
            "View posts",
            f'<select name=course>{opts}</select><input name=query placeholder="Search or leave blank for recent activity">',
        )
        + "</section>"
    )
    return (
        out
        + form("relogin", "Sign in again")
        + form("quit", "Stop local service")
        + "<small>The session remains stored locally. Opening a post may mark it as read.</small>"
    )


def login(q):
    s = execute(dict(q, op="login"))
    if not s.get("cookies", {}).get("session_id"):
        raise ValueError()
    save(cookie, s["cookies"])
    session.update(s)


def act(f):
    global notice
    op = f["op"]
    if op == "quit":
        stop()
        threading.Thread(target=http.shutdown, daemon=True).start()
        return "Stopped. You may close this page."
    if not session:
        if op == "login":
            login(dict(email=f["email"], password=f["password"]))
        elif op == "browser":
            from mcp_piazza.login import browser_cookie_sets

            for _, jar in browser_cookie_sets()[0]:
                try:
                    login(dict(cookies=jar))
                    break
                except Exception:
                    continue
            if not session:
                raise ValueError()
        else:
            raise ValueError()
        notice = ""
        return page()
    if op == "relogin":
        stop()
        draft.clear()
        session.clear()
        notice = "Please sign in again."
    elif op == "cancel" and draft.get("ticket") == f["ticket"]:
        draft.clear()
    elif op == "send" and f.get("agree") == "yes":
        try:
            notice = "Piazza returned post ID " + submit(f["ticket"])
        except Exception:
            notice = "The publishing result is unknown. Check Piazza before trying again to avoid duplicates."
    elif op in ("feed", "read", "preview"):
        c = course(f["course"])
        nid = c["id"]
        h = f'<input type=hidden name=course value="{e(nid)}">'
        if op == "preview":
            stage(
                dict(
                    course=nid,
                    label=c["name"],
                    folder=f["folder"],
                    title=f["title"].strip(),
                    body=f["body"].strip().replace("\r\n", "\n"),
                    expires=time.time() + 600,
                )
            )
            notice = ""
        elif op == "read":
            data = execute(dict(session, op="get_post", course=nid, number=f["number"]))
            return page(
                extra=f'<a href="{e(data["url"])}">Open in Piazza</a><pre>{e(data["text"])}</pre>'
                + form("feed", "Back to recent posts", h)
            )
        else:
            fs = "".join(f"<option>{e(x)}</option>" for x in c["folders"])
            extra = "<h2>" + e(c["name"]) + "</h2>"
            if fs and not draft:
                extra += (
                    "<details><summary>Write a named question</summary>"
                    + form(
                        "preview",
                        "Preview draft",
                        h
                        + f"<select name=folder>{fs}</select><input name=title required maxlength=150 placeholder=Title><textarea rows=6 name=body required maxlength=5000 placeholder=Question></textarea>",
                    )
                    + "</details>"
                )
            items = execute(
                dict(session, op="list_posts", course=nid, query=f.get("query", ""))
            )["posts"]
            for i in items:
                extra += form(
                    "read",
                    "@" + str(i["id"]) + "　" + e(i["title"]),
                    h + f'<input type=hidden name=number value="{i["id"]}">',
                )
            return page(extra=extra if items else extra + "No matching posts.")
    else:
        raise ValueError()
    return page()


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def respond(self, s):
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Referrer-Policy", "same-origin")
        self.send_header(
            "Content-Security-Policy",
            "default-src 'none'; style-src 'unsafe-inline'; form-action 'self'; frame-ancestors 'none'; base-uri 'none'",
        )
        self.end_headers()
        self.wfile.write(s.encode())

    def do_GET(self):
        if self.headers.get("Host") != host or self.path != token:
            return self.send_error(404)
        with lock:
            self.respond(page())

    def do_POST(self):
        if (
            self.headers.get("Host") != host
            or self.path != token
            or self.headers.get("Origin") != origin
            or self.headers.get_content_type() != "application/x-www-form-urlencoded"
        ):
            return self.send_error(403)
        n = int(self.headers.get("Content-Length", "0"))
        if not 0 < n < 100000:
            return self.send_error(400)
        f = {k: v[0] for k, v in parse_qs(self.rfile.read(n).decode()).items()}
        with lock:
            try:
                result = act(f)
            except Exception:
                result = page(
                    "Request failed. Check your session, connection, and draft."
                    if session
                    else "Sign-in failed. Check your account or sign in to Piazza in your browser."
                )
            self.respond(result)


if __name__ == "__main__":
    os.umask(0o077)
    root.mkdir(mode=0o700, parents=True, exist_ok=True)
    fp = (root / "lock").open("w")
    try:
        fcntl.flock(fp, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        subprocess.run(["/usr/bin/open", (root / "url").read_text()])
        sys.exit(0)
    http = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    host = "127.0.0.1:" + str(http.server_port)
    origin = "http://" + host
    (root / "url").write_text(origin + token)
    try:
        session.update(
            execute(dict(op="login", cookies=json.loads(cookie.read_text())))
        )
    except Exception:
        notice = "The saved session is unavailable. Please sign in again."
    threading.Thread(target=monitor, daemon=True).start()
    print("Piazza for Agent is running. Keep this window open and stop it from the browser.", flush=True)
    for sig in (signal.SIGHUP, signal.SIGTERM):
        signal.signal(sig, lambda *_: sys.exit())
    try:
        openpage()
        http.serve_forever()
    finally:
        stop()
        (root / "url").unlink(missing_ok=True)
