"""Desenhos em corte da obra (SVG próprios) e textos «como é feita e porquê».

Só descreve o que o site já afirma: limpeza e primário, tela com armadura em poliéster soldada a maçarico,
faixas sobrepostas, duas camadas com acabamento mineral em xisto nas coberturas e terraços expostos,
remates em platibandas e ralos, proteção por pavimento, paredes enterradas com uma camada e drenagem definida no projeto.
Esquemas ilustrativos, sem escala: as espessuras estão exageradas para se verem.
"""
import html

e = lambda s: html.escape(str(s), quote=True)

NAVY, GOLD = "#0a2340", "#b8923a"

DEFS = ('<defs>'
        '<pattern id="bet" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="8" height="8" fill="#d5dbe0"/><line x1="0" y1="0" x2="0" y2="8" stroke="#b4bec7" stroke-width="2"/></pattern>'
        '<pattern id="terra" width="14" height="14" patternUnits="userSpaceOnUse"><rect width="14" height="14" fill="#c9ad88"/><circle cx="3" cy="4" r="1.4" fill="#a98b64"/><circle cx="10" cy="9" r="1.6" fill="#a98b64"/><circle cx="6" cy="12" r="1" fill="#e0c9a6"/></pattern>'
        '</defs>')


def _marca(n, x, y, alvo=None):
    """Círculo numerado; com alvo=(x, y) desenha a linha até à camada."""
    s = ""
    if alvo:
        s += f'<line x1="{x}" y1="{y}" x2="{alvo[0]}" y2="{alvo[1]}" stroke="{NAVY}" stroke-width="1.5"/><circle cx="{alvo[0]}" cy="{alvo[1]}" r="3" fill="{NAVY}"/>'
    s += f'<circle cx="{x}" cy="{y}" r="12" fill="{GOLD}" stroke="#fff" stroke-width="2"/><text x="{x}" y="{y + 5}" text-anchor="middle" font-size="14" font-weight="800" fill="#fff" font-family="Inter,Arial,sans-serif">{n}</text>'
    return s


def _caminho(pontos):
    return "M" + " L".join(f"{x},{y}" for x, y in pontos)


def _perfil(c, topo=122, ralo=True):
    """Camada à distância c da laje e da platibanda (laje em y=230, platibanda em x=540)."""
    y, x = 230 - c, 540 - c
    pts = [(40, y)]
    if ralo:
        pts += [(96, y), (106, y + 9), (134, y + 9), (144, y)]
    pts += [(x, y), (x, topo)]
    return _caminho(pts)


def corte_cobertura(protegido=False):
    """Cobertura plana ou terraço: laje, platibanda, ralo, primário, duas camadas de tela e remate.
    protegido=True acrescenta a proteção pesada ou pavimento por cima (terraço transitável)."""
    s = [f'<svg viewBox="0 0 640 340" role="img" xmlns="http://www.w3.org/2000/svg">{DEFS}',
         '<rect width="640" height="340" rx="14" fill="#f3f6f9"/>',
         '<rect x="40" y="230" width="560" height="70" fill="url(#bet)"/><rect x="540" y="90" width="60" height="140" fill="url(#bet)"/>',
         '<rect x="108" y="236" width="24" height="64" fill="#8795a1"/>',
         f'<path d="{_perfil(3)}" fill="none" stroke="#8a5a25" stroke-width="5" stroke-linejoin="round"/>',
         f'<path d="{_perfil(13)}" fill="none" stroke="#64727e" stroke-width="14" stroke-linejoin="round"/>',
         f'<path d="{_perfil(29, topo=118)}" fill="none" stroke="#27323c" stroke-width="16" stroke-linejoin="round"/>']
    if not protegido:
        s.append(f'<path d="{_perfil(39, topo=118)}" fill="none" stroke="#d3dce2" stroke-width="4" stroke-dasharray="2 3" stroke-linejoin="round"/>')
        s.append('<rect x="100" y="184" width="40" height="7" rx="3" fill="#6c7a86"/>')
    else:
        s.append(f'<path d="{_perfil(52, topo=150, ralo=False)}" fill="none" stroke="#d8b78a" stroke-width="16" stroke-dasharray="32 2" stroke-linejoin="round"/>')
        s.append('<rect x="100" y="160" width="40" height="7" rx="3" fill="#6c7a86"/>')
    s.append('<rect x="492" y="112" width="22" height="8" rx="2" fill="#27323c"/>')
    s.append(_marca(1, 300, 268))
    s.append(_marca(2, 205, 150, (205, 227)))
    s.append(_marca(3, 255, 120, (255, 217)))
    s.append(_marca(4, 305, 90, (305, 201)))
    if protegido:
        s.append(_marca(5, 355, 70, (355, 178)))
        s.append(_marca(6, 440, 70, (503, 120)))
        s.append(_marca(7, 120, 120, (120, 163)))
    else:
        s.append(_marca(5, 440, 90, (503, 117)))
        s.append(_marca(6, 120, 120, (120, 187)))
    s.append('</svg>')
    return "".join(s)


