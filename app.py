from flask import Flask, request, jsonify
import requests
import os
from dotenv import load_dotenv

# بارگذاری متغیرهای محیطی
load_dotenv()

app = Flask(__name__)

# تنظیمات
TELEGRAM_TOKEN = os.getenv('TELEGRAM_TOKEN')
TELEGRAM_CHAT_ID = os.getenv('TELEGRAM_CHAT_ID')
DISCORD_WEBHOOK = os.getenv('DISCORD_WEBHOOK', '')

def send_telegram_message(message):
    """ارسال پیام به تلگرام"""
    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
    payload = {
        'chat_id': TELEGRAM_CHAT_ID,
        'text': message,
        'parse_mode': 'HTML'
    }
    
    try:
        response = requests.post(url, json=payload)
        return response.status_code == 200
    except Exception as e:
        print(f"خطا در ارسال به تلگرام: {e}")
        return False

def send_discord_message(message):
    """ارسال پیام به دیسکورد (اختیاری)"""
    if not DISCORD_WEBHOOK:
        return True
        
    payload = {
        'content': message
    }
    
    try:
        response = requests.post(DISCORD_WEBHOOK, json=payload)
        return response.status_code == 204
    except Exception as e:
        print(f"خطا در ارسال به دیسکورد: {e}")
        return False

def format_github_message(event_type, payload):
    """فرمت‌دهی پیام براساس رویداد گیت‌هاب"""
    
    if event_type == 'star':
        if payload['action'] == 'created':
            user = payload['sender']['login']
            repo = payload['repository']['name']
            return f"⭐ <b>ستاره جدید!</b>\n\nکاربر: {user}\nریپوی: {repo}\n\n{payload['repository']['html_url']}"
        elif payload['action'] == 'deleted':
            user = payload['sender']['login']
            repo = payload['repository']['name']
            return f"💔 <b>ستاره حذف شد!</b>\n\nکاربر: {user}\nریپوی: {repo}"
    
    elif event_type == 'fork':
        user = payload['sender']['login']
        repo = payload['repository']['name']
        fork_url = payload['forkee']['html_url']
        return f"🍴 <b>فورک جدید!</b>\n\nکاربر: {user}\nریپوی: {repo}\n\nلینک فورک: {fork_url}"
    
    elif event_type == 'pull_request':
        if payload['action'] == 'opened':
            user = payload['sender']['login']
            repo = payload['repository']['name']
            pr_title = payload['pull_request']['title']
            pr_url = payload['pull_request']['html_url']
            return f"🔔 <b>پول ریکوئست جدید!</b>\n\nکاربر: {user}\nریپوی: {repo}\nعنوان: {pr_title}\n\nلینک: {pr_url}"
    
    return None

@app.route('/webhook', methods=['POST'])
def handle_webhook():
    """مدیریت وب‌هوک گیت‌هاب"""
    
    # دریافت هدر و داده‌ها
    event_type = request.headers.get('X-GitHub-Event')
    payload = request.json
    
    print(f"دریافت رویداد: {event_type}")
    
    # فرمت‌دهی پیام
    message = format_github_message(event_type, payload)
    
    if message:
        # ارسال نوتیفیکیشن
        telegram_success = send_telegram_message(message)
        discord_success = send_discord_message(message.replace('<b>', '**').replace('</b>', '**'))
        
        if telegram_success or discord_success:
            return jsonify({'status': 'success', 'message': 'Notification sent'}), 200
        else:
            return jsonify({'status': 'error', 'message': 'Failed to send notification'}), 500
    else:
        return jsonify({'status': 'ignored', 'message': 'Event not handled'}), 200

@app.route('/health', methods=['GET'])
def health_check():
    """بررسی سلامت سرور"""
    return jsonify({'status': 'healthy', 'message': 'Server is running'}), 200

@app.route('/', methods=['GET'])
def home():
    """صفحه اصلی"""
    return '''
    <h1>GitHub Notifier</h1>
    <p>سرور فعال است! برای تنظیم وب‌هوک:</p>
    <ol>
        <li>به تنظیمات ریپوی گیت‌هاب بروید</li>
        <li>Webhooks → Add webhook</li>
        <li>Payload URL: آدرس این سرور + /webhook</li>
        <li>Content type: application/json</li>
        <li>Which events: فقط رویدادهای مورد نظر</li>
    </ol>
    '''

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)