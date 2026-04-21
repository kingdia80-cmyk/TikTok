import json
import os
import anthropic

DATA_FILE = os.path.join(os.path.dirname(__file__), "..", "data", "trending.json")
ANALYSIS_FILE = os.path.join(os.path.dirname(__file__), "..", "data", "analysis.json")


def load_trending():
    if not os.path.exists(DATA_FILE):
        return []
    with open(DATA_FILE) as f:
        return json.load(f)


def analyze_trends(videos: list) -> dict:
    if not videos:
        return {"error": "No trending data available"}

    client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])

    # Build a compact summary for the prompt
    video_list = "\n".join(
        f"- \"{v['title']}\" by {v['author']} | Likes: {v['likes']} | Views: {v['views']}"
        for v in videos[:15]
    )

    prompt = f"""You are a TikTok content strategist. Analyze these currently trending TikTok videos and provide actionable insights.

TRENDING VIDEOS:
{video_list}

Respond with a JSON object (no markdown, no code blocks) with exactly this structure:
{{
  "summary": "2-3 sentence overview of what's trending right now",
  "top_themes": ["theme1", "theme2", "theme3", "theme4", "theme5"],
  "top_hashtags": ["#tag1", "#tag2", "#tag3", "#tag4", "#tag5", "#tag6", "#tag7", "#tag8"],
  "content_ideas": [
    {{
      "title": "Video idea title",
      "hook": "Opening line to grab attention in first 2 seconds",
      "description": "What to film and how",
      "hashtags": ["#tag1", "#tag2", "#tag3"],
      "why_itll_work": "Why this fits current trends"
    }},
    {{
      "title": "Video idea title 2",
      "hook": "Opening line",
      "description": "What to film and how",
      "hashtags": ["#tag1", "#tag2", "#tag3"],
      "why_itll_work": "Why this fits current trends"
    }},
    {{
      "title": "Video idea title 3",
      "hook": "Opening line",
      "description": "What to film and how",
      "hashtags": ["#tag1", "#tag2", "#tag3"],
      "why_itll_work": "Why this fits current trends"
    }}
  ],
  "best_posting_times": ["Time slot 1", "Time slot 2", "Time slot 3"],
  "draft_caption": "A ready-to-copy caption with emojis and hashtags for one of the ideas above"
}}"""

    message = client.messages.create(
        model="claude-opus-4-5",
        max_tokens=1500,
        messages=[{"role": "user", "content": prompt}]
    )

    raw = message.content[0].text.strip()

    # Strip markdown code fences if present
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
    raw = raw.strip()

    analysis = json.loads(raw)
    analysis["analyzed_at"] = __import__("datetime").datetime.utcnow().isoformat()
    analysis["video_count"] = len(videos)

    return analysis


def save_analysis(analysis: dict):
    os.makedirs(os.path.dirname(ANALYSIS_FILE), exist_ok=True)
    with open(ANALYSIS_FILE, "w") as f:
        json.dump(analysis, f, indent=2)
    print("Analysis saved.")


if __name__ == "__main__":
    videos = load_trending()
    print(f"Analyzing {len(videos)} videos...")
    analysis = analyze_trends(videos)
    save_analysis(analysis)
    print(json.dumps(analysis, indent=2))