def corte_parede():
    """Parede enterrada: parede de betão, sapata, primário, uma camada de tela, proteção e drenagem, aterro."""
    def v(c, topo=100):
        return _caminho([(380, 262 - c), (290 + c, 262 - c), (290 + c, topo)])
    s = [f'<svg viewBox="0 0 640 340" role="img" xmlns="http://www.w3.org/2000/svg">{DEFS}',
         '<rect width="640" height="340" rx="14" fill="#f3f6f9"/>',
         '<rect x="310" y="106" width="290" height="194" fill="url(#terra)"/>',
         '<rect x="170" y="262" width="210" height="38" fill="url(#bet)"/><rect x="230" y="60" width="60" height="202" fill="url(#bet)"/>',
         f'<path d="{v(3)}" fill="none" stroke="#8a5a25" stroke-width="5" stroke-linejoin="round"/>',
         f'<path d="{v(13)}" fill="none" stroke="#27323c" stroke-width="14" stroke-linejoin="round"/>',
         '<rect x="316" y="118" width="12" height="124" fill="#9fb1bd" stroke="#6c7a86" stroke-width="1"/>',
         '<circle cx="352" cy="240" r="12" fill="#fff" stroke="#6c7a86" stroke-width="3" stroke-dasharray="3 3"/>',
         '<rect x="296" y="98" width="22" height="8" rx="2" fill="#27323c"/>']
    s.append(_marca(1, 260, 180))
    s.append(_marca(2, 470, 130, (293, 150)))
    s.append(_marca(3, 470, 175, (303, 190)))
    s.append(_marca(4, 215, 282, (300, 252)))
    s.append(_marca(5, 470, 280, (352, 240)))
    s.append(_marca(6, 535, 90, (500, 130)))
    s.append('</svg>')
    return "".join(s)


# ---------------------------------------------------------------- legendas: (n.º, o quê, porquê)
LEG_COBERTURA = [
    ("1", "Laje de cobertura", "É o suporte. Tem de ter pendentes para a água correr até aos ralos."),
    ("2", "Limpeza e primário", "A tela só fica bem presa numa superfície limpa e primarizada."),
    ("3", "Tela asfáltica, 1.ª camada", "Rolos com armadura em poliéster, soldados a maçarico em faixas que se sobrepõem. É a barreira contínua contra a água."),
    ("4", "Tela asfáltica, 2.ª camada, com acabamento mineral", "Reforça o sistema. Os grânulos de xisto protegem o betume do sol quando a tela fica à vista."),
    ("5", "Remate na platibanda", "A tela sobe pelo muro. É nos encontros que a água entra mais vezes."),
    ("6", "Ralo", "A tela liga-se ao ralo, para a água sair sem ficar parada."),
]
LEG_TERRACO = [
    ("1", "Laje do terraço", "É o suporte. Tem de ter pendentes para a água correr até aos ralos."),
    ("2", "Limpeza e primário", "A tela só fica bem presa numa superfície limpa e primarizada."),
    ("3", "Tela asfáltica, 1.ª camada", "Soldada a maçarico, em faixas que se sobrepõem."),
    ("4", "Tela asfáltica, 2.ª camada", "Reforça o sistema onde há circulação ou muita exposição."),
    ("5", "Proteção pesada ou pavimento", "Protege a tela do desgaste e de quem circula no terraço."),
    ("6", "Remate na platibanda", "A tela sobe pelo muro, acima do pavimento acabado."),
    ("7", "Ralo", "A tela liga-se ao ralo, para a água sair sem ficar parada."),
]
LEG_PAREDE = [
    ("1", "Parede de betão", "É o suporte. A impermeabilização fica do lado do terreno."),
    ("2", "Limpeza e primário", "Uma parede limpa e primarizada dá aderência à tela."),
    ("3", "Tela com armadura em poliéster", "Soldada a maçarico, com sobreposições. A água vem do terreno e faz pressão, por isso a tela tem de ser contínua."),
    ("4", "Remate junto à fundação", "A tela é rematada junto à fundação e no topo, onde a água procuraria caminho."),
    ("5", "Proteção e drenagem", "Em terrenos com água, é definida no projeto e complementa a impermeabilização."),
    ("6", "Aterro", "Só depois da tela aplicada e protegida. A sequência combina-se com a construtora."),
]

