#!/usr/bin/env python3
"""Miniaturas del catálogo Lunanoa.

Por cada img/<nombre>.jpg genera:
  img/s/<nombre>.jpg   lado mayor 540 px  (rejillas, tarjetas, vista previa de tela)
  img/xs/<nombre>.jpg  lado mayor 240 px  (botones del selector, círculos, buscador)
Las fotos grandes de img/ no se tocan: se usan solo al abrir una ficha o el visor.
Solo rehace una miniatura si la foto original ha cambiado (huella SHA-1 en img/s/.src.json)
y borra las miniaturas de fotos que ya no existen.

Uso (desde la raíz del repositorio, después de copiar fotos nuevas a img/):
  python3 thumbs.py
"""
import hashlib, json, os, sys
from PIL import Image, ImageOps

ROOT = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(ROOT, "img")
SIZES = {"s": (540, 76), "xs": (240, 74)}
MAN = os.path.join(IMG, "s", ".src.json")


def sha(p):
    with open(p, "rb") as f:
        return hashlib.sha1(f.read()).hexdigest()


def main():
    for d in SIZES:
        os.makedirs(os.path.join(IMG, d), exist_ok=True)
    man = json.load(open(MAN)) if os.path.exists(MAN) else {}
    src = sorted(f for f in os.listdir(IMG) if f.lower().endswith(".jpg"))
    made = 0
    for f in src:
        h = sha(os.path.join(IMG, f))
        if man.get(f) == h and all(os.path.exists(os.path.join(IMG, d, f)) for d in SIZES):
            continue
        im = ImageOps.exif_transpose(Image.open(os.path.join(IMG, f))).convert("RGB")
        for d, (px, q) in SIZES.items():
            t = im.copy()
            t.thumbnail((px, px), Image.LANCZOS)
            t.save(os.path.join(IMG, d, f), "JPEG", quality=q, optimize=True, progressive=True)
        man[f] = h
        made += 1
    gone = 0
    for d in SIZES:
        for f in os.listdir(os.path.join(IMG, d)):
            if f.lower().endswith(".jpg") and f not in src:
                os.remove(os.path.join(IMG, d, f))
                gone += 1
    man = {k: v for k, v in man.items() if k in src}
    json.dump(man, open(MAN, "w"), indent=0, sort_keys=True)
    print(f"miniaturas nuevas o rehechas={made} borradas={gone} total={len(src)}")


if __name__ == "__main__":
    sys.exit(main())
