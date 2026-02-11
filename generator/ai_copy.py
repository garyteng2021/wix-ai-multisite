import json
import os
import time
from pathlib import Path
import requests

ROOT = Path(__file__).resolve().parent
CACHE_PATH = ROOT / "sites_generated.json"

def load_cache():
    if CACHE_PATH.exists():
        return json.loads(CACHE_PATH.read_text(encoding="utf-8"))
    return {}

def save_cache(data):
    CACHE_PATH.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")

def call_lmstudio(prompt):
    base_url = os.getenv("LMSTUDIO_BASE_URL", "http://127.0.0.1:1234/v1")
    model = os.getenv("LMSTUDIO_MODEL", "mistral-7b-instruct")

    payload = {
        "model": model,
        "temperature": float(os.getenv("AI_TEMPERATURE", "0.9")),
        "messages": [
            {"role": "system", "content": "You write realistic, compliant business website copy. Avoid exaggerated claims."},
            {"role": "user", "content": prompt}
        ]
    }

    r = requests.post(f"{base_url}/chat/completions", json=payload, timeout=120)
    r.raise_for_status()
    return r.json()["choices"][0]["message"]["content"]

def generate_for_site(site):
    cache = load_cache()
    slug = site["slug"]

    if slug in cache:
        return cache[slug]

    prompt = f"""
Generate UNIQUE website copy in JSON format.

Business name: {site['business_name']}
Industry: {site.get('industry', 'general services')}
Country: {site.get('country', '')}
Tone: {site.get('tone', 'professional and friendly')}
Services: {site.get('services', [])}

Return JSON with:
hero_title, hero_subtitle,
about_paragraphs (array),
service_cards (array of title+desc),
faq (array of q+a),
seo_title, seo_description,
contact_blurb
"""

    for _ in range(3):
        try:
            raw = call_lmstudio(prompt)
            data = json.loads(raw)
            cache[slug] = data
            save_cache(cache)
            return data
        except Exception:
            time.sleep(2)

    raise RuntimeError(f"AI generation failed for {slug}")
