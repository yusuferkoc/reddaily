#!/usr/bin/env python3
"""
Reddit RSS Fetcher
Reddit subreddit'lerinden RSS feed kullanarak günlük top post'ları ve kullanıcı yorumlarını çeker.
API key gerektirmez — Reddit'in public RSS endpoint'lerini kullanır.

Rate limiting stratejisi:
- İstekler arası 5 saniye base delay + 1-4 saniye random jitter
- 429 hatası alınırsa exponential backoff ile 3 kez retry
- Browser User-Agent ile bot engelleri aşılır
"""

import xml.etree.ElementTree as ET
import urllib.request
import urllib.error
import time
import json
import re
import html
import os
import random
from datetime import datetime, timezone
from typing import Optional


# Reddit RSS namespace
ATOM_NS = "http://www.w3.org/2005/Atom"
MEDIA_NS = "http://search.yahoo.com/mrss/"

# Retry ayarları
MAX_RETRIES = 3
BASE_BACKOFF = 10


def clean_html(raw_html: str) -> str:
    """HTML etiketlerini temizleyip düz metin döndürür."""
    text = html.unescape(raw_html)
    text = re.sub(r"<[^>]+>", "", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def extract_score_and_comments(content_html: str) -> tuple[int, int]:
    """RSS content alanından upvote ve yorum sayısını çıkarmaya çalışır."""
    score = 0
    comments = 0

    score_match = re.search(r"(\d+)\s*(?:point|upvote)", content_html, re.IGNORECASE)
    if score_match:
        score = int(score_match.group(1))

    comment_match = re.search(r"(\d+)\s*comment", content_html, re.IGNORECASE)
    if comment_match:
        comments = int(comment_match.group(1))

    return score, comments


def _make_request_with_retry(url: str, headers: dict, max_retries: int = MAX_RETRIES) -> str:
    """
    HTTP isteğini retry + exponential backoff ile yapar.
    """
    last_error = None
    
    for attempt in range(max_retries + 1):
        try:
            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, timeout=20) as response:
                data = response.read().decode("utf-8")
            
            if data.strip().startswith("<!DOCTYPE") or data.strip().startswith("<html"):
                if attempt < max_retries:
                    wait_time = BASE_BACKOFF * (2 ** attempt) + random.uniform(1, 5)
                    print(f"      ⏳ HTML yanıtı (RSS değil) — {wait_time:.0f}s bekleniyor (deneme {attempt + 1}/{max_retries})...")
                    time.sleep(wait_time)
                    continue
                raise ValueError("Reddit RSS yerine HTML döndürdü (muhtemelen rate limit)")
            
            return data
                
        except urllib.error.HTTPError as e:
            last_error = e
            if e.code == 429 and attempt < max_retries:
                wait_time = BASE_BACKOFF * (2 ** attempt) + random.uniform(1, 5)
                print(f"      ⏳ 429 rate limit — {wait_time:.0f}s bekleniyor (deneme {attempt + 1}/{max_retries})...")
                time.sleep(wait_time)
                continue
            raise
        except ValueError:
            raise
        except Exception as e:
            last_error = e
            if attempt < max_retries:
                wait_time = BASE_BACKOFF * (2 ** attempt)
                print(f"      ⏳ Hata — {wait_time:.0f}s sonra tekrar denenecek...")
                time.sleep(wait_time)
                continue
            raise


def fetch_post_comments_rss(post_url: str, headers: dict, max_comments: int = 3) -> list[dict]:
    """Post linkinden .rss kullanarak en popüler kullanıcı yorumlarını çeker."""
    if not post_url or not post_url.startswith("http"):
        return []
    
    comment_rss_url = post_url.rstrip("/") + "/.rss"
    try:
        xml_data = _make_request_with_retry(comment_rss_url, headers, max_retries=1)
        root = ET.fromstring(xml_data)
        entries = root.findall(f"{{{ATOM_NS}}}entry")
        
        comments = []
        for entry in entries[:max_comments + 1]:
            author_elem = entry.find(f"{{{ATOM_NS}}}author/{{{ATOM_NS}}}name")
            content_elem = entry.find(f"{{{ATOM_NS}}}content")
            
            author = author_elem.text if author_elem is not None else "Topluluk"
            content_html = content_elem.text if content_elem is not None else ""
            comment_text = clean_html(content_html)
            
            if comment_text and len(comment_text) > 15:
                if len(comment_text) > 250:
                    comment_text = comment_text[:250] + "…"
                comments.append({"author": author, "text": comment_text})
                if len(comments) >= max_comments:
                    break
        return comments
    except Exception:
        return []


