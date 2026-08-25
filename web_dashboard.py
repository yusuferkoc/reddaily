#!/usr/bin/env python3
"""
Web Dashboard Generator — Birebir Sherwood Gazete Satırları (Emoji Yok + Genişletilmiş AI Özetli)
Özellikler:
- Sıfır emoji — tamamen temiz, tipografik ve editoryal tasarım
- Sol tarafta: 38px Serif Numaratör / Sıra (#01, #02, #03...) veya Kaynak Subreddit
- Ortada: Dev Manşet (Oswald / PP Right Slab) + Doğrudan Satır İçinde Büyük AI Soru & Çözüm Özeti
- Sağ tarafta: Kaynak Subreddit ve Topluluk Etkileşim Kutusu
- Tıklandığında: Detaylı topluluk yanıtları ve orijinal Reddit bağlantısı
"""

import os
import json
import glob
from collections import defaultdict
from typing import Dict, Any, Optional, List


def generate_single_site_html(all_days_data: Dict[str, Dict[str, Any]]) -> str:
    sorted_dates = sorted(all_days_data.keys(), reverse=True)
    if not sorted_dates:
        return "<html><body>Veri bulunamadı.</body></html>"

    embedded_data_json = json.dumps(all_days_data, ensure_ascii=False)

    html = f"""<!DOCTYPE html>
<html lang="tr">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Reddit Digest — Sherwood Editorial</title>
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Oswald:wght@600;700;800;900&family=Newsreader:ital,opsz,wght@0,6..72,400;0,6..72,500;0,6..72,600;0,6..72,700;1,6..72,400&family=Syne:wght@700;800;900&family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@500;600;700&display=swap');

        :root {{
            --bg: #F8F8F8;
            --surface: #FFFFFF;
            --black: #000000;
            --dark: #0A0A0A;
            --border: #000000;
            --border-subtle: #D9D9D9;
            --sherwood-blue: #5869FF;
            --sherwood-lime: #EBFF02;
            --sherwood-green-bg: #F0FDF4;
            --sherwood-green-text: #065F46;
            
            --font-slab: 'Oswald', -apple-system, sans-serif;
            --font-serif: 'Newsreader', Georgia, serif;
            --font-sans: 'Inter', -apple-system, sans-serif;
            --font-mono: 'JetBrains Mono', monospace;
        }}

        * {{ box-sizing: border-box; margin: 0; padding: 0; }}

        body {{
            background: var(--bg);
            color: var(--black);
            font-family: var(--font-sans);
            line-height: 1.5;
            -webkit-font-smoothing: antialiased;
        }}

        a {{ color: inherit; text-decoration: none; }}

        /* ── HEADER ── */
        header {{
            background: var(--bg);
            border-bottom: 2px solid var(--black);
            position: sticky;
            top: 0;
            z-index: 100;
        }}

        .header-inner {{
            max-width: 1200px;
            margin: 0 auto;
            padding: 16px 24px;
            display: flex;
            justify-content: space-between;
            align-items: center;
            flex-wrap: wrap;
            gap: 12px;
        }}

        .sherwood-brand {{
            display: flex;
            align-items: center;
            gap: 8px;
            font-family: 'Syne', sans-serif;
            font-size: 26px;
            font-weight: 900;
            letter-spacing: -1px;
            text-transform: uppercase;
            text-decoration: none;
            color: var(--black);
            cursor: pointer;
        }}

        .brand-badge {{
            background: var(--sherwood-lime);
            color: var(--black);
            padding: 2px 8px;
            border: 1px solid var(--black);
            font-size: 13px;
        }}

        .date-pills-row {{
            display: flex;
            gap: 6px;
            overflow-x: auto;
        }}

        .date-pill-btn {{
            font-family: var(--font-mono);
            font-size: 11.5px;
            font-weight: 700;
            padding: 5px 12px;
            border: 1px solid var(--black);
            background: #FFFFFF;
            color: var(--black);
            cursor: pointer;
            transition: all 0.15s;
            white-space: nowrap;
        }}

        .date-pill-btn:hover {{ background: var(--sherwood-lime); }}
        .date-pill-btn.active {{
            background: var(--black);
            color: var(--sherwood-lime);
        }}

        /* ── STATİK KATEGORİ FİLTRELERİ (KAYMA / SCROLL YOK) ── */
        .cat-filter-bar {{
            background: #FFFFFF;
            border-bottom: 1px solid var(--black);
            padding: 14px 24px;
        }}

        .cat-filter-inner {{
            max-width: 1200px;
            margin: 0 auto;
            display: flex;
            align-items: center;
            flex-wrap: wrap;
            gap: 8px;
        }}

        .filter-chip {{
            font-family: var(--font-mono);
            font-size: 11.5px;
            font-weight: 700;
            padding: 5px 12px;
            border: 1px solid var(--black);
            background: var(--bg);
            color: var(--black);
            cursor: pointer;
            text-transform: uppercase;
            transition: all 0.15s;
            border-radius: 4px;
        }}

        .filter-chip:hover {{ background: var(--sherwood-lime); }}
        .filter-chip.active {{
            background: var(--black);
            color: var(--sherwood-lime);
            border-color: var(--black);
        }}

        /* ── ANA DÜZEN ── */
        .main-wrap {{
            max-width: 1160px;
            margin: 36px auto 100px;
            padding: 0 24px;
            display: flex;
            flex-direction: column;
            gap: 36px;
        }}

        /* ── STRATEJİK ÇIKARIMLAR ── */
        .takeaways-box {{
            background: #FFFFFF;
            border: 2px solid var(--black);
            padding: 24px;
            display: flex;
            flex-direction: column;
            gap: 14px;
        }}

        .takeaways-title {{
            font-family: var(--font-slab);
            font-size: 24px;
            font-weight: 800;
            letter-spacing: -0.5px;
            text-transform: uppercase;
            border-bottom: 1px solid var(--black);
            padding-bottom: 6px;
        }}

        .takeaway-item-row {{
            display: flex;
            gap: 12px;
            align-items: flex-start;
            font-family: var(--font-serif);
            font-size: 18.5px;
            color: #1A1A1A;
            line-height: 1.5;
        }}

        .takeaway-bullet {{
            font-family: var(--font-mono);
            font-size: 12px;
            font-weight: 800;
            background: var(--black);
            color: var(--sherwood-lime);
            padding: 2px 6px;
            flex-shrink: 0;
            margin-top: 3px;
        }}

        /* ── BÖLÜM BAŞLIĞI ── */
        .section-header-row {{
            border-bottom: 2px solid var(--black);
            padding-bottom: 8px;
            display: flex;
            justify-content: space-between;
            align-items: flex-end;
        }}

        .section-title-text {{
            font-family: var(--font-serif);
            font-size: 26px;
            font-weight: 700;
            letter-spacing: -0.5px;
            color: var(--black);
        }}

        .section-count-tag {{
            font-family: var(--font-mono);
            font-size: 12px;
            font-weight: 700;
            text-transform: uppercase;
            color: var(--mid-gray);
        }}

        /* ── GENİŞLETİLMİŞ SHERWOOD POST SATIRLARI (AI ÖZETLİ) ── */
        .sherwood-post-rows-list {{
            display: flex;
            flex-direction: column;
            border-bottom: 2px solid var(--border);
        }}

        .sh-row-item {{
            border-top: 1px solid var(--border);
            padding: 28px 12px;
            display: grid;
            grid-template-columns: 80px 1fr 140px;
            align-items: flex-start;
            gap: 28px;
            background: var(--bg);
            transition: background 0.15s ease;
            position: relative;
        }}

        .sh-row-item:hover {{
            background: #FFFFFF;
        }}

        .sh-row-item:hover .sh-row-main-title {{
            color: var(--sherwood-blue);
        }}

        .sh-row-item:hover .sh-row-right-box {{
            background: var(--sherwood-blue);
            color: #FFFFFF;
            border-color: var(--sherwood-blue);
        }}

        /* 1. SOL KOLON: SIRA NUMARASI (#01, #02... 38px Serif) */
        .sh-row-left-num {{
            font-family: var(--font-serif);
            font-size: 40px;
            font-weight: 500;
            letter-spacing: -1.2px;
            line-height: 1;
            color: var(--black);
            padding-top: 4px;
        }}

        /* 2. ORTA KOLON: DEV MANŞET + DOĞRUDAN SATIR İÇİNDE BÜYÜK AI ÖZETİ */
        .sh-row-center-col {{
            display: flex;
            flex-direction: column;
            gap: 12px;
        }}

        .sh-row-main-title {{
            font-family: var(--font-slab);
            font-size: 44px;
            font-weight: 900;
            letter-spacing: -1.2px;
            line-height: 1.05;
            text-transform: uppercase;
            margin: 0;
            color: var(--black);
            transition: color 0.15s ease;
        }}

        .sh-row-orig-title {{
            font-size: 13.5px;
            color: var(--mid-gray);
            font-style: italic;
            margin-top: -6px;
        }}

        /* Doğrudan Satırda Gösterilen AI Özet Kutuları */
        .sh-inline-q-box {{
            background: #FFFFFF;
            border: 1px solid var(--black);
            border-left: 4px solid var(--black);
            padding: 12px 16px;
            font-size: 15px;
            line-height: 1.55;
            color: #1A1A1A;
        }}

        .sh-inline-s-box {{
            background: var(--sherwood-green-bg);
            border: 1px solid #10B981;
            border-left: 4px solid #10B981;
            padding: 12px 16px;
            font-size: 15px;
            line-height: 1.55;
            color: var(--sherwood-green-text);
        }}

        .sh-inline-tag {{
            font-family: var(--font-mono);
            font-size: 11px;
            font-weight: 800;
            text-transform: uppercase;
            letter-spacing: 0.6px;
            margin-bottom: 4px;
            display: block;
        }}

        .sh-inline-q-box .sh-inline-tag {{ color: var(--black); }}
        .sh-inline-s-box .sh-inline-tag {{ color: #047857; }}

        /* Topluluk Yanıtları Akordeonu */
        .sh-row-accordion summary {{
            font-family: var(--font-mono);
            font-size: 11.5px;
            font-weight: 700;
            color: var(--mid-gray);
            cursor: pointer;
            text-transform: uppercase;
            padding: 4px 0;
            user-select: none;
        }}

        .sh-row-accordion summary:hover {{ color: var(--black); }}

        .sh-row-accordion ul {{
            list-style: none;
            margin-top: 6px;
            display: flex;
            flex-direction: column;
            gap: 6px;
            padding-left: 10px;
            border-left: 2px solid var(--black);
        }}

        .sh-row-accordion li {{
            font-size: 13px;
            color: #333333;
            line-height: 1.45;
        }}

        /* 3. SAĞ KOLON: KAYNAK SUBREDDIT & BUTON */
        .sh-row-right-box {{
            width: 140px;
            border: 1.5px solid var(--black);
            border-radius: 10px;
            background: var(--sherwood-lime);
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            padding: 12px 8px;
            text-align: center;
            gap: 6px;
            flex-shrink: 0;
            transition: all 0.15s ease;
        }}

        .sh-row-sub-name {{
            font-family: var(--font-mono);
            font-size: 12.5px;
            font-weight: 800;
            text-transform: uppercase;
            letter-spacing: -0.3px;
        }}

        .sh-row-stat-text {{
            font-family: var(--font-mono);
            font-size: 11px;
            font-weight: 600;
            opacity: 0.9;
        }}

        .sh-btn-direct-link {{
            font-family: var(--font-mono);
            font-size: 10.5px;
            font-weight: 700;
            background: var(--black);
            color: #FFFFFF;
            padding: 3px 8px;
            text-transform: uppercase;
            text-decoration: none;
            margin-top: 4px;
            transition: all 0.15s;
        }}

        .sh-row-item:hover .sh-btn-direct-link {{
            background: var(--sherwood-lime);
            color: var(--black);
        }}

        @media (max-width: 850px) {{
            .sh-row-item {{
                grid-template-columns: 1fr;
                gap: 16px;
                padding: 24px 8px;
            }}
            .sh-row-left-num {{ font-size: 26px; }}
            .sh-row-main-title {{ font-size: 32px; letter-spacing: -0.8px; }}
            .sh-row-right-box {{ width: 100%; flex-direction: row; justify-content: space-between; padding: 10px 14px; }}
        }}

        /* ── FOOTER ── */
        footer {{
            background: var(--dark);
            color: #888888;
            padding: 36px 24px;
            border-top: 2px solid var(--black);
            text-align: center;
            font-family: var(--font-mono);
            font-size: 12px;
        }}
    </style>
</head>
<body>
    <header>
        <div class="header-inner">
            <a class="sherwood-brand" onclick="filterCategory('ALL')">
                REDDIT <span class="brand-badge">DIGEST</span>
            </a>
            
            <div class="date-pills-row" id="date-selector-container">
                <!-- JS ile doldurulur -->
            </div>
        </div>
    </header>

    <!-- Kategori Filtreleme Şeridi -->
    <div class="cat-filter-bar">
        <div class="cat-filter-inner" id="cat-filter-container">
            <!-- JS ile kategori butonları -->
        </div>
    </div>

    <main class="main-wrap">
        <!-- Günün Stratejik Aksiyon Maddeleri -->
        <section class="takeaways-box" id="takeaways-section">
            <!-- JS ile doldurulur -->
        </section>

        <!-- RECENT POST ROWS (Büyük Satırlar + AI Soru & Çözüm Özeti) -->
        <section>
            <div class="section-header-row">
                <h2 class="section-title-text" id="section-heading-text">Günün Öne Çıkan Tartışmaları & Analizleri</h2>
                <span class="section-count-tag" id="section-count-tag">50 POST</span>
            </div>

            <div class="sherwood-post-rows-list" id="post-rows-container">
                <!-- Geniş Satırlar JS ile buraya basılır -->
            </div>
        </section>
    </main>

    <footer>
        Sherwood News Editorial Design System · Reddit Daily Digest & Analysis
    </footer>

    <script>
        const ALL_DAYS = {embedded_data_json};
        const AVAILABLE_DATES = {json.dumps(sorted_dates)};
        let CURRENT_DATE = "{sorted_dates[0]}";
        let SELECTED_CATEGORY = "ALL";

        function cleanEmoji(text) {{
            if (!text) return '';
            // Regex to remove all emojis
            return text.replace(/([\\u2700-\\u27BF]|[\uE000-\\uF8FF]|\\uD83C[\\uDC00-\\uDFFF]|\\uD83D[\\uDC00-\\uDFFF]|[\u2011-\\u26FF]|\\uD83E[\\uDD10-\\uDDFF])/g, '').trim();
        }}

        function renderDateSelector() {{
            document.getElementById('date-selector-container').innerHTML = AVAILABLE_DATES.map(d => `
                <button class="date-pill-btn ${{d === CURRENT_DATE ? 'active' : ''}}" onclick="selectDate('${{d}}')">
                    ${{d}}
                </button>
            `).join('');
        }}

        function selectDate(dateStr) {{
            CURRENT_DATE = dateStr;
            SELECTED_CATEGORY = "ALL";
            renderDateSelector();
            renderCategoryFilters();
            renderDayRows();
            window.scrollTo({{ top: 0, behavior: 'smooth' }});
        }}

        function filterCategory(catName) {{
            SELECTED_CATEGORY = catName;
            renderCategoryFilters();
            renderDayRows();
        }}

        function renderCategoryFilters() {{
            const dayData = ALL_DAYS[CURRENT_DATE] || {{}};
            const results = dayData.results || {{}};
            const catNames = Object.keys(results).filter(c => results[c].length > 0);

            const allBtn = `
                <button class="filter-chip ${{SELECTED_CATEGORY === 'ALL' ? 'active' : ''}}" onclick="filterCategory('ALL')">
                    TÜMÜ (${{Object.values(results).reduce((acc, p) => acc + p.length, 0)}})
                </button>
            `;

            const catBtns = catNames.map(c => `
                <button class="filter-chip ${{SELECTED_CATEGORY === c ? 'active' : ''}}" onclick="filterCategory('${{c}}')">
                    ${{cleanEmoji(c)}} (${{results[c].length}})
                </button>
            `).join('');

            document.getElementById('cat-filter-container').innerHTML = allBtn + catBtns;
        }}

        function renderDayRows() {{
            const dayData = ALL_DAYS[CURRENT_DATE];
            if (!dayData) return;

            const results = dayData.results || {{}};
            const aiAnalysis = dayData.ai_analysis || {{}};
            const takeaways = aiAnalysis.actionable_takeaways || [];

            // 1. Takeaways
            const takeawaysSection = document.getElementById('takeaways-section');
            if (takeaways.length > 0) {{
                takeawaysSection.innerHTML = `
                    <div class="takeaways-title">Günün Stratejik Aksiyon Maddeleri (${{takeaways.length}})</div>
                    <div style="display:flex;flex-direction:column;gap:10px;">
                        ${{takeaways.map((t, idx) => `
                            <div class="takeaway-item-row">
                                <span class="takeaway-bullet">${{String(idx + 1).padStart(2, '0')}}</span>
                                <div>${{cleanEmoji(t)}}</div>
                            </div>
                        `).join('')}}
                    </div>
                `;
                takeawaysSection.style.display = 'flex';
            }} else {{
                takeawaysSection.style.display = 'none';
            }}

            // 2. Post Rows Listesi
            let postsToDisplay = [];
            for (const [catName, posts] of Object.entries(results)) {{
                if (SELECTED_CATEGORY !== 'ALL' && SELECTED_CATEGORY !== catName) continue;
                for (const p of posts) {{
                    p._category = catName;
                    postsToDisplay.push(p);
                }}
            }}

            // Sırala
            postsToDisplay.sort((a, b) => ((b.score || 0) + (b.comments || 0) + ((b.top_comments || []).length * 10)) - ((a.score || 0) + (a.comments || 0) + ((a.top_comments || []).length * 10)));

            document.getElementById('section-count-tag').textContent = `${{postsToDisplay.length}} POST`;
            document.getElementById('section-heading-text').textContent = SELECTED_CATEGORY === 'ALL' ? 'Günün Öne Çıkan Tartışmaları & Analizleri' : cleanEmoji(SELECTED_CATEGORY);

            const rowsHtml = postsToDisplay.map((p, idx) => {{
                const title = cleanEmoji(p.tr_title || p.title || '');
                const subName = p.subreddit || '';
                const cmts = p.top_comments ? p.top_comments.length : (p.comments || 0);
                const score = p.score || 0;
                const question = cleanEmoji(p.question_or_topic || p.tr_summary || p.summary || '');
                const solution = cleanEmoji(p.solution_and_community_analysis || p.overall_evaluation || '');
                const comments = p.top_comments || [];

                const cmtsDropdownHtml = comments.length > 0 ? `
                    <details class="sh-row-accordion">
                        <summary>Öne Çıkan Topluluk Cevapları (${{comments.length}})</summary>
                        <ul>
                            ${{comments.map(c => `<li><b>u/${{c.author || ''}}:</b> ${{c.text || ''}}</li>`).join('')}}
                        </ul>
                    </details>
                ` : '';

                return `
                <article class="sh-row-item">
                    <!-- Sol Kolon: Sıra Numarası (40px Serif) -->
                    <div class="sh-row-left-num">${{String(idx + 1).padStart(2, '0')}}</div>

                    <!-- Orta Kolon: Dev Başlık + Doğrudan Satır İçi AI Soru & Çözüm Özeti -->
                    <div class="sh-row-center-col">
                        <h2 class="sh-row-main-title">
                            <a href="${{p.url || '#'}}" target="_blank" rel="noopener">${{title}}</a>
                        </h2>

                        ${{p.tr_title && p.title && p.tr_title !== p.title ? `
                        <div class="sh-row-orig-title">${{p.title}}</div>
                        ` : ''}}

                        <!-- Doğrudan Satır İçi Soru & Problem Kutusu -->
                        <div class="sh-inline-q-box">
                            <span class="sh-inline-tag">Tartışılan Soru & Problem</span>
                            ${{question}}
                        </div>

                        <!-- Doğrudan Satır İçi Topluluk Çözüm & Cevap Kutusu -->
                        ${{solution ? `
                        <div class="sh-inline-s-box">
                            <span class="sh-inline-tag">Topluluğun Çözüm & Cevap Analizi</span>
                            ${{solution}}
                        </div>` : ''}}

                        ${{cmtsDropdownHtml}}
                    </div>

                    <!-- Sağ Kolon: Kaynak Subreddit Kutusu & Doğrudan Link -->
                    <div class="sh-row-right-box">
                        <span class="sh-row-sub-name">r/${{subName}}</span>
                        <span class="sh-row-stat-text">${{cmts}} Yanıt</span>
                        <a href="${{p.url || '#'}}" target="_blank" rel="noopener" class="sh-btn-direct-link">Reddit ↗</a>
                    </div>
                </article>`;
            }}).join('');

            document.getElementById('post-rows-container').innerHTML = rowsHtml || `
                <div style="padding:40px;text-align:center;font-family:var(--font-mono);font-size:13px;color:var(--mid-gray);">
                    Bu kategoride gösterilecek post bulunamadı.
                </div>
            `;
        }}

        // İlk Yükleme
        renderDateSelector();
        renderCategoryFilters();
        renderDayRows();
    </script>
</body>
</html>"""
    return html


