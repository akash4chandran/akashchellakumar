# AI News Instagram Bot — Setup Guide

A step-by-step guide to obtaining every credential the bot needs.

---

## Prerequisites

- Python 3.11+
- A Telegram account
- An OpenAI account with billing enabled (**only** for DALL-E 3 image generation)
- A Groq account **or** Ollama installed locally (free, for text/caption generation)
- A Facebook Developer account linked to a Facebook Page + Instagram Professional/Creator account

---

## LLM Provider — Choose One (Free Options)

The bot separates the **text/LLM step** (news analysis + caption) from the **image step** (DALL-E 3).
You only need a paid OpenAI key for images. For the LLM, pick whichever is easiest:

| Provider | Cost | Best for |
|---|---|---|
| **Groq** (default) | Free tier | Cloud inference, no local setup, fastest |
| **Ollama** | Free (local) | Maximum privacy, no API key at all |
| **OpenAI** | Paid | If you already have a key |

Set `LLM_PROVIDER=groq` (or `ollama` / `openai`) in your `.env`.

---

## 1. Telegram Bot Token

1. Open Telegram and search for **@BotFather**.
2. Send `/newbot` and follow the prompts:
   - Choose a display name (e.g., `AI News Bot`)
   - Choose a unique username ending in `bot` (e.g., `my_ai_news_bot`)
3. BotFather replies with your **Bot Token** — a string like `7123456789:AAFxxxxxx`.
4. Copy it into `.env` as `TELEGRAM_BOT_TOKEN`.

> **Tip:** Also send `/setprivacy` → Disable, so the bot can read commands in group chats if needed.

---

## 2. Groq API Key (Recommended Free LLM)

Groq provides **free** inference on top open-source models — no credit card required.

