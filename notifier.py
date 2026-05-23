# notifier.py
import requests
import config

def send_telegram_message(message):
    """ Sends a message to your Telegram via HTTP request """
    if not config.TELEGRAM_TOKEN or not config.TELEGRAM_CHAT_ID:
        print("TELEGRAM ERROR: Keys are missing in config.py")
        return

    try:
        url = f"https://api.telegram.org/bot{config.TELEGRAM_TOKEN}/sendMessage"
        data = {
            "chat_id": config.TELEGRAM_CHAT_ID,
            "text": message
        }
        # Timeout ensures the bot doesn't freeze if internet lags
        response = requests.post(url, data=data, timeout=5)
        
        if response.status_code != 200:
            print(f"TELEGRAM FAILED: {response.text}")
        else:
            print("TELEGRAM SENT: Message delivered successfully.")
            
    except Exception as e:
        print(f"TELEGRAM ERROR: {e}")

# --- TEST BLOCK ---
if __name__ == "__main__":
    print("::: TESTING TELEGRAM CONNECTION :::")
    send_telegram_message("🔔 APEX WATCHMAN: Communication Link Established.")
    print("Check your phone now.")