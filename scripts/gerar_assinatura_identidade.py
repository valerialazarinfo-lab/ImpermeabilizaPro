#!/usr/bin/env python3
"""Gera as imagens de identidade das assinaturas de email (símbolo LS + nome + cargo).
Uso: python3 scripts/gerar_assinatura_identidade.py   (precisa de rsvg-convert e da fonte Montserrat)
"""
import pathlib, re, subprocess
RAIZ = pathlib.Path(__file__).resolve().parent.parent
sym = (RAIZ / "assets/logo-ls.svg").read_text(encoding="utf-8")
defs = re.search(r"<defs>.*?</defs>", sym, re.S).group(0)
formas = "".join(re.findall(r"<polygon[^>]*/>", sym))

PESSOAS = {
    "identidade.png": ("Valeria Lazar", "Gestão Comercial e Desenvolvimento de Negócio"),
    "identidade-vinicius.png": ("Vinícius Nascimento", "Diretor Técnico e Operações"),
}
for ficheiro, (nome, cargo) in PESSOAS.items():
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="1308" height="639" viewBox="0 0 1308 639">{defs}
<rect width="1308" height="639" fill="#FFFFFF"/>
<g transform="translate(70,120) scale(.64)">{formas}</g>
<g font-family="Montserrat" fill="#10202E">
<text x="520" y="235" font-size="92" font-weight="700">Lazar &amp; Souza</text>
<text x="524" y="300" font-size="36" letter-spacing="4" fill="#4A5B6B">Impermeabilização profissional</text>
<rect x="524" y="335" width="720" height="3" fill="#B98A2E"/>
<text x="520" y="425" font-size="66" font-weight="700">{nome}</text>
<text x="524" y="480" font-size="34" fill="#4A5B6B">{cargo}</text></g>
<path d="M0 560 Q500 600 1308 600 V639 H0 Z" fill="#10202E"/></svg>'''
    tmp = pathlib.Path("/tmp") / (ficheiro + ".svg"); tmp.write_text(svg, encoding="utf-8")
    subprocess.run(["rsvg-convert", str(tmp), "-o", str(RAIZ / "assinatura" / ficheiro)], check=True)
print("Imagens de identidade geradas.")
