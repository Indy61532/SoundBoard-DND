import json
import re
import subprocess
import sys
import tempfile
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Lock
from urllib.parse import parse_qs, quote, urlsplit

HOST = "127.0.0.1"
PORT = 48732
ORIGIN = f"http://{HOST}:{PORT}"
LIVE_ORIGINS = {"http://127.0.0.1:5500", "http://localhost:5500"}
HTML = Path(__file__).with_name("index.html")
IMPORT_LOCK = Lock()


def download_error(stderr):
    if "No module named yt_dlp" in stderr:
        return 503, 'Chybí yt-dlp. Spusť: python -m pip install -U "yt-dlp[default]"'
    details = [
        line.strip() for line in stderr.splitlines()
        if line.strip().startswith(("ERROR:", "WARNING:"))
    ]
    error = next((line for line in reversed(details) if line.startswith("ERROR:")), "")
    warning = next((line for line in details if "JavaScript" in line or "challenge" in line), "")
    return 422, "Stažení se nezdařilo. " + " ".join(filter(None, (error, warning)))[:700]


def youtube_id(url):
    parsed = urlsplit(url)
    if parsed.scheme not in {"https", "http"}:
        raise ValueError("Zadej odkaz na YouTube.")
    if parsed.netloc.lower() in {"youtube.com", "www.youtube.com", "m.youtube.com"}:
        if parsed.path == "/watch":
            video = parse_qs(parsed.query).get("v", [""])[0]
        else:
            match = re.fullmatch(r"/(?:shorts|live|embed)/([\w-]+)", parsed.path, re.ASCII)
            video = match[1] if match else ""
    elif parsed.netloc.lower() == "youtu.be":
        video = parsed.path.removeprefix("/")
    else:
        video = ""
    if not re.fullmatch(r"[A-Za-z0-9_-]{11}", video):
        raise ValueError("Zadej odkaz na jedno video na YouTube.")
    return video


class Handler(BaseHTTPRequestHandler):
    def cors_headers(self):
        origin = self.headers.get("Origin")
        if origin in LIVE_ORIGINS:
            self.send_header("Access-Control-Allow-Origin", origin)
            self.send_header("Access-Control-Expose-Headers", "X-Audio-Name")
            self.send_header("Vary", "Origin")

    def do_OPTIONS(self):
        if (self.path != "/api/youtube" or self.headers.get("Host") != f"{HOST}:{PORT}"
                or self.headers.get("Origin") not in LIVE_ORIGINS
                or self.headers.get("Access-Control-Request-Method") != "POST"):
            self.error(403, "Tento požadavek není povolen.")
            return
        self.send_response(204)
        self.cors_headers()
        self.send_header("Access-Control-Allow-Methods", "POST")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def send_data(self, code, data, mime, filename=None):
        self.send_response(code)
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.cors_headers()
        if filename:
            self.send_header("X-Audio-Name", quote(filename, safe=""))
        self.end_headers()
        self.wfile.write(data)

    def error(self, code, message):
        self.send_data(code, json.dumps({"error": message}).encode(), "application/json")

    def do_GET(self):
        if self.headers.get("Host") != f"{HOST}:{PORT}":
            self.error(403, "Otevři aplikaci na " + ORIGIN)
        elif self.path in {"/", "/index.html"}:
            self.send_data(200, HTML.read_bytes(), "text/html; charset=utf-8")
        else:
            self.error(404, "Stránka nebyla nalezena.")

    def do_POST(self):
        if self.path != "/api/youtube":
            self.error(404, "Neznámý požadavek.")
            return
        if (self.headers.get("Host") != f"{HOST}:{PORT}"
                or self.headers.get("Origin") not in LIVE_ORIGINS | {ORIGIN}):
            self.error(403, "Import spusť z místního soundboardu nebo Live Serveru na portu 5500.")
            return
        try:
            size = int(self.headers.get("Content-Length", 0))
            if not 0 < size <= 4096:
                raise ValueError()
            payload = json.loads(self.rfile.read(size))
            if not isinstance(payload, dict) or not isinstance(payload.get("url"), str):
                raise ValueError()
        except (ValueError, UnicodeError):
            self.error(400, "Neplatný požadavek.")
            return
        try:
            video = youtube_id(payload["url"])
        except ValueError as exc:
            self.error(400, str(exc))
            return
        if not IMPORT_LOCK.acquire(blocking=False):
            self.error(409, "Právě probíhá jiný import.")
            return
        try:
            self.download(video)
        finally:
            IMPORT_LOCK.release()

    def download(self, video):
        try:
            with tempfile.TemporaryDirectory(prefix="dnd-audio-") as directory:
                result = subprocess.run(
                    [
                        sys.executable, "-m", "yt_dlp", "--ignore-config", "--no-playlist",
                        "--js-runtimes", "node",
                        "-f", "bestaudio[ext=m4a]/bestaudio[ext=webm]",
                        "--socket-timeout", "15", "--retries", "2",
                        "--windows-filenames",
                        "--max-filesize", "60M", "--no-progress",
                        "-o", str(Path(directory) / "%(title).100B-%(id)s.%(ext)s"),
                        "--", f"https://www.youtube.com/watch?v={video}",
                    ],
                    capture_output=True, encoding="utf-8", errors="replace", timeout=240,
                    stdin=subprocess.DEVNULL,
                )
                audio = next((path for path in Path(directory).iterdir()
                              if path.suffix.lower() in {".m4a", ".webm"}), None)
                if result.returncode or audio is None:
                    print(result.stderr, file=sys.stderr)
                    self.error(*download_error(result.stderr))
                    return
                if audio.stat().st_size > 60 * 1024 * 1024:
                    self.error(413, "Zvuk překročil limit 60 MiB.")
                    return
                mime = "audio/mp4" if audio.suffix.lower() == ".m4a" else "audio/webm"
                self.send_data(200, audio.read_bytes(), mime, audio.name)
        except subprocess.TimeoutExpired:
            self.error(504, "Import překročil časový limit.")
        except OSError as exc:
            print(exc, file=sys.stderr)
            self.error(500, "Chyba při zpracování zvuku.")


if __name__ == "__main__":
    with ThreadingHTTPServer((HOST, PORT), Handler) as server:
        print(f"D&D Soundboard: {ORIGIN}", flush=True)
        server.serve_forever()
