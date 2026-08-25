#!/usr/bin/env python3
"""
Obsidian Export
Reddit günlük özetlerini Obsidian vault'a uygun formatta kaydeder.
- YAML frontmatter (Dataview uyumlu)
- Tag'ler ve linkler
- Obsidian uyumlu Markdown
"""

import os
from datetime import datetime, timezone, timedelta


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


def generate_obsidian_note(results: dict, date_str: str) -> str:
    """
    Obsidian vault'a uygun YAML frontmatter'lı Markdown oluşturur.
    Dataview plugin ile sorgulanabilir.
    """
    tr_tz = timezone(timedelta(hours=3))
    now = datetime.now(tr_tz)

    total_posts = sum(len(posts) for posts in results.values())
    active_cats = sum(1 for posts in results.values() if posts)

    # Tüm subreddit'leri topla
    all_subs = set()
    for posts in results.values():
        for p in posts:
            all_subs.add(p.get("subreddit", ""))

    # Tüm postları topla ve sırala
    all_posts = []
    for cat_name, posts in results.items():
        for post in posts:
            post["_category"] = cat_name
            all_posts.append(post)
    all_posts.sort(key=lambda x: x.get("score", 0) + x.get("comments", 0), reverse=True)

    # YAML Frontmatter
    tags_str = "\n".join(f"  - {s}" for s in sorted(all_subs) if s)
    lines = [
        "---",
        f"date: {date_str}",
        f"type: reddit-digest",
        f"total_posts: {total_posts}",
        f"active_categories: {active_cats}",
        f"created: {now.strftime('%Y-%m-%dT%H:%M:%S')}",
        "tags:",
        "  - reddit-digest",
        "  - daily-digest",
        "subreddits:",
        tags_str,
        "---",
        "",
        f"# 📰 Reddit Günlük Özet — {date_str}",
        "",
        f"> {active_cats} kategoride {total_posts} post tarandı  ",
        f"> Oluşturulma: {now.strftime('%H:%M')} TR saati",
        "",
        "---",
        "",
    ]

    # Top 5 Spotlight
    if all_posts:
        lines.append("## ⭐ Günün En Çok Konuşulanları")
        lines.append("")
        for i, post in enumerate(all_posts[:5], 1):
            trend = get_trend_emoji(post.get("score", 0), post.get("comments", 0))
            title = post.get("title", "")
            url = post.get("url", "")
            sub = post.get("subreddit", "")
            score = post.get("score", 0)
            comments = post.get("comments", 0)
            lines.append(
                f"{i}. {trend} [{title}]({url}) "
                f"— r/{sub} ({score}⬆ · {comments}💬)"
            )
        lines.append("")
        lines.append("---")
        lines.append("")

    # Kategori bazlı
    for cat_name, posts in results.items():
        lines.append(f"## {cat_name}")
        lines.append("")

        if not posts:
            lines.append("*Bu kategoride bugün öne çıkan post bulunamadı.*")
            lines.append("")
            continue

        subs = sorted(set(p.get("subreddit", "") for p in posts))
        lines.append(f"📍 Kaynak: {', '.join(f'r/{s}' for s in subs)}")
        lines.append("")

        for i, post in enumerate(posts[:5], 1):
            trend = get_trend_emoji(post.get("score", 0), post.get("comments", 0))
            title = post.get("title", "").replace("|", "∣")
            url = post.get("url", "")
            score = post.get("score", 0)
            comments = post.get("comments", 0)
            sub = post.get("subreddit", "")

            lines.append(
                f"- {trend} [{title}]({url}) "
                f"(r/{sub} · {score}⬆ · {comments}💬)"
            )

        lines.append("")
        lines.append("---")
        lines.append("")

    # Footer
    lines.append(
        f"*Bu not [[Reddit Günlük Özet Sistemi]] tarafından "
        f"otomatik oluşturulmuştur.*"
    )

    return "\n".join(lines)


def save_to_obsidian(content: str, vault_path: str, date_str: str) -> str:
    """
    Obsidian vault'a günlük özet notunu kaydeder.

    Args:
        content: Markdown içerik
        vault_path: Obsidian vault kök dizini
        date_str: YYYY-MM-DD

    Returns:
        Kaydedilen dosya yolu
    """
    # Reddit Digest alt klasörü
    digest_dir = os.path.join(vault_path, "Reddit Digest")
    os.makedirs(digest_dir, exist_ok=True)

    filepath = os.path.join(digest_dir, f"Reddit Özet {date_str}.md")

    with open(filepath, "w", encoding="utf-8") as f:
        f.write(content)

    print(f"📓 Obsidian notu kaydedildi: {filepath}")
    return filepath