PASSOS = [
    ("Avaliamos a obra", "Com fotografias e medidas, ou visita. Cada obra tem o seu suporte, os seus remates e o seu sistema.",
     "o preço e o sistema certos dependem do que lá está."),
    ("Preparamos a superfície", "Limpeza, primário e, quando é preciso, remoção do sistema antigo.",
     "se a base falha, a melhor tela descola."),
    ("Aplicamos a tela a maçarico", "Rolos soldados em faixas que se sobrepõem, em uma ou duas camadas.",
     "as sobreposições soldadas formam uma barreira contínua."),
    ("Rematamos os pontos críticos", "Platibandas, soleiras, ralos e passagens de tubos.",
     "é aí que a água entra quase sempre. Um bom material mal rematado infiltra."),
    ("Acabamento e verificação", "Acabamento mineral em xisto quando a tela fica à vista, ou proteção e pavimento por cima.",
     "o xisto protege o betume do sol. Antes de tapar com pavimento, pode fazer-se um teste de alagamento."),
]

_DESC = {
    "cobertura": "Corte de uma cobertura plana com laje, primário, duas camadas de tela com acabamento mineral, remate na platibanda e ralo",
    "terraco": "Corte de um terraço com laje, primário, duas camadas de tela, pavimento por cima, remate na platibanda e ralo",
    "parede": "Corte de uma parede enterrada com tela do lado do terreno, proteção, drenagem e aterro",
}


_N = [0]


def svg(tipo):
    _N[0] += 1
    s = {"cobertura": corte_cobertura, "terraco": lambda: corte_cobertura(True), "parede": corte_parede}[tipo]()
    s = s.replace('role="img"', f'role="img" aria-label="{e(_DESC[tipo])}"', 1)
    for i in ("bet", "terra"):
        s = s.replace(f'id="{i}"', f'id="{i}{_N[0]}"').replace(f'url(#{i})', f'url(#{i}{_N[0]})')
    return s


def legenda(linhas):
    corpo = "".join(f'<tr><th scope="row"><span class="h-num">{e(n)}</span></th><td><b>{e(o)}</b></td><td>{e(p)}</td></tr>' for n, o, p in linhas)
    return (f'<div class="price-table-wrap"><table class="price-table h-legenda"><thead><tr><th scope="col">N.º</th><th scope="col">Camada</th>'
            f'<th scope="col">Para que serve</th></tr></thead><tbody>{corpo}</tbody></table></div>')


LEG = {"cobertura": LEG_COBERTURA, "terraco": LEG_TERRACO, "parede": LEG_PAREDE}


def bloco(tipo, titulo, intro, nota=True):
    """Bloco pronto a pôr numa página: título, desenho em corte e tabela de camadas."""
    return (f'<div class="h-como"><div><h3>{e(titulo)}</h3><p>{e(intro)}</p>{legenda(LEG[tipo])}</div><figure class="h-corte">{svg(tipo)}</figure></div>'
            + ('<p class="calc-legal">Esquema ilustrativo, sem escala: as espessuras estão exageradas para se verem.</p>' if nota else ""))


def passos_html(n=5):
    li = "".join(f'<li><strong>{e(t)}</strong>{e(d)}<em>Porquê: {e(p)}</em></li>' for t, d, p in PASSOS[:n])
    return f'<ol class="h-passos h-passos-5">{li}</ol>'
