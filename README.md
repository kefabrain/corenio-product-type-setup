# Corenio Product Type Setup

Classificatore automatico di product type per e-commerce multi-canale.

Dato un **product type in inglese**, restituisce:
- Nome in italiano
- Descrizione categoria in italiano
- Categoria Google Shopping IT (con ID dalla tassonomia ufficiale)
- Categoria eBay IT (con ID)

## Requisiti

- Python 3.8+
- [Claude Code CLI](https://claude.ai/claude-code) con piano Max

## Uso singolo

```bash
python setup.py "Brake Pads"
```

## Uso batch

Crea un file con un product type per riga:

```
Brake Pads
Oil Filters
Spark Plugs
Headlights
```

Poi lancia:

```bash
python batch.py product_types.txt output.json
```

## Cache

I risultati vengono salvati in `data/cache.json` per evitare chiamate duplicate.

## Struttura

```
data/
  google_taxonomy_it.txt   # 5.596 categorie Google Shopping IT
  ebay_categories_it.txt   # Categorie principali eBay IT
  cache.json               # Cache risultati (generato automaticamente)
setup.py                   # CLI singolo product type
batch.py                   # Batch da file
```
