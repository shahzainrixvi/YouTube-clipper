#!/usr/bin/env python3
"""YouTube Clipper (computer wala version) — koi API key nahi chahiye.

Chalao:  python3 clip.py
Phir ye khud poochega: link, start time, end time.
Clip `clips/` folder mein save ho jayega.

Ya seedha:  python3 clip.py "https://youtu.be/..." 0:30 1:45
"""
import os
import sys

from yt_dlp import YoutubeDL
from yt_dlp.utils import download_range_func

from app import is_youtube_url, parse_time


def main():
    url = sys.argv[1] if len(sys.argv) > 1 else input("YouTube link paste karein: ").strip()
    if not is_youtube_url(url):
        print("Sahi YouTube link dein.")
        return
    start_raw = sys.argv[2] if len(sys.argv) > 2 else input("Start time (maslan 0:30): ").strip()
    end_raw = sys.argv[3] if len(sys.argv) > 3 else input("End time (maslan 1:45): ").strip()
    start, end = parse_time(start_raw), parse_time(end_raw)
    if start is None or end is None or end <= start:
        print("Time sahi likhein — end, start se aage ho.")
        return

    os.makedirs("clips", exist_ok=True)
    opts = {
        "format": "bestvideo[height<=720]+bestaudio/best[height<=720]/best",
        "outtmpl": os.path.join("clips", "%(title)s [%(id)s].%(ext)s"),
        "noplaylist": True,
        "download_ranges": download_range_func(None, [(start, end)]),
        "force_keyframes_at_cuts": True,
        "merge_output_format": "mp4",
    }
    with YoutubeDL(opts) as ydl:
        ydl.download([url])
    print("Ho gaya! Clip `clips/` folder mein hai.")


if __name__ == "__main__":
    main()
