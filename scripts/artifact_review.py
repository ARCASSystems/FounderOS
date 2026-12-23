"""Versioned review of operator-provided work. The caller owns storage and locking."""
import datetime
import hashlib
import json
import re
import shutil
import subprocess
from pathlib import Path

TYPES = {".pdf": "application/pdf", ".png": "image/png", ".jpg": "image/jpeg",
         ".jpeg": "image/jpeg", ".webp": "image/webp", ".mp4": "video/mp4",
         ".webm": "video/webm", ".mp3": "audio/mpeg", ".wav": "audio/wav",
         ".m4a": "audio/mp4", ".txt": "text/plain", ".md": "text/plain"}


def locate(root, roots, name):
    if not isinstance(name, str) or not name or ":" in name or Path(name).is_absolute():
        raise ValueError("Choose a workspace-relative file.")
    path = (root / name).resolve()
    if not any(path.is_relative_to(folder.resolve()) for folder in roots):
        raise ValueError("Choose a file in a review folder.")
    if path.suffix.lower() not in TYPES or not path.is_file():
        raise ValueError("File unavailable. Check the media location and file type.")
    return path


def caption(root, roots, name):
    path = locate(root, roots, name)
    if TYPES[path.suffix.lower()] != "text/plain" or path.stat().st_size > 65536:
        raise ValueError("Choose a UTF-8 .txt or .md caption up to 64 KB.")
    text = path.read_text(encoding="utf-8-sig")
    if not text.strip():
        raise ValueError("The caption is empty.")
    return text


def revision(card, stream):
    if card.get("caption_missing"):
        raise ValueError("Restore the linked caption before reviewing this item.")
    fields = {key: card.get(key) for key in ("artifact", "title", "draft", "payload", "entity")}
    digest = hashlib.sha256(json.dumps(fields, sort_keys=True).encode())
    for block in iter(lambda: stream.read(1024 * 1024), b""):
        digest.update(block)
    stream.seek(0)
    return digest.hexdigest()


def pending(cards):
    return [c for c in cards if c.get("artifact") and c.get("status") in ("triage", "scheduled")
            and not c.get("provisional") and c.get("kind", "commitment") == "commitment"]


def find(cards, item):
    for card in cards:
        if card["id"] == item and card.get("artifact"):
            return card
    raise ValueError("Review item unavailable. Return to the queue.")


def decide(cards, data, root, roots):
    card = find(cards, data.get("id"))
    action = data.get("action")
    note = data.get("note", "")
    page = data.get("page")
    if action not in ("approve", "changes") or not isinstance(note, str) or len(note) > 2000:
        raise ValueError("Choose a decision and use up to 2000 characters.")
    if action == "changes" and not note.strip():
        raise ValueError("Describe the change you need.")
    if page is not None and (type(page) is not int or not 1 <= page <= 100000):
        raise ValueError("Choose a valid page.")
    path = locate(root, roots, card["artifact"])
    with path.open("rb") as stream:
        current = revision(card, stream)
    if action == "approve" and TYPES[path.suffix.lower()].startswith(("audio/", "video/")):
        if not note.strip():
            raise ValueError("Describe what you heard or saw at the review point.")
    if current != data.get("revision"):
        raise ValueError("This version changed. Reload and review the new version.")
    history = card.setdefault("reviews", [])
    if history and history[-1]["revision"] == current:
        last = history[-1]
        if (last["action"], last["note"], last["page"]) == (action, note.strip(), page):
            return last
        raise ValueError("A decision exists for this version. Review the updated file.")
    replacing = (card.get("status") == "ready" and history and history[-1]["action"] == "approve"
                 and not card.get("provisional"))
    if not replacing and card not in pending(cards):
        raise ValueError("This item has moved. Return to the queue.")
    if len(history) != data.get("sequence"):
        raise ValueError("Review history changed. Reload before deciding.")
    related = []
    for other in pending(cards):
        if other == card or not card.get("entity") or other.get("entity") != card["entity"]:
            continue
        try:
            other_path = locate(root, roots, other["artifact"])
            if other.get("reviews"):
                with other_path.open("rb") as stream:
                    if other["reviews"][-1]["revision"] == revision(other, stream):
                        continue
        except (ValueError, OSError):
            continue
        related.append(other)
        break
    receipt = dict(action=action, revision=current, page=page, note=note.strip(),
                   destination=card["payload"].get("destination") if isinstance(card.get("payload"), dict) else None,
                   at=datetime.datetime.now(datetime.timezone.utc).isoformat(),
                   artifact=card["artifact"], next=related[0]["id"] if related else None)
    history.append(receipt)
    if action == "approve":
        card["status"] = "ready"
    elif replacing:
        card["status"] = "triage"
    return receipt


