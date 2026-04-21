import os
import json
import time
import urllib.request
import urllib.parse
import threading
from pathlib import Path

def load_config():
    config_path = Path(__file__).parent / "config.json"
    if not config_path.exists():
        print("[TelegramNotifier] config.json not found!")
        return None

    try:
        with open(config_path, "r") as f:
            config = json.load(f)
            return config
    except Exception as e:
        print(f"[TelegramNotifier] Error loading config.json: {e}")
        return None

def send_telegram_message(bot_token, chat_id, text):
    if bot_token == "YOUR_BOT_TOKEN_HERE" or chat_id == "YOUR_CHAT_ID_HERE":
        print("[TelegramNotifier] Bot Token or Chat ID not configured. Skipping message.")
        return

    url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
    data = urllib.parse.urlencode({
        "chat_id": chat_id,
        "text": text
    }).encode("utf-8")

    try:
        req = urllib.request.Request(url, data=data)
        with urllib.request.urlopen(req) as response:
            if response.status != 200:
                print(f"[TelegramNotifier] Failed to send message. HTTP Status: {response.status}")
    except Exception as e:
        print(f"[TelegramNotifier] Error sending message: {e}")

def notifier_loop(WireguardConfigurations, config):
    print("[TelegramNotifier] Loop thread started.")
    bot_token = config.get("bot_token")
    chat_id = config.get("chat_id")
    check_interval = config.get("check_interval", 10)

    # Dictionary to keep track of the last known status of each peer
    # Structure: { "config_name": { "peer_id": "status" } }
    peer_states = {}

    while True:
        try:
            if WireguardConfigurations is not None:
                for conf_name, conf_obj in WireguardConfigurations.items():
                    if conf_name not in peer_states:
                        peer_states[conf_name] = {}

                    # WGDashboard configuration object provides these methods.
                    # We need to trigger a handshake check to update status in DB,
                    # then load peers, then get them.
                    if hasattr(conf_obj, "getPeersLatestHandshake") and hasattr(conf_obj, "getPeers") and hasattr(conf_obj, "getPeersList"):
                        conf_obj.getPeersLatestHandshake()
                        conf_obj.getPeers()
                        peers = conf_obj.getPeersList()

                        for peer in peers:
                            peer_id = getattr(peer, "id", None)
                            peer_name = getattr(peer, "name", peer_id)
                            current_status = getattr(peer, "status", None)

                            if peer_id is None or current_status is None:
                                continue

                            last_status = peer_states[conf_name].get(peer_id)

                            if last_status is not None:
                                if last_status != current_status:
                                    # Status has changed
                                    if current_status == "running":
                                        msg = f"🟢 Conectado: Peer '{peer_name}' en '{conf_name}'"
                                        send_telegram_message(bot_token, chat_id, msg)
                                    elif current_status == "stopped":
                                        msg = f"🔴 Desconectado: Peer '{peer_name}' en '{conf_name}'"
                                        send_telegram_message(bot_token, chat_id, msg)

                            # Update the known status
                            peer_states[conf_name][peer_id] = current_status

        except Exception as e:
            print(f"[TelegramNotifier] Error in main loop: {e}")

        time.sleep(check_interval)

def main(WireguardConfigurations: dict[str, object] = None):
    print("[TelegramNotifier] Plugin loaded.")

    config = load_config()
    if not config:
        print("[TelegramNotifier] Plugin stopping due to missing or invalid config.")
        return

    # Start the monitoring loop in a background thread
    t = threading.Thread(target=notifier_loop, args=(WireguardConfigurations, config), daemon=True)
    t.start()
