# Telegram Flashcard Bot

A Telegram bot for memorizing foreign words using a quiz system.

## Commands

| Command | Description |
|---|---|
| `/start` | Welcome message and command list |
| `/add word - translation` | Add a word pair |
| `/quiz` | Start a quiz session |
| `/list` | Show all saved words |
| `/delete word` | Remove a word |
| `/stats` | Today's correct/total score |

## Local Setup

```bash
git clone https://github.com/Xurshidbek079/quizbot
cd quizbot
pip3 install -r requirements.txt
cp .env.example .env
# Edit .env and set your BOT_TOKEN
python3 bot.py
```

## Server Deployment (systemd)

```bash
cp flashcard-bot.service /etc/systemd/system/
systemctl daemon-reload
systemctl enable flashcard-bot
systemctl start flashcard-bot
systemctl status flashcard-bot
```

Data is stored in `flashcards.db` (SQLite). Each Telegram user has an isolated word list.
