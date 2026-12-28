#!/usr/bin/env python3
"""YouTube Clipper — link paste karo, start/end time do, clip download karo.

Koi API key nahi chahiye. Do free open-source tools kaam karte hain:
  - yt-dlp : YouTube se sirf wohi hissa (start-end) download karta hai,
             poori video download nahi hoti.
  - ffmpeg : clip ko exact second pe cut karke MP4 banata hai.

Run (local):
  pip install -r requirements.txt
  python3 app.py            # http://localhost:5000

Live karna ho to Dockerfile + render.yaml ready hain (Render free tier).
Sirf wohi videos clip karein jo aapki apni hain ya jin ki permission hai.
"""
import os
import re
import tempfile

from flask import Flask, jsonify, request, send_file
from yt_dlp import YoutubeDL
from yt_dlp.utils import download_range_func

app = Flask(__name__)
MAX_CLIP_SEC = 15 * 60  # ek clip zyada se zyada 15 minute (free server safe rahe)


@app.before_request
def answer_preflight():
    # Netlify page ki pehli "permission" wali request ka jawab.
    if request.method == "OPTIONS":
        resp = app.make_default_options_response()
        resp.headers["Access-Control-Allow-Origin"] = "*"
        resp.headers["Access-Control-Allow-Headers"] = "Content-Type"
        resp.headers["Access-Control-Allow-Methods"] = "GET, POST, OPTIONS"
        return resp


@app.after_request
def allow_netlify_frontend(resp):
    # Netlify wala page (alag domain) is backend ko call kar sake.
    resp.headers["Access-Control-Allow-Origin"] = "*"
    resp.headers["Access-Control-Allow-Headers"] = "Content-Type"
    resp.headers["Access-Control-Allow-Methods"] = "GET, POST, OPTIONS"
    return resp


# YouTube aksar server (Railway/Render) ke IP ko "bot" keh ke rok deta hai.
# Pehle normal tareeqa (full quality), phir TV client — TV client aksar
# bot-check se nikal jata hai lekin sirf 360p deta hai. TV client ke liye
# deno + yt-dlp-ejs chahiye (Dockerfile/requirements mein hain).
PLAYER_CLIENTS = [[], ["tv"]]


def _cookie_file():
    """Railway Variables mein YT_COOKIES (cookies.txt ka content) diya ho to
    usay file bana ke yt-dlp ko do. Cookies kabhi GitHub/chat mein mat daalo."""
    content = os.environ.get("YT_COOKIES", "").strip()
    if not content:
        return None
    path = os.path.join(tempfile.gettempdir(), "yt-cookies.txt")
    with open(path, "w") as f:
        f.write(content)
    return path


def client_opts(base: dict, clients) -> dict:
    opts = dict(base)
    # Chrome jaisa browser ban ke request bhejo — bot-check kam lagta hai.
    try:
        from yt_dlp.networking.impersonate import ImpersonateTarget
        opts["impersonate"] = ImpersonateTarget("chrome")
    except Exception:
        pass
    cookies = _cookie_file()
    if cookies:
        opts["cookiefile"] = cookies
    if clients:
        opts["extractor_args"] = {"youtube": {"player_client": clients}}
    return opts


def is_youtube_url(url: str) -> bool:
    return bool(re.match(
        r"^https?://(www\.|m\.|music\.)?(youtube\.com|youtu\.be)/", url or ""))


def parse_time(value: str):
    """'90' -> 90, '1:30' -> 90, '01:02:03' -> 3723. Galat ho to None."""
    value = (value or "").strip()
    if not value:
        return None
    if re.fullmatch(r"\d+(\.\d+)?", value):
        return float(value)
    parts = value.split(":")
    if len(parts) > 3 or not all(re.fullmatch(r"\d+(\.\d+)?", p) for p in parts):
        return None
    total = 0.0
    for p in parts:
        total = total * 60 + float(p)
    return total


@app.route("/")
def home():
    # index.html app.py ke saath hi hai — templates folder ki zaroorat nahi,
    # taake GitHub pe saari files ek saath select karke upload ho jayein.
    return send_file(os.path.join(os.path.dirname(__file__), "index.html"))


@app.route("/healthz")
def healthz():
    return "ok"


@app.route("/api/info", methods=["POST"])
def info():
    data = request.get_json(force=True, silent=True) or {}
    url = (data.get("url") or "").strip()
    if not is_youtube_url(url):
        return jsonify({"error": "Sahi YouTube link paste karein."}), 400
    base = {"quiet": True, "noplaylist": True, "skip_download": True}
    meta, last_err = None, None
    for clients in PLAYER_CLIENTS:
        try:
            with YoutubeDL(client_opts(base, clients)) as ydl:
                meta = ydl.extract_info(url, download=False)
            break
        except Exception as e:
            last_err = e
    if meta is None:
        return jsonify({"error": f"Video nahi mili: {last_err}"}), 400
    return jsonify({
        "title": meta.get("title"),
        "duration": meta.get("duration"),
        "thumbnail": meta.get("thumbnail"),
        "uploader": meta.get("uploader"),
    })


@app.route("/clip")
def clip():
    url = (request.args.get("url") or "").strip()
    start = parse_time(request.args.get("start", ""))
    end = parse_time(request.args.get("end", ""))
    quality = request.args.get("quality", "720")

    if not is_youtube_url(url):
        return "Sahi YouTube link paste karein.", 400
    if start is None or end is None:
        return "Start aur end time sahi likhein, maslan 0:30 aur 1:45.", 400
    if end <= start:
        return "End time start time se aage hona chahiye.", 400
    if end - start > MAX_CLIP_SEC:
        return "Clip 15 minute se lamba nahi ho sakta.", 400

    q = quality if quality in ("360", "720", "1080") else "720"
    tmpdir = tempfile.mkdtemp(prefix="ytclip-")
    opts = {
        "format": f"bestvideo[height<={q}]+bestaudio/best[height<={q}]/best",
        "outtmpl": os.path.join(tmpdir, "clip.%(ext)s"),
        "noplaylist": True,
        "quiet": True,
        # Sirf start-end wala hissa download hota hai, poori video nahi.
        "download_ranges": download_range_func(None, [(start, end)]),
        # Exact second pe cut (ffmpeg re-encode karta hai, thora slow magar sahi).
        "force_keyframes_at_cuts": True,
        "merge_output_format": "mp4",
    }
    files, last_err = [], None
    for clients in PLAYER_CLIENTS:
        try:
            with YoutubeDL(client_opts(opts, clients)) as ydl:
                ydl.download([url])
        except Exception as e:
            last_err = e
            continue
        files = [os.path.join(tmpdir, f) for f in os.listdir(tmpdir)
                 if f.endswith(".mp4")]
        if files:
            break
    if not files:
        return f"Clip nahi ban saka: {last_err}", 400
    return send_file(files[0], as_attachment=True,
                     download_name="youtube-clip.mp4",
                     mimetype="video/mp4")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
