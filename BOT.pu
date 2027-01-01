import os
import time
import threading
from http.server import HTTPServer, BaseHTTPRequestHandler
import requests

BOT_TOKEN = os.environ["BOT_TOKEN"]
GEMINI_KEY = os.environ["GEMINI_API_KEY"]

TG = "https://telegram.org" + BOT_TOKEN
AI = "https://googleapis.com"


class HealthHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"Bot is running!")

    def log_message(self, format, *args):
        pass


def start_web_server():
    port = int(os.environ.get("PORT", 10000))
    server = HTTPServer(("0.0.0.0", port), HealthHandler)
    server.serve_forever()


def ask_ai(text):
    try:
        r = requests.post(
            AI,
            headers={"x-goog-api-key": GEMINI_KEY, "Content-Type": "application/json"},
            json={"contents": [{"parts": [{"text": text}]}]},
            timeout=90,
        )
        if not r.ok:
            print("AI xatosi:", r.status_code, r.text[:300])
            return "AI hozir javob bera olmadi. Birozdan keyin urinib ko'ring."
        parts = r.json()["candidates"][0]["content"]["parts"]
        return "".join(p.get("text", "") for p in parts)
    except Exception as e:
        print("So'rov xatosi:", e)
        return "Bu savolga javob ololmadim."


def send(chat_id, text):
    for i in range(0, len(text), 4000):
        requests.post(
            f"{TG}/sendMessage",
            json={"chat_id": chat_id, "text": text[i : i + 4000]},
            timeout=30,
        )


def main():
    threading.Thread(target=start_web_server, daemon=True).start()
    offset = 0
    print("Bot ishga tushdi")
    while True:
        try:
            updates = requests.get(
                f"{TG}/getUpdates",
                params={"offset": offset, "timeout": 30},
                timeout=40,
            ).json()
            for u in updates.get("result", []):
                offset = u["update_id"] + 1
                msg = u.get("message", {})
                text = msg.get("text")
                if not text:
                    continue
                chat_id = msg["chat"]["id"]
                if text == "/start":
                    send(chat_id, "Salom! Savolingizni yozing.")
                else:
                    send(chat_id, ask_ai(text))
        except Exception as e:
            print("Xato:", type(e).__name__)
            time.sleep(5)


if __name__ == "__main__":
    main()
