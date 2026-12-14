"""Dynamic topic bank seeded in DB and refreshed from live world news RSS feeds."""

import xml.etree.ElementTree as ET
from typing import Dict, List
import httpx
from sqlalchemy.orm import Session

from app.db.models import Topic

CURATED_TOPICS: List[Dict[str, str]] = [
    {"title": "Introduce yourself in 60 seconds", "category": "Personal", "difficulty": "Easy", "hint": "Cover your strengths, passions, and one memorable goal."},
    {"title": "Talk about your hometown", "category": "Personal", "difficulty": "Easy", "hint": "Describe what makes its culture or food special."},
    {"title": "A person who inspires you", "category": "Personal", "difficulty": "Easy", "hint": "Focus on one habit or value you admire."},
    {"title": "Your biggest strength", "category": "Personal", "difficulty": "Medium", "hint": "Give a brief real example of how it helped you."},
    {"title": "A challenge that changed you", "category": "Personal", "difficulty": "Hard", "hint": "Explain what shifted in your mindset."},
    {"title": "Is AI replacing jobs?", "category": "Technology", "difficulty": "Easy", "hint": "Balance automation risks with new opportunities."},
    {"title": "Your favorite tech app and why", "category": "Technology", "difficulty": "Easy", "hint": "Mention what problem it solves cleanly."},
    {"title": "Future of Artificial Intelligence", "category": "Technology", "difficulty": "Medium", "hint": "Think about education, healthcare, or daily life."},
    {"title": "Pros and cons of social media", "category": "Technology", "difficulty": "Medium", "hint": "Compare connection against attention span."},
    {"title": "Ethics of facial recognition", "category": "Technology", "difficulty": "Hard", "hint": "Weigh public safety against personal privacy."},
    {"title": "Online learning vs classroom learning", "category": "Education", "difficulty": "Easy", "hint": "Compare flexibility with face-to-face focus."},
    {"title": "Importance of skill-based education", "category": "Education", "difficulty": "Medium", "hint": "Why hands-on projects matter alongside exams."},
    {"title": "Do exams truly measure intelligence?", "category": "Education", "difficulty": "Hard", "hint": "Offer one concrete alternative assessment."},
    {"title": "Why do startups fail?", "category": "Startups", "difficulty": "Easy", "hint": "Think about solving a problem nobody really has."},
    {"title": "Bootstrapping vs venture funding", "category": "Startups", "difficulty": "Medium", "hint": "Compare creative control with rapid growth."},
    {"title": "Scaling a startup sustainably", "category": "Startups", "difficulty": "Hard", "hint": "Mention unit economics and team culture."},
    {"title": "Daily habits for a healthy life", "category": "Health", "difficulty": "Easy", "hint": "Sleep, movement, and screen breaks."},
    {"title": "Work-life balance in modern life", "category": "Health", "difficulty": "Medium", "hint": "How boundaries protect focus."},
    {"title": "Mental health stigma in society", "category": "Health", "difficulty": "Hard", "hint": "How open conversations make support normal."},
    {"title": "Why should we protect nature?", "category": "Environment", "difficulty": "Easy", "hint": "Connect clean air and water to daily life."},
    {"title": "Plastic pollution solutions", "category": "Environment", "difficulty": "Medium", "hint": "Focus on practical swaps over guilt."},
    {"title": "Economic cost of climate action", "category": "Environment", "difficulty": "Hard", "hint": "Compare short-term costs with long-term resilience."},
    {"title": "Role of youth in society", "category": "Society", "difficulty": "Easy", "hint": "Share how students can lead small local changes."},
    {"title": "Freedom vs responsibility", "category": "Society", "difficulty": "Medium", "hint": "Why rights work best alongside accountability."},
    {"title": "Is society becoming more divided?", "category": "Society", "difficulty": "Hard", "hint": "Mention echo chambers and empathy."},
    {"title": "Importance of teamwork", "category": "Workplace", "difficulty": "Easy", "hint": "Give an example from a college project."},
    {"title": "Remote work vs office work", "category": "Workplace", "difficulty": "Medium", "hint": "Compare deep focus with spontaneous collaboration."},
    {"title": "Leadership vs management", "category": "Workplace", "difficulty": "Hard", "hint": "Contrast inspiring vision with organizing execution."},
    {"title": "Your favorite movie or book", "category": "Creativity", "difficulty": "Easy", "hint": "Explain why one scene or idea stayed with you."},
    {"title": "Art vs technology", "category": "Creativity", "difficulty": "Medium", "hint": "Show how both fuel human imagination."},
    {"title": "AI and creative ownership", "category": "Creativity", "difficulty": "Hard", "hint": "Who deserves credit when AI assists an artist?"},
    {"title": "If you could change one law, what would it be?", "category": "Random", "difficulty": "Easy", "hint": "State the law and one positive ripple effect."},
    {"title": "Describe a world without the internet", "category": "Random", "difficulty": "Medium", "hint": "How would studying and socializing look?"},
    {"title": "If you had to teach one idea to the world, what would it be?", "category": "Random", "difficulty": "Hard", "hint": "Make it memorable in three clear sentences."},
]

LIVE_RSS_FEEDS = [
    ("Technology", "Medium", "https://feeds.bbci.co.uk/news/technology/rss.xml"),
    ("Environment", "Medium", "https://feeds.bbci.co.uk/news/science_and_environment/rss.xml"),
    ("Health", "Easy", "https://feeds.bbci.co.uk/news/health/rss.xml"),
    ("Society", "Hard", "https://feeds.bbci.co.uk/news/world/rss.xml"),
]


def seed_topics_if_empty(db: Session) -> int:
    existing_titles = {row[0] for row in db.query(Topic.title).all()}
    added = 0
    for item in CURATED_TOPICS:
        if item["title"] not in existing_titles:
            db.add(
                Topic(
                    title=item["title"],
                    category=item["category"],
                    difficulty=item["difficulty"],
                    prompt_hint=item["hint"],
                )
            )
            added += 1
    if added:
        db.commit()
    return added


async def refresh_topics_from_live_world(db: Session, max_per_feed: int = 3) -> int:
    """Fetch live headlines from BBC RSS feeds and store fresh extempore prompts in DB."""
    existing_titles = {row[0] for row in db.query(Topic.title).all()}
    added = 0

    async with httpx.AsyncClient(timeout=8.0, follow_redirects=True) as client:
        for category, difficulty, url in LIVE_RSS_FEEDS:
            try:
                resp = await client.get(url)
                if resp.status_code != 200:
                    continue
                root = ET.fromstring(resp.text)
                count_for_feed = 0
                for item in root.findall(".//item"):
                    raw_title = (item.findtext("title") or "").strip()
                    if not raw_title or len(raw_title) < 18:
                        continue
                    prompt_title = f"In the news: {raw_title} — What is your perspective?"
                    if prompt_title in existing_titles:
                        continue
                    db.add(
                        Topic(
                            title=prompt_title[:250],
                            category=category,
                            difficulty=difficulty,
                            prompt_hint="Explain why this real-world event matters and who it impacts.",
                        )
                    )
                    existing_titles.add(prompt_title)
                    added += 1
                    count_for_feed += 1
                    if count_for_feed >= max_per_feed:
                        break
            except Exception:
                continue

    if added:
        db.commit()
    return added
