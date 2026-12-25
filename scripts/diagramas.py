"""Cortes 3D isométricos (SVG próprios) da obra e textos «como é feita e porquê».

Só descreve o que o site já afirma: limpeza e primário, tela com armadura em poliéster soldada a maçarico,
faixas sobrepostas, duas camadas com acabamento mineral em xisto nas coberturas e terraços expostos,
remates em platibandas, proteção por pavimento, paredes enterradas com uma camada e drenagem definida no projeto.
Esquemas ilustrativos, sem escala: as espessuras estão exageradas para se verem.
"""
import html
import math
import random
import re

e = lambda s: html.escape(str(s), quote=True)

NAVY, GOLD = "#0a2340", "#c49a3c"
C30, S30 = math.cos(math.radians(30)), 0.5

# materiais: (topo, face direita +x, face esquerda +y)
M = {
    "betao": ("#e3e6e9", "#aeb6bd", "#ccd2d7"),
    "primario": ("#94602f", "#6a4320", "#7f5124"),
    "tela1": ("#5d6b76", "#3e4a54", "#4d5a65"),
    "tela2": ("#363f48", "#1f262d", "#2b333b"),
    "xisto": ("#8a969e", "#566168", "#6c7880"),
    "pavimento": ("#dcbf92", "#a78a5e", "#c2a273"),
    "placa": ("#8fb4c4", "#5f8aa0", "#76a0b4"),
    "terra": ("#b08d63", "#7d5f3d", "#98774f"),
}


class Cena:
    def __init__(self, S):
        self.S, self.out, self.pts, self.sombra = S, [], [], []

    def p(self, x, y, z):
        return ((x - y) * C30 * self.S, (x + y) * S30 * self.S - z * self.S)

    def poly(self, pts3, fill, stroke="rgba(10,20,30,.38)", sw=.7):
        q = [self.p(*a) for a in pts3]
        self.pts += q
        d = " ".join(f"{x:.1f},{y:.1f}" for x, y in q)
        self.out.append(f'<polygon points="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round"/>')

    def linha(self, a, b, cor, w=1, op=1):
        (x1, y1), (x2, y2) = self.p(*a), self.p(*b)
        self.out.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{cor}" stroke-width="{w}" stroke-opacity="{op}" stroke-linecap="round"/>')

    def pontos(self, P0, U, V, n, cores, rmin, rmax, seed):
        """Pontinhos (agregado, grânulos, terra) dentro de um paralelogramo 3D."""
        r = random.Random(seed)
        for _ in range(n):
            u, v = r.random(), r.random()
            a = tuple(P0[i] + u * U[i] + v * V[i] for i in range(3))
            x, y = self.p(*a)
            self.out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r.uniform(rmin, rmax):.2f}" fill="{r.choice(cores)}"/>')

    def caixa(self, x0, x1, y0, y1, z0, z1, mat):
        t, rt, lf = M[mat]
        self.poly([(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)], lf)          # face +y
        self.poly([(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)], rt)          # face +x
        self.poly([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], t)           # topo

    def agregado(self, x0, x1, y0, y1, z0, z1, seed=1):
        cores = ["#98a1a8", "#c3c9ce", "#838d95", "#d7dbde"]
        self.pontos((x1, y0, z0), (0, y1 - y0, 0), (0, 0, z1 - z0), 34, cores, .7, 1.8, seed)
        self.pontos((x0, y1, z0), (x1 - x0, 0, 0), (0, 0, z1 - z0), 34, cores, .7, 1.8, seed + 1)

    def faixas(self, x0, x1, y0, y1, z, w=24):
        k, x = 0, x0
        while x < x1:
            xe = min(x + w, x1)
            if k % 2:
                self.poly([(x, y0, z), (xe, y0, z), (xe, y1, z), (x, y1, z)], "rgba(255,255,255,.07)", stroke="none", sw=0)
            self.linha((x, y0, z), (x, y1, z), "#ffffff", .8, .22)
            x, k = x + w, k + 1

    def armadura(self, y0, z0, z1, xf, x0):
        zm = (z0 + z1) / 2
        self.linha((xf, y0, zm), (xf, xf, zm), "#b3c0c9", 1.1, .75)
        self.linha((x0, xf, zm), (xf, xf, zm), "#b3c0c9", 1.1, .75)


