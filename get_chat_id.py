import requests
import time

TOKEN = "YOUR_BOT_TOKEN_HERE"

def get_chat_id():
    url = f"https://api.telegram.org/bot{8266677072:AAFUqGgNgF6gyurab6SYGPMxFw7VU8ZsZDU}/getUpdates"
    
    while True:
        try:
            response = requests.get(url)
            data = response.json()
            
            if data["ok"] and data["result"]:
                chat_id = data["result"][-1]["message"]["chat"]["id"]
                print(f"✅ Chat ID شما: {chat_id}")
                return chat_id
            else:
                print("⏳ لطفاً یک پیام به ربات خود در تلگرام ارسال کنید...")
                time.sleep(5)
        except Exception as e:
            print(f"خطا: {e}")
            time.sleep(5)

if __name__ == "__main__":
    chat_id = get_chat_id()