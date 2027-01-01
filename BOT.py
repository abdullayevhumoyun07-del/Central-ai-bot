import os
import time
import requests

BOT_TOKEN = os.environ["BOT_TOKEN"]
GEMINI_KEY = os.environ["GEMINI_API_KEY"]

TG = f"https://api.telegram.org/bot{BOT_TOKEN}"
AI = "https://generativelanguage.googleapis.com/v1beta/models/gemini-flash-latest:generateContent"


def ask_ai(text):
    r = requests.post(
        AI,
        headers={"x-goog-api-key": GEMINI_KEY},
        json={"contents": [{"parts": [{"text": text}]}]},
        timeout=90,
    )
    if not r.ok:
        print("AI xatosi:", r.status_code, r.text[:300])
        return "AI hozir javob bera olmadi. Birozdan keyin urinib ko'ring."
    try:
        parts = r.json()["candidates"][0]["content"]["parts"]
        return "".join(p.get("text", "") for p in parts) or "Javob bo'sh."
    except (KeyError, IndexError):
        return "Bu savolga javob ololmadim."


def send(chat_id, text):
    for i in range(0, len(text), 4000):
        requests.post(
            f"{TG}/sendMessage",
            json={"chat_id": chat_id, "text": text[i:i + 4000]},
            timeout=30,
        )


def main():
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


main()