def describe(card, root, roots):
    path = locate(root, roots, card["artifact"])
    history = card.get("reviews", [])
    with path.open("rb") as stream:
        version = revision(card, stream)
        info = dict(id=card["id"], title=card["title"], name=path.name, revision=version,
                    mime=TYPES[path.suffix.lower()], draft=card.get("draft"),
                    context=card.get("payload"), last=history[-1] if history else None,
                    sequence=len(history))
        if info["mime"] == "text/plain":
            if path.stat().st_size > 1024 * 1024:
                raise ValueError("Text preview exceeds 1 MB.")
            info["text"] = stream.read().decode("utf-8-sig")
        if info["mime"] == "application/pdf" and shutil.which("pdfinfo") and shutil.which("pdftoppm"):
            result = subprocess.run(["pdfinfo", "-"], stdin=stream, capture_output=True, timeout=15)
            match = re.search(rb"(?m)^Pages:\s+(\d+)", result.stdout)
            if match:
                info["pages"] = int(match[1])
    return info


def serve_file(handler, card, query, root, roots):
    path = locate(root, roots, card["artifact"])
    mime = TYPES[path.suffix.lower()]
    with path.open("rb") as stream:
        if revision(card, stream) != query.get("revision"):
            raise ValueError("The file changed. Reload to review it.")
        page = query.get("page")
        if page:
            if mime != "application/pdf" or not page.isdigit() or not 1 <= int(page) <= 100000:
                raise ValueError("Invalid PDF page.")
            result = subprocess.run(["pdftoppm", "-singlefile", "-f", page, "-l", page,
                                     "-scale-to", "1800", "-png", "-"],
                                    stdin=stream, capture_output=True, timeout=30)
            if result.returncode or not result.stdout:
                raise ValueError("Page unavailable. Open the original PDF.")
            handler.send_response(200)
            handler.send_header("Content-Type", "image/png")
            handler.send_header("Content-Length", str(len(result.stdout)))
            handler.send_header("Cache-Control", "no-store")
            handler.end_headers()
            handler.wfile.write(result.stdout)
            return
        size = stream.seek(0, 2)
        start, end = 0, size - 1
        requested = handler.headers.get("Range")
        if requested:
            match = re.fullmatch(r"bytes=(\d*)-(\d*)", requested)
            if not match or not any(match.groups()):
                return handler.send_error(416)
            left, right = match.groups()
            start = int(left) if left else max(0, size - int(right))
            if left and right:
                end = min(end, int(right))
            if start > end:
                return handler.send_error(416)
        handler.send_response(206 if requested else 200)
        if requested:
            handler.send_header("Content-Range", f"bytes {start}-{end}/{size}")
        handler.send_header("Accept-Ranges", "bytes")
        handler.send_header("Content-Length", str(end - start + 1))
        handler.send_header("Content-Type", mime)
        handler.send_header("X-Content-Type-Options", "nosniff")
        handler.send_header("Cache-Control", "no-store")
        handler.end_headers()
        stream.seek(start)
        remaining = end - start + 1
        while remaining:
            block = stream.read(min(remaining, 256 * 1024))
            if not block:
                break
            handler.wfile.write(block)
            remaining -= len(block)
