#!/usr/bin/env python3
"""
Reddit Daily Digest — Ana çalıştırma script'i
Config'i okur, tüm subreddit'lerden veri çeker, AI ile sentezler, 3 çıktı oluşturur:
1. Markdown rapor (digests/ klasörü)
2. Web dashboard (digests/web/ — tarayıcıda açılır)
3. Obsidian notu (vault'a düşer — opsiyonel)
"""

import os
import sys
import yaml
from datetime import datetime, timezone, timedelta

# Proje kök dizini
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, SCRIPT_DIR)

from reddit_fetcher import fetch_all_subreddits, save_raw_data
from digest_generator import generate_digest_markdown, save_digest
from web_dashboard import generate_dashboard_html, save_dashboard, get_all_digest_dates
from obsidian_export import generate_obsidian_note, save_to_obsidian
from ai_analyzer import analyze_with_ai


def load_config(config_path: str) -> dict:
    """YAML config dosyasını yükler."""
    with open(config_path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def main():
    print("=" * 60)
    print("📰 Reddit Günlük Özet & AI İçgörü Sistemi")
    print("=" * 60)

    tr_tz = timezone(timedelta(hours=3))
    now = datetime.now(tr_tz)
    date_str = now.strftime("%Y-%m-%d")
    print(f"📅 Tarih: {date_str}")
    print(f"⏰ Saat: {now.strftime('%H:%M:%S')} (TR)")

    config_path = os.path.join(SCRIPT_DIR, "config.yaml")
    if not os.path.exists(config_path):
        print(f"❌ Config dosyası bulunamadı: {config_path}")
        sys.exit(1)

    config = load_config(config_path)
    print(f"\n📋 {len(config['categories'])} kategori yüklenecek")

    total_subs = sum(len(cat["subreddits"]) for cat in config["categories"])
    print(f"🌐 {total_subs} subreddit taranacak")

    estimated_time = total_subs * (config.get("request_delay", 5) + 2.5)
    print(f"⏱️  Tahmini süre: ~{estimated_time:.0f} saniye")

    # Veri çek
    print("\n" + "-" * 60)
    print("📡 Reddit RSS Feed'lerinden veri çekiliyor...")
    print("-" * 60)

    results = fetch_all_subreddits(config)

    # Ham veriyi kaydet
    output_dir = os.path.join(SCRIPT_DIR, config.get("digest_output_dir", "digests"))
    save_raw_data(results, output_dir, date_str)

    # AI Analiz Katmanı
    print("\n" + "-" * 60)
    print("🧠 YZ ile Türkçe Çeviri, Özet ve İçgörüler Üretiliyor...")
    print("-" * 60)

    ai_analysis = analyze_with_ai(results, date_str)

    # Zenginleştirilmiş veriyi ve AI analizini kaydet
    save_raw_data(results, output_dir, date_str)
    if ai_analysis:
        ai_cache_file = os.path.join(output_dir, "raw", f"{date_str}_ai.json")
        try:
            with open(ai_cache_file, "w", encoding="utf-8") as f:
                json.dump(ai_analysis, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"⚠️ AI önbellek kaydı hatası: {e}")

    # 1️⃣ Markdown rapor
    print("\n" + "-" * 60)
    print("📝 Markdown raporu oluşturuluyor...")
    print("-" * 60)

    markdown = generate_digest_markdown(results, date_str, ai_analysis=ai_analysis)
    digest_path = save_digest(markdown, output_dir, date_str)

    # 2️⃣ Web dashboard
    if config.get("web_dashboard", True):
        print("\n" + "-" * 60)
        print("🌐 Web dashboard oluşturuluyor...")
        print("-" * 60)

        all_dates = get_all_digest_dates(output_dir)
        if date_str not in all_dates:
            all_dates.append(date_str)

        dashboard_html = generate_dashboard_html(results, date_str, all_dates, ai_analysis=ai_analysis)
        dashboard_path = save_dashboard(dashboard_html, output_dir, date_str)

    # 3️⃣ Obsidian export
    vault_path = config.get("obsidian_vault_path", "")
    if vault_path and os.path.exists(vault_path):
        print("\n" + "-" * 60)
        print("📓 Obsidian notu oluşturuluyor...")
        print("-" * 60)

        obsidian_md = generate_obsidian_note(results, date_str)
        obsidian_path = save_to_obsidian(obsidian_md, vault_path, date_str)
    elif vault_path:
        print(f"\n⚠️  Obsidian vault yolu bulunamadı: {vault_path}")
        print("   config.yaml'daki obsidian_vault_path ayarını kontrol edin.")
    else:
        print("\n📓 Obsidian export devre dışı (vault yolu ayarlanmamış)")

    # Özet istatistik
    total_posts = sum(len(posts) for posts in results.values())
    active_cats = sum(1 for posts in results.values() if posts)
    empty_cats = len(results) - active_cats

    print("\n" + "=" * 60)
    print("✅ Günlük özet ve AI analizi tamamlandı!")
    print("=" * 60)
    print(f"   📊 Toplam post: {total_posts}")
    print(f"   ✅ Aktif kategori: {active_cats}")
    if empty_cats:
        print(f"   ⚠️  Boş kategori: {empty_cats}")
    print(f"   📄 Markdown: {digest_path}")
    if config.get("web_dashboard", True):
        web_index = os.path.join(output_dir, "web", "index.html")
        print(f"   🌐 Dashboard: {web_index}")
    print()

    return digest_path


if __name__ == "__main__":
    main()
