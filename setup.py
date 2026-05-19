#!/usr/bin/env python3
"""
Corenio Product Type Setup
--------------------------
Dato un product type in inglese, restituisce:
  - Nome in italiano
  - Descrizione categoria in italiano
  - Categoria Google Shopping IT (con ID)
  - Categoria eBay IT (con ID)

Usa claude -p (piano Max) come backend AI.
"""

import subprocess
import sys
import os
import json
import re

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
GOOGLE_TAXONOMY = os.path.join(SCRIPT_DIR, "data", "google_taxonomy_it.txt")
EBAY_CATEGORIES = os.path.join(SCRIPT_DIR, "data", "ebay_categories_it.txt")
CACHE_FILE = os.path.join(SCRIPT_DIR, "data", "cache.json")


def load_cache():
    if os.path.exists(CACHE_FILE):
        with open(CACHE_FILE, "r") as f:
            return json.load(f)
    return {}


def save_cache(cache):
    with open(CACHE_FILE, "w") as f:
        json.dump(cache, f, indent=2, ensure_ascii=False)


def load_taxonomy(path):
    with open(path, "r") as f:
        return f.read()


def build_prompt(product_type, google_tax, ebay_cats):
    return f"""Sei un esperto di e-commerce e classificazione prodotti.

Ti viene dato un PRODUCT TYPE in inglese. Devi restituire SOLO un JSON valido (senza markdown, senza ```), con questi campi:

{{
  "product_type_en": "il product type originale in inglese",
  "product_type_it": "traduzione italiana del product type",
  "description_it": "descrizione della categoria in italiano, 2-3 frasi, utile per un e-commerce",
  "google_shopping_category_id": numero_id,
  "google_shopping_category": "percorso completo della categoria Google Shopping in italiano",
  "ebay_category_id": numero_id,
  "ebay_category": "percorso completo della categoria eBay in italiano"
}}

REGOLE:
1. La categoria Google Shopping DEVE essere scelta ESATTAMENTE dal file tassonomia fornito sotto (copia il percorso esatto)
2. La categoria eBay DEVE essere scelta dalla lista categorie eBay fornita sotto (copia il percorso esatto)
3. Scegli la categoria PIU' SPECIFICA possibile, non quella generica
4. La descrizione deve essere professionale, orientata alla vendita
5. Rispondi SOLO con il JSON, niente altro

--- PRODUCT TYPE ---
{product_type}

--- TASSONOMIA GOOGLE SHOPPING IT ---
{google_tax}

--- CATEGORIE EBAY IT ---
{ebay_cats}
"""


def call_claude(prompt):
    """Chiama claude -p con il prompt dato."""
    result = subprocess.run(
        ["claude", "-p", prompt, "--output-format", "json"],
        capture_output=True,
        text=True,
        timeout=120,
    )
    if result.returncode != 0:
        print(f"Errore claude: {result.stderr}", file=sys.stderr)
        sys.exit(1)

    # claude --output-format json wraps response in {"type":"result","result":"..."}
    try:
        wrapper = json.loads(result.stdout)
        raw = wrapper.get("result", result.stdout)
    except (json.JSONDecodeError, AttributeError):
        raw = result.stdout

    # Strip markdown fences if present
    raw = raw.strip()
    raw = re.sub(r"^```(?:json)?\s*", "", raw)
    raw = re.sub(r"\s*```$", "", raw)

    return json.loads(raw)


def display_result(data):
    print("\n" + "=" * 60)
    print(f"  Product Type (EN):  {data['product_type_en']}")
    print(f"  Product Type (IT):  {data['product_type_it']}")
    print("-" * 60)
    print(f"  Descrizione IT:")
    print(f"    {data['description_it']}")
    print("-" * 60)
    print(f"  Google Shopping:    [{data['google_shopping_category_id']}]")
    print(f"    {data['google_shopping_category']}")
    print("-" * 60)
    print(f"  eBay IT:            [{data['ebay_category_id']}]")
    print(f"    {data['ebay_category']}")
    print("=" * 60 + "\n")


def main():
    if len(sys.argv) < 2:
        print("Uso: python setup.py <product_type_in_inglese>")
        print('Esempio: python setup.py "Brake Pads"')
        sys.exit(1)

    product_type = " ".join(sys.argv[1:])

    # Check cache
    cache = load_cache()
    cache_key = product_type.lower().strip()
    if cache_key in cache:
        print(f"(da cache)")
        display_result(cache[cache_key])
        return cache[cache_key]

    # Load taxonomies
    print(f"Classifico: {product_type} ...")
    google_tax = load_taxonomy(GOOGLE_TAXONOMY)
    ebay_cats = load_taxonomy(EBAY_CATEGORIES)

    # Build prompt and call Claude
    prompt = build_prompt(product_type, google_tax, ebay_cats)
    data = call_claude(prompt)

    # Cache result
    cache[cache_key] = data
    save_cache(cache)

    # Display
    display_result(data)

    # Also output JSON to stdout for piping
    print(json.dumps(data, indent=2, ensure_ascii=False))
    return data


if __name__ == "__main__":
    main()
