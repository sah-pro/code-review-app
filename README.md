# AI Code Review Assistant — Deployment Guide

## Deploy to Render (FREE) — Recommended

1. **Create GitHub repo**
   - Go to github.com → New repository
   - Upload all files from this folder

2. **Deploy on Render**
   - Go to render.com → Sign up free
   - Click "New" → "Web Service"
   - Connect your GitHub repo
   - Settings:
     - **Build Command:** `pip install -r requirements.txt`
     - **Start Command:** `gunicorn "phase3:app" --bind 0.0.0.0:$PORT --workers 2 --timeout 120`
     - **Environment:** Python 3

3. **Set Environment Variables** (in Render Dashboard → Environment)
   ```
   SECRET_KEY = any-random-string-here-123
   ```

4. **Deploy** → Your app goes live at `https://yourapp.onrender.com`

---

## Deploy to Railway (FREE)

1. Go to railway.app → Login with GitHub
2. New Project → Deploy from GitHub repo
3. Add variable: `SECRET_KEY = your-secret-key`
4. Done — Railway auto-detects Python and uses Procfile

---

## Default Login
- **Username:** admin
- **Password:** admin123

---

## Notes
- SQLite database is stored in `/tmp/` on the server
- Files uploaded by users go to `/tmp/uploads/`
- On free tier, data resets if the server restarts (normal for free hosting)
- To keep data permanently, upgrade to paid plan or add a free PostgreSQL database
