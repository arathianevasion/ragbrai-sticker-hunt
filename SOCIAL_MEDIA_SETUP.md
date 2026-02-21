# Social Media Setup Guide

This guide walks you through setting up Facebook and Instagram posting for the RAGBRAI Sticker Hunt app.

## Overview

The app uses the **Meta Graph API** to post sticker uploads to:
- Your team's **Facebook Page**
- Your team's **Instagram Business Account** (connected to the Facebook Page)

---

## Step 1: Create a Meta Developer Account & App

1. Go to [developers.facebook.com](https://developers.facebook.com) and log in with your Facebook account
2. Click **My Apps** → **Create App**
3. Select **Business** as the app type
4. Fill in your app name (e.g., "RAGBRAI Sticker Hunt") and contact email
5. Click **Create App**

---

## Step 2: Add Required Permissions

In your Meta App dashboard:
1. Go to **App Review** → **Permissions and Features**
2. Request the following permissions:
   - `pages_manage_posts` — to post to your Facebook Page
   - `pages_read_engagement` — to read page info
   - `instagram_basic` — basic Instagram access
   - `instagram_content_publish` — to publish Instagram posts

> **Note:** For testing, you can use these in Development mode with your own accounts. For public use, you'll need to submit for App Review.

---

## Step 3: Generate a Page Access Token

1. Go to [developers.facebook.com/tools/explorer](https://developers.facebook.com/tools/explorer)
2. Select your app from the dropdown
3. Click **Generate Access Token** and log in as the Page admin
4. Add these permissions: `pages_show_list`, `pages_manage_posts`, `instagram_basic`, `instagram_content_publish`
5. Click **Generate Access Token**
6. Click **"i"** next to the token → **Open in Access Token Tool** → **Extend Access Token** (gives you a long-lived token)
7. Under **Page Tokens**, find your page and copy the Page Access Token

---

## Step 4: Get Your Page ID and Instagram Business Account ID

**Facebook Page ID:**
1. Go to your Facebook Page
2. Click **About** → scroll to the bottom → Page ID is listed there
   - OR use the Graph API Explorer: `GET /me/accounts` to list your pages and their IDs

**Instagram Business Account ID:**
1. Make sure your Instagram account is a **Business** or **Creator** account
2. Connect it to your Facebook Page in Facebook Page Settings → Instagram
3. Use Graph API Explorer: `GET /{page-id}?fields=instagram_business_account`
4. Copy the `id` from the result

---

## Step 5: Set Environment Variables

Copy `.env.example` to `.env` and fill in your values:

```bash
cp .env.example .env
```

Then edit `.env`:

```
FACEBOOK_PAGE_ID=123456789012345
FACEBOOK_PAGE_ACCESS_TOKEN=EAAxxxxxxxxxxxxxxx...
INSTAGRAM_BUSINESS_ACCOUNT_ID=987654321098765
SITE_URL=https://your-domain.com
```

---

## Step 6: Test the Integration

Run the Django shell:

```bash
python manage.py shell
```

```python
from hunt.models import Sticker
from hunt.services import post_sticker_to_social_media

sticker = Sticker.objects.last()
result = post_sticker_to_social_media(sticker)
print(result)
```

---

## Important Notes

- **Instagram requires a publicly accessible image URL.** When testing locally, use a service like ngrok (`ngrok http 8000`) to expose your local server.
- **Page Access Tokens expire** — consider using a System User access token for production (never expires).
- For production, submit your app for **Meta App Review** to get full public posting permissions.
- Keep your access tokens **secret** — never commit `.env` to git.