1. Go to [https://console.groq.com](https://console.groq.com) and sign up.
2. Navigate to **API Keys** → **Create API Key**.
3. Copy the key (starts with `gsk_`) into `.env` as `GROQ_API_KEY`.
4. Set `LLM_PROVIDER=groq` (this is already the default).
5. Optionally set `GROQ_MODEL`. Recommended choices:

| Model | Best for |
|---|---|
| `llama-3.3-70b-versatile` | Best quality, still fast (default) |
| `mixtral-8x7b-32768` | Very fast, large context window |
| `gemma2-9b-it` | Lightweight, good for simple tasks |

**Free tier limits (as of 2025):** 14,400 requests/day, 30 requests/minute — far more than 1-2 posts/day.

---

## 2b. Ollama (Fully Local — No API Key)

If you prefer everything to run on your own machine with no external services:

1. Install Ollama from [https://ollama.com](https://ollama.com).
2. Pull a model:
   ```bash
   ollama pull llama3.2      # ~2 GB, fast on most machines
   # or for higher quality:
   ollama pull llama3.1:8b
   ```
3. Ollama starts automatically on `http://localhost:11434`.
4. In `.env` set:
   ```env
   LLM_PROVIDER=ollama
   OLLAMA_MODEL=llama3.2
   ```
No API key is needed.

---

## 2c. OpenAI API Key (for DALL-E 3 Image Generation — Always Required)

Even when using Groq or Ollama for text, **DALL-E 3 still requires an OpenAI key**.

1. Go to [https://platform.openai.com/api-keys](https://platform.openai.com/api-keys).
2. Click **Create new secret key**, name it (e.g., `ai-news-bot`), copy it immediately.
3. Add it to `.env` as `OPENAI_API_KEY`.
4. Make sure your account has **billing enabled** — DALL-E 3 is a paid API (~$0.04 per image HD).

> At 1-2 posts/day that's roughly **$1-2/month** for images only.

---

## 3. News API Key (Optional)

The bot falls back to Google News RSS if this key is absent, so this step is optional.

1. Register at [https://newsapi.org/register](https://newsapi.org/register).
2. Confirm your email; your API key appears on the dashboard.
3. Add it to `.env` as `NEWSAPI_KEY`.

---

## 4. Instagram Graph API Credentials

This is the most involved part. You need:

| Item | Where to get it |
|---|---|
| Facebook Developer account | [developers.facebook.com](https://developers.facebook.com) |
| Facebook Page | facebook.com → Pages → Create |
| Instagram Professional/Creator account | Must be linked to the Facebook Page |
| A Facebook App with Instagram Graph API | Developer Portal |

### 4a. Create a Facebook App

1. Go to [https://developers.facebook.com/apps](https://developers.facebook.com/apps).
2. Click **Create App** → choose **Business** type.
3. Give it a name and click **Create App**.
4. In your app dashboard, click **Add Product** → **Instagram Graph API** → **Set Up**.

### 4b. Link your Instagram Account

1. In your app, go to **Instagram Graph API → Basic Display** or the main settings.
2. Under **Instagram Accounts**, click **Add Instagram Account**.
3. Log in with the Instagram account you want to post from.
4. The account **must be Professional (Business or Creator)** — go to Instagram Settings → Account → Switch to Professional Account if needed.

### 4c. Get a Page Access Token (Long-lived)

The recommended flow for a personal automation bot is:

1. Open **[Graph API Explorer](https://developers.facebook.com/tools/explorer/)**.
2. Select your app from the **Facebook App** dropdown.
3. Select your **Facebook Page** from the **User or Page** dropdown.
4. Click **Generate Access Token** — approve all permissions, especially:
   - `instagram_basic`
   - `instagram_content_publish`
   - `pages_read_engagement`
5. Click **Generate Access Token** — this gives you a **short-lived token** (~1 hour).
6. Exchange it for a **long-lived token** (~60 days) by calling:

```
GET https://graph.facebook.com/v19.0/oauth/access_token
    ?grant_type=fb_exchange_token
    &client_id={YOUR_APP_ID}
    &client_secret={YOUR_APP_SECRET}
    &fb_exchange_token={SHORT_LIVED_TOKEN}
```

You can use the Graph API Explorer or `curl`. Copy the `access_token` from the response.

7. Add the long-lived token to `.env` as `INSTAGRAM_ACCESS_TOKEN`.

> **For permanent tokens:** Use a System User in **Business Manager** → Settings → System Users → Generate token. This token never expires.

### 4d. Find your Instagram Account ID

In the Graph API Explorer, with your Page token selected, run:

```
GET /me/accounts
```

Find your page, then:

```
GET /{page-id}?fields=instagram_business_account
```

The `id` inside `instagram_business_account` is your numeric **Instagram User ID**.

Add it to `.env` as `INSTAGRAM_ACCOUNT_ID`.

---

## 5. imgbb API Key (Image Hosting)

The Instagram Graph API requires a publicly accessible HTTPS URL for the image (it pulls the image server-side). imgbb provides a free image hosting API.

1. Sign up at [https://imgbb.com](https://imgbb.com).
2. Go to [https://api.imgbb.com/](https://api.imgbb.com/) and click **Get API key**.
3. Copy the key into `.env` as `IMGBB_API_KEY`.

---

## 6. Environment Variables Summary

Copy `.env.example` to `.env`. Minimum required for the **Groq (free) + DALL-E 3** setup:

```env
# Always required
TELEGRAM_BOT_TOKEN=...
OPENAI_API_KEY=...            # for DALL-E 3 image generation only
INSTAGRAM_ACCESS_TOKEN=...
INSTAGRAM_ACCOUNT_ID=...
IMGBB_API_KEY=...

# LLM — pick ONE block:

## Option A: Groq (free, recommended)
LLM_PROVIDER=groq
GROQ_API_KEY=gsk_...
GROQ_MODEL=llama-3.3-70b-versatile   # optional, this is the default

## Option B: Ollama (local, fully free)
# LLM_PROVIDER=ollama
# OLLAMA_MODEL=llama3.2               # optional, this is the default

## Option C: OpenAI (paid, if you prefer)
# LLM_PROVIDER=openai
# OPENAI_MODEL=gpt-4o-mini

# Optional extras
NEWSAPI_KEY=...               # omit to use Google News RSS fallback
```

---

## 7. Running the Bot

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Copy and fill in environment variables
cp .env.example .env
# (edit .env with your real values)

# 3. Start the bot
python main.py
```

Open Telegram, find your bot, and send:

```
/generate_ai_post
```

The bot will reply with live status updates through each of the 5 workflow steps.

---

## Project Structure

```
.
├── main.py                        # Entry point
├── bot.py                         # Telegram command handlers
├── services/
│   ├── __init__.py
│   ├── news_fetcher.py            # NewsAPI + RSS fallback
│   ├── content_generator.py      # Groq/Ollama/OpenAI → image prompt + caption
│   ├── image_generator.py        # DALL-E 3 → local PNG
│   └── instagram_poster.py       # Instagram Graph API publisher
├── requirements.txt
├── .env.example                   # Template — copy to .env
├── SETUP_GUIDE.md                 # This file
└── tmp_images/                    # Auto-created; deleted after each post
```

---

## Troubleshooting

| Error | Likely cause | Fix |
|---|---|---|
| `TELEGRAM_BOT_TOKEN` missing | `.env` not loaded | Ensure `.env` is in the project root |
| `GROQ_API_KEY is not set` | Forgot to add Groq key | Sign up at console.groq.com and set `GROQ_API_KEY` |
| `groq.AuthenticationError` | Wrong Groq key | Double-check `GROQ_API_KEY` starts with `gsk_` |
| `Connection refused localhost:11434` | Ollama not running | Run `ollama serve` or start the Ollama app |
| `openai.AuthenticationError` | Bad OpenAI key (for DALL-E) | Double-check `OPENAI_API_KEY` |
| `IG container ERROR state` | Image URL not accessible | Check `IMGBB_API_KEY` and upload succeeded |
| `OAuthException` from IG | Token expired / wrong scopes | Refresh token; ensure `instagram_content_publish` is granted |
| NewsAPI returns 0 articles | Free tier rate limit or key | Check key; bot auto-falls back to RSS |
| LLM returns invalid JSON | Smaller model inconsistency | Switch `GROQ_MODEL` to `llama-3.3-70b-versatile` for better adherence |
