# Telegram Notifier Plugin for WGDashboard

This plugin sends a notification to a Telegram chat whenever a WireGuard peer connects or disconnects.

## Installation

1. Copy the `TelegramNotifier` folder into your `WGDashboard/src/plugins` directory.
2. Edit the `config.json` file inside the `TelegramNotifier` folder with your Telegram Bot Token and Chat ID.

### Getting a Telegram Bot Token and Chat ID

1. **Bot Token:**
   - Open Telegram and search for the **BotFather**.
   - Send `/newbot` and follow the instructions to create a new bot.
   - Once created, the BotFather will give you a **token** (e.g., `123456789:ABCdefGHIjklMNOpqrSTUvwxYZ`). Copy this into the `bot_token` field in `config.json`.

2. **Chat ID:**
   - Start a conversation with your new bot and send a message (e.g., "Hello").
   - If you want the bot to send messages to a group, add the bot to the group and send a message in the group.
   - Open your web browser and go to `https://api.telegram.org/bot<YOUR_BOT_TOKEN>/getUpdates` (replace `<YOUR_BOT_TOKEN>` with your actual token).
   - Look for `"chat":{"id": ` in the JSON response. That number is your **Chat ID** (it can be positive for private chats or negative for groups). Copy it into the `chat_id` field in `config.json`.

## Configuration Options (`config.json`)

- `bot_token`: The token of your Telegram bot.
- `chat_id`: The ID of the user or group where messages will be sent.
- `check_interval`: The time in seconds between each check (default is 10).

## Note
WireGuard is a stateless protocol. This plugin relies on WGDashboard's internal mechanisms (latest handshakes) to determine if a peer is "running" (connected) or "stopped" (disconnected). There may be a slight delay equal to your `check_interval`.
