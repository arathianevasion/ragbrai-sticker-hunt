# 🚴 RAGBRAI Sticker Hunt

A Django web app for our bicycling team's sticker scavenger hunt during RAGBRAI. Participants find stickers along the route, upload photos, vote for favorites, and earn virtual trophies!

## Features

- **Sticker Uploads** — Upload photos of stickers you find along the RAGBRAI route
- **Auto Social Media Posting** — Uploads are automatically posted to the team Facebook Page and Instagram, tagging the finder
- **Gallery & Voting** — Browse all sticker finds and vote for your favorites
- **Leaderboard** — See who has found the most stickers and earned the most votes
- **Virtual Trophies** — Earn achievements like "First Find", "Sticker Legend", "Fan Favorite", and more
- **User Profiles** — Connect your Facebook/Instagram handles for tagging

## Quick Start

```bash
# 1. Clone the repo
git clone https://github.com/awatson80/ragbrai-sticker-hunt.git
cd ragbrai-sticker-hunt

# 2. Install dependencies
pip install -r requirements.txt

# 3. Set up environment variables
cp .env.example .env
# Edit .env with your settings

# 4. Run migrations
python manage.py migrate

# 5. Create a superuser (admin)
python manage.py createsuperuser

# 6. Start the server
python manage.py runserver
```

Visit http://localhost:8000 to see the app.

## Social Media Setup

See [SOCIAL_MEDIA_SETUP.md](SOCIAL_MEDIA_SETUP.md) for detailed instructions on connecting your Facebook Page and Instagram Business Account via the Meta Graph API.

## Trophies

| Trophy | Criteria |
|--------|----------|
| 🏆 First Find | Upload your first sticker |
| 🎯 Sticker Collector | Upload 10 stickers |
| 🌟 Sticker Legend | Upload 25 stickers |
| 👍 Community Voice | Cast your first vote |
| 👑 Fan Favorite | Have a sticker with 10+ votes |
| 🗺️ Route Explorer | Upload from 5+ different towns |
| 🦋 Social Butterfly | Have a sticker shared to both FB & IG |

## Tech Stack

- **Backend:** Django 4.2
- **Database:** SQLite (dev) — easy to swap to PostgreSQL for production
- **Frontend:** Bootstrap 5 + Font Awesome
- **Social Media:** Meta Graph API (Facebook & Instagram)
- **Images:** Django ImageField with Pillow

## Deployment

For production, set `DEBUG=False` in `.env` and use a proper web server (gunicorn + nginx). Whitenoise is included for static file serving.

```bash
pip install gunicorn
gunicorn config.wsgi:application
```

## Admin Panel

Visit `/admin/` to manage stickers, users, votes, and trophies directly.
# ragbrai-sticker-hunt
# ragbrai-sticker-hunt