def fetch_subreddit_rss(
    subreddit: str,
    time_filter: str = "day",
    limit: int = 10,
    request_delay: float = 5.0,
    fetch_comments: bool = True,
) -> list[dict]:
    """
    Bir subreddit'ten RSS feed ile top post'ları ve yorumlarını çeker.
    """
    url = (
        f"https://www.reddit.com/r/{subreddit}/top/.rss"
        f"?sort=top&t={time_filter}&limit={limit}"
    )

    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/128.0.0.0 Safari/537.36"
        ),
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.9",
        "Accept-Encoding": "identity",
    }

    jitter = random.uniform(1.0, 4.0)
    actual_delay = request_delay + jitter
    time.sleep(actual_delay)

    posts = []

    try:
        xml_data = _make_request_with_retry(url, headers)
        root = ET.fromstring(xml_data)

        entries = root.findall(f"{{{ATOM_NS}}}entry")

        for i, entry in enumerate(entries[:limit]):
            title_elem = entry.find(f"{{{ATOM_NS}}}title")
            link_elem = entry.find(f"{{{ATOM_NS}}}link")
            content_elem = entry.find(f"{{{ATOM_NS}}}content")
            updated_elem = entry.find(f"{{{ATOM_NS}}}updated")
            author_elem = entry.find(f"{{{ATOM_NS}}}author/{{{ATOM_NS}}}name")
            category_elem = entry.find(f"{{{ATOM_NS}}}category")

            title = title_elem.text if title_elem is not None else "Başlık yok"
            link = link_elem.get("href", "") if link_elem is not None else ""
            content_html = content_elem.text if content_elem is not None else ""
            updated = updated_elem.text if updated_elem is not None else ""
            author = author_elem.text if author_elem is not None else "Bilinmiyor"
            flair = (
                category_elem.get("label", "")
                if category_elem is not None
                else ""
            )

            score, comments_count = extract_score_and_comments(content_html or "")
            summary = clean_html(content_html or "")
            if len(summary) > 250:
                summary = summary[:250] + "…"

            # İlk 3 popüler post için topluluk yorumlarını da çek
            top_comments = []
            if fetch_comments and i < 3 and comments_count > 0:
                top_comments = fetch_post_comments_rss(link, headers, max_comments=3)

            posts.append(
                {
                    "rank": i + 1,
                    "title": title,
                    "url": link,
                    "score": score,
                    "comments": comments_count,
                    "author": author,
                    "flair": flair,
                    "summary": summary,
                    "top_comments": top_comments,
                    "updated": updated,
                    "subreddit": subreddit,
                }
            )

    except urllib.error.HTTPError as e:
        print(f"  ⚠️  HTTP Hatası r/{subreddit}: {e.code} {e.reason}")
    except urllib.error.URLError as e:
        print(f"  ⚠️  Bağlantı Hatası r/{subreddit}: {e.reason}")
    except ET.ParseError as e:
        print(f"  ⚠️  XML Parse Hatası r/{subreddit}: {e}")
    except Exception as e:
        print(f"  ⚠️  Beklenmeyen Hata r/{subreddit}: {e}")

    return posts


def fetch_all_subreddits(config: dict) -> dict[str, list[dict]]:
    """
    Config'deki tüm kategorilerden aday post'ları çeker, her kategori için en popüler
    ve etkileşimi en yüksek 5 postu seçer ve bu 5 postun topluluk yorumlarını çeker.
    """
    results = {}
    posts_per_sub = config.get("posts_per_subreddit", 3)
    posts_per_cat = config.get("posts_per_category", 5)
    delay = config.get("request_delay", 3)

    total_subs = sum(
        len(cat["subreddits"]) for cat in config["categories"]
    )
    fetched = 0

    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/128.0.0.0 Safari/537.36"
        ),
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    }

    for category in config["categories"]:
        cat_name = category["name"]
        cat_pool = []

        print(f"\n📂 {cat_name}")
        print(f"   {category.get('description', '')}")

        for sub_info in category["subreddits"]:
            sub_name = sub_info["name"]
            fetched += 1
            print(f"   [{fetched}/{total_subs}] r/{sub_name} aday postları taranıyor...")

            posts = fetch_subreddit_rss(
                subreddit=sub_name,
                time_filter="day",
                limit=posts_per_sub,
                request_delay=delay,
                fetch_comments=False,  # Önce adayları hızlıca topla
            )

            if posts:
                print(f"      ✅ {len(posts)} aday post bulundu")
                cat_pool.extend(posts)
            else:
                print(f"      ❌ Post bulunamadı")

        # Kategori genelinde en popüler postları sırala
        cat_pool.sort(key=lambda x: x.get("score", 0) + x.get("comments", 0), reverse=True)
        
        # Kategori için en iyi 5 postu seç
        top_cat_posts = cat_pool[:posts_per_cat]
        print(f"   🎯 Bu kategori için en popüler {len(top_cat_posts)} post seçildi.")

        # Seçilen bu 5 post için topluluk yorumlarını çek
        for idx, p in enumerate(top_cat_posts, 1):
            if p.get("comments", 0) > 0 and not p.get("top_comments"):
                print(f"      💬 [{idx}/{len(top_cat_posts)}] r/{p.get('subreddit')} - Topluluk yanıtları alınıyor...")
                p["top_comments"] = fetch_post_comments_rss(p.get("url", ""), headers, max_comments=3)
                time.sleep(1)

        results[cat_name] = top_cat_posts

    return results


def save_raw_data(results: dict, output_dir: str, date_str: str) -> str:
    """Ham veriyi JSON olarak kaydeder."""
    raw_dir = os.path.join(output_dir, "raw")
    os.makedirs(raw_dir, exist_ok=True)

    filepath = os.path.join(raw_dir, f"{date_str}.json")
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

    print(f"\n💾 Ham veri kaydedildi: {filepath}")
    return filepath
