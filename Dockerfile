FROM python:3.12-slim
RUN apt-get update && apt-get install -y ffmpeg curl unzip && rm -rf /var/lib/apt/lists/*
# deno: yt-dlp ko YouTube ke JS challenges solve karne ke liye chahiye,
# warna server pe "Sign in to confirm you're not a bot" / no formats aata hai.
RUN curl -fsSL -o /tmp/deno.zip https://github.com/denoland/deno/releases/latest/download/deno-x86_64-unknown-linux-gnu.zip \
    && unzip -o /tmp/deno.zip -d /usr/local/bin && rm /tmp/deno.zip
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
ENV PORT=7860
EXPOSE 7860
CMD ["sh", "-c", "gunicorn --timeout 300 --workers 1 --threads 4 --bind 0.0.0.0:${PORT:-7860} app:app"]
