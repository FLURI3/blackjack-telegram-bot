# Blackjack Telegram Bot

Interactive Telegram blackjack game built with Python and Aiogram.

## Features

- Complete blackjack round against an automated dealer
- Inline keyboard controls and animated card dealing
- Flexible ace scoring
- Per-user game state with Aiogram FSM
- Persistent ratings, statistics, and leaderboard

## Stack

Python 3.10+, Aiogram 3, python-dotenv

## Quick Start

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
python bot.py
```

Set `BOT_TOKEN` in `.env` before starting the bot.

## Structure

- `bot.py` - Telegram handlers, menus, and game flow
- `game_logic.py` - framework-independent blackjack rules
- `rating_system.py` - player statistics and leaderboard persistence

## Status

Functional pet project. Planned improvements include tests for game rules, SQLite persistence, and multiplayer modes.
