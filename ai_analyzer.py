#!/usr/bin/env python3
"""
AI Analyzer & Synthesizer Module — Zenginleştirilmiş Editoryal Şablon
Kullanıcının ilgi alanlarına göre:
1. O subredditte/kategoride o günkü konuların genel yorumu (daily_overview)
2. En çok öne çıkan postlar, sorulan sorular (question_or_topic)
3. Topluluğun ürettiği muhtemel çözüm ve cevapların analizi (solution_and_community_analysis)
4. Kullanıcının ilgi alanlarına benzer alt subredditlerde konuşulan paralel konular (cross_subreddit_trends)
5. Günün uygulanabilir aksiyon çıkarımları (actionable_takeaways)
üretir.
"""

import os
import json
from typing import Dict, List, Any
from pydantic import BaseModel, Field

# Gemini SDK (google-genai)
try:
    from google import genai
    from google.genai import types
    GENAI_AVAILABLE = True
except ImportError:
    GENAI_AVAILABLE = False


class CategoryAnalysis(BaseModel):
    category_name: str = Field(description="Kategori adı")
    daily_overview: str = Field(
        description="O gün o ilgi alanında/subredditte konuşulan konuların, öne çıkan tartışma dinamiklerinin 2-3 cümlelik kapsamlı genel yorumu"
    )
    cross_subreddit_trends: str = Field(
        description="Bu konuya benzer veya ilişkili alt topluluklarda (adjacent subreddits) konuşulan paralel eğilimler ve ortak trendler"
    )


class ItemAnalysis(BaseModel):
    item_id: str = Field(description="Post ID (örneğin ClaudeAI_0)")
    tr_title: str = Field(description="Post başlığının akıcı, ilgi çekici Türkçe çevirisi")
    question_or_topic: str = Field(
        description="Göndericinin ortaya attığı ana soru, karşılaştığı teknik/iş problemi veya paylaştığı kritik konu"
    )
    solution_and_community_analysis: str = Field(
        description="Topluluktan gelen en popüler yanıtlarda sunulan muhtemel çözümlerin, verilen tavsiyelerin, alternatif yaklaşımların ve eleştirilerin detaylı analizi"
    )


class AIAnalysisResult(BaseModel):
    categories_analysis: List[CategoryAnalysis] = Field(description="Kategori bazlı genel yorumlar ve benzer sub trendleri")
    actionable_takeaways: List[str] = Field(description="Okuyucunun kendi projelerinde uygulayabileceği 3-5 adet net aksiyon maddesi")
    posts_analysis: List[ItemAnalysis] = Field(description="Post bazlı soru, çözüm ve topluluk cevap analizleri")


def get_gemini_client():
    """GEMINI_API_KEY (env, .env veya config.yaml'dan) varsa client döndürür."""
    if not GENAI_AVAILABLE:
        return None
    
    api_key = os.environ.get("GEMINI_API_KEY")
    
    if not api_key:
        script_dir = os.path.dirname(os.path.abspath(__file__))
        env_file = os.path.join(script_dir, ".env")
        if os.path.exists(env_file):
            with open(env_file, "r", encoding="utf-8") as f:
                for line in f:
                    if line.startswith("GEMINI_API_KEY="):
                        api_key = line.split("=", 1)[1].strip().strip('"').strip("'")
                        break
                        
    if not api_key:
        config_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), "config.yaml")
        if os.path.exists(config_file):
            try:
                import yaml
                with open(config_file, "r", encoding="utf-8") as f:
                    cfg = yaml.safe_load(f)
                    api_key = cfg.get("gemini_api_key")
            except Exception:
                pass

    if not api_key:
        return None

    try:
        return genai.Client(api_key=api_key)
    except Exception as e:
        print(f"⚠️ Gemini client başlatılamadı: {e}")
        return None