def _callouts(itens, W, H):
    """itens: (n, lado 'E'/'D', (x, y) do alvo). Círculos em colunas laterais, sem se tocarem."""
    s = []
    for lado in ("E", "D"):
        lista = sorted([i for i in itens if i[1] == lado], key=lambda i: i[2][1])
        cx = 42 if lado == "E" else W - 42
        y_ant, pos = -99, []
        for n, _, (tx, ty) in lista:
            y = max(ty, y_ant + 42, 42)
            pos.append([n, tx, ty, y])
            y_ant = y
        excesso = max([p[3] for p in pos] + [0]) - (H - 40)
        for n, tx, ty, y in pos:
            y -= max(excesso, 0)
            s.append(f'<line x1="{cx}" y1="{y:.1f}" x2="{tx:.1f}" y2="{ty:.1f}" stroke="{NAVY}" stroke-width="1.6" stroke-opacity=".85"/>'
                     f'<circle cx="{tx:.1f}" cy="{ty:.1f}" r="3.6" fill="#fff" stroke="{NAVY}" stroke-width="1.7"/>')
            s.append(f'<circle cx="{cx}" cy="{y:.1f}" r="16" fill="{GOLD}" stroke="#fff" stroke-width="2.5" filter="url(#sombra)"/>'
                     f'<text x="{cx}" y="{y + 6:.1f}" text-anchor="middle" font-size="17" font-weight="800" fill="#fff" font-family="Inter,Arial,sans-serif">{n}</text>')
    return "".join(s)


def _envolver(c, alvos, W, H):
    xs, ys = [p[0] for p in c.pts], [p[1] for p in c.pts]
    dx = W / 2 - (min(xs) + max(xs)) / 2
    dy = H / 2 - (min(ys) + max(ys)) / 2 - 4
    itens = [(n, lado, (x + dx, y + dy)) for n, lado, (x, y) in alvos]
    defs = ('<defs><radialGradient id="fundo" cx="50%" cy="45%" r="75%"><stop offset="0" stop-color="#ffffff"/><stop offset="1" stop-color="#e6ebf0"/></radialGradient>'
            '<filter id="sombra" x="-40%" y="-40%" width="180%" height="180%"><feDropShadow dx="0" dy="2" stdDeviation="2.2" flood-color="#0a2340" flood-opacity=".35"/></filter>'
            '<filter id="desfoque" x="-30%" y="-60%" width="160%" height="220%"><feGaussianBlur stdDeviation="10"/></filter></defs>')
    fp = " ".join(f"{px + dx + 16:.1f},{py + dy + 14:.1f}" for px, py in (c.p(*q) for q in c.sombra))
    sh = f'<polygon points="{fp}" fill="#0a2340" opacity=".28" filter="url(#desfoque)"/>'
    corpo = f'<g transform="translate({dx:.1f},{dy:.1f})">{"".join(c.out)}</g>'
    return (f'<svg viewBox="0 0 {W} {H}" role="img" xmlns="http://www.w3.org/2000/svg">{defs}'
            f'<rect width="{W}" height="{H}" rx="16" fill="url(#fundo)"/>{sh}{corpo}{_callouts(itens, W, H)}</svg>')


