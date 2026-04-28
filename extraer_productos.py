import re, csv, json
import cloudscraper

scraper = cloudscraper.create_scraper(
    browser={"browser": "chrome", "platform": "darwin", "mobile": False}
)

BASE = "https://juegosdigitalesps4ps5.com"

xml = scraper.get(f"{BASE}/sitemap.xml", timeout=30).text
urls = sorted(set(re.findall(r"<loc>(https://juegosdigitalesps4ps5\.com/productos/[^<]+)</loc>", xml)))
urls = [u if u.endswith("/") else u + "/" for u in urls]

rows = []

def parse_variants(html):
    m = re.search(r"LS\.variants\s*=\s*(\[[\s\S]*?\]);", html)
    if not m:
        return []
    try:
        return json.loads(m.group(1))
    except Exception:
        return []

def parse_name(html, fallback):
    m = re.search(r'LS\.product\s*=\s*(\{[\s\S]*?\});', html)
    if m:
        try:
            obj = json.loads(m.group(1))
            if obj.get("name"):
                return obj["name"]
        except Exception:
            pass
    t = re.search(r"<title>(.*?)</title>", html, re.I|re.S)
    return re.sub(r"\s+", " ", t.group(1)).strip() if t else fallback

for url in urls:
    slug_m = re.search(r"/productos/([^/?#]+)/", url)
    slug = slug_m.group(1) if slug_m else url
    try:
        html = scraper.get(url, timeout=25).text
    except Exception:
        continue

    variants = parse_variants(html)
    if not variants:
        continue

    name = parse_name(html, slug)

    for v in variants:
        c = (v.get("option0") or "").upper().strip()
        if c not in {"PS4", "PS5"}:
            continue

        o1 = (v.get("option1") or "").upper()
        tipo = "Primaria" if "PRIMARIA" in o1 else ("Secundaria" if "SECUNDARIA" in o1 else None)
        if not tipo:
            continue

        precio = v.get("price_number")
        if precio is None:
            continue

        img = (v.get("image_url") or "").replace("\\/", "/")
        if img.startswith("//"):
            img = "https:" + img

        rows.append({
            "slug": slug,
            "producto": name,
            "consola": c,
            "tipo": tipo,
            "precio_cop": int(precio),
            "precio_tu_web_cop": int(precio) + 10000,
            "img": img,
            "url": url,
        })

seen = set()
out = []
for r in rows:
    k = (r["slug"], r["consola"], r["tipo"], r["precio_cop"])
    if k in seen:
        continue
    seen.add(k)
    out.append(r)

with open("productos_final.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(out[0].keys()) if out else ["slug"])
    w.writeheader()
    if out:
        w.writerows(out)

with open("productos_final.json", "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=2)

print(f"OK: {len(out)} variantes guardadas en productos_final.csv y productos_final.json")
