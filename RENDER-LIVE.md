# Clipper live karo — sirf Render (shortcut, free)

Netlify ki zaroorat nahi. Render pe page + engine dono chalenge,
ek hi link milega jese `https://yt-clipper-xxxx.onrender.com`.
Card nahi chahiye. Free tier 15 minute khali rehne pe so jata hai —
pehli dafa khulne mein ~30-60 second lag sakte hain.

## Step 1 — GitHub pe code daalo
1. github.com pe free account banao (agar nahi hai).
2. **New repository** → naam `youtube-clipper` → **Public** → Create.
3. Repo page pe **uploading an existing file** link pe click karo.
4. Zip kholo, andar ki saari 9 files ek saath select karke drag kar do.
   Koi folder nahi hai — `index.html` bhi baqi files ke saath hi hai.
5. Neeche **Commit changes** dabao.

## Step 2 — Render pe deploy karo
1. render.com pe free account banao — **GitHub se sign in** wala
   button use karo, asaan rahega.
2. **New +** → **Web Service** → apna `youtube-clipper` repo select karo.
3. Render `Dockerfile` khud pehchan lega. Plan **Free** rakho.
4. **Deploy Web Service** dabao. 3-5 minute lagenge.
5. Upar tumhara link nazar aayega: `https://yt-clipper-xxxx.onrender.com`

## Step 3 — Test karo
Link phone/computer pe kholo, koi YouTube link paste karo,
start/end time do, clip download karo. Ho gaya to link bookmark kar lo —
yehi tumhara live clipper hai.

## Agar kuch atke
- Deploy fail ho to Render ke **Logs** ka screenshot Muse ko bhej do.
- Clip na bane to pehle choti video + chota clip (maslan 10 second) try karo.
- Private / age-restricted / mulk-blocked videos clip nahi hongi.
- Sirf wohi videos clip karein jo aapki apni hain ya jin ki permission hai.