def _cobertura(pavimento=False):
    W, H = 800, 540
    c = Cena(1.42)
    X = Y = 250
    T, Pw, Ht = 34, 18, 66
    c.sombra = [(0, 0, -T), (X, 0, -T), (X, Y, -T), (0, Y, -T)]
    c.caixa(0, X, 0, Y, -T, 0, "betao")
    c.agregado(0, X, 0, Y, -T, 0, 3)
    c.caixa(0, Pw, 0, Y, 0, Ht, "betao")
    c.caixa(Pw, X, 0, Pw, 0, Ht, "betao")
    c.pontos((Pw, 0, 0), (0, Y, 0), (0, 0, Ht), 22, ["#98a1a8", "#c3c9ce", "#d7dbde"], .6, 1.4, 7)
    camadas = [("primario", 3, 8), ("tela1", 7, 40), ("tela2", 7, 72)]
    cb, alvo = 0, {}
    for i, (mat, esp, inset) in enumerate(camadas):
        ca = cb + esp
        Xi = X - inset
        zt = Ht - 5 - 4 * i
        c.caixa(Pw + cb, Xi, Pw + cb, Xi, cb, ca, mat)
        if mat != "primario":
            c.faixas(Pw + ca, Xi, Pw + cb, Xi, ca, 22 if i == 1 else 26)
            c.armadura(Pw + cb, cb, ca, Xi, Pw + cb)
        c.caixa(Pw + cb, Pw + ca, Pw + cb, Xi, ca, zt, mat)               # sobe pelo muro (x)
        c.caixa(Pw + ca, Xi, Pw + cb, Pw + ca, ca, zt, mat)               # sobe pelo muro (y)
        alvo[mat] = (Xi, cb, ca, zt)
        cb = ca
    Xf = X - 104
    if pavimento:
        esp = 11
        c.caixa(Pw + cb, Xf, Pw + cb, Xf, cb, cb + esp, "pavimento")
        z, t = cb + esp, 26
        x = Pw + cb + t
        while x < Xf:
            c.linha((x, Pw + cb, z), (x, Xf, z), "#a98a5d", 1, .7)
            c.linha((Pw + cb, x, z), (Xf, x, z), "#a98a5d", 1, .7)
            c.linha((x, Xf, cb + 1), (x, Xf, z - 1), "#a98a5d", .9, .7)
            c.linha((Xf, x, cb + 1), (Xf, x, z - 1), "#7e6540", .9, .6)
            x += t
        fin = (Xf, cb, cb + esp)
    else:
        esp = 4
        c.caixa(Pw + cb, Xf, Pw + cb, Xf, cb, cb + esp, "xisto")
        n = Xf - Pw - cb
        c.pontos((Pw + cb, Pw + cb, cb + esp), (n, 0, 0), (0, n, 0), 560, ["#a9b3ba", "#6b767e", "#c4ccd1", "#4f5a61", "#8e9aa2"], .6, 1.5, 11)
        fin = (Xf, cb, cb + esp)
    a = c.p
    xi3, b3, a3, _ = alvo["tela1"]
    xi4, b4, a4, zt4 = alvo["tela2"]
    alvos = [
        (1, "D", a(X, Y * .55, -T / 2)),
        (2, "D", a(X - 8, Y * .42, 1.5)),
        (3, "D", a(xi3, Y * .42, (b3 + a3) / 2)),
        (4, "D", a(xi4, Y * .42, (b4 + a4) / 2)),
        (5, "D", a(fin[0], fin[0] * .5, (fin[1] + fin[2]) / 2)),
        (6, "D", a(X * .6, Pw + a4, (a4 + zt4) / 2 + 3)),
    ]
    return _envolver(c, alvos, W, H)


