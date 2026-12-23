"""Local FounderOS review queue. One operator-owned workspace per root."""
import argparse
import datetime
import html
import json
import os
import sqlite3
import subprocess
import urllib.parse
from contextlib import closing
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import artifact_review as review
import review_page


DEFAULT_ROOT = Path(__file__).resolve().parent.parent / "user" / "review"


class LocalServer(ThreadingHTTPServer):
    # Windows lets a second server share a port in use, and the browser then shows the first one.
    allow_reuse_address = os.name != "nt"


class Workspace:
    def __init__(self, root):
        self.root = root.resolve()
        self.media = self.root / "media"
        self.media.mkdir(parents=True, exist_ok=True)
        rule = self.root / ".gitignore"
        if self.root == DEFAULT_ROOT and not rule.exists():
            # Saves run on their own, and a .gitignore from before 1.59 does not list this folder.
            rule.write_text("*\n", encoding="utf-8")
        self.path = self.root / "reviews.sqlite3"
        with closing(sqlite3.connect(self.path)) as db:
            db.execute("CREATE TABLE IF NOT EXISTS items (id INTEGER PRIMARY KEY, body TEXT NOT NULL)")
            db.execute("CREATE TABLE IF NOT EXISTS drafts (request TEXT PRIMARY KEY, body TEXT NOT NULL)")

    def add(self, title, artifact, entity, draft, destination=None, draft_file=None):
        review.locate(self.root, [self.media], artifact)
        if draft_file:
            if draft is not None:
                raise ValueError("Choose a caption file or inline copy.")
            review.caption(self.root, [self.media], draft_file)
        record = dict(title=title, entity=entity, artifact=artifact, status="triage", draft=draft)
        if destination or draft_file:
            record["payload"] = dict(destination=destination, draft_file=draft_file)
        with closing(sqlite3.connect(self.path)) as db, db:
            cursor = db.execute("INSERT INTO items(body) VALUES (?)", (json.dumps(record),))
            return str(cursor.lastrowid)

    def capture(self, request, text):
        if not request.strip() or not text.strip():
            raise ValueError("Supply a stable request ID and draft text.")
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute("INSERT OR IGNORE INTO drafts VALUES (?,?)", (request, text))
            saved = db.execute("SELECT body FROM drafts WHERE request=?", (request,)).fetchone()[0]
            if saved != text:
                raise ValueError("That request already refers to a different draft.")
            return dict(request=request, draft=saved)

    def drafts(self):
        with closing(sqlite3.connect(self.path)) as db:
            return dict(db.execute("SELECT request,body FROM drafts ORDER BY rowid DESC"))

    def cards(self):
        with closing(sqlite3.connect(self.path)) as db:
            return self._read(db)

    def _read(self, db):
        cards = []
        for key, body in db.execute("SELECT id,body FROM items ORDER BY id"):
            card = dict(json.loads(body), id=str(key))
            name = (card.get("payload") or {}).get("draft_file")
            if name:
                try:
                    card["draft"] = review.caption(self.root, [self.media], name)
                except (ValueError, OSError):
                    card["caption_missing"] = True
            cards.append(card)
        return cards

    def decide(self, data):
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute("BEGIN IMMEDIATE")
            cards = self._read(db)
            receipt = review.decide(cards, data, self.root, [self.media])
            card = review.find(cards, data["id"])
            if (card.get("payload") or {}).get("draft_file"):
                card["draft"] = None
            db.execute("UPDATE items SET body=? WHERE id=?", (json.dumps(card), card["id"]))
            return receipt


def queue_items(workspace):
    cards = workspace.cards()
    recent = max((card["reviews"][-1] for card in cards if card.get("reviews")),
                 key=lambda decision: decision["at"], default={})
    rows = []
    for card in cards:
        history = card.get("reviews", [])
        label = "Awaiting review"
        try:
            if card.get("caption_missing"):
                raise ValueError("Caption unavailable.")
            path = review.locate(workspace.root, [workspace.media], card["artifact"])
            if history:
                last = history[-1]
                label = "Approved" if last["action"] == "approve" else "Changes requested"
                with path.open("rb") as stream:
                    if review.revision(card, stream) != last["revision"]:
                        label = "Revised"
        except (ValueError, OSError):
            label = "File unavailable"
        actionable = label in ("Awaiting review", "Revised")
        if actionable and card["id"] == recent.get("next"):
            rows.insert(0, (card, "Continue · " + label, True))
        else:
            rows.append((card, label, actionable))
    return rows


