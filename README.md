# ✂️ YouTube Clipper

Link paste karo → start time do → end time do → clip download.

**Koi API key nahi chahiye, koi paid tool nahi.** Do free open-source
tools kaam karte hain:

| Tool | Kaam |
|---|---|
| **yt-dlp** | YouTube se sirf start–end wala hissa download karta hai (poori video nahi) |
| **ffmpeg** | Clip ko exact second pe cut karke MP4 banata hai |

## Chalana kese hai

### Option A — Website (phone/computer dono)
```bash
pip install -r requirements.txt
python3 app.py
```
Browser mein kholo: http://localhost:5000
Link paste karo, **Video check karo** dabao (title + total time nazar aayega),
phir start/end time likh ke **Clip download karo**.

Time is tarah likho: `0:30` = 30 second, `1:45` = 1 min 45 sec,
`1:02:03` = 1 ghanta 2 min 3 sec. Sirf seconds bhi chalenge (`90`).

### Option B — Computer pe sawal-jawab wala
```bash
python3 clip.py
```
Ye khud poochega: link, start time, end time. Clip `clips/` folder mein
save ho jayega.

## Live (internet pe) karna ho to
`Dockerfile` + `render.yaml` ready hain — bilkul downloader website wala
tareeqa: ye folder GitHub pe daalo, Render (free tier, card nahi chahiye)
se connect karo, deploy. Netlify pe nahi chalega (wahan backend/ffmpeg
nahi hota).

## Limits / sachai
- Ek clip zyada se zyada **15 minute** ka (free server ko bachane ke liye;
  `app.py` mein `MAX_CLIP_SEC` badal sakte ho).
- Quality 360p / 720p / 1080p. 1080p slow hota hai.
- Kuch videos nahi chalengi: private, age-restricted, ya kisi mulk mein
  blocked (geo-blocked) videos.
- YouTube kabhi kabhi server ka IP block kar deta hai — phir kuch dair
  baad dobara try karna parta hai.
- Sirf wohi videos clip karein jo aapki apni hain ya jin ki permission hai.