def save_single_portal(output_dir: str) -> str:
    raw_dir = os.path.join(output_dir, "raw")
    web_dir = os.path.join(output_dir, "web")
    os.makedirs(web_dir, exist_ok=True)

    all_days_data = {}

    for raw_file in sorted(glob.glob(os.path.join(raw_dir, "*.json")), reverse=True):
        basename = os.path.basename(raw_file)
        if basename.endswith("_ai.json"):
            continue

        date_str = basename.replace(".json", "")
        with open(raw_file, "r", encoding="utf-8") as f:
            try:
                results = json.load(f)
            except Exception:
                continue

        ai_file = os.path.join(raw_dir, f"{date_str}_ai.json")
        ai_data = None
        if os.path.exists(ai_file):
            try:
                with open(ai_file, "r", encoding="utf-8") as f:
                    ai_data = json.load(f)
            except Exception:
                pass

        all_days_data[date_str] = {
            "date": date_str,
            "results": results,
            "ai_analysis": ai_data or {},
        }

    html = generate_single_site_html(all_days_data)
    index_path = os.path.join(web_dir, "index.html")
    with open(index_path, "w", encoding="utf-8") as f:
        f.write(html)

    print(f"🌐 Emoji-free & AI-özetli genişletilmiş Sherwood portalı güncellendi: {index_path}")
    return index_path


def generate_dashboard_html(results: dict, date_str: str, all_dates: Optional[List[str]] = None, ai_analysis: Optional[Dict[str, Any]] = None) -> str:
    raw_dir = "/Users/yusuf/Desktop/feee/reddit_daily_digest/digests/raw"
    if ai_analysis:
        ai_cache_file = os.path.join(raw_dir, f"{date_str}_ai.json")
        try:
            with open(ai_cache_file, "w", encoding="utf-8") as f:
                json.dump(ai_analysis, f, ensure_ascii=False, indent=2)
        except Exception:
            pass

    save_single_portal("/Users/yusuf/Desktop/feee/reddit_daily_digest/digests")
    
    with open("/Users/yusuf/Desktop/feee/reddit_daily_digest/digests/web/index.html", "r", encoding="utf-8") as f:
        return f.read()


def save_dashboard(html: str, output_dir: str, date_str: str) -> str:
    return save_single_portal(output_dir)
