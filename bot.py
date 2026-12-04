
import os
import json
import time
import urllib.request
import urllib.parse
from datetime import datetime, timedelta, timezone

TOKEN = os.environ["BOT_TOKEN"]
DESTINATION = "@ajjasjajajajsjjss"

API = f"https://api.telegram.org/bot{TOKEN}/"
MSK = timezone(timedelta(hours=3))


def api(method, data=None):
    url = API + method
    payload = urllib.parse.urlencode(data or {}).encode()

    req = urllib.request.Request(url, data=payload)

    with urllib.request.urlopen(req, timeout=40) as response:
        return json.loads(response.read().decode())


def send_message(chat_id, text):
    return api("sendMessage", {
        "chat_id": chat_id,
        "text": text
    })


def is_working():
    now = datetime.now(MSK)
    return 9 <= now.hour < 19


def wait_until_open():
    while not is_working():
        time.sleep(30)


def main():
    print("ILYABOTBUGS STARTED")

    offset = None

    while True:
        try:
            wait_until_open()

            updates = api("getUpdates", {
                "offset": offset,
                "timeout": 25,
                "allowed_updates": json.dumps(["message"])
            })

            for update in updates.get("result", []):
                offset = update["update_id"] + 1

                if not is_working():
                    break

                message = update.get("message")
                if not message:
                    continue

                if message.get("from", {}).get("is_bot"):
                    continue

                chat_id = message["chat"]["id"]
                text = message.get("text", "")

                if text.startswith("/start") or text.startswith("/help"):
                    send_message(
                        chat_id,
                        "Отправляйте сюда свои жалобы и сообщения администрации.\n\n"
                        "Send your complaints and messages to the administration here.\n\n"
                        "أرسل شكاواك ورسائلك إلى الإدارة هنا.\n\n"
                        "请在这里向管理部门发送投诉和消息。"
                    )
                    continue

                try:
                    api("copyMessage", {
                        "chat_id": DESTINATION,
                        "from_chat_id": chat_id,
                        "message_id": message["message_id"]
                    })

                    send_message(
                        chat_id,
                        "✅ Ваше сообщение отправлено администрации."
                    )

                    print("Жалоба получена:", chat_id)

                except Exception as error:
                    print("Ошибка отправки:", error)
                    send_message(
                        chat_id,
                        "Не удалось отправить сообщение. Попробуйте позже."
                    )

        except Exception as error:
            print("Ошибка:", error)
            time.sleep(5)


if __name__ == "__main__":
    main()