def queue_html(workspace):
    rows = []
    for card, label, _ in queue_items(workspace):
        title = html.escape(card["title"])
        group = html.escape(card["entity"] or "General")
        rows.append(f'<a href="/review?id={card["id"]}"><small>{group}</small>'
                    f'<strong>{title}</strong><span>{label}</span></a>')
    drafts = "".join(f"<article><small>{html.escape(key)}</small><p>{html.escape(body)}</p></article>"
                     for key, body in workspace.drafts().items())
    return """<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Review queue · FounderOS</title>
<style>
body{font:16px/1.5 system-ui,sans-serif;color:#14263c;background:#f5f6f8;
 max-width:840px;margin:5vh auto;padding:0 20px;overflow-wrap:anywhere}
h1{letter-spacing:-1px} a,article{display:grid;gap:6px;background:white;border:1px solid #dce1e7;
 padding:18px 22px;color:inherit;border-radius:14px;margin-bottom:12px;text-decoration:none}
a:hover{border-color:#155e50}small{color:#53637a}span{color:#155e50;font-size:14px}
strong{font-size:19px}p{white-space:pre-wrap}
</style><main><h1>Review queue</h1>""" + ("".join(rows) or "<p>Add a file with the cockpit_review.py add command.</p>") + (
        "<h2>Captured drafts</h2>" + drafts if drafts else "") + "</main></html>"


def handler(workspace):
    class Handler(BaseHTTPRequestHandler):
        def send(self, result, status=200):
            page = isinstance(result, str)
            body = (result if page else json.dumps(result)).encode()
            self.send_response(status)
            self.send_header("Content-Type", ("text/html" if page else "application/json") + "; charset=utf-8")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("X-Frame-Options", "DENY")
            self.end_headers()
            self.wfile.write(body)

        def local(self):
            host = f"127.0.0.1:{self.server.server_port}"
            return self.headers.get("Host") == host and self.headers.get("Origin", "http://" + host) == "http://" + host

        def do_GET(self):
            if not self.local():
                return self.send_error(403)
            url = urllib.parse.urlsplit(self.path)
            if url.path == "/":
                return self.send(queue_html(workspace))
            if url.path == "/review":
                return self.send(review_page.HTML)
            if url.path not in ("/api/review", "/api/review/file"):
                return self.send_error(404)
            query = dict(urllib.parse.parse_qsl(url.query))
            try:
                card = review.find(workspace.cards(), query.get("id"))
                if url.path.endswith("/file"):
                    return review.serve_file(self, card, query, workspace.root, [workspace.media])
                self.send(review.describe(card, workspace.root, [workspace.media]))
            except ConnectionError:
                return  # Page navigation cancelled an in-flight preview.
            except (ValueError, OSError, subprocess.TimeoutExpired) as exc:
                self.send({"message": str(exc)}, 400)

        def do_POST(self):
            if not self.local() or self.path != "/api/review" or self.headers.get_content_type() != "application/json":
                return self.send_error(403)
            try:
                size = int(self.headers.get("Content-Length", 0))
                if not 0 < size <= 32768:
                    raise ValueError("Invalid decision size.")
                data = json.loads(self.rfile.read(size))
                if not isinstance(data, dict):
                    raise ValueError("Expected a decision object.")
                self.send(workspace.decide(data))
            except (ValueError, OSError, sqlite3.Error) as exc:
                self.send({"message": str(exc)}, 409)

    return Handler


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=DEFAULT_ROOT)
    parser.add_argument("--port", type=int, default=8766)
    commands = parser.add_subparsers(dest="command")
    add = commands.add_parser("add")
    add.add_argument("--title", required=True)
    add.add_argument("--artifact", required=True)
    add.add_argument("--entity", help="Shared project name for related items")
    text = add.add_mutually_exclusive_group()
    text.add_argument("--draft", help="Caption or accompanying text")
    text.add_argument("--draft-file", help="Live caption under media/ (.txt or .md)")
    add.add_argument("--destination", help="Where the founder intends to use the draft")
    capture = commands.add_parser("capture")
    capture.add_argument("--request", required=True)
    capture.add_argument("--text", required=True)
    commands.add_parser("list")
    commands.add_parser("brief")
    args = parser.parse_args()
    try:
        workspace = Workspace(args.root)
        if args.command == "add":
            print(workspace.add(args.title, args.artifact, args.entity, args.draft,
                                args.destination, args.draft_file))
        elif args.command == "capture":
            print(json.dumps(workspace.capture(args.request, args.text)))
        elif args.command == "list":
            print(json.dumps(dict(items=workspace.cards(), drafts=workspace.drafts()), indent=2))
        elif args.command == "brief":
            first = next((card for card, _, actionable in queue_items(workspace)
                          if actionable), None)
            print(json.dumps(dict(as_of=datetime.date.today().isoformat(),
                                  review=first["title"] if first else None)))
        else:
            with LocalServer(("127.0.0.1", args.port), handler(workspace)) as server:
                print(f"Review queue at http://127.0.0.1:{server.server_port}", flush=True)
                server.serve_forever()
    except KeyboardInterrupt:
        print("Review queue closed.")
    except (ValueError, OSError, sqlite3.Error) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
