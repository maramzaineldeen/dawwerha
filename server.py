"""Web server written with the Python standard library only (no framework)."""
import os
import re
import secrets
from email.parser import BytesParser
from email.policy import default
from http.cookies import SimpleCookie
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlsplit

from app import views
from app.controllers import AppError, AuthController, ItemController
from app.db import Database

ROOT = os.path.dirname(os.path.abspath(__file__))
UPLOADS = os.path.join(ROOT, "uploads")
os.makedirs(UPLOADS, exist_ok=True)
db = Database(os.path.join(ROOT, "dawwerha.db"))
auth = AuthController(db)
items = ItemController(db, UPLOADS)
SESSIONS = {}  # session id -> {"csrf": ..., "user": ...}


class Handler(BaseHTTPRequestHandler):
    def session(self):
        """Return the visitor's session, creating one if needed."""
        cookie = SimpleCookie(self.headers.get("Cookie", ""))
        sid = cookie["sid"].value if "sid" in cookie else None
        if sid not in SESSIONS:
            sid = self.newSession()
        self.sid = sid
        return SESSIONS[sid]

    def newSession(self, user=None):
        self.sid = secrets.token_hex(32)
        SESSIONS[self.sid] = {"csrf": secrets.token_hex(16), "user": user}
        self.cookie = f"sid={self.sid}; HttpOnly; SameSite=Lax; Path=/"
        return self.sid

    def send(self, body=b"", status=200, kind="text/html; charset=utf-8", location=None):
        if isinstance(body, str):
            body = body.encode()
        self.send_response(303 if location else status)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("X-Content-Type-Options", "nosniff")
        if location:
            self.send_header("Location", location)
        if self.cookie:
            self.send_header("Set-Cookie", self.cookie)
        self.end_headers()
        self.wfile.write(body)

    def sendFile(self, folder, name, kind):
        path = os.path.join(folder, name)
        if not re.fullmatch(r"[\w-]+\.\w+", name) or not os.path.isfile(path):
            return self.send("404", 404)
        with open(path, "rb") as f:
            self.send(f.read(), kind=kind)

    def do_GET(self):
        self.cookie = None
        url = urlsplit(self.path)
        if url.path == "/static/style.css":
            return self.sendFile(os.path.join(ROOT, "static"), "style.css", "text/css")
        session = self.session()
        if url.path == "/login":
            return self.send(views.authScreen(session, False))
        if url.path == "/register":
            return self.send(views.authScreen(session, True))
        if not session["user"]:
            return self.send(location="/login")
        if url.path.startswith("/uploads/"):
            name = url.path[len("/uploads/"):]
            kind = "image/png" if name.endswith(".png") else "image/jpeg"
            return self.sendFile(UPLOADS, name, kind)
        if url.path == "/add":
            return self.send(views.itemForm(session))
        if url.path == "/":
            q = {k: v[0] for k, v in parse_qs(url.query).items()}
            try:
                found = items.search(q.get("q", ""), q.get("category", ""), q.get("max", ""))
                return self.send(views.searchScreen(session, found, q))
            except AppError as e:
                return self.send(views.searchScreen(session, [], q, str(e)), 400)
        self.send("404", 404)

    def readForm(self):
        """Read a normal or multipart form. Files are returned as bytes."""
        length = int(self.headers.get("Content-Length", 0))
        if not 0 <= length <= 3_000_000:
            raise AppError("الملف كبير جداً.")
        data = self.rfile.read(length)
        kind = self.headers.get("Content-Type", "")
        if not kind.startswith("multipart/form-data"):
            return {k: v[0] for k, v in parse_qs(data.decode()).items()}
        message = BytesParser(policy=default).parsebytes(
            b"Content-Type: " + kind.encode() + b"\r\n\r\n" + data)
        form = {}
        for part in message.iter_parts():
            name = part.get_param("name", header="content-disposition")
            value = part.get_payload(decode=True)
            form[name] = value if part.get_filename() is not None else value.decode()
        return form

    def do_POST(self):
        self.cookie = None
        path = urlsplit(self.path).path
        session = self.session()
        try:
            form = self.readForm()
            if form.get("csrf") != session["csrf"]:
                return self.send("403", 403)
            if path in ("/login", "/register"):
                if path == "/login":
                    user = auth.login(form.get("uni_id", ""), form.get("password", ""))
                else:
                    user = auth.register(form.get("uni_id", ""), form.get("name", ""),
                                         form.get("password", ""))
                SESSIONS.pop(self.sid, None)
                self.newSession(user)  # new id after login
                return self.send(location="/")
            if not session["user"]:
                return self.send(location="/login")
            if path == "/logout":
                SESSIONS.pop(self.sid, None)
                return self.send(location="/login")
            if path == "/add":
                items.addItem(session["user"]["id"], form.get("title", ""),
                              form.get("category", ""), form.get("course_code", ""),
                              form.get("condition", ""), form.get("price", ""),
                              form.get("photo", b""))
                return self.send(location="/")
            self.send("404", 404)
        except AppError as e:
            if path == "/add" and session["user"]:
                return self.send(views.itemForm(session, str(e)), 400)
            self.send(views.authScreen(session, path == "/register", str(e)), 400)


if __name__ == "__main__":
    print("Open http://localhost:8000")
    ThreadingHTTPServer(("127.0.0.1", 8000), Handler).serve_forever()
