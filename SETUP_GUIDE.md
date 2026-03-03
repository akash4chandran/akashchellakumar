# AI News Instagram Bot — Setup Guide

A step-by-step guide to obtaining every credential the bot needs.

---

## Prerequisites

- Python 3.11+
- A Telegram account
- An OpenAI account with billing enabled (for DALL-E 3 + GPT-4o)
- A Facebook Developer account linked to a Facebook Page + Instagram Professional/Creator account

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

## 2. OpenAI API Key

1. Go to [https://platform.openai.com/api-keys](https://platform.openai.com/api-keys).
2. Click **Create new secret key**.
3. Give it a name (e.g., `ai-news-bot`) and copy the key immediately (it is shown only once).
4. Add it to `.env` as `OPENAI_API_KEY`.
5. Make sure your account has **billing set up** — DALL-E 3 and GPT-4o are paid APIs.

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

Copy `.env.example` to `.env` and fill in all values:

```env
TELEGRAM_BOT_TOKEN=...
OPENAI_API_KEY=...
OPENAI_MODEL=gpt-4o          # optional
NEWSAPI_KEY=...               # optional
INSTAGRAM_ACCESS_TOKEN=...
INSTAGRAM_ACCOUNT_ID=...
IMGBB_API_KEY=...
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
│   ├── content_generator.py      # GPT-4o → image prompt + caption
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
| `openai.AuthenticationError` | Bad API key | Double-check `OPENAI_API_KEY` |
| `IG container ERROR state` | Image URL not accessible | Check `IMGBB_API_KEY` and upload |
| `OAuthException` from IG | Token expired / wrong scopes | Refresh token; ensure `instagram_content_publish` is granted |
| NewsAPI returns 0 articles | Free tier rate limit or key | Check key; bot auto-falls back to RSS |
