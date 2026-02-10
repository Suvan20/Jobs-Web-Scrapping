"""
Off-Campus Jobs Intelligence Dashboard
Crash-proof & concise
"""

import pandas as pd
import json, sys, re
from pathlib import Path
from collections import Counter

BASE_DIR = Path(__file__).parent
CSV_FILE = BASE_DIR / "off_campus_jobs_complete.csv"
EXPORT_DIR = BASE_DIR / "exports"
EXPORT_DIR.mkdir(exist_ok=True)


if not CSV_FILE.exists():
    print(f"❌ CSV not found: {CSV_FILE}")
    print("👉 Run off_campus_aggregator.py first")
    sys.exit(1)


def bar(n, total, w=25):
    return "█" * int((n / total) * w) if total else ""


class JobIntelligenceDashboard:
    def __init__(self, csv):
        self.df = pd.read_csv(csv)
        self.df["skills_required"] = self.df["skills_required"].apply(
            lambda x: json.loads(x) if pd.notna(x) else []
        )

    def header(self, t):
        print("\n" + "=" * 70)
        print(f" {t}")
        print("=" * 70)

    # ---------- SECTIONS ----------

    def summary(self):
        self.header("📊 EXECUTIVE SUMMARY")
        print(f"Total Jobs: {len(self.df)}")
        print(f"Avg Score: {self.df.overall_score.mean():.1f}")

    def skills(self):
        self.header("🎯 SKILL DEMAND")
        c = Counter(s for lst in self.df.skills_required for s in lst)
        for s, n in c.most_common(10):
            print(f"{s:12} {bar(n, len(self.df))} {n}")

    def top_jobs(self, n=10):
        self.header("🏆 TOP OPPORTUNITIES")
        for i, j in enumerate(self.df.nlargest(n, "overall_score").itertuples(), 1):
            print(f"{i:2}. {j.title[:40]} | {j.overall_score}")

    def exports(self):
        self.header("💾 EXPORTS")
        hi = self.df[self.df.overall_score >= 80]
        hi.to_csv(EXPORT_DIR / "high_priority.csv", index=False)
        print(f"Saved {len(hi)} high_priority.csv")

    def run(self):
        print("\n🌟 OFF-CAMPUS JOBS DASHBOARD 🌟")
        self.summary()
        self.skills()
        self.top_jobs()
        self.exports()
        print("\n✅ Done!")


if __name__ == "__main__":
    JobIntelligenceDashboard(CSV_FILE).run()