def analyze_with_ai(results: Dict[str, List[Dict[str, Any]]], date_str: str) -> Dict[str, Any]:
    """
    Çekilen Reddit verisini ve topluluk yanıtlarını zengin şablonla analiz eder.
    """
    client = get_gemini_client()
    
    analysis = {
        "category_insights": {},
        "cross_subreddit_trends": {},
        "actionable_takeaways": [],
        "enriched_results": results
    }

    if not client:
        print("ℹ️ GEMINI_API_KEY bulunamadı. Yerel modda çalışılıyor.")
        for cat_name, posts in results.items():
            for post in posts:
                post["tr_title"] = post.get("title", "")
                post["question_or_topic"] = post.get("summary", "")
                post["solution_and_community_analysis"] = ""
        return analysis

    print("🤖 Gemini AI ile soru, çözüm ve ilişkili topluluk analizleri üretiliyor...")

    compact_data_for_prompt = {}
    for cat_name, posts in results.items():
        compact_data_for_prompt[cat_name] = [
            {
                "id": f"{post.get('subreddit')}_{i}",
                "subreddit": post.get("subreddit"),
                "title": post.get("title"),
                "summary": post.get("summary", "")[:200],
                "top_comments": [
                    f"{c.get('author')}: {c.get('text')}"
                    for c in post.get("top_comments", [])[:4]
                ]
            }
            for i, post in enumerate(posts[:5])
        ]

    prompt = f"""
Sen girişimcilik, yapay zeka araçları (Claude, Cursor, AI agents), vibe-coding, micro-SaaS, e-ticaret (Shopify, TikTok Shop) ve teknoloji alanında uzman kıdemli bir analistsin.
Aşağıda {date_str} tarihli Reddit ilgi alanlarından çekilen tartışmalar ve TOPLULUK YORUMLARI yer alıyor.

KULLANICININ İSTEDİĞİ ANALİZ ŞABLONU:
1. Her Kategori İçin:
   - `daily_overview`: O subredditte/alanda o günkü konuların derinlemesine genel yorumu (Neler konuşuldu, ana tartışma ekseni neydi?).
   - `cross_subreddit_trends`: Kullanıcının ilgi alanlarına benzer alt subredditlerde konuşulan paralel eğilimler (Örn: ClaudeAI'daki bir sorunun Cursor/ChatGPT veya webdev topluluklarında nasıl yankılandığı).
2. Her Post İçin:
   - `tr_title`: Doğal ve akıcı Türkçe başlık.
   - `question_or_topic`: Gönderide öne çıkan ana soru, ortaya konan problem veya paylaşılan temel konu.
   - `solution_and_community_analysis`: O soruya/konuya topluluk tarafından verilen muhtemel çözüm önerileri, paylaşılan ipuçları, eleştiriler ve konsensüs analizi.
3. Genel Rapor İçin:
   - `actionable_takeaways`: Okuyucunun kendi projelerinde uygulayabileceği 3-5 adet net aksiyon tavsiyesi.

Veri:
{json.dumps(compact_data_for_prompt, ensure_ascii=False, indent=2)}
"""

    models_to_try = ['gemini-2.5-flash', 'gemini-3.6-flash', 'gemini-2.5-pro']
    last_error = None
    parsed_response = None

    for model_name in models_to_try:
        try:
            print(f"🤖 {model_name} ile AI analizi çalıştırılıyor...")
            response = client.models.generate_content(
                model=model_name,
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    response_schema=AIAnalysisResult,
                    temperature=0.2
                )
            )
            parsed_response = json.loads(response.text)
            break
        except Exception as e:
            last_error = e
            print(f"⚠️ {model_name} çağrısında hata: {e}. Diğer model deneniyor...")
            import time
            time.sleep(2)

    if not parsed_response:
        print(f"⚠️ AI Analizi tamamlanamadı: {last_error}")
        for cat_name, posts in results.items():
            for post in posts:
                post["tr_title"] = post.get("title", "")
                post["question_or_topic"] = post.get("summary", "")
                post["solution_and_community_analysis"] = ""
                post["overall_evaluation"] = ""
        return analysis

    try:
        # Category Insights & Cross Trends
        cat_insights_dict = {}
        cross_trends_dict = {}
        for ci in parsed_response.get("categories_analysis", []):
            if isinstance(ci, dict) and "category_name" in ci:
                cat_name = ci["category_name"]
                cat_insights_dict[cat_name] = ci.get("daily_overview", "")
                cross_trends_dict[cat_name] = ci.get("cross_subreddit_trends", "")
                
        analysis["category_insights"] = cat_insights_dict
        analysis["cross_subreddit_trends"] = cross_trends_dict
        analysis["actionable_takeaways"] = parsed_response.get("actionable_takeaways", [])
        
        # Posts Analysis
        posts_map = {}
        for pa in parsed_response.get("posts_analysis", []):
            if isinstance(pa, dict) and "item_id" in pa:
                posts_map[pa["item_id"]] = pa
        
        for cat_name, posts in results.items():
            for i, post in enumerate(posts[:5]):
                item_id = f"{post.get('subreddit')}_{i}"
                if item_id in posts_map:
                    p_info = posts_map[item_id]
                    post["tr_title"] = p_info.get("tr_title", post.get("title"))
                    post["question_or_topic"] = p_info.get("question_or_topic", post.get("summary"))
                    post["solution_and_community_analysis"] = p_info.get("solution_and_community_analysis", "")
                    post["overall_evaluation"] = p_info.get("solution_and_community_analysis", "")
                else:
                    post["tr_title"] = post.get("title")
                    post["question_or_topic"] = post.get("summary")
                    post["solution_and_community_analysis"] = ""
                    post["overall_evaluation"] = ""
                    
        print("✅ Kapsamlı Soru-Çözüm ve Benzer Subreddit Analizleri başarıyla üretildi!")
        
    except Exception as e:
        print(f"⚠️ Yanıt işleme sırasında hata: {e}")

    return analysis
