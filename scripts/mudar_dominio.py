#!/usr/bin/env python3
"""Passo B da mudança de marca: troca o domínio impermeabilizapro.pt por lazarsouza.pt.

Só correr no dia em que o DNS de lazarsouza.pt já aponta para o GitHub Pages e o
impermeabilizapro.pt já redireciona (301) para o novo. Antes disso, o site fica fora do ar.
Uso: python3 scripts/mudar_dominio.py [--aplicar]   (sem --aplicar só mostra o que mudaria)
Depois: gerar_paginas.py, harmonizar_layout.py, gerar_pdf.js, gerar_qr.py, verificar_site.py.
"""
import pathlib, sys
RAIZ = pathlib.Path(__file__).resolve().parent.parent
ANTIGO, NOVO = "impermeabilizapro.pt", "lazarsouza.pt"
EXT = {".html", ".py", ".js", ".mjs", ".txt", ".xml", ".md", ".json", ".jsonc", ".csv", ""}
SALTAR = {".git", "node_modules"}
aplicar = "--aplicar" in sys.argv
total = 0
for f in RAIZ.rglob("*"):
    if not f.is_file() or SALTAR & set(f.parts) or f.suffix not in EXT or f.name == "mudar_dominio.py":
        continue
    if f.name == "_redirects":
        continue  # redirecionamentos antigos tratados à mão
    try:
        s = f.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        continue
    n = s.count(ANTIGO)
    if n:
        total += n
        print(f"{n:4d}  {f.relative_to(RAIZ)}")
        if aplicar:
            f.write_text(s.replace(ANTIGO, NOVO), encoding="utf-8")
print(f"{total} ocorrências", "substituídas" if aplicar else "(simulação, nada alterado)")
