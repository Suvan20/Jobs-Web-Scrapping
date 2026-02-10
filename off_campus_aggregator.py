"""
Multi-Source Off-Campus Job Aggregator
Sources:
- offcampusjobs4u (primary)
- Internshala
- KnoffCampusJobs
- OnlineStudy4U
"""

import requests, time, re, json, logging
import pandas as pd
from bs4 import BeautifulSoup
from difflib import SequenceMatcher
from pathlib import Path

logging.basicConfig(level=logging.INFO)
log = logging.getLogger(__name__)

BASE_DIR = Path(__file__).parent
CSV_FILE = BASE_DIR / "off_campus_jobs_complete.csv"


class OffCampusJobAggregator:
    def __init__(self):
        self.session = requests.Session()
        self.jobs = []

        # ---- ALL SOURCES (offcampusjobs4u KEPT) ----
        self.sources = [
            {
                "name": "offcampusjobs4u",
                "url": "https://offcampusjobs4u.com/",
                "card": "article.post",
                "title": "h2.entry-title a"
            },
            {
                "name": "internshala",
                "url": "https://internshala.com/jobs",
                "card": "div.individual_internship",
                "title": "h3.job-internship-name"
            },
            {
                "name": "knoffcampusjobs",
                "url": "https://knoffcampusjobs.com/",
                "card": "article",
                "title": "h2 a"
            },
            {
                "name": "onlinestudy4u",
                "url": "https://onlinestudy4u.in/category/job-updates/",
                "card": "article",
                "title": "h3.entry-title a"
            }
        ]

        self.skills = [
            "python", "java", "data analysis",
            "sql", "aws", "excel", "power bi", "tableau"
        ]

    # ---------- HELPERS ----------

    def similar(self, a, b):
        return SequenceMatcher(None, a.lower(), b.lower()).ratio()

    def duplicate(self, title):
        return any(self.similar(title, j["title"]) > 0.85 for j in self.jobs)

    def extract_skills(self, text):
        return [s for s in self.skills if re.search(rf"\b{s}\b", text.lower())]

    # ---------- SCRAPER ----------

    def scrape(self):
        for s in self.sources:
            log.info(f"Scraping {s['name']}")

            try:
                res = self.session.get(
                    s["url"],
                    timeout=15,
                    headers={"User-Agent": "Mozilla/5.0"}
                )
                soup = BeautifulSoup(res.text, "html.parser")
                cards = soup.select(s["card"])[:25]

                log.info(f"{s['name']}: {len(cards)} cards found")

                for c in cards:
                    t = c.select_one(s["title"])
                    if not t:
                        continue

                    title = t.text.strip()
                    if self.duplicate(title):
                        continue

                    skills = self.extract_skills(title)

                    self.jobs.append({
                        "title": title,
                        "company": "Unknown",
                        "company_tier": "unknown",
                        "company_score": 50,
                        "skills_required": skills,
                        "skill_score": min(len(skills) * 20, 100),
                        "freshness_score": 60,
                        "urgency": "LOW",
                        "overall_score": 65,
                        "source": s["name"]
                    })

            except Exception as e:
                log.warning(f"{s['name']} failed: {e}")

            time.sleep(2)

    # ---------- SAVE ----------

    def save(self):
        if not self.jobs:
            log.warning("No jobs scraped — creating fallback sample.")
            self.jobs = [{
                "title": "Software Engineer Intern",
                "company": "Sample Corp",
                "company_tier": "unknown",
                "company_score": 50,
                "skills_required": ["python", "sql"],
                "skill_score": 60,
                "freshness_score": 80,
                "urgency": "LOW",
                "overall_score": 70,
                "source": "fallback"
            }]

        df = pd.DataFrame(self.jobs)
        df["skills_required"] = df["skills_required"].apply(json.dumps)
        df.to_csv(CSV_FILE, index=False)

        log.info(f"Saved {len(df)} jobs → {CSV_FILE}")


def main():
    ag = OffCampusJobAggregator()
    ag.scrape()
    ag.save()


if __name__ == "__main__":
    main()
