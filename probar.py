#!/usr/bin/env python3
"""Prueba qué datos abre la API oficial con tu cuenta. Solo lee. Recorre TODAS las categorías principales, sin elegir.
Uso: python3 probar.py   → deja el detalle en resultado_prueba.csv (sin claves ni tokens)"""
import csv, json, os, time, urllib.error, urllib.parse, urllib.request
from conectar import API, token
AQUI = os.path.dirname(os.path.abspath(__file__)); filas = []
def leer(que, ruta):
    tk, _ = token()
    try:
        with urllib.request.urlopen(urllib.request.Request(API + ruta, headers={"Authorization": "Bearer " + tk}), timeout=30) as r: st, d = r.status, json.load(r)
    except urllib.error.HTTPError as e:
        st = e.code
        try: d = json.loads(e.read().decode())
        except ValueError: d = {}
    except Exception as e: st, d = 0, {"message": type(e).__name__}
    ok = st == 200
    n = len(d) if isinstance(d, list) else len(d.get("content") or d.get("results") or []) if ok else 0
    filas.append({"dato": que, "ruta": ruta.split("?")[0], "estado": st, "cantidad": n, "motivo": "" if ok else str(d.get("code") or d.get("message") or d.get("error") or "")[:120]})
    time.sleep(0.5)
    return d if ok else None
def main():
    _, uid = token()
    leer("Mi cuenta", "/users/me")
    cats = leer("Categorías", "/sites/MLA/categories") or []
    tend = leer("Lo más buscado, general", "/trends/MLA") or []
    ficha = pub = None
    for c in cats:
        leer("Lo más buscado, por categoría", f"/trends/MLA/{c['id']}")
        for x in (leer("Más vendidos, por categoría", f"/highlights/MLA/category/{c['id']}") or {}).get("content", []):
            if x.get("type") == "PRODUCT": ficha = ficha or x["id"]
            if x.get("type") == "ITEM": pub = pub or x["id"]
    if tend: leer("Buscar en el catálogo", "/products/search?" + urllib.parse.urlencode({"status": "active", "site_id": "MLA", "q": tend[0]["keyword"]}))
    if ficha:
        leer("Ficha de catálogo", f"/products/{ficha}"); leer("Vendedores de una ficha", f"/products/{ficha}/items")
    if pub:
        leer("Publicación de otro vendedor", f"/items/{pub}"); leer("Opiniones de otro vendedor", f"/reviews/item/{pub}")
    leer("Comisiones", "/sites/MLA/listing_prices?price=15000")
    leer("Mis pedidos", f"/orders/search?seller={uid}")
    with open(os.path.join(AQUI, "resultado_prueba.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, ["dato", "ruta", "estado", "cantidad", "motivo"]); w.writeheader(); w.writerows(filas)
    grupos = {}
    for r in filas: grupos.setdefault(r["dato"], []).append(r)
    for k, v in grupos.items():
        bien = sum(r["estado"] == 200 for r in v); mal = sorted({f"{r['estado']} {r['motivo']}" for r in v if r["estado"] != 200})
        print(f"{'ABRE ' if bien == len(v) else 'NO   ' if not bien else 'PARTE'} {k}: {bien} de {len(v)}" + (f"  [{'; '.join(mal[:3])}]" if mal else ""))
if __name__ == "__main__": main()
