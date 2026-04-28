#!/usr/bin/env python3
import argparse
import json
from pathlib import Path


def load_json(path: Path):
    with path.open("r", encoding="utf-8") as f:
        data = json.load(f)
    if not isinstance(data, list):
        raise ValueError("El JSON de entrada debe ser una lista de productos.")
    return data


def normalize_items(items):
    normalized = []
    next_id = 1
    for item in items:
        if not isinstance(item, dict):
            continue

        nombre = str(item.get("nombre", "")).strip()
        consola = str(item.get("consola", "")).strip()
        tipo = str(item.get("tipo", "")).strip()
        slug = str(item.get("slug", "")).strip()
        img = str(item.get("img", "")).strip()

        if not nombre or not consola or not tipo:
            continue

        raw_price = item.get("precio", 0)
        try:
            precio = int(float(raw_price))
        except (TypeError, ValueError):
            continue

        product_id = item.get("id")
        if isinstance(product_id, int) and product_id > 0:
            safe_id = product_id
        else:
            safe_id = next_id
        next_id = max(next_id + 1, safe_id + 1)

        normalized.append(
            {
                "id": safe_id,
                "slug": slug,
                "nombre": nombre,
                "consola": consola,
                "tipo": tipo,
                "precio": precio,
                "img": img,
            }
        )
    return normalized


def write_js(path: Path, items):
    json_payload = json.dumps(items, ensure_ascii=False, separators=(",", ":"))
    output = f"window.PRODUCTOS_DATA = {json_payload};\n"
    path.write_text(output, encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(
        description="Actualiza productos.js a partir de un archivo JSON de productos."
    )
    parser.add_argument(
        "--input",
        default="productos_final.json",
        help="Ruta del JSON de entrada (default: productos_final.json)",
    )
    parser.add_argument(
        "--output",
        default="productos.js",
        help="Ruta del JS de salida (default: productos.js)",
    )
    args = parser.parse_args()

    input_path = Path(args.input).expanduser().resolve()
    output_path = Path(args.output).expanduser().resolve()

    if not input_path.exists():
        raise FileNotFoundError(f"No existe el archivo de entrada: {input_path}")

    items = load_json(input_path)
    normalized = normalize_items(items)
    write_js(output_path, normalized)

    print(f"OK: {len(normalized)} variantes escritas en {output_path}")


if __name__ == "__main__":
    main()
