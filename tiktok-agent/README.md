# TikTok Trend Agent 🎯

A self-running agent that scrapes TikTok trending videos, analyzes them with Claude AI, and helps you create content drafts — all for free.

## What it does

- **Scrapes** TikTok trending videos every hour (via GitHub Actions + Playwright)
- **Analyzes** trends with Claude AI → gives you themes, hashtags, and 3 content ideas
- **Dashboard** to browse trends and manage your content drafts
- **Draft manager** to write, save, and track posts (with ready-to-copy captions)

## Stack

- Python 3.11 + Flask (backend)
- Playwright (headless browser scraper — no TikTok API needed)
- Anthropic Claude API (trend analysis)
- GitHub Actions (free hourly scheduler)
- Vercel (free dashboard hosting)

---

## Setup (step by step)

### 1. Clone & install locally

```bash
git clone https://github.com/YOUR_USERNAME/tiktok-agent
cd tiktok-agent
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
playwright install chromium
```

### 2. Add your Anthropic API key

Create a `.env` file (never commit this):
```
ANTHROPIC_API_KEY=sk-ant-...
```

Or export it directly:
```bash
export ANTHROPIC_API_KEY=sk-ant-...
```

Get your key at: https://console.anthropic.com/

### 3. Run locally

```bash
# Scrape trending videos
python scraper/scraper.py

# Analyze with Claude AI
python scraper/analyzer.py

# Start the dashboard
python app.py
# → Open http://localhost:5000
```

### 4. Deploy dashboard to Vercel (free)

```bash
npm i -g vercel
vercel
```

Set your environment variable in Vercel:
- Go to your project → Settings → Environment Variables
- Add `ANTHROPIC_API_KEY` = your key

### 5. Set up GitHub Actions (free hourly scheduler)

1. Push this repo to GitHub
2. Go to your repo → **Settings → Secrets and variables → Actions**
3. Click **New repository secret**
4. Name: `ANTHROPIC_API_KEY`, Value: your Anthropic key
5. Go to **Actions** tab and enable workflows
6. The scraper will now run automatically every hour and commit fresh data

You can also trigger it manually: Actions → TikTok Trend Scraper → Run workflow

---

## Project structure

```
tiktok-agent/
├── app.py                        # Flask web app
├── scraper/
│   ├── scraper.py                # Playwright scraper
│   └── analyzer.py               # Claude AI analyzer
├── templates/
│   └── index.html                # Dashboard UI
├── data/                         # Auto-created, holds JSON data
│   ├── trending.json
│   ├── analysis.json
│   └── drafts.json
├── .github/
│   └── workflows/
│       └── scrape.yml            # Hourly GitHub Actions job
├── requirements.txt
└── vercel.json
```

## Notes

- TikTok sometimes blocks scrapers. The scraper has fallback sample data so the app always works during development.
- The `data/` folder is in `.gitignore` locally but GitHub Actions commits it to the repo — this is intentional so Vercel always has fresh data.
- Auto-posting to TikTok requires their official API (business account + approval). This agent generates ready-to-copy drafts instead.

## Cost

| Service | Cost |
|---|---|
| GitHub Actions | Free (2000 min/month free tier) |
| Vercel hosting | Free |
| Anthropic API | ~$0.01–0.05 per analysis run |