def _parede():
    W, H = 800, 540
    c = Cena(1.5)
    Y = 240
    c.sombra = [(0, 0, -18), (150, 0, -18), (150, Y, -18), (0, Y, -18)]
    c.caixa(0, 150, 0, Y, -18, 0, "betao")                     # sapata
    c.agregado(0, 150, 0, Y, -18, 0, 5)
    c.caixa(26, 54, 0, Y, 0, 112, "betao")                     # parede
    c.agregado(26, 54, 0, Y, 0, 112, 9)
    c.caixa(54, 57, 0, Y - 6, 0, 108, "primario")
    c.caixa(57, 66, 0, Y - 34, 0, 104, "tela2")
    c.caixa(66, 84, 0, Y - 62, 0, 9, "tela2")                  # tela dobra sobre a fundação (L)
    c.linha((57, Y - 34, 4.5), (84, Y - 34, 4.5), "#b3c0c9", 1.1, .75)
    c.linha((61.5, Y - 34, 0), (61.5, Y - 34, 104), "#b3c0c9", 1.1, .75)
    c.caixa(66, 82, 0, Y - 62, 9, 100, "placa")
    for iz in range(14, 98, 12):                               # nódulos da placa de drenagem
        for iy in range(8, Y - 70, 14):
            x, y = c.p(82, iy, iz)
            c.out.append(f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="2.6" ry="2.2" fill="#a9cbd9" stroke="#4f7a90" stroke-width=".5"/>')
    c.caixa(82, 150, 0, Y - 92, 0, 90, "terra")                # aterro
    cs = ["#8a6a45", "#c8a77a", "#6d5233", "#d9bc92", "#9c7c55"]
    c.pontos((150, 0, 0), (0, Y - 92, 0), (0, 0, 90), 170, cs, .8, 2.6, 21)
    c.pontos((82, Y - 92, 0), (68, 0, 0), (0, 0, 90), 170, cs, .8, 2.6, 22)
    c.pontos((82, 0, 90), (68, 0, 0), (0, Y - 92, 0), 190, cs[:4] + ["#6f8f4d"], .8, 2.2, 23)
    yt0, yt1, xc, zc, r = Y - 92, Y - 40, 108, 13, 11          # tubo de drenagem
    ang = [i * math.pi / 12 for i in range(24)]
    for k in range(21):
        y = yt0 + (yt1 - yt0) * k / 20
        pts = [c.p(xc + r * math.cos(t), y, zc + r * math.sin(t)) for t in ang]
        c.pts += pts
        c.out.append(f'<polygon points="{" ".join(f"{px:.1f},{py:.1f}" for px, py in pts)}" fill="#aab5bd"/>')
    for rr, fill, st in ((r, "#e7ecef", ' stroke="#6f7c85" stroke-width="1.2"'), (r - 3.5, "#4a565e", "")):
        pts = [c.p(xc + rr * math.cos(t), yt1, zc + rr * math.sin(t)) for t in ang]
        c.out.append(f'<polygon points="{" ".join(f"{px:.1f},{py:.1f}" for px, py in pts)}" fill="{fill}"{st}/>')
    a = c.p
    alvos = [
        (1, "E", a(40, Y, 98)),
        (2, "E", a(55.5, Y - 6, 84)),
        (3, "E", a(61.5, Y - 34, 70)),
        (4, "E", a(74, Y - 62, 52)),
        (5, "E", a(75, Y - 62, 4.5)),
        (6, "D", a(150, 40, 50)),
    ]
    return _envolver(c, alvos, W, H)


# ---------------------------------------------------------------- legendas: (n.º, o quê, porquê)
LEG_COBERTURA = [
    ("1", "Laje de cobertura", "É o suporte. Tem de ter pendentes para a água correr até aos ralos."),
    ("2", "Limpeza e primário", "A tela só fica bem presa numa superfície limpa e primarizada."),
    ("3", "Tela asfáltica, 1.ª camada", "Rolos com armadura em poliéster, soldados a maçarico em faixas que se sobrepõem. É a barreira contínua contra a água."),
    ("4", "Tela asfáltica, 2.ª camada", "Reforça o sistema e cobre as sobreposições da camada de baixo."),
    ("5", "Acabamento mineral em xisto", "Os grânulos de xisto protegem o betume do sol quando a tela fica à vista."),
    ("6", "Remate na platibanda", "A tela sobe pelo muro. É nos encontros que a água entra mais vezes."),
]
LEG_TERRACO = [
    ("1", "Laje do terraço", "É o suporte. Tem de ter pendentes para a água correr até aos ralos."),
    ("2", "Limpeza e primário", "A tela só fica bem presa numa superfície limpa e primarizada."),
    ("3", "Tela asfáltica, 1.ª camada", "Soldada a maçarico, em faixas que se sobrepõem."),
    ("4", "Tela asfáltica, 2.ª camada", "Reforça o sistema onde há circulação ou muita exposição."),
    ("5", "Proteção pesada ou pavimento", "Protege a tela do desgaste e de quem circula no terraço."),
    ("6", "Remate na platibanda", "A tela sobe pelo muro, acima do pavimento acabado."),
]
LEG_PAREDE = [
    ("1", "Parede de betão", "É o suporte. A impermeabilização fica do lado do terreno."),
    ("2", "Limpeza e primário", "Uma parede limpa e primarizada dá aderência à tela."),
    ("3", "Tela com armadura em poliéster", "Soldada a maçarico, com sobreposições. A água vem do terreno e faz pressão, por isso a tela tem de ser contínua."),
    ("4", "Proteção e drenagem", "Em terrenos com água, é definida no projeto e complementa a impermeabilização."),
    ("5", "Remate junto à fundação", "A tela dobra sobre a base, onde a água procuraria caminho."),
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
    "cobertura": "Corte 3D de uma cobertura plana: laje, primário, duas camadas de tela, acabamento mineral em xisto e remate na platibanda",
    "terraco": "Corte 3D de um terraço: laje, primário, duas camadas de tela, pavimento e remate na platibanda",
    "parede": "Corte 3D de uma parede enterrada: tela do lado do terreno, remate junto à fundação, proteção e drenagem e aterro",
}

_N = [0]


def svg(tipo):
    _N[0] += 1
    s = {"cobertura": _cobertura, "terraco": lambda: _cobertura(True), "parede": _parede}[tipo]()
    s = s.replace('role="img"', f'role="img" aria-label="{e(_DESC[tipo])}"', 1)
    for i in set(re.findall(r'id="([^"]+)"', s)):
        s = s.replace(f'id="{i}"', f'id="{i}{_N[0]}"').replace(f'url(#{i})', f'url(#{i}{_N[0]})')
    return s


def legenda(linhas):
    li = "".join(f'<li><span class="h-num">{e(n)}</span><div><b>{e(o)}</b><span>{e(p)}</span></div></li>' for n, o, p in linhas)
    return f'<ol class="h-leg">{li}</ol>'


LEG = {"cobertura": LEG_COBERTURA, "terraco": LEG_TERRACO, "parede": LEG_PAREDE}


# Fotografias reais de obra para cada fase (pedido da Valeria, 25-12-2026: substituem os desenhos).
FOTOS = {
    "cobertura": [
        ("g-obra-queijas-antes-01", "Preparar a superfície", "Limpar, aplicar primário e reforçar os cantos. A tela só fica bem presa numa base limpa e seca.", "Terraço em Queijas preparado, antes da tela"),
        ("g-obra-queijas-durante-01", "Primeira camada de tela", "Rolos soldados a maçarico, em faixas que se sobrepõem. É a barreira contínua contra a água.", "Queijas: primeira camada de tela em aplicação"),
        ("g-obra-cobertura35-durante-02", "Segunda camada", "Com acabamento mineral. Desencontra as juntas e cobre as sobreposições da primeira.", "Sesimbra: segunda camada a ser aplicada sobre a primeira"),
        ("g-obra-cobertura35-depois-02", "Remates", "A tela sobe pelos muros. É nos cantos e encontros que a água entra mais vezes.", "Sesimbra: remates da tela nas platibandas"),
        ("g-obra-queijas-depois-01", "Acabamento", "O mineral protege o betume do sol quando a tela fica à vista.", "Queijas: terraço terminado com acabamento mineral"),
    ],
    "parede": [
        ("g-parede-real-02", "Tela na parede", "Faixas verticais soldadas a maçarico, do lado do terreno.", "Aplicação de tela numa parede enterrada"),
        ("g-parede-real-01", "Parede com tela", "Antes do aterro, a tela leva proteção. A drenagem é definida no projeto.", "Parede enterrada coberta com tela, antes do aterro"),
    ],
}
FOTOS["terraco"] = FOTOS["cobertura"][:4] + [("", "Proteção e pavimento", "Num terraço transitável, a tela fica protegida por pavimento ou proteção pesada.", "")]


def fotos(tipo, pdf=False):
    li = []
    for n, (img, titulo, txt, alt) in enumerate(FOTOS[tipo], 1):
        foto = ""
        if img:
            foto = (f'<img src="/assets/{img}.webp" alt="{e(alt)}">' if pdf else
                    f'<img src="/assets/{img}.webp" alt="{e(alt)}" width="600" height="450" loading="lazy">')
        li.append(f'<li>{foto}<div><span class="h-num">{n}</span><b>{e(titulo)}</b><p>{e(txt)}</p></div></li>')
    return f'<ol class="h-fases">{"".join(li)}</ol>'


def bloco(tipo, titulo, intro, nota=True):
    """Fases da obra em fotografias reais."""
    return f'<div class="h-como-fotos"><h3>{e(titulo)}</h3><p>{e(intro)}</p>{fotos(tipo)}</div>'


def passos_html(n=5):
    li = "".join(f'<li><strong>{e(t)}</strong>{e(d)}<em>Porquê: {e(p)}</em></li>' for t, d, p in PASSOS[:n])
    return f'<ol class="h-passos h-passos-5">{li}</ol>'
