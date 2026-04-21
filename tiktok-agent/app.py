import json
import os
import subprocess
import sys
from datetime import datetime
from flask import Flask, render_template, jsonify, request

app = Flask(__name__)

BASE_DIR = os.path.dirname(__file__)
DATA_FILE = os.path.join(BASE_DIR, "data", "trending.json")
ANALYSIS_FILE = os.path.join(BASE_DIR, "data", "analysis.json")
DRAFTS_FILE = os.path.join(BASE_DIR, "data", "drafts.json")


def load_json(path, default):
    if os.path.exists(path):
        with open(path) as f:
            return json.load(f)
    return default


def save_json(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        json.dump(data, f, indent=2)


@app.route("/")
def index():
    videos = load_json(DATA_FILE, [])
    analysis = load_json(ANALYSIS_FILE, None)
    drafts = load_json(DRAFTS_FILE, [])
    last_scraped = videos[0]["scraped_at"] if videos else None
    return render_template(
        "index.html",
        videos=videos[:20],
        analysis=analysis,
        drafts=drafts,
        last_scraped=last_scraped,
        video_count=len(videos)
    )


@app.route("/api/refresh", methods=["POST"])
def refresh():
    """Trigger scraper + analyzer manually."""
    try:
        subprocess.run(
            [sys.executable, os.path.join(BASE_DIR, "scraper", "scraper.py")],
            check=True, capture_output=True, timeout=60
        )
        subprocess.run(
            [sys.executable, os.path.join(BASE_DIR, "scraper", "analyzer.py")],
            check=True, capture_output=True, timeout=30
        )
        return jsonify({"status": "ok", "message": "Refresh complete"})
    except subprocess.CalledProcessError as e:
        return jsonify({"status": "error", "message": str(e)}), 500
    except subprocess.TimeoutExpired:
        return jsonify({"status": "error", "message": "Scraper timed out"}), 500


@app.route("/api/drafts", methods=["GET"])
def get_drafts():
    return jsonify(load_json(DRAFTS_FILE, []))


@app.route("/api/drafts", methods=["POST"])
def save_draft():
    data = request.json
    drafts = load_json(DRAFTS_FILE, [])
    draft = {
        "id": int(datetime.utcnow().timestamp() * 1000),
        "title": data.get("title", ""),
        "caption": data.get("caption", ""),
        "hashtags": data.get("hashtags", []),
        "hook": data.get("hook", ""),
        "scheduled_for": data.get("scheduled_for", ""),
        "status": "draft",
        "created_at": datetime.utcnow().isoformat()
    }
    drafts.insert(0, draft)
    save_json(DRAFTS_FILE, drafts)
    return jsonify({"status": "ok", "draft": draft})


@app.route("/api/drafts/<int:draft_id>", methods=["DELETE"])
def delete_draft(draft_id):
    drafts = load_json(DRAFTS_FILE, [])
    drafts = [d for d in drafts if d["id"] != draft_id]
    save_json(DRAFTS_FILE, drafts)
    return jsonify({"status": "ok"})


@app.route("/api/drafts/<int:draft_id>/status", methods=["PATCH"])
def update_draft_status(draft_id):
    status = request.json.get("status", "draft")
    drafts = load_json(DRAFTS_FILE, [])
    for d in drafts:
        if d["id"] == draft_id:
            d["status"] = status
    save_json(DRAFTS_FILE, drafts)
    return jsonify({"status": "ok"})


@app.route("/api/data")
def api_data():
    return jsonify({
        "videos": load_json(DATA_FILE, [])[:20],
        "analysis": load_json(ANALYSIS_FILE, None)
    })


if __name__ == "__main__":
    os.makedirs(os.path.join(BASE_DIR, "data"), exist_ok=True)
    app.run(debug=True, port=5000)
