#!/usr/bin/env python3
"""
Batch processing: classifica multipli product types da un file.
Ogni riga del file = un product type in inglese.

Uso: python batch.py product_types.txt [output.json]
"""

import sys
import json
import os
from setup import load_cache, save_cache, load_taxonomy, build_prompt, call_claude

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
GOOGLE_TAXONOMY = os.path.join(SCRIPT_DIR, "data", "google_taxonomy_it.txt")
EBAY_CATEGORIES = os.path.join(SCRIPT_DIR, "data", "ebay_categories_it.txt")


def main():
    if len(sys.argv) < 2:
        print("Uso: python batch.py <file_product_types.txt> [output.json]")
        sys.exit(1)

    input_file = sys.argv[1]
    output_file = sys.argv[2] if len(sys.argv) > 2 else "results.json"

    with open(input_file, "r") as f:
        product_types = [line.strip() for line in f if line.strip() and not line.startswith("#")]

    print(f"Trovati {len(product_types)} product types da classificare")

    cache = load_cache()
    google_tax = load_taxonomy(GOOGLE_TAXONOMY)
    ebay_cats = load_taxonomy(EBAY_CATEGORIES)

    results = []
    for i, pt in enumerate(product_types, 1):
        cache_key = pt.lower().strip()
        if cache_key in cache:
            print(f"[{i}/{len(product_types)}] {pt} (cache)")
            results.append(cache[cache_key])
            continue

        print(f"[{i}/{len(product_types)}] {pt} ...")
        try:
            prompt = build_prompt(pt, google_tax, ebay_cats)
            data = call_claude(prompt)
            cache[cache_key] = data
            save_cache(cache)
            results.append(data)
            print(f"  -> {data['product_type_it']} | Google: {data['google_shopping_category_id']} | eBay: {data['ebay_category_id']}")
        except Exception as e:
            print(f"  ERRORE: {e}")
            results.append({"product_type_en": pt, "error": str(e)})

    with open(output_file, "w") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)

    print(f"\nRisultati salvati in {output_file}")
    print(f"Classificati: {sum(1 for r in results if 'error' not in r)}/{len(results)}")


if __name__ == "__main__":
    main()
