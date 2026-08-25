#!/usr/bin/env python3
"""
Digest Generator
Çekilen ve YZ ile zenginleştirilen Reddit verilerini Markdown raporuna dönüştürür.
"""

import os
from datetime import datetime, timezone, timedelta
from typing import Dict, Any, Optional


def get_trend_emoji(score: int, comments: int) -> str:
    """Popülerlik seviyesine göre trend emoji'si döndürür."""
    total = score + comments
    if total >= 1000:
        return "🔥🔥🔥"
    elif total >= 500:
        return "🔥🔥"
    elif total >= 100:
        return "🔥"
    elif total >= 50:
        return "📈"
    else:
        return "💬"


def generate_digest_markdown(
    results: dict,
    date_str: str,
    max_posts_per_category: int = 5,
    ai_analysis: Optional[Dict[str, Any]] = None,
) -> str:
    """
    Çekilen verileri Markdown formatında rapora dönüştürür.
    """
    tr_tz = timezone(timedelta(hours=3))
    now = datetime.now(tr_tz)

    lines = []
    lines.append(f"# 📰 Reddit Günlük Özet & AI İçgörüler — {date_str}")
    lines.append("")
    lines.append(f"> Oluşturulma: {now.strftime('%d %B %Y, %H:%M')} (TR saati)  ")

    total_posts = sum(len(posts) for posts in results.values())
    active_cats = sum(1 for posts in results.values() if posts)
    lines.append(f"> {active_cats} kategoride toplam {total_posts} post tarandı")
    lines.append("")
    lines.append("---")
    lines.append("")

    # AI Aksiyon Maddeleri (Varsa)
    if ai_analysis and ai_analysis.get("actionable_takeaways"):
        lines.append("## 📌 Günün Aksiyon Maddeleri & Önemli Çıkarımları")
        lines.append("")
        for takeaway in ai_analysis["actionable_takeaways"]:
            lines.append(f"- 💡 {takeaway}")
        lines.append("")
        lines.append("---")
        lines.append("")

    # Günün En Çok Konuşulanları
    all_posts = []
    for cat_name, posts in results.items():
        for post in posts:
            post["_category"] = cat_name
            all_posts.append(post)

    all_posts.sort(key=lambda x: x.get("score", 0) + x.get("comments", 0), reverse=True)
    top_5 = all_posts[:5]

    if top_5:
        lines.append("## ⭐ Günün En Popüler Tartışmaları")
        lines.append("")
        for i, post in enumerate(top_5, 1):
            trend = get_trend_emoji(post.get("score", 0), post.get("comments", 0))
            title = post.get("tr_title") or post.get("title")
            orig_title = post.get("title")
            title_display = f"**[{title}]({post.get('url')})**"
            if post.get("tr_title") and post.get("tr_title") != orig_title:
                title_display += f" _({orig_title})_"

            lines.append(
                f"{i}. {trend} {title_display} "
                f"— r/{post.get('subreddit')} "
                f"({post.get('score')}⬆ · {post.get('comments')}💬)"
            )
        lines.append("")
        lines.append("---")
        lines.append("")

    # Kategori Bazlı Detaylar & AI Insights
    category_insights = ai_analysis.get("category_insights", {}) if ai_analysis else {}
    cross_trends = ai_analysis.get("cross_subreddit_trends", {}) if ai_analysis else {}

    for cat_name, posts in results.items():
        lines.append(f"## {cat_name}")
        lines.append("")

        if category_insights.get(cat_name):
            lines.append(f"> 📌 **Günün Genel Tartışma Özeti:** {category_insights[cat_name]}")
            lines.append(">")
        if cross_trends.get(cat_name):
            lines.append(f"> 🔄 **İlişkili & Benzer Subredditlerdeki Yansımalar:** {cross_trends[cat_name]}")
            lines.append("")

        if not posts:
            lines.append("_Bu kategoride bugün öne çıkan post bulunamadı._")
            lines.append("")
            lines.append("---")
            lines.append("")
            continue

        subs_seen = sorted(set(p.get("subreddit", "") for p in posts))
        lines.append(f"📍 Kaynak: {', '.join(f'r/{s}' for s in subs_seen)}")
        lines.append("")

        for i, post in enumerate(posts[:max_posts_per_category], 1):
            trend = get_trend_emoji(post.get("score", 0), post.get("comments", 0))
            title = (post.get("tr_title") or post.get("title", "")).replace("|", "∣")
            question_topic = post.get("question_or_topic") or post.get("tr_summary") or post.get("summary", "")
            solution_analysis = post.get("solution_and_community_analysis") or post.get("overall_evaluation", "")

            lines.append(f"### {i}. {trend} [{title}]({post.get('url')})")
            lines.append(f"- **Subreddit:** `r/{post.get('subreddit')}` | **Yazar:** `u/{post.get('author', '?').replace('/u/', '')}` | [Reddit Postuna Git ↗]({post.get('url')})")
            if question_topic:
                lines.append(f"- ❓ **Öne Çıkan Soru / Konu:** {question_topic}")
            if solution_analysis:
                lines.append(f"- 💡 **Topluluğun Muhtemel Çözüm & Cevap Analizi:** {solution_analysis}")
            lines.append("")

        lines.append("---")
        lines.append("")

    # İstatistikler
    lines.append("## 📊 İstatistikler")
    lines.append("")
    lines.append("| Kategori | Post Sayısı | En Yüksek Skor |")
    lines.append("|---|---|---|")

    for cat_name, posts in results.items():
        count = len(posts)
        max_score = max((p.get("score", 0) for p in posts), default=0)
        lines.append(f"| {cat_name} | {count} | {max_score}⬆ |")

    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("_Bu rapor [Reddit Daily Digest](file:///Users/yusuf/Desktop/feee/reddit_daily_digest/) AI sentez sistemi tarafından oluşturulmuştur._")

    return "\n".join(lines)


def save_digest(content: str, output_dir: str, date_str: str) -> str:
    """Digest raporunu dosyaya kaydeder."""
    os.makedirs(output_dir, exist_ok=True)
    filepath = os.path.join(output_dir, f"{date_str}.md")

    with open(filepath, "w", encoding="utf-8") as f:
        f.write(content)

    print(f"\n📝 Günlük özet kaydedildi: {filepath}")
    return filepath
