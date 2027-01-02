#!/usr/bin/env python3
"""Gera as páginas de serviço, preço e localidade, a tabela de preços da página inicial, o sitemap e o llms.txt.

Fonte única do conteúdo: este ficheiro (PAGINAS, LOCAIS). Fonte única dos preços: calculadora/precos.csv.
Uso: python3 scripts/gerar_paginas.py && python3 scripts/harmonizar_layout.py && python3 scripts/verificar_site.py

Regras (AGENTS.md): só fotografias reais, sem avaliações, garantias, certificações ou números inventados;
não anunciar telhados de telha nem trabalhos em grande altura; manter os URLs existentes.
"""
import datetime
import html
import diagramas
import json
import pathlib
import re
import urllib.parse

RAIZ = pathlib.Path(__file__).resolve().parent.parent
SITE = "https://lazarsouza.pt"
HOJE = datetime.date.today().isoformat()
NEGOCIO_ID = SITE + "/#negocio"
# Sociedade (registo definitivo AP. 18/20261123; certidão permanente de 25-11-2026; sede e capital do pacto social, artigos 2.º e 4.º).
# Identificação obrigatória em sítios na Internet: art. 171.º do Código das Sociedades Comerciais e art. 10.º do DL 7/2004.
EMAIL = "geral@lazarsouza.pt"
EMPRESA = dict(denominacao="LAZAR & SOUZA, LDA", nipc="519771311", tipo="Sociedade por quotas",
               localidade="Sobral de Monte Agraço", capital="1.000 €",  # morada da sede não vai para o site (decisão da Valeria, 26-11-2026)
               conservatoria="Conservatória do Registo Comercial", registada=True)
EMPRESA_LEGAL = (f"{EMPRESA['denominacao']} · {EMPRESA['tipo']} · Sede: {EMPRESA['localidade']} · "
                 f"NIPC e matrícula {EMPRESA['nipc']}, {EMPRESA['conservatoria']} · Capital social {EMPRESA['capital']}")
EMPRESA_FRASE = (f"Lazar & Souza é o nome comercial da {EMPRESA['denominacao']}, sociedade por quotas com sede em {EMPRESA['localidade']}, "
                 f"NIPC e matrícula {EMPRESA['nipc']} ({EMPRESA['conservatoria']}), capital social {EMPRESA['capital']}.")
WA_BASE = "https://wa.me/351930446198?text="
e = lambda s: html.escape(str(s), quote=True)

# ---------------------------------------------------------------- preços (CSV)
_linhas = [l for l in (RAIZ / "calculadora/precos.csv").read_text(encoding="utf-8").splitlines() if l.strip() and not l.startswith("#")]
_cab = _linhas[0].split(";")
CSV = {}
for _l in _linhas[1:]:
    _r = dict(zip(_cab, _l.split(";", len(_cab) - 1)))
    CSV[(_r["grupo"], _r["chave"])] = _r
num = lambda v: float(str(v).replace(",", "."))
cfg = lambda k: num(CSV[("config", k)]["min"])
MIN = int(cfg("minimo_obra_m2"))
IVA = cfg("iva_percentagem")
FATOR = cfg("fator_preco_entrada")
AUTOLIQ = cfg("autoliquidacao_ativa") == 1
IVA_CURTO = "Autoliquidação para empresas; taxa legal para os restantes." if AUTOLIQ else "IVA à taxa legal (23%); dedutível para empresas."
IVA_LONGO = ("Para empresas e construtoras com IVA dedutível, os serviços de construção civil são faturados com autoliquidação (o preço é sem IVA). Para condomínios e particulares aplica-se o IVA à taxa legal: 23%, ou 6% quando a lei o permite." if AUTOLIQ else "Aplicamos o IVA à taxa legal: 23%, ou 6% nas obras de habitação em que a lei o permite. Para empresas com IVA dedutível, o valor que conta é o preço sem IVA, que mostramos sempre.")


MARGEM = cfg("margem_base_percentagem") / 100


def linha(g, k):
    """Linha do CSV; ("mo", material) = só mão de obra desse material (material × fator «cliente fornece»)."""
    if g == "mo":
        r = dict(CSV[("material", k)])
        f = num(CSV[("fornecimento", "cliente")]["min"])
        r.update(min=str(num(r["min"]) * f), max=str(num(r["max"]) * f), descricao="Só mão de obra: " + r["descricao"].lower().replace(" (sistema multicamada)", "") + " (material do cliente)",
                 origem=r["origem"] + " · " + CSV[("fornecimento", "cliente")]["origem"])
        return r
    return CSV[(g, k)]


# Preço médio publicado nas tabelas e dados estruturados (decisão da Valeria, 20-12-2026). A calculadora continua a usar o CSV e dá valores dentro destes intervalos.
PUBLICO = {("material", "tela_1"): (15, 20), ("material", "tela_2"): (18, 32),
           ("mo", "tela_1"): (6, 8), ("mo", "tela_2"): (12, 14)}  # tabela revista pela Valeria a 25-12-2026


def faixa(g, k):
    """Preço publicado: valor médio da linha × fator de entrada, ± a margem da calculadora (igual à calculadora)."""
    if (g, k) in PUBLICO:
        return PUBLICO[(g, k)]
    r = linha(g, k)
    medio = (num(r["min"]) + num(r["max"])) / 2 * FATOR
    return medio * (1 - MARGEM), medio * (1 + MARGEM)


def n0(v):
    return f"{v:,.0f}".replace(",", " ")


def com_fonte(linhas):
    """Só publica valores com fonte: as linhas marcadas HIPÓTESE ficam só na calculadora."""
    return [(g, k) for g, k in linhas if "HIPÓTESE" not in linha(g, k)["origem"]]


def tabela_precos(linhas, titulo="Preços de referência por m²"):
    rows = []
    for g, k in com_fonte(linhas):
        r = linha(g, k)
        a, b = faixa(g, k)
        base = g in ("material", "mo")
        rot = {"suporte": "Superfície: ", "acesso": "Acesso: ", "remocao": "", "isolamento": "", "acabamento": ""}.get(g, "") + r["descricao"]
        s = "" if base else "+ "
        rows.append(f'<tr><th scope="row">{e(rot)}<small>{("Só mão de obra" if g == "mo" else "Material e mão de obra") if base else "Acréscimo"}</small></th>'
                    f"<td>{s}{n0(a)}–{n0(b)} €/m²</td><td>{s}{n0(a * (1 + IVA / 100))}–{n0(b * (1 + IVA / 100))} €/m²</td></tr>")
    return (f'<div class="price-table-wrap"><table class="price-table"><caption class="sr-only">{e(titulo)}</caption><thead><tr><th scope="col">Trabalho</th>'
            f'<th scope="col">Sem IVA</th><th scope="col">Com IVA ({IVA:.0f}%)</th></tr></thead><tbody>{"".join(rows)}</tbody></table></div>')


def oferta(g, k):
    a, b = faixa(g, k)
    return {"@type": "Offer", "priceCurrency": "EUR", "priceSpecification": {"@type": "UnitPriceSpecification", "minPrice": round(a, 2), "maxPrice": round(b, 2), "priceCurrency": "EUR", "unitText": "m²", "valueAddedTaxIncluded": False}}


# ---------------------------------------------------------------- fotografias reais
F = {
    "gaia_largo": ("g-foto-real-20260915-162859.webp", "Vila Nova de Gaia: terraço de 440 m² com acabamento mineral"),
    "gaia_rolo": ("g-telhado-real-04.webp", "Primeira camada de tela em cobertura plana"),
    "gaia_obra": ("g-foto-real-20260915-162840.webp", "Vila Nova de Gaia: terraço sobre garagem em obra nova"),
    "gaia_vista": ("g-foto-real-20260915-161005.webp", "Vila Nova de Gaia: vista geral da obra"),
    "gaia_juntas": ("g-foto-real-20260915-161418.webp", "Vila Nova de Gaia: sobreposição das faixas de tela"),
    "gaia_remate": ("g-foto-real-20260915-161929.webp", "Vila Nova de Gaia: remate junto à platibanda"),
    "cobertura_mineral": ("g-obra-real-cobertura-02.webp", "Cobertura plana com acabamento mineral"),
    "cobertura_remates": ("g-telhado-real-01.webp", "Cobertura plana com remates laterais"),
    "cobertura_ralo": ("g-telhado-real-02.webp", "Cobertura com tela aplicada e remates"),
    "terraco_grua": ("g-foto-real-20260917-01.webp", "Terraço em obra nova, antes do acabamento"),
    "terraco_claraboia": ("g-foto-real-20260917-02.webp", "Terraço com remates de claraboia"),
    "terraco_passadico": ("g-foto-real-20260909-151643.webp", "Terraço com tela de armadura e remates"),
    "murete": ("g-obra-terraco-1.webp", "Remate de murete com tela"),
    "parede_maquina": ("g-parede-real-03.webp", "Paredes enterradas em obra de construção"),
    "parede_imperalum": ("g-parede-real-01.webp", "Tela Imperalum em parede enterrada"),
    "parede_fundacao": ("g-parede-real-02.webp", "Tela em parede de cave antes do aterro"),
    "queijas_antes_1": ("g-obra-queijas-antes-01.webp", "Queijas: terraço antes da obra, vista do canto"),
    "queijas_antes_2": ("g-obra-queijas-antes-02.webp", "Queijas: terraço antes da obra, vista geral"),
    "queijas_durante_1": ("g-obra-queijas-durante-01.webp", "Queijas: rolo de tela a ser aplicado a maçarico"),
    "queijas_durante_2": ("g-obra-queijas-durante-02.webp", "Queijas: tela aplicada na superfície do terraço"),
    "queijas_depois_1": ("g-obra-queijas-depois-01.webp", "Queijas: terraço terminado com acabamento mineral"),
    "cob35_antes_1": ("g-obra-cobertura35-antes-01.webp", "Cobertura plana em Sesimbra antes da obra"),
    "cob35_durante_1": ("g-obra-cobertura35-durante-01.webp", "Cobertura plana: aplicação da tela asfáltica a maçarico"),
    "cob35_durante_2": ("g-obra-cobertura35-durante-02.webp", "Cobertura plana: faixas de tela e remates a meio da obra"),
    "cob35_depois_1": ("g-obra-cobertura35-depois-01.webp", "Cobertura plana de 25 m² com a tela aplicada"),
    "cob35_depois_2": ("g-obra-cobertura35-depois-02.webp", "Cobertura plana: faixas de tela e remates nas platibandas"),
    "cob35_depois_3": ("g-obra-cobertura35-depois-03.webp", "Cobertura plana: vista geral depois da obra"),
    "vialonga_1": ("g-obra-vialonga-01.webp", "Terraço amplo em Vialonga com tela asfáltica em faixas"),
    "vialonga_2": ("g-obra-vialonga-02.webp", "Vialonga: tela asfáltica e remates nos muros"),
    "vialonga_3": ("g-obra-vialonga-03.webp", "Vialonga: vista geral do terraço impermeabilizado"),
    "aroeira": ("caso-aroeira-3000m2.webp", "Aroeira: mais de 3.000 m² de paredes enterradas"),
    "ericeira": ("caso-ericeira-200m2.webp", "Ericeira: terraço de cobertura com cerca de 200 m²"),
    "gaia_caso": ("caso-gaia-440m2.webp", "Vila Nova de Gaia: terraço sobre garagem com 440 m²"),
}

# ---------------------------------------------------------------- conteúdo
FAQ_MIN = ("Qual é o mínimo de obra?", "Por enquanto não temos área mínima. O valor mínimo por obra é de 2.000 € sem IVA. Não fazemos pequenas reparações, telhados de telha ou inclinados. Várias zonas da mesma morada somam-se.")
FAQ_IVA = ("Os preços têm IVA?", IVA_LONGO)
FAQ_GARANTIA = ("Que garantia dão?", "Damos 5 anos de garantia nas obras de impermeabilização que executamos.")
FAQ_ZONA = ("Em que zonas trabalham?", "Fazemos obras em Lisboa e Grande Lisboa, Margem Sul, Oeste, Santarém e Ribatejo, e em todo o Algarve. Mais longe, só mediante confirmação.")
LINKS_SERV = [("/como-e-feita-a-obra/", "Como é feita a obra"), ("/coberturas-planas/", "Coberturas planas"), ("/terracos/", "Terraços"), ("/impermeabilizacao-terraco-garagem/", "Terraços sobre garagens"), ("/paredes/", "Paredes enterradas"), ("/tela-asfaltica/", "Tela asfáltica"), ("/impermeabilizacao-lajes/", "Lajes"), ("/impermeabilizacao-armazens-pavilhoes/", "Armazéns e pavilhões"),
              ("/impermeabilizacao-condominios/", "Condomínios"), ("/empresas/", "Construtoras"), ("/precos-impermeabilizacao/", "Preços por m²"), ("/obras/", "Obras reais"), ("/guias/", "Guias")]
PRECOS_TELA = [("material", "tela_1"), ("material", "tela_2"), ("acesso", "escadas")]
PRECOS_TERRACO = [("material", "tela_1"), ("material", "tela_2"), ("material", "membrana_liquida"), ("acesso", "escadas")]
PRECOS_MO = [("mo", "tela_1"), ("mo", "tela_2")]
PRECOS_TODOS = PRECOS_TERRACO[:3] + PRECOS_MO + [("material", "cimenticia")] + PRECOS_TERRACO[3:]

PAGINAS = {
    "coberturas-planas": dict(
        corte="cobertura",
        titulo="Impermeabilização de Coberturas Planas | Preço por m²",
        desc=f"Impermeabilização de coberturas planas de edifícios, armazéns e pavilhões com tela asfáltica ou membrana líquida. Sem área mínima. Veja o preço por m².",
        eyebrow="COBERTURAS PLANAS", h1="Impermeabilização de coberturas planas",
        sub="Edifícios, armazéns, pavilhões e moradias com grandes áreas. Tela asfáltica de uma ou duas camadas, ou membrana líquida.",
        sup="cobertura_plana", fotos=["gaia_largo", "gaia_rolo", "cobertura_mineral", "gaia_juntas", "cobertura_remates", "gaia_remate"],
        inclui=[("Preparação da superfície", "Limpeza e primário."), ("Tela ou membrana", "Uma ou duas camadas, conforme a exposição."),
                ("Remates e ralos", "Platibandas, muretes, tubos e escoamentos."), ("Acabamento", "Tela com acabamento mineral, quando fica à vista.")],
        texto=["Numa cobertura plana, a água entra quase sempre pelos pontos singulares: ralos, encontros com platibandas, juntas e passagens de tubos. Por isso o preço por m² inclui sempre os remates.",
               "Quanto maior a área, mais baixo é o preço por m². Em coberturas acima de 500 m² preparamos proposta com planeamento por fases, para não parar a atividade do edifício."],
        precos=PRECOS_TELA, faq=[("Que sistema usam numa cobertura plana?", "Normalmente tela asfáltica em duas camadas com acabamento mineral quando fica exposta. Em coberturas com muitos remates ou equipamentos, membrana líquida."), FAQ_MIN, FAQ_IVA],
        servico="Impermeabilização de coberturas planas", oferta=("material", "tela_2")),
    "terracos": dict(
        corte="terraco",
        titulo="Impermeabilização de Terraços: Preço por m² | Lazar & Souza",
        desc=f"Impermeabilização de terraços de cobertura, sobre garagens e de condomínios. Tela asfáltica ou membrana líquida. Preço por m² na hora.",
        eyebrow="TERRAÇOS", h1="Impermeabilização de terraços",
        sub="Terraços de cobertura, sobre garagens e de condomínios. Com ou sem remoção do sistema antigo.",
        sup="terraco", fotos=["gaia_caso", "ericeira", "terraco_grua", "terraco_claraboia", "terraco_passadico", "murete"],
        inclui=[("Remoção do sistema antigo", "Tela, membrana ou pavimento, quando necessário."), ("Impermeabilização", "Tela de uma ou duas camadas, ou membrana líquida."), ("Ralos, soleiras e muretes", "Onde a água entra mais vezes.")],
        texto=["Num terraço transitável, a impermeabilização fica protegida por pavimento ou proteção pesada. Num terraço técnico, a tela pode ficar à vista com acabamento mineral.",
               "Em condomínios preparamos a proposta com preço por m² e total, pronta para levar à assembleia."],
        precos=PRECOS_TERRACO, faq=[("É preciso levantar o pavimento?", "Nem sempre. Em alguns casos aplica-se o sistema sobre o cerâmico existente; quando não é possível, o pavimento tem de ser levantado antes de começarmos, porque a preparação do suporte é feita pelo cliente. Decidimos depois de ver fotografias."), FAQ_MIN, FAQ_IVA],
        servico="Impermeabilização de terraços", oferta=("material", "tela_2")),
    "impermeabilizacao-terraco-garagem": dict(
        corte="terraco",
        titulo="Impermeabilização de Terraço sobre Garagem: Preço por m² | Lazar & Souza",
        desc=f"Infiltrações no teto da garagem? Impermeabilização de terraços sobre garagens de prédios e condomínios, com tela asfáltica. Sem área mínima.",
        eyebrow="TERRAÇOS SOBRE GARAGENS", h1="Impermeabilização de terraço sobre garagem",
        sub="Para infiltrações no teto da garagem: impermeabilização do terraço ou da laje por cima, em prédios, condomínios e obra nova. Já fizemos um terraço sobre garagem com 440 m².",
        sup="terraco", fotos=["gaia_caso", "gaia_obra", "gaia_juntas", "gaia_remate", "gaia_largo"],
        inclui=[("Diagnóstico com fotografias", "Do teto da garagem e do terraço por cima, para ver por onde entra a água."),
                ("Remoção do sistema antigo", "Tela, membrana ou pavimento, quando necessário."),
                ("Tela em duas camadas", "Como no terraço de 440 m² em Vila Nova de Gaia."),
                ("Ralos, juntas e remates", "Encontros com paredes, platibandas e soleiras, onde a água entra mais vezes.")],
        texto=["Num terraço sobre garagem, a água que passa a impermeabilização aparece no teto da garagem, muitas vezes longe do ponto onde entra. Por isso pedimos fotografias das duas zonas antes de propor a solução.",
               "Em Vila Nova de Gaia impermeabilizámos um terraço sobre garagem com 440 m², com duas camadas de tela e acabamento mineral em xisto. Quando o terraço leva pavimento por cima, a tela fica protegida por ele.",
               "Para lajes com circulação de viaturas, o sistema é avaliado caso a caso, depois de vermos a obra."],
        precos=PRECOS_TERRACO,
        faq=[("A água entra pelo teto da garagem. O problema está no terraço?", "Muitas vezes sim, sobretudo junto a ralos, juntas e encontros com paredes. Confirmamos com fotografias do teto da garagem e do terraço por cima."),
             ("É preciso levantar o pavimento do terraço?", "Nem sempre. Em alguns casos aplica-se o sistema sobre o pavimento existente; quando não é possível, o pavimento tem de ser levantado antes de começarmos, porque a preparação do suporte é feita pelo cliente. Decidimos depois de ver fotografias."),
             ("Fazem a proposta para a assembleia do condomínio?", "Sim. A proposta escrita tem o preço por m², o total com IVA e o que está incluído."), FAQ_MIN, FAQ_IVA],
        servico="Impermeabilização de terraço sobre garagem", oferta=("material", "tela_2"),
        wa="Olá, temos infiltrações no teto da garagem e queria uma proposta para impermeabilizar o terraço por cima. Tem cerca de [m²] e fica em [localidade]."),
    "paredes": dict(
        corte="parede",
        titulo="Impermeabilização de Caves e Paredes Enterradas | Lazar & Souza",
        desc=f"Impermeabilização de caves, fundações e paredes enterradas com tela asfáltica, em obra nova e reabilitação. Sem área mínima. Preço por m².",
        eyebrow="CAVES E PAREDES ENTERRADAS", h1="Impermeabilização de paredes enterradas",
        sub="Fundações, muros e paredes em contacto com o terreno, em obra nova e reabilitação. Já executámos mais de 3.000 m² numa só obra.",
        sup="cave", fotos=["aroeira", "parede_maquina", "parede_imperalum", "parede_fundacao"],
        inclui=[("Preparação da parede", "Limpeza e primário."), ("Tela asfáltica", "Tela com armadura em poliéster, soldada a maçarico."),
                ("Remates na fundação", "Encontro com a sapata e juntas."), ("Coordenação com a obra", "Antes do aterro, no planeamento da construtora.")],
        texto=["Em obra nova, a impermeabilização de paredes enterradas tem de ser feita antes do aterro: depois, o acesso é muito mais caro. Trabalhamos no planeamento da construtora.",
               "Na obra da Aroeira, com mais de 3.000 m² de paredes enterradas, aplicámos tela Imperalum com armadura em poliéster."],
        precos=[("material", "tela_1"), ("material", "tela_2"), ("mo", "tela_1"), ("material", "cimenticia")],
        faq=[("Fazem só a mão de obra?", "Sim. Trabalhamos com material e mão de obra ou só a execução, em subempreitada."), FAQ_MIN, FAQ_IVA],
        servico="Impermeabilização de paredes enterradas", oferta=("material", "tela_1")),
    "tela-asfaltica": dict(
        corte="cobertura",
        titulo="Aplicação de Tela Asfáltica em Coberturas e Terraços | Lazar & Souza",
        desc=f"Aplicação de tela asfáltica de uma ou duas camadas em coberturas, terraços e paredes enterradas. Sem área mínima. Veja o preço por m².",
        eyebrow="TELA ASFÁLTICA", h1="Aplicação de tela asfáltica",
        sub="Uma ou duas camadas, soldadas a maçarico, com ou sem acabamento mineral. Coberturas, terraços e paredes enterradas.",
        sup="cobertura_plana", fotos=["gaia_rolo", "gaia_obra", "gaia_juntas", "parede_imperalum"],
        inclui=[("Primário", "Para a tela aderir ao suporte."), ("Uma ou duas camadas", "Duas camadas em coberturas expostas."),
                ("Sobreposições e remates", "Juntas soldadas, ralos e platibandas."), ("Acabamento mineral", "Quando a tela fica à vista.")],
        texto=["A tela asfáltica é a solução mais usada em coberturas planas e terraços em Portugal. Em coberturas expostas recomendamos duas camadas, com a segunda autoprotegida com acabamento mineral.",
               "Usámos tela Imperalum nas obras que mostramos."],
        precos=PRECOS_TELA, faq=[("Uma ou duas camadas?", "Duas camadas em coberturas e terraços expostos; uma camada pode bastar em paredes enterradas ou sob proteção pesada."), ("O que é uma tela autoprotegida?", "É uma tela asfáltica com acabamento mineral (grânulos de xisto) na face de cima, que protege o betume do sol. Por isso é a camada final habitual em coberturas e terraços à vista, sem proteção pesada por cima."), FAQ_MIN, FAQ_IVA],
        servico="Aplicação de tela asfáltica", oferta=("material", "tela_2")),
    "impermeabilizacao-terraco-preco": dict(
        titulo="Preço de Impermeabilização de Terraço por m² (2026)",
        desc=f"Quanto custa impermeabilizar um terraço em 2026: preços por m² com e sem IVA, acréscimos e calculadora. Sem área mínima.",
        eyebrow="PREÇO · TERRAÇOS", h1="Quanto custa impermeabilizar um terraço?",
        sub="Preços por m² com e sem IVA, e o que faz o preço subir. Calcule o valor para a sua obra.",
        sup="terraco", fotos=["gaia_caso", "terraco_claraboia", "ericeira"], precos_topo=True,
        inclui=[("Material e mão de obra", "Os preços da tabela incluem os dois."), ("O que faz subir", "Remoção do sistema antigo e acessos."),
                ("O que faz descer", "Áreas grandes e superfícies em bom estado."), ("IVA", IVA_CURTO)],
        texto=[f"Os valores são indicativos, para obras com acesso fácil. O valor final é confirmado depois de vermos fotografias ou a obra."],
        precos=PRECOS_TERRACO, faq=[("Porque é que o preço por m² desce em áreas grandes?", "Os custos de montagem, deslocação e remates pesam menos quando a área é maior."), FAQ_IVA, FAQ_MIN],
        servico="Impermeabilização de terraços", oferta=("material", "tela_2")),
    "tela-asfaltica-preco": dict(
        titulo="Preço da Tela Asfáltica Aplicada por m² (2026)",
        desc=f"Preço da tela asfáltica aplicada por m² em 2026, com e sem IVA: uma camada, duas camadas e acréscimos. Sem área mínima.",
        eyebrow="PREÇO · TELA ASFÁLTICA", h1="Quanto custa aplicar tela asfáltica?",
        sub="Preço por m² da tela aplicada, com material e mão de obra. Com e sem IVA.",
        sup="cobertura_plana", fotos=["gaia_rolo", "gaia_juntas", "gaia_largo"], precos_topo=True,
        inclui=[("Uma camada", "Paredes enterradas e superfícies protegidas."), ("Duas camadas", "Coberturas e terraços expostos."),
                ("Remoção da tela antiga", "Quando a antiga já não adere."), ("Acessos", "Prédios sem elevador custam mais.")],
        texto=[f"Os valores são indicativos, para obras. O valor final é confirmado depois de vermos a obra."],
        precos=PRECOS_TELA, faq=[("A tela antiga tem de ser retirada?", "Se estiver descolada, com bolhas ou várias camadas sobrepostas, sim. Se estiver aderente, pode servir de base."), FAQ_IVA, FAQ_MIN],
        servico="Aplicação de tela asfáltica", oferta=("material", "tela_2")),
    "impermeabilizacao-lajes": dict(
        titulo="Impermeabilização de Lajes: Preço por m² | Lazar & Souza",
        desc=f"Impermeabilização de lajes de cobertura e de terraços com tela asfáltica ou membrana líquida, em obra nova e renovação. Sem área mínima. Preço por m².",
        eyebrow="LAJES", h1="Impermeabilização de lajes",
        sub="Lajes de cobertura e de terraços, em obra nova e em renovação. Tela asfáltica de uma ou duas camadas, ou membrana líquida.",
        sup="cobertura_plana", fotos=["gaia_largo", "gaia_rolo", "cobertura_mineral", "gaia_juntas", "cobertura_remates"],
        inclui=[("Preparação da laje", "Limpeza, primário e verificação das pendentes para os ralos."), ("Tela ou membrana", "Uma ou duas camadas, conforme a exposição."),
                ("Juntas, ralos e remates", "Encontros com platibandas, muretes e passagens de tubos."), ("Acabamento", "Tela com acabamento mineral quando fica à vista.")],
        texto=["Uma laje bem impermeabilizada depende de duas coisas: a água ter por onde sair (pendentes e ralos) e os pontos singulares estarem bem resolvidos. É aí que a água entra quase sempre, por isso o preço por m² inclui os remates.",
               "Em obra nova, a impermeabilização entra depois das lajes e das pendentes e antes dos pavimentos finais. Em renovação, vemos primeiro fotografias do estado da tela antiga e dos ralos."],
        precos=PRECOS_TELA, faq=[("Qual é a diferença entre impermeabilizar a laje e o terraço?", "É a mesma superfície vista de dois lados: a laje é a base estrutural e o terraço é a área transitável que fica por cima. O sistema depende de a área ficar à vista ou protegida por pavimento."), ("Que sistema usam numa laje de cobertura?", "Normalmente tela asfáltica em duas camadas, com acabamento mineral quando fica à vista. Membrana líquida em zonas com muitos remates."), FAQ_MIN, FAQ_IVA],
        servico="Impermeabilização de lajes", oferta=("material", "tela_2")),
    "impermeabilizacao-armazens-pavilhoes": dict(
        titulo="Impermeabilização de Cobertura de Armazém e Pavilhão | Lazar & Souza",
        desc=f"Impermeabilização de coberturas planas de armazéns e pavilhões sem parar a atividade, por fases, com tela asfáltica. Sem área mínima. Preço por m².",
        eyebrow="ARMAZÉNS E PAVILHÕES", h1="Impermeabilização de cobertura de armazéns e pavilhões",
        sub="Coberturas planas de grande área, feitas por zonas para a atividade continuar. Não fazemos telhados de telha ou de chapa inclinados.",
        sup="cobertura_plana", cliente="empresa", fotos=["gaia_largo", "gaia_rolo", "cobertura_mineral", "gaia_remate", "cobertura_ralo"],
        inclui=[("Escoamento verificado", "Ralos, caleiras e pendentes antes de começar."), ("Obra por zonas", "Cada zona fica protegida ao fim do dia."),
                ("Tela em duas camadas", "Com acabamento mineral quando fica à vista."), ("Remates e equipamentos", "Platibandas, juntas e zonas com equipamentos.")],
        texto=["Em coberturas planas de grande área, o que mais conta é o escoamento e fazer a obra por fases, para o armazém continuar a trabalhar. Os trabalhos são marcados para dias secos.",
               "Acima de 500 m² preparamos a proposta com planeamento por fases. Precisamos de acesso seguro à cobertura (escada fixa ou acesso interior): não fazemos trabalhos em grande altura."],
        precos=PRECOS_TELA, faq=[("É preciso parar o armazém?", "Não. Trabalhamos por zonas e protegemos cada zona ao fim do dia."), ("Fazem coberturas de chapa?", "Fazemos coberturas planas. Telhados inclinados, de telha ou chapa, não fazemos."), FAQ_MIN, FAQ_IVA],
        servico="Impermeabilização de coberturas de armazéns e pavilhões", oferta=("material", "tela_2"),
        wa="Olá, gostaria de uma proposta para impermeabilizar a cobertura plana de um armazém/pavilhão. Tem cerca de [m²] e fica em [localidade]."),
    "reparacao-infiltracoes": dict(
        titulo="Infiltrações em Coberturas e Terraços | Lazar & Souza",
        desc=f"Infiltrações em coberturas planas e terraços de prédios, armazéns e condomínios: renovação completa da impermeabilização.",
        eyebrow="INFILTRAÇÕES", h1="Infiltrações em coberturas e terraços",
        sub=f"Quando a impermeabilização já não protege, renovamos o sistema inteiro. Não fazemos pequenas reparações pontuais.",
        sup="cobertura_plana", fotos=["terraco_passadico", "gaia_remate", "cobertura_ralo"],
        inclui=[("Diagnóstico por fotografias", "Ralos, juntas, remates e estado da tela."), ("Remoção do sistema antigo", "Quando já não adere ou tem várias camadas."),
                ("Nova impermeabilização", "Tela ou membrana em toda a área."), ("Remates", "Onde a água entra mais vezes.")],
        texto=["Uma mancha no teto raramente está por baixo do ponto onde a água entra. Por isso, em coberturas com vários anos, remendar costuma adiar o problema: renovar a impermeabilização em toda a área resolve-o."],
        precos=PRECOS_TELA[:4], faq=[("Fazem reparações pequenas?", f"Não. Fazemos a renovação da impermeabilização em coberturas e áreas planas."), FAQ_IVA, FAQ_ZONA],
        servico="Renovação de impermeabilização com infiltrações", oferta=("material", "tela_2")),
    "humidade-parede-exterior": dict(
        titulo="Humidade em Paredes Exteriores e Enterradas | Lazar & Souza",
        desc=f"Impermeabilização de paredes exteriores até ao 1.º piso e paredes enterradas com humidade. Sem área mínima. Preço por m².",
        eyebrow="PAREDES", h1="Humidade em paredes exteriores e enterradas",
        sub="Paredes encostadas ao terreno, muros e paredes exteriores até ao 1.º piso. Não fazemos trabalhos em grande altura.",
        sup="cave", fotos=["parede_imperalum", "parede_fundacao", "parede_maquina"],
        inclui=[("Origem da humidade", "Terreno, chuva batida ou capilaridade."), ("Paredes enterradas", "Tela asfáltica antes do aterro."),
                ("Paredes exteriores", "Membrana cimentícia ou líquida."), ("Sem grande altura", "Até ao 1.º piso.")],
        texto=["Numa parede enterrada, a água vem do terreno e a solução é pelo lado de fora, antes do aterro. Numa parede exterior, a chuva batida entra por fissuras e juntas: aí usamos membranas cimentícias ou líquidas."],
        precos=[("material", "cimenticia"), ("material", "membrana_liquida"), ("material", "tela_1")],
        faq=[("Fazem fachadas de prédios?", "Só até ao 1.º piso, sem andaimes de grande altura."), FAQ_MIN, FAQ_IVA],
        servico="Impermeabilização de paredes", oferta=("material", "membrana_liquida")),
    "casas-de-banho": dict(
        titulo="Impermeabilização de Casas de Banho | Lazar & Souza",
        desc="Impermeabilização de casas de banho e zonas húmidas interiores antes do revestimento. Serviço à parte, orçamentado depois de vermos fotografias.",
        eyebrow="CASAS DE BANHO", h1="Impermeabilização de casas de banho",
        sub="Zonas de duche, cantos e passagens de tubos, antes do revestimento. É um serviço à parte: orçamentamos depois de ver fotografias.",
        sup=None, fotos=[],
        inclui=[("Antes do revestimento", "Em remodelações e obra nova."), ("Membrana líquida ou cimentícia", "Compatível com a cola e o azulejo."),
                ("Cantos e tubagens", "Com bandas de reforço."), ("Para empreiteiros", "Integrado no planeamento da remodelação.")],
        texto=["Nas coberturas e áreas planas não há área mínima por enquanto. Nas casas de banho só aceitamos obras maiores, como vários apartamentos ou remodelações completas. Não fazemos uma casa de banho isolada, com muitos remates. Envie fotografias, a fase da obra e a localidade."],
        precos=[], faq=[("Conseguem dar preço por m²?", "Nas casas de banho o preço depende sobretudo dos cantos, tubagens e bases de duche, por isso orçamentamos depois de ver fotografias."), FAQ_IVA, FAQ_ZONA],
        servico="Impermeabilização de casas de banho", oferta=None,
        wa="Olá, preciso de impermeabilizar uma casa de banho. A obra fica em [localidade]. Posso enviar fotografias."),
    "empresas": dict(
        titulo="Subempreitada de Impermeabilização para Construtoras | Lazar & Souza",
        desc=f"Subempreitada de impermeabilização para construtoras: coberturas, terraços e paredes enterradas. Com material ou só mão de obra. Sem área mínima.",
        eyebrow="CONSTRUTORAS E EMPREITEIROS", h1="Subempreitada de impermeabilização para construtoras",
        sub="Coberturas, terraços e paredes enterradas, com material e mão de obra ou só a execução. Integrados no planeamento da sua obra.",
        sup="terraco", cliente="empresa", fotos=["aroeira", "parede_maquina", "gaia_obra", "terraco_grua"],
        inclui=[("Proposta por m²", "A partir das medições ou do caderno de encargos."), ("Com material ou só execução", "Como for melhor para a obra."),
                ("Preços sem IVA", "Mostramos sempre o valor sem IVA, o que conta para a sua empresa."), ("Obras grandes", "Já executámos mais de 3.000 m² numa só obra.")],
        texto=["Envie as medições, a planta ou o mapa de quantidades e a data prevista. Respondemos com preço por m², o que está incluído e a disponibilidade.",
               "Procuramos parcerias com construtoras na região de Lisboa e Oeste: proposta rápida, preço por m² claro e cumprimento do planeamento da obra."],
        precos=PRECOS_TELA[:2] + PRECOS_MO + [("material", "membrana_liquida")], faq=[("Como é faturado o IVA?", IVA_LONGO), ("Fazem só a mão de obra?", "Sim, quando a construtora fornece o material. A calculadora tem a opção «só mão de obra» e a tabela mostra o preço por m²."), FAQ_MIN],
        servico="Subempreitada de impermeabilização", oferta=("material", "tela_2"),
        wa="Olá, sou de uma construtora e queria uma proposta de impermeabilização. A obra tem cerca de [m²] e fica em [localidade]. Posso enviar medições.",
        dossier=dict(
            enviar=["Medições ou mapa de quantidades.", "Plantas de cobertura e cortes, com os pormenores de remates (platibandas, soleiras, ralos), se houver.",
                    "Caderno de encargos ou sistema especificado, se houver.", "Localidade da obra e data prevista para a impermeabilização."],
            recebe=["Proposta escrita com o sistema, o preço por m² e o total sem IVA.", "O que está incluído: com material e mão de obra, ou só a execução.", "A disponibilidade para entrar em obra."],
            obra=["Ralos, tubos e passagens colocados antes da impermeabilização.", "Soleiras e caixilharias com altura suficiente para o remate subir acima do pavimento acabado.",
                  "Evitar furar a impermeabilização depois de feita; se for preciso, avisar para rematar."],
            guia=("/guias/planear-impermeabilizacao-obra-nova/", "Guia: como planear a impermeabilização numa obra nova"),
            email=("Pedido de proposta: impermeabilização (construtora)",
                   "Olá,\n\nEmpresa: \nObra (localidade): \nÁrea aproximada (m²): \nTipo: cobertura / terraço / paredes enterradas\nCom material ou só mão de obra: \nData prevista: \n\nSeguem em anexo as medições e as plantas.\n"))),
    "impermeabilizacao-condominios": dict(
        titulo="Impermeabilização de Terraços de Condomínios | Preço por m²",
        desc=f"Impermeabilização de terraços de cobertura e coberturas planas de condomínios. Proposta clara com preço por m² e total para a assembleia. Sem área mínima.",
        eyebrow="CONDOMÍNIOS E ADMINISTRAÇÕES", h1="Impermeabilização de terraços de condomínios",
        sub="Terraços de cobertura e coberturas planas de prédios. Proposta com preço por m² e total, pronta para a assembleia.",
        sup="terraco", cliente="condominio", fotos=["gaia_caso", "cobertura_mineral", "terraco_passadico"],
        inclui=[("Proposta para a assembleia", "Preço por m², total com IVA e o que inclui."), ("Acessos", "Prédios com ou sem elevador."),
                ("Pouco incómodo", "Trabalho no terraço, sem entrar nas frações."), ("Remates e ralos", "Onde as infiltrações começam.")],
        texto=["Em prédios, a infiltração do último andar vem muitas vezes do terraço de cobertura. Uma renovação completa custa menos do que reparações repetidas.",
               "Envie fotografias do terraço e a área aproximada; a administração recebe a proposta por escrito."],
        precos=PRECOS_TERRACO, faq=[("O IVA é de 23%?", "Para condomínios aplica-se a taxa legal: 23%, ou 6% em obras de reparação de habitação quando os materiais não passam de 20% do valor."), FAQ_MIN, FAQ_ZONA],
        servico="Impermeabilização de terraços de condomínios", oferta=("material", "tela_2"),
        wa="Olá, sou da administração de um condomínio e queria uma proposta para impermeabilizar o terraço. Tem cerca de [m²] e fica em [localidade].",
        dossier=dict(
            enviar=["Fotografias do terraço: vista geral, ralos, platibandas e as zonas com problemas.", "Área aproximada em m².", "Localidade e acesso à cobertura (escada, alçapão, elevador)."],
            recebe=["Proposta escrita com o preço por m², o total com IVA e o que está incluído, pronta para a assembleia."],
            obra=["Trabalho no terraço, sem entrar nas frações.", "Datas combinadas com a administração."],
            guia=("/guias/impermeabilizar-terraco-condominio/", "Guia: impermeabilizar o terraço do condomínio"),
            email=("Pedido de proposta: terraço de condomínio",
                   "Olá,\n\nCondomínio (localidade): \nÁrea aproximada do terraço (m²): \nAcesso à cobertura: \n\nSeguem em anexo as fotografias do terraço.\n"))),
    "precos-impermeabilizacao": dict(
        titulo="Preços de Impermeabilização por m² em 2026 | Lazar & Souza",
        desc=f"Tabela de preços de impermeabilização por m² em 2026: tela asfáltica, membrana líquida e cimentícia, com e sem IVA, e acréscimos. Sem área mínima.",
        eyebrow="PREÇOS 2026", h1="Preços de impermeabilização por m²",
        sub="Tabela de preços com e sem IVA, para obras. Para o valor da sua obra, use a calculadora.",
        sup=None, fotos=["gaia_largo", "aroeira", "ericeira"], precos_topo=True,
        inclui=[("Preço base", "Material e mão de obra por m²."), ("Acréscimos", "Somam-se quando se aplicam."),
                ("Escala", "Acima de 200 m² o preço por m² desce ligeiramente."), ("IVA", IVA_CURTO)],
        texto=[f"Os preços são indicativos para obras, com acesso fácil, na zona de Lisboa e Oeste. Os preços são iguais aos da calculadora."],
        precos=PRECOS_TODOS, faq=[FAQ_IVA, FAQ_MIN, ("O preço inclui deslocação?", "Na zona de Sobral de Monte Agraço e Oeste, sim. Nas outras zonas de Lisboa, Margem Sul, Santarém e Ribatejo pode haver um pequeno acréscimo, que a calculadora já inclui. No Algarve, a deslocação é confirmada no orçamento.")],
        servico="Impermeabilização", oferta=("material", "tela_1")),
}

LOCAIS = {
    "sobral-de-monte-agraco": dict(nome="Sobral de Monte Agraço", nova=True,
        freg=["Sobral de Monte Agraço", "Santo Quintino", "Sapataria"],
        fatores=[("A nossa base", "Trabalhamos a partir de Sobral de Monte Agraço: sem custos extra de deslocação no concelho."), ("Moradias e armazéns", "Coberturas planas de armazéns, pavilhões agrícolas e moradias com terraços grandes.")]),
    "alenquer": dict(nome="Alenquer", nova=True,
        freg=["Abrigada e Cabanas de Torres", "Aldeia Galega da Merceana e Aldeia Gavinha", "Alenquer (Santo Estêvão e Triana)", "Carnota", "Carregado e Cadafais", "Meca", "Olhalvo", "Ota", "Ribafria e Pereiro de Palhacana", "Ventosa", "Vila Verde dos Francos"],
        fatores=[("Armazéns e logística", "No Carregado e junto à A1 há muitos armazéns com coberturas planas de grande área."), ("Moradias no interior", "Terraços e anexos em moradias, onde a área total pode ser grande.")]),
    "arruda-dos-vinhos": dict(nome="Arruda dos Vinhos", nova=True,
        freg=["Arranhó", "Arruda dos Vinhos", "Cardosas", "Santiago dos Velhos"],
        fatores=[("Perto da nossa base", "Concelho vizinho de Sobral de Monte Agraço: sem custos extra de deslocação."), ("Moradias e adegas", "Terraços de moradias e coberturas de armazéns agrícolas.")]),
    "vila-franca-de-xira": dict(nome="Vila Franca de Xira", nova=True,
        freg=["Alhandra, São João dos Montes e Calhandriz", "Alverca do Ribatejo e Sobralinho", "Castanheira do Ribatejo e Cachoeiras", "Póvoa de Santa Iria e Forte da Casa", "Vialonga", "Vila Franca de Xira"],
        fatores=[("Indústria e logística", "Armazéns e pavilhões com coberturas planas em Alverca, Castanheira e Vialonga."), ("Prédios e condomínios", "Terraços de cobertura em Póvoa de Santa Iria, Forte da Casa e Vila Franca.")]),
    "mafra": dict(nome="Mafra",
        freg=["Azueira e Sobral da Abelheira", "Carvoeira", "Encarnação", "Enxara do Bispo, Gradil e Vila Franca do Rosário", "Ericeira", "Igreja Nova e Cheleiros", "Mafra", "Malveira e São Miguel de Alcainça", "Milharado", "Santo Isidoro", "Venda do Pinheiro e Santo Estêvão das Galés"],
        fatores=[("Perto do mar", "Na Ericeira e na costa, o vento e a maresia desgastam mais depressa as telas expostas: o acabamento mineral protege-as."), ("Obra feita no concelho", "Terraço de cobertura com cerca de 200 m² na Ericeira.")], fotos=["ericeira", "gaia_largo", "murete"]),
    "torres-vedras": dict(nome="Torres Vedras",
        freg=["A dos Cunhados e Maceira", "Campelos e Outeiro da Cabeça", "Carvoeira e Carmões", "Dois Portos e Runa", "Freiria", "Maxial e Monte Redondo", "Ponte do Rol", "Ramalhal", "Santa Maria, São Pedro e Matacães", "São Pedro da Cadeira", "Silveira", "Turcifal", "Ventosa"],
        fatores=[("Chuva com vento", "No Oeste a chuva vem batida pelo vento e entra sobretudo por remates, platibandas e soleiras."), ("Armazéns e moradias", "Coberturas planas de armazéns e terraços de moradias com grandes áreas.")]),
    "loures": dict(nome="Loures",
        freg=["Bucelas", "Camarate, Unhos e Apelação", "Fanhões", "Loures", "Lousa", "Moscavide e Portela", "Sacavém e Prior Velho", "Santa Iria de Azoia, São João da Talha e Bobadela", "Santo Antão e São Julião do Tojal", "Santo António dos Cavaleiros e Frielas"],
        fatores=[("Prédios e condomínios", "Muitos terraços de cobertura em Sacavém, Moscavide, Portela e Santo António dos Cavaleiros."), ("Indústria", "Armazéns em São João da Talha, Bobadela e Prior Velho com coberturas planas grandes.")]),
    "sintra": dict(nome="Sintra",
        freg=["Agualva e Mira-Sintra", "Algueirão-Mem Martins", "Almargem do Bispo, Pêro Pinheiro e Montelavar", "Cacém e São Marcos", "Casal de Cambra", "Colares", "Massamá e Monte Abraão", "Queluz e Belas", "Rio de Mouro", "São João das Lampas e Terrugem", "Sintra (Santa Maria e São Miguel, São Martinho e São Pedro de Penaferrim)"],
        fatores=[("Humidade e nevoeiro", "Perto da serra as superfícies demoram a secar: marcamos a aplicação para dias secos."), ("Condomínios e caves", "Terraços de prédios em Queluz, Cacém e Algueirão; caves em terrenos inclinados.")]),
    "odivelas": dict(nome="Odivelas", nova=True,
        freg=["Odivelas", "Pontinha e Famões", "Póvoa de Santo Adrião e Olival Basto", "Ramada e Caneças"],
        fatores=[("Prédios e condomínios", "Terraços de cobertura de prédios em Odivelas, Póvoa de Santo Adrião e Ramada."), ("Caves e garagens", "Garagens e caves de condomínios, onde a água entra por paredes enterradas e juntas.")]),
    "amadora": dict(nome="Amadora", em="na", de="da", nova=True,
        freg=["Águas Livres", "Alfragide", "Encosta do Sol", "Falagueira-Venda Nova", "Mina de Água", "Venteira"],
        fatores=[("Prédios e condomínios", "Concelho muito urbano: sobretudo terraços de cobertura de prédios e garagens de condomínios."), ("Comércio e serviços", "Coberturas planas de edifícios de comércio e serviços, por exemplo em Alfragide.")]),
    "lourinha": dict(nome="Lourinhã", em="na", de="da", nova=True,
        freg=["Lourinhã e Atalaia", "Miragaia e Marteleira", "Moita dos Ferreiros", "Reguengo Grande", "Ribamar", "Santa Bárbara", "São Bartolomeu dos Galegos e Moledo", "Vimeiro"],
        fatores=[("Perto do mar", "Em Ribamar e na costa, o vento e a maresia desgastam mais depressa as telas expostas: o acabamento mineral protege-as."), ("Armazéns agrícolas", "Coberturas planas de armazéns e pavilhões agrícolas com grandes áreas.")]),
    "cadaval": dict(nome="Cadaval", em="no", de="do", nova=True,
        freg=["Alguber", "Cadaval e Pêro Moniz", "Lamas e Cercal", "Painho e Figueiros", "Peral", "Vermelha", "Vilar"],
        fatores=[("Armazéns e pavilhões", "Coberturas planas de armazéns e pavilhões agrícolas com grandes áreas."), ("Chuva com vento", "No Oeste a chuva vem batida pelo vento e entra sobretudo por remates, platibandas e soleiras.")]),
    "setubal": dict(nome="Setúbal", freg=[], fatores=[("Zona industrial e porto", "Armazéns e pavilhões com coberturas planas de grande área na zona industrial e portuária."), ("Perto do mar", "Junto ao mar e ao estuário, a humidade e a maresia desgastam mais depressa as telas expostas: o acabamento mineral protege-as.")]),
    "almada": dict(nome="Almada", freg=[], fatores=[("Prédios e condomínios", "Terraços de cobertura e garagens de prédios, onde a água entra por ralos, juntas e remates."), ("Perto do rio e do mar", "O vento e a maresia desgastam mais depressa as telas expostas: o acabamento mineral protege-as.")]),
    "seixal": dict(nome="Seixal", em="no", de="do", freg=[], fatores=[("Prédios e condomínios", "Terraços de cobertura e garagens de condomínios."), ("Armazéns e pavilhões", "Coberturas planas de armazéns e pavilhões com grandes áreas.")]),
    "barreiro": dict(nome="Barreiro", em="no", de="do", freg=[], fatores=[("Zona industrial", "Armazéns e pavilhões com coberturas planas de grande área."), ("Prédios e condomínios", "Terraços de cobertura e garagens de condomínios.")]),
    "montijo": dict(nome="Montijo", em="no", de="do", freg=[], fatores=[("Armazéns e logística", "Coberturas planas de armazéns e pavilhões com grandes áreas."), ("Moradias", "Terraços de moradias onde a área total pode ser grande.")]),
    "palmela": dict(nome="Palmela", freg=[], fatores=[("Armazéns e pavilhões", "Coberturas planas de armazéns e pavilhões industriais e agrícolas com grandes áreas."), ("Moradias", "Terraços e coberturas planas de moradias com grandes áreas.")]),
    "sesimbra": dict(nome="Sesimbra", freg=[], fatores=[("Obra feita no concelho", "Cobertura plana de 25 m² em Sesimbra, mostrada como exemplo do nosso trabalho. O valor mínimo por obra é de 2.000 € sem IVA."), ("Perto do mar", "O vento e a maresia desgastam mais depressa as telas expostas: o acabamento mineral protege-as.")]),
    "cascais": dict(nome="Cascais", freg=[], fatores=[("Prédios e condomínios", "Terraços de cobertura e garagens de condomínios."), ("Perto do mar", "O vento e a maresia desgastam mais depressa as telas expostas: o acabamento mineral protege-as.")]),
    "oeiras": dict(nome="Oeiras", freg=[], fatores=[("Obra feita no concelho", "Terraço de 15 m² em Queijas, mostrado como exemplo do nosso trabalho. O valor mínimo por obra é de 2.000 € sem IVA."), ("Escritórios e condomínios", "Coberturas planas de edifícios de serviços e terraços de condomínios.")]),
    "azambuja": dict(nome="Azambuja", em="na", de="da", freg=[], fatores=[("Armazéns e logística", "Coberturas planas de armazéns e pavilhões com grandes áreas junto à A1."), ("Moradias e quintas", "Terraços e anexos onde a área total pode ser grande.")]),
    "santarem": dict(nome="Santarém", freg=[], fatores=[("Armazéns e pavilhões", "Coberturas planas de armazéns e pavilhões agrícolas e industriais com grandes áreas."), ("Condomínios", "Terraços de cobertura de prédios.")]),
    "caldas-da-rainha": dict(nome="Caldas da Rainha", em="nas", de="das", freg=[], fatores=[("Armazéns e pavilhões", "Coberturas planas de armazéns e pavilhões com grandes áreas."), ("Chuva com vento", "No Oeste a chuva vem batida pelo vento e entra sobretudo por remates, platibandas e soleiras.")]),
    "obidos": dict(nome="Óbidos", em="em", freg=[], fatores=[("Hotelaria e moradias", "Terraços e coberturas planas de unidades hoteleiras e moradias com grandes áreas."), ("Chuva com vento", "No Oeste a chuva vem batida pelo vento e entra sobretudo por remates, platibandas e soleiras.")]),
    "peniche": dict(nome="Peniche", freg=[], fatores=[("Perto do mar", "O vento e a maresia desgastam mais depressa as telas expostas: o acabamento mineral protege-as."), ("Armazéns e pavilhões", "Coberturas planas de armazéns e pavilhões com grandes áreas.")]),
    "leiria": dict(nome="Leiria", freg=[], fatores=[("Armazéns e pavilhões", "Coberturas planas de armazéns e pavilhões industriais com grandes áreas."), ("Condomínios", "Terraços de cobertura de prédios.")]),
    "lisboa": dict(nome="Lisboa", freg=[],
        fatores=[("Edifícios antigos", "Terraços de cobertura com várias camadas antigas: muitas vezes é preciso remover antes de impermeabilizar."), ("Logística na cidade", "Acesso, estacionamento e licença de ocupação da via pública quando há contentor ou andaime.")]),
}
FOTOS_LOCAL = [["gaia_largo", "cobertura_mineral", "terraco_claraboia"], ["gaia_caso", "parede_imperalum", "gaia_rolo"], ["terraco_grua", "gaia_juntas", "aroeira"]]
def titulo_zona(base):
    """Nomes compridos: sem «Terraços e Coberturas», para o título não ser cortado no Google."""
    longo = f"{base}: Terraços e Coberturas"
    return f"{longo if len(longo) <= 62 else base} | Lazar & Souza"


for i, (slug, d) in enumerate(LOCAIS.items()):
    n = d["nome"]
    em = d.get("em", "em")  # "na Amadora", "no Cadaval"
    PAGINAS["impermeabilizacao-" + slug] = dict(
        titulo=titulo_zona(f"Impermeabilização {em} {n}"),
        desc=f"Impermeabilização de coberturas planas, terraços e paredes {em} {n} para construtoras, condomínios e empresas. Sem área mínima.",
        eyebrow=f"IMPERMEABILIZAÇÃO · {n.upper()}", h1=f"Impermeabilização {em} {n}",
        sub=f"Coberturas planas, terraços e paredes {em} {n}, para construtoras, condomínios e empresas. Sem área mínima.",
        sup=None, fotos=d.get("fotos", FOTOS_LOCAL[i % 3]), local=d,
        inclui=[(t, x) for t, x in d["fatores"]] + [("Preço por m² na hora", "Use a calculadora ou envie fotografias pelo WhatsApp.")],
        texto=[], precos=PRECOS_TELA[:3],
        faq=[(f"Fazem obras de impermeabilização {em} {n}?", f"Sim. Fazemos obras de impermeabilização {em} {n}."), FAQ_MIN, FAQ_IVA],
        servico=f"Impermeabilização {em} {n}", oferta=("material", "tela_2"), area=n)

for _s, _p in PAGINAS.items():
    if _s != "casas-de-banho" and FAQ_GARANTIA not in _p["faq"]:
        _p["faq"] = list(_p["faq"]) + [FAQ_GARANTIA]


# ---------------------------------------------------------------- HTML
def figura(k):
    img, cap = F[k]
    w, h = (1200, 675) if img.startswith("caso-") else (600, 450)
    ss = f' srcset="/assets/{img.replace(".webp", "-600.webp")} 600w, /assets/{img} 1200w" sizes="(max-width: 620px) 100vw, 40vw"' if img.startswith("caso-") else ""
    return f'<figure><img src="/assets/{img}"{ss} alt="{e(cap)}" width="{w}" height="{h}" loading="lazy"><figcaption>{e(cap)}</figcaption></figure>'


def minimo_span(t):
    return e(t)


def og_img(chave):
    """Imagem de partilha (1200×630) gerada por scripts/gerar_imagens.py; se faltar, usa a foto geral."""
    if chave and (RAIZ / "assets" / "og" / f"{chave}.jpg").exists():
        return f"{SITE}/assets/og/{chave}.jpg"
    return f"{SITE}/assets/og-lazar-souza.jpg"



# ---------------------------------------------------------------- «Como é feita a obra» (fotografias por fase, scripts/diagramas.py)
COMO_TITULOS = {
    "cobertura": ("Camada a camada", "Do suporte ao acabamento, em fotografias de obra."),
    "terraco": ("Camada a camada", "Num terraço transitável, a tela fica protegida por pavimento ou proteção pesada."),
    "parede": ("Camada a camada", "A impermeabilização fica do lado do terreno, protegida antes do aterro."),
}


def seccao_como(tipo):
    t, intro = COMO_TITULOS[tipo]
    return (f'<section class="h-sec" id="como"><div class="wrap"><h2>Como é feita a obra</h2>'
            f'<p class="h-lead">Veja o que se aplica, por que ordem e para que serve cada camada.</p>{diagramas.bloco(tipo, t, intro)}'
            f'<p><a class="btn outline" href="/como-e-feita-a-obra/">Ver o passo a passo completo</a></p></div></section>\n')


def como_home():
    p = RAIZ / "index.html"
    s = p.read_text(encoding="utf-8")
    t, intro = COMO_TITULOS["cobertura"]
    bloco = ('<!-- como:inicio -->\n<section class="h-sec" id="como"><div class="wrap"><h2>Como é feita a obra</h2>'
             '<p class="h-lead">Sabe o que vai ser aplicado, por que ordem e porquê. Sem surpresas na obra.</p>'
             f'{diagramas.bloco("cobertura", t, intro, nota=True)}'
                          '<p style="margin-top:16px"><a class="btn outline big" href="/como-e-feita-a-obra/">Ver terraços e paredes enterradas</a></p></div></section>\n<!-- como:fim -->')
    if "<!-- como:inicio -->" in s:
        s = re.sub(r"<!-- como:inicio -->.*?<!-- como:fim -->", lambda m: bloco, s, flags=re.S)
    else:
        s = s.replace('<section class="h-sec soft" id="servicos">', bloco + '\n\n<section class="h-sec soft" id="servicos">', 1)
    p.write_text(s, encoding="utf-8")


def pagina_como():
    url = f"{SITE}/como-e-feita-a-obra/"
    titulo = "Como é feita a impermeabilização: passo a passo | Lazar & Souza"
    desc = "Veja em fotografias como se impermeabiliza uma cobertura, um terraço e uma parede enterrada: o que se aplica, por que ordem e porquê."
    crumbs = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Início", "item": SITE + "/"}, {"@type": "ListItem", "position": 2, "name": "Como é feita a obra", "item": url}]}
    wa = WA_BASE + urllib.parse.quote("Olá, vi como fazem a impermeabilização e gostaria de pedir uma proposta. A obra tem cerca de [m²] e fica em [localidade].")
    corpo = ('<section class="h-hero slim h-hero-texto"><div class="wrap"><p class="h-crumbs"><a href="/">Início</a> › Como é feita a obra</p>'
             f'<h1>Como é feita a impermeabilização</h1><p class="h-sub">{e(desc)}</p></div></section>'
             f'<section class="h-sec"><div class="wrap"><h2>Em cinco passos</h2><p class="h-lead">É assim que trabalhamos, e o porquê de cada passo.</p>{diagramas.passos_html()}</div></section>'
             f'<section class="h-sec soft"><div class="wrap"><h2>Cobertura plana</h2>{diagramas.bloco("cobertura", *COMO_TITULOS["cobertura"], nota=False)}</div></section>'
             f'<section class="h-sec"><div class="wrap"><h2>Terraço</h2>{diagramas.bloco("terraco", *COMO_TITULOS["terraco"], nota=False)}</div></section>'
             f'<section class="h-sec soft"><div class="wrap"><h2>Parede enterrada</h2>{diagramas.bloco("parede", *COMO_TITULOS["parede"], nota=True)}</div></section>'
             '<section class="h-sec"><div class="wrap narrow h-artigo"><h2>Cada obra é avaliada</h2>'
             '<p>O sistema certo para a sua obra depende do suporte, dos remates e do sistema que lá está. Envie fotografias e medidas e dizemos-lhe o que aplicar.</p>'
             f'<div class="h-cta"><div><h2>Tem uma obra para orçamentar?</h2><p>Envie medidas e fotografias. Respondemos com preço por m² e total.</p></div>'
             f'<a class="btn whatsapp big wa-direct" data-placement="cta_como" href="{wa}" target="_blank" rel="noopener noreferrer">Pedir proposta pelo WhatsApp</a></div>'
             '<p style="margin-top:14px"><a href="/calculadora/">Calcular o preço por m²</a> · <a href="/assets/apresentacao-lazar-souza.pdf" download>Descarregar a apresentação (PDF)</a></p></div></section>')
    head = cabeca(titulo, desc, url, [crumbs])
    return head + f"<main id=\"conteudo\">\n{corpo}\n</main>\n<footer></footer>\n</body>\n</html>\n"


def gerar_como():
    (RAIZ / "como-e-feita-a-obra").mkdir(exist_ok=True)
    (RAIZ / "como-e-feita-a-obra" / "index.html").write_text(pagina_como(), encoding="utf-8")


def pagina(slug, p):
    url = f"{SITE}/{slug}/"
    wa = WA_BASE + urllib.parse.quote(p.get("wa", "Olá, gostaria de pedir uma proposta de impermeabilização. A obra tem cerca de [m²] e fica em [localidade]."))
    faq_ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in p["faq"]]}
    serv = {"@context": "https://schema.org", "@type": "Service", "name": p["servico"], "serviceType": "Impermeabilização", "url": url,
            "provider": {"@type": "HomeAndConstructionBusiness", "@id": NEGOCIO_ID, "name": "Lazar & Souza", "legalName": EMPRESA["denominacao"], "taxID": EMPRESA["nipc"], "email": EMAIL, "address": {"@type": "PostalAddress", "addressLocality": EMPRESA["localidade"], "addressCountry": "PT"}, "telephone": "+351930446198", "url": SITE + "/"},
            "areaServed": [{"@type": "AdministrativeArea", "name": p.get("area")}] if p.get("area") else [{"@type": "GeoCircle", "geoMidpoint": {"@type": "GeoCoordinates", "latitude": 38.9, "longitude": -9.15}, "geoRadius": "150000"}]}
    if p.get("oferta"):
        serv["offers"] = oferta(*p["oferta"])
    crumbs = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Início", "item": SITE + "/"}, {"@type": "ListItem", "position": 2, "name": p["h1"], "item": url}]}
    calc = ""
    if p.get("sup") is not False and slug != "casas-de-banho":
        attrs = (f' data-superficie="{p["sup"]}"' if p.get("sup") else "") + (f' data-cliente="{p["cliente"]}"' if p.get("cliente") else "")
        calc = (f'<div class="calc" data-calc data-modo="rapido"{attrs}><h2>Preço por m² em 30 segundos</h2><form data-calc-form novalidate><p class="calc-vazio">A carregar a calculadora…</p></form>'
                f'<div class="calc-res" data-calc-result aria-live="polite"></div><div class="calc-acoes" id="calcAcoes" hidden><a class="btn whatsapp big" id="calcWa" data-placement="calculadora_{slug}" href="https://wa.me/351930446198" target="_blank" rel="noopener noreferrer">Pedir proposta pelo WhatsApp</a>'
                f'<a class="btn outline big" href="tel:+351930446198" data-track="phone_calculadora">Ligar</a><a class="btn outline big calc-email" id="calcEmail" href="mailto:geral@lazarsouza.pt">Enviar por email (com plantas)</a></div><p class="calc-legal">Estimativa indicativa, não é orçamento. O WhatsApp abre com os dados preenchidos; só nos chega quando carregar em Enviar.</p>'
                f'<noscript><p class="calc-aviso">A calculadora precisa de JavaScript. Ligue 930 446 198 ou use o WhatsApp.</p></noscript></div>')
    else:
        calc = (f'<div class="calc"><h2>Peça o orçamento</h2><p>Envie fotografias, a fase da obra e a localidade.</p><div class="calc-acoes"><a class="btn whatsapp big wa-direct" data-placement="hero_{slug}" href="{wa}" target="_blank" rel="noopener noreferrer">Enviar fotografias pelo WhatsApp</a>'
                f'<a class="btn outline big" href="tel:+351930446198" data-track="phone_hero">Ligar</a></div></div>')
    fotos = "".join(figura(k) for k in p["fotos"])
    sec_fotos = f'<section class="h-sec" id="obras"><div class="wrap"><h2>Obras reais</h2><div class="h-galeria h-galeria-{min(len(p["fotos"]), 6)}">{fotos}</div></div></section>' if fotos else ""
    inclui = "".join(f"<li><strong>{e(t)}</strong><span>{minimo_span(x)}</span></li>" for t, x in p["inclui"])
    texto = "".join(f"<p>{minimo_span(t)}</p>" for t in p["texto"])
    local = ""
    if p.get("local"):
        d = p["local"]
        fr = f'<p><strong>Freguesias do concelho:</strong> {e("; ".join(d["freg"]))}.</p>' if d["freg"] else (f'<p><strong>Todo o concelho {d.get("de", "de")} {e(d["nome"])}</strong>, sujeito às condições de acesso da obra.</p>' if d["nome"] != "Lisboa" else "<p><strong>Toda a cidade de Lisboa</strong>, sujeito às condições de acesso da obra.</p>")
        local = fr
    precos = ""
    if com_fonte(p["precos"]):
        precos = (f'<section class="h-sec soft" id="precos"><div class="wrap"><h2>Preços de referência por m²</h2><p class="h-lead">Material e mão de obra, para obras com acesso fácil. Preços claros desde o primeiro contacto.</p>'
                  f'{tabela_precos(p["precos"])}<p class="calc-legal">Valores indicativos, não são orçamento. A calculadora junta os acréscimos e o desconto por área. Atualizado em {HOJE}.</p></div></section>')
    faq = "".join(f"<details><summary>{e(q)}</summary><p>{minimo_span(a)}</p></details>" for q, a in p["faq"])
    links = "".join(f'<a href="{u}">{e(t)}</a>' for u, t in LINKS_SERV if u != f"/{slug}/")
    zonas = "".join(f'<a href="/impermeabilizacao-{s}/">{e(d["nome"])}</a>' for s, d in LOCAIS.items() if f"impermeabilizacao-{s}" != slug)
    ordem_precos_topo = p.get("precos_topo")
    corpo = (f'<section class="h-hero slim" id="pedido"><img src="/assets/hero-obra-terraco-1600.webp" srcset="/assets/hero-obra-terraco-800.webp 800w, /assets/hero-obra-terraco-1600.webp 1600w" sizes="100vw" alt="Terraço com tela asfáltica aplicada numa obra" width="1600" height="1200" fetchpriority="high">'
             f'<div class="wrap h-hero-in"><div><p class="h-crumbs"><a href="/">Início</a> › {e(p["h1"])}</p><p class="h-eyebrow">{e(p["eyebrow"])}</p><h1>{e(p["h1"])}</h1><p class="h-sub">{minimo_span(p["sub"])}</p>'
             f'<ul class="h-chips"><li>Sem área mínima</li><li>Preço claro por m²</li><li>Fotografias reais</li></ul>'
             f'<p>Prefere falar? <a class="h-tel" href="tel:+351930446198" data-track="phone_hero">930 446 198</a> · Vinícius Nascimento</p>'
             + ('<p><a class="h-tel" href="/assets/apresentacao-lazar-souza.pdf" download>Descarregar apresentação (PDF, 6 páginas)</a></p>' if slug in ("empresas", "impermeabilizacao-condominios") else "")
             + f'</div>{calc}</div></section>\n')
    corpo += (precos if ordem_precos_topo else sec_fotos)
    corpo += f'<section class="h-sec{" soft" if not ordem_precos_topo else ""}"><div class="wrap"><h2>{"O que inclui" if not p.get("local") else p["local"].get("em", "em").capitalize() + " " + e(p["local"]["nome"])}</h2><ul class="h-inclui">{inclui}</ul>'
    corpo += f'<div class="h-texto" style="margin-top:18px">{texto}{local}</div></div></section>\n'
    if p.get("corte"):
        corpo += seccao_como(p["corte"])
    corpo += (sec_fotos if ordem_precos_topo else precos)
    if p.get("dossier"):
        d = p["dossier"]
        ul = lambda xs: "<ul>" + "".join(f"<li>{e(x)}</li>" for x in xs) + "</ul>"
        mail = "mailto:geral@lazarsouza.pt?subject=" + urllib.parse.quote(d["email"][0]) + "&body=" + urllib.parse.quote(d["email"][1])
        dados = ""
        if slug == "empresas":
            linhas = [("Empresa", EMPRESA["denominacao"]), ("Tipo", EMPRESA["tipo"]), ("Sede", EMPRESA["localidade"]), ("NIPC e matrícula", EMPRESA["nipc"]), ("Capital social", EMPRESA["capital"]),
                      ("Responsável técnico", "Vinícius Nascimento"), ("Contacto", "930 446 198 · geral@lazarsouza.pt")] + list(SOBRE["credenciais"])
            dados = '<h3>Dados da empresa</h3><table class="price-table h-ficha"><tbody>' + "".join(f'<tr><th scope="row">{e(k)}</th><td>{e(v)}</td></tr>' for k, v in linhas) + "</tbody></table>"
        corpo += (f'<section class="h-sec" id="proposta"><div class="wrap narrow h-artigo"><h2>Como pedir a proposta</h2><h3>O que nos enviar</h3>{ul(d["enviar"])}'
                  f'<p><a class="btn outline big" href="{e(mail)}" data-track="email_proposta_{slug}">Enviar por email com anexos</a></p>'
                  f'<h3>O que recebe</h3>{ul(d["recebe"])}<h3>Em obra</h3>{ul(d["obra"])}<p><a href="{d["guia"][0]}">{e(d["guia"][1])}</a></p>{dados}</div></section>\n')
    corpo += f'<section class="h-sec h-faq" id="faq"><div class="wrap narrow"><h2>Perguntas frequentes</h2>{faq}</div></section>\n'
    corpo += (f'<section class="h-sec soft"><div class="wrap"><div class="h-cta"><div><h2>Tem uma obra para orçamentar?</h2><p>Envie medidas e fotografias. Respondemos com preço por m² e total.</p></div>'
              f'<a class="btn whatsapp big wa-direct" data-placement="cta_final" href="{wa}" target="_blank" rel="noopener noreferrer">Pedir proposta pelo WhatsApp</a></div>'
              f'<h2 style="margin-top:28px;font-size:1.2rem">Outros serviços</h2><div class="h-links">{links}</div><h2 style="margin-top:20px;font-size:1.2rem">Zonas</h2><div class="h-links">{zonas}</div>{guias_obras()}</div></section>')
    modulo = '<script type="module" src="/calculadora/widget.mjs?v=20261225b"></script>' if 'data-calc ' in calc or 'data-calc>' in calc else ""
    return f'''<!doctype html>
<html lang="pt-PT">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="referrer" content="strict-origin-when-cross-origin">
<title>{e(curto(p["titulo"]))}</title>
<meta name="description" content="{e(p["desc"])}">
<meta name="robots" content="index,follow,max-image-preview:large">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website"><meta property="og:locale" content="pt_PT"><meta property="og:url" content="{url}">
<meta property="og:title" content="{e(p["titulo"])}"><meta property="og:description" content="{e(p["desc"])}">
<meta property="og:image" content="{og_img((p.get('fotos') or [None])[0])}"><meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#0a2340">
<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
<link rel="preload" as="image" href="/assets/hero-obra-terraco-800.webp" imagesrcset="/assets/hero-obra-terraco-800.webp 800w, /assets/hero-obra-terraco-1600.webp 1600w" imagesizes="100vw">
<link rel="stylesheet" href="/style.css?v=20261207-premium6">
<link rel="stylesheet" href="/calculadora/calc.css?v=20261225b">
<link rel="stylesheet" href="/assets/b2b.css?v=20261225-fotos">
<script type="application/ld+json">{json.dumps(serv, ensure_ascii=False)}</script>
<script type="application/ld+json">{json.dumps(crumbs, ensure_ascii=False)}</script>
<script type="application/ld+json">{json.dumps(faq_ld, ensure_ascii=False)}</script>
</head>
<body class="pagina-b2b">
<header class="header"></header>
<main id="conteudo">
{corpo}
</main>
<footer></footer>
{modulo}
</body>
</html>
'''


def tabela_home():
    p = RAIZ / "index.html"
    s = p.read_text(encoding="utf-8")
    bloco = (f'<!-- precos-referencia:inicio -->\n<section class="h-sec soft" id="precos"><div class="wrap"><h2>Preço médio por m²</h2>'
             f'<p class="h-lead">Material e mão de obra, para obras com acesso fácil. O valor final depende da obra.</p>'
             f'{tabela_precos(PRECOS_TERRACO[:2])}'
             f'<p style="margin-top:14px"><a class="btn whatsapp big" href="#calculadora">Faça o seu orçamento em 30 segundos</a> <a class="btn outline big" href="/precos-impermeabilizacao/">Ver todos os preços</a></p></div></section>\n<!-- precos-referencia:fim -->')
    s = re.sub(r"<!-- precos-referencia:inicio -->.*?<!-- precos-referencia:fim -->", bloco, s, flags=re.S)
    p.write_text(s, encoding="utf-8")


def avaliacoes_home():
    """Secção «O que dizem os clientes» da página inicial, a partir de scripts/avaliacoes.json (avaliações reais do Google, texto original)."""
    d = json.loads((RAIZ / "scripts" / "avaliacoes.json").read_text(encoding="utf-8"))
    itens = d["avaliacoes"][:6]
    M = e(d["perfil_url"])
    n = len(itens)
    cards = "".join(
        f'<a class="h-gcard" href="{M}" target="_blank" rel="noopener noreferrer" aria-label="Ver a avaliação de {e(a["nome"])} no Google Maps">'
        f'<span class="h-gtop"><span class="h-gav" aria-hidden="true">{e(a["nome"][0])}</span><span><b>{e(a["nome"])}</b><small>{e(a["data"])}</small></span></span>'
        f'<span class="h-gstars" role="img" aria-label="{a["estrelas"]} estrelas em 5">{"★" * a["estrelas"]}</span>'
        f'<span class="h-gtxt">{e(a["texto"])}</span><span class="h-gfonte">Avaliação no Google · Ver no Maps</span></a>' for a in itens)
    media = f'{sum(a["estrelas"] for a in itens) / n:.1f}'.replace(".", ",")
    bloco = ('<!-- avaliacoes:inicio -->\n<section class="h-sec soft" id="avaliacoes"><div class="wrap"><div class="h-gcab"><div><h2>O que dizem os clientes</h2>'
             f'<p class="h-gnota"><b>{media}</b> <span class="h-gstars" aria-hidden="true">★★★★★</span> · avaliações no Google</p></div>'
             f'<a class="btn" href="{M}" target="_blank" rel="noopener noreferrer">Ver todas no Google Maps</a></div>'
             f'<div class="h-ggrelha">{cards}</div><p class="h-gmais"><a href="/avaliar/">Deixar uma avaliação</a></p></div></section>\n<!-- avaliacoes:fim -->')
    p = RAIZ / "index.html"
    t = p.read_text(encoding="utf-8")
    t = re.sub(r"<!-- avaliacoes:inicio -->.*?<!-- avaliacoes:fim -->", lambda m: bloco, t, flags=re.S)
    p.write_text(t, encoding="utf-8")


def sitemap():
    urls = ["", "calculadora/"] + [f"{s}/" for s in PAGINAS] + ["sobre-nos/", "como-e-feita-a-obra/", "obras/"] + [f"obras/{s}/" for s in obras_publicadas()] + ["guias/"] + [f"guias/{s}/" for s in GUIAS]
    corpo = "".join(f"  <url><loc>{SITE}/{u}</loc><lastmod>{HOJE}</lastmod></url>\n" for u in urls)
    (RAIZ / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{corpo}</urlset>\n', encoding="utf-8")


def llms():
    linhas = [f"- {linha(g, k)['descricao']}: {n0(faixa(g, k)[0])}–{n0(faixa(g, k)[1])} €/m² sem IVA" + (" (material e mão de obra)" if g == "material" else (" (sem material)" if g == "mo" else " (acréscimo)")) for g, k in com_fonte(PRECOS_TODOS)]
    txt = f"""# Lazar & Souza

> Marca da {EMPRESA['denominacao']} (NIPC {EMPRESA['nipc']}, sede em {EMPRESA['localidade']}). Impermeabilização de coberturas planas, terraços, paredes enterradas para construtoras, condomínios e empresas, em Portugal (Lisboa e Grande Lisboa, Margem Sul, Oeste, Santarém e Ribatejo, e todo o Algarve). Responsável: Vinícius Nascimento (5 anos de experiência). Sem área mínima.

## Factos
- Serviços: coberturas planas, terraços, paredes enterradas, aplicação de tela asfáltica (uma ou duas camadas), membranas líquidas e cimentícias, subempreitada para construtoras. Casas de banho: serviço à parte.
- Não faz: pequenas reparações, telhados de telha ou inclinados, trabalhos em grande altura.
- Mínimo de obra: sem área mínima por enquanto; valor mínimo por obra de 2.000 € sem IVA.
- Obras reais: Vialonga (terraço para campo de jogos, duas camadas de tela asfáltica), Aroeira (mais de 3.000 m² de paredes enterradas, tela Imperalum), Vila Nova de Gaia (terraço sobre garagem, 440 m², duas camadas), Ericeira (terraço de cobertura, cerca de 200 m²).
- Garantia: 5 anos nas obras de impermeabilização executadas.
- IVA: {IVA_LONGO}
- Contacto: +351 930 446 198 (telefone e WhatsApp), geral@lazarsouza.pt. Resposta em 8 a 24 horas.

## Preços indicativos (atualizado em {HOJE}, acesso fácil)
""" + "\n".join(linhas) + f"""
- Áreas maiores têm preço por m² ligeiramente mais baixo (a partir de 200 m², 500 m² e 1000 m²).

## Páginas
- [Calculadora de preço por m²]({SITE}/calculadora/)
- [Preços de impermeabilização por m²]({SITE}/precos-impermeabilizacao/)
""" + "\n".join(f"- [{p['h1']}]({SITE}/{s}/)" for s, p in PAGINAS.items() if s != "precos-impermeabilizacao") + "\n\n## Avaliações de clientes\n" + avaliacoes_llms() + "\n\n## Obras reais\n" + "\n".join(f"- [{a['h1']}]({SITE}/obras/{s}/): " + "; ".join(f"{k}: {v}" for k, v in a["ficha"]) for s, a in obras_publicadas().items()) + "\n\n## Guias\n" + "\n".join(f"- [{a['h1']}]({SITE}/guias/{s}/): {a['resumo']}" for s, a in GUIAS.items()) + "\n"
    (RAIZ / "llms.txt").write_text(txt, encoding="utf-8")



# ---------------------------------------------------------------- obras reais e guias
OBRAS = {
    "vialonga-terraco-campo-de-jogos": dict(
        titulo="Obra: Terraço em Vialonga para Campo de Jogos | Lazar & Souza",
        desc="Impermeabilização de um terraço amplo em Vialonga, para campo de jogos, com duas camadas de tela asfáltica.",
        h1="Terraço em Vialonga para campo de jogos", img="caso-vialonga-terraco.webp",
        ficha=[("Local", "Vialonga"), ("Tipo", "Terraço para campo de jogos"), ("Sistema", "Duas camadas de tela asfáltica")],
        texto=["Terraço amplo impermeabilizado com duas camadas de tela asfáltica.",
               "Numa área grande como esta, a tela é aplicada em faixas sobrepostas e sobe pelos muros à volta."],
        galeria=["vialonga_1", "vialonga_2", "vialonga_3"], galeria_titulo="Fotografias da obra", sup="terraco"),
    "gaia-terraco-garagem-440m2": dict(
        titulo="Obra: Terraço sobre Garagem em Vila Nova de Gaia, 440 m² | Lazar & Souza",
        desc="Impermeabilização de um terraço sobre garagem com 440 m² em Vila Nova de Gaia: duas camadas de tela e acabamento mineral em xisto.",
        h1="Terraço sobre garagem em Vila Nova de Gaia", img="caso-gaia-440m2.webp",
        ficha=[("Local", "Vila Nova de Gaia"), ("Área", "440 m²"), ("Tipo", "Terraço sobre garagem"), ("Sistema", "Duas camadas de tela asfáltica"), ("Acabamento", "Mineral em xisto")],
        texto=["Um terraço sobre garagem tem de aguentar água parada, variações de temperatura e, muitas vezes, passagem. Por isso usámos duas camadas de tela.",
               "A segunda camada tem acabamento mineral em xisto, que protege a tela do sol quando fica à vista."],
        galeria=["gaia_largo", "gaia_obra", "gaia_vista", "gaia_juntas", "gaia_remate"], galeria_titulo="Fotografias da obra", sup="terraco"),
    "ericeira-terraco-cobertura-200m2": dict(
        titulo="Obra: Terraço de Cobertura na Ericeira, cerca de 200 m² | Lazar & Souza",
        desc="Impermeabilização de um terraço de cobertura com cerca de 200 m² na Ericeira (Mafra): tela com fibra de vidro e acabamento mineral em xisto.",
        h1="Terraço de cobertura na Ericeira", img="caso-ericeira-200m2.webp",
        ficha=[("Local", "Ericeira (Mafra)"), ("Área", "Cerca de 200 m²"), ("Tipo", "Terraço de cobertura"), ("Sistema", "Tela com armadura em fibra de vidro"), ("Acabamento", "Mineral em xisto")],
        texto=["Junto ao mar, o vento e a maresia desgastam mais depressa as superfícies expostas. O acabamento mineral protege a tela do sol e do desgaste.",
               "Num terraço comprido com platibandas, os remates laterais são a parte mais importante: é por aí que a água entra mais vezes."],
        galeria=["cobertura_remates", "cobertura_ralo", "murete"], sup="terraco"),
    "queijas-terraco-15m2": dict(
        publicar=True, autorizacao_cliente=True,
        titulo="Obra: Terraço em Queijas, 15 m² | Lazar & Souza",
        desc="Impermeabilização de um terraço de 15 m² em Queijas (Oeiras): tela asfáltica a maçarico, com acabamento mineral. Obra para um cliente particular.",
        h1="Terraço em Queijas", img="caso-queijas-15m2.webp",
        ficha=[("Local", "Queijas (Oeiras)"), ("Cliente", "Particular"), ("Área", "15 m²"), ("Tipo", "Terraço"), ("Sistema", "Tela asfáltica Soprema aplicada a maçarico"), ("Acabamento", "Mineral")],
        data="dezembro de 2026",
        texto=["Obra para um cliente particular. Mostramo-la como exemplo do método: preparação da superfície e tela soldada a maçarico.",
               "As fotografias mostram o antes, a aplicação da tela e o terraço terminado, com acabamento mineral."],
        fases=dict(antes=["queijas_antes_1", "queijas_antes_2"], durante=["queijas_durante_1", "queijas_durante_2"], depois=["queijas_depois_1"]), sup="terraco"),
    "sesimbra-cobertura-plana-25m2": dict(
        publicar=True, autorizacao_cliente=True,
        titulo="Obra: Cobertura Plana em Sesimbra, 25 m² | Lazar & Souza",
        desc="Impermeabilização de uma cobertura plana de 25 m² em Sesimbra com tela asfáltica a maçarico, com remates nas platibandas. Obra para um cliente particular.",
        h1="Cobertura plana em Sesimbra", img="caso-cobertura-25m2.webp",
        ficha=[("Local", "Sesimbra"), ("Cliente", "Particular"), ("Área", "25 m²"), ("Tipo", "Cobertura plana"), ("Sistema", "Tela asfáltica Soprema aplicada a maçarico")],
        data="dezembro de 2026",
        texto=["Cobertura plana com platibandas à volta, impermeabilizada com tela asfáltica aplicada a maçarico, em faixas sobrepostas.",
               "Numa cobertura com platibandas, a tela sobe pelos muretes e os remates laterais são a parte mais importante: é por aí que a água entra mais vezes. Esta obra foi para um cliente particular e serve de exemplo do nosso trabalho."],
        fases=dict(antes=["cob35_antes_1"], durante=["cob35_durante_1", "cob35_durante_2"], depois=["cob35_depois_1", "cob35_depois_2", "cob35_depois_3"]), sup="cobertura_plana"),
    "aroeira-paredes-enterradas": dict(
        titulo="Obra: Paredes Enterradas na Aroeira, mais de 3.000 m² | Lazar & Souza",
        desc="Impermeabilização de mais de 3.000 m² de paredes enterradas na Aroeira, com tela Imperalum com armadura em poliéster.",
        h1="Paredes enterradas na Aroeira", img="caso-aroeira-3000m2.webp",
        ficha=[("Local", "Aroeira"), ("Área", "Mais de 3.000 m²"), ("Tipo", "Paredes enterradas"), ("Sistema", "Tela Imperalum com armadura em poliéster"), ("Estado", "Em execução")],
        texto=["Obra nova com grande área de paredes em contacto com o terreno. A tela é aplicada antes do aterro, no planeamento da construtora.",
               "Numa parede enterrada, a água vem do terreno e exerce pressão: a impermeabilização tem de ser contínua, bem soldada nas sobreposições e rematada junto à fundação."],
        galeria=["parede_maquina", "parede_imperalum", "parede_fundacao"], sup="cave"),
}

# ---------------------------------------------------------------- modelo de obra nova (guia: docs/modelo-obra.md)
# Copiar este bloco para dentro de OBRAS, com um slug novo («localidade-tipo-area»), e preencher só com dados reais.
# Enquanto publicar=False a obra não gera página, não entra no sitemap, no índice, no llms.txt nem no PDF.
# Para publicar=True é obrigatório autorizacao_cliente=True (autorização escrita do cliente guardada no Drive, nunca aqui).
# Campos opcionais (ficam escondidos se vazios): tipo_cliente, data, duracao, fases (antes/durante/depois).
MODELO_OBRA = dict(
    publicar=False, autorizacao_cliente=False,
    titulo="Obra: [Tipo] em [Localidade], [área] m² | Lazar & Souza",
    desc="Impermeabilização de [tipo] com [área] m² em [localidade]: [sistema] e [acabamento].",
    h1="[Tipo] em [Localidade]", img="caso-[localidade]-[area]m2.webp",
    ficha=[("Local", "[Concelho]"), ("Área", "[área] m²"), ("Tipo", "[cobertura plana / terraço / cave]"), ("Sistema", "[sistema e marca]"), ("Acabamento", "[acabamento]")],
    tipo_cliente="[Construtora / Condomínio / Empresa]", data="[mês e ano]", duracao="[n.º de dias]",
    texto=["[O problema ou o pedido: o que o cliente precisava.]", "[A solução: porque escolhemos este sistema e o ponto mais difícil da obra.]"],
    fases=dict(antes=["[chave F]"], durante=["[chave F]"], depois=["[chave F]"]),
    sup="terraco",
)


# Texto alternativo das fotos de capa das obras: só o que a fotografia mostra (nada inventado).
ALT_OBRA = {
    "vialonga-terraco-campo-de-jogos": "Terraço amplo em Vialonga com tela asfáltica aplicada em faixas",
    "aroeira-paredes-enterradas": "Paredes enterradas impermeabilizadas com tela Imperalum, em obra na Aroeira",
    "gaia-terraco-garagem-440m2": "Terraço sobre garagem com tela asfáltica e acabamento mineral, com o rio ao fundo, em Vila Nova de Gaia",
    "ericeira-terraco-cobertura-200m2": "Terraço de cobertura com tela e acabamento mineral em xisto, na Ericeira",
    "queijas-terraco-15m2": "Terraço de 15 m² com tela asfáltica e acabamento mineral, em Queijas",
    "sesimbra-cobertura-plana-25m2": "Cobertura plana com tela asfáltica aplicada em faixas e remates nas platibandas, em Sesimbra",
}


def obras_publicadas():
    """Obras antigas (sem o campo publicar) e obras novas com publicar=True e autorização do cliente."""
    out = {}
    for s, a in OBRAS.items():
        if not a.get("publicar", True):
            continue
        if "publicar" in a and a.get("autorizacao_cliente") is not True:
            raise SystemExit(f"Obra «{s}»: publicar=True exige autorizacao_cliente=True (autorização escrita do cliente).")
        textos = [a["titulo"], a["desc"], a["h1"], a.get("tipo_cliente", ""), a.get("data", ""), a.get("duracao", "")] + [x for par in a["ficha"] for x in par] + a["texto"]
        if any(re.search(r"\[[^\]]+\]", str(t)) for t in textos):
            raise SystemExit(f"Obra «{s}»: ainda tem campos do modelo por preencher ([...]).")
        out[s] = a
    return out

GUIAS = {
    "tela-asfaltica-ou-membrana-liquida": dict(
        titulo="Tela Asfáltica ou Membrana Líquida: Qual Escolher? | Lazar & Souza",
        desc="Tela asfáltica ou membrana líquida numa cobertura plana ou terraço: diferenças, quando usar cada uma e preço por m².",
        h1="Tela asfáltica ou membrana líquida: qual escolher?", sup="cobertura_plana",
        resumo="Em coberturas planas e terraços grandes, a tela asfáltica em duas camadas é normalmente a opção mais económica e robusta. A membrana líquida compensa quando há muitos remates, equipamentos ou formas irregulares.",
        secoes=[("Tela asfáltica", ["Rolos de betume modificado com armadura (poliéster ou fibra de vidro), soldados a maçarico, em uma ou duas camadas.", "Boa em áreas grandes e regulares. Com acabamento mineral pode ficar à vista; sem acabamento, precisa de proteção."]),
                ("Membrana líquida", ["Produto aplicado a rolo, trincha ou projeção, que forma uma película contínua sem juntas.", "Boa em superfícies com muitos tubos, maciços, caleiras ou claraboias, onde soldar tela à volta de cada ponto é demorado."]),
                ("O que pesa mais do que o material", ["Preparação da superfície, remoção do sistema antigo e remates. Um bom material mal rematado infiltra.", "A durabilidade depende do produto concreto: peça sempre a ficha técnica do sistema proposto."])],
        precos=[("material", "tela_1"), ("material", "tela_2"), ("material", "membrana_liquida")],
        faq=[("Posso aplicar membrana líquida sobre tela antiga?", "Depende do estado e da compatibilidade dos produtos. Se a tela antiga estiver descolada ou com bolhas, tem de ser removida."), ("Qual dura mais?", "Depende do produto, da espessura e da exposição. Compare as fichas técnicas dos sistemas propostos.")]),
    "quanto-custa-impermeabilizar-2026": dict(
        titulo="Quanto Custa Impermeabilizar uma Cobertura ou Terraço em 2026 | Lazar & Souza",
        desc="Preço por m² para impermeabilizar coberturas planas e terraços em obras: sem e com IVA, e o que faz o preço subir.",
        h1="Quanto custa impermeabilizar uma cobertura ou terraço em 2026", sup="terraco",
        resumo="em obras, o preço depende sobretudo do sistema (tela asfáltica em uma ou duas camadas, ou membrana líquida), do acesso e do estado da superfície. Aqui ficam os valores por m², sem e com IVA, e o que os faz mudar.",
        secoes=[("Como lemos os preços", ["Os valores são por m², com material e mão de obra, para obras com acesso fácil. Mostramos primeiro o preço sem IVA e depois com IVA a 23%.", "São valores de referência, não são orçamento. O valor final confirma-se depois de vermos a obra."]),
                ("O que faz o preço subir", ["Acesso difícil: um prédio sem elevador obriga a subir o material à mão. Se for preciso andaime ou plataforma, avaliamos a segurança e os meios antes de dar qualquer preço.", "Remoção do sistema antigo: depende da quantidade de tela ou membrana, do contentor e dos meios, por isso é orçamentada à parte.", "Remates: tubos, claraboias, muretes e soleiras dão mais trabalho do que uma área aberta.", "Localização e urgência: fora do distrito de Lisboa pode haver deslocação, e uma infiltração ativa pode pedir diagnóstico antes da obra."]),
                ("O que faz o preço descer", ["Obras maiores: o desconto por área é pequeno, porque a maior parte do custo é variável (tela e aplicação), mas existe a partir dos 200 m².", "Só mão de obra: se o material for fornecido pela empresa construtora ou pelo cliente, o preço por m² é bastante mais baixo."]),
                ("Referência de mercado", ["Para ter um termo de comparação: o portal habitissimo.pt indica, para impermeabilização de terraços, uma média de cerca de 52,5 € por m², com valores entre 45 e 60 € por m² (consultado em 15/12/2026).", "É uma média geral de pedidos de orçamento. Ao comparar propostas, confirme sempre o sistema (uma ou duas camadas de tela), o que está incluído (remates, remoção do sistema antigo) e se o preço é com ou sem IVA."]),
                ("Como pedir um valor mais exato", ["Use a calculadora do site, com a superfície, a área, a localização e para quem é a obra. Pode também enviar fotografias e medidas por WhatsApp para uma estimativa mais rápida."])],
        precos=[("material", "tela_1"), ("material", "tela_2"), ("material", "membrana_liquida"), ("acesso", "escadas")],
        faq=[("O preço inclui IVA?", "A tabela mostra os dois valores: primeiro sem IVA e depois com IVA a 23%."), ("Há um valor mínimo por obra?", "Sim: 2.000 € sem IVA por obra. Abaixo desse valor não fazemos orçamento automático.")]),
    "impermeabilizar-terraco-condominio": dict(
        titulo="Terraço do Condomínio: Quem Paga a Impermeabilização",
        desc="O terraço de cobertura é parte comum do prédio. Quem paga a impermeabilização, como aprovar em assembleia e o que pedir nas propostas.",
        h1="Impermeabilizar o terraço do condomínio: quem paga e como aprovar", sup="terraco", cliente="condominio",
        resumo="O terraço de cobertura é parte comum do prédio, mesmo quando só uma fração o usa. A obra é normalmente decidida em assembleia e paga pelos condóminos na proporção da permilagem, com exceções.",
        secoes=[("O terraço é parte comum", ["O Código Civil considera partes comuns «o telhado ou os terraços de cobertura, ainda que destinados ao uso de qualquer fração» (art. 1421.º, n.º 1, alínea b))."]),
                ("Quem paga", ["As despesas de conservação das partes comuns são pagas pelos condóminos na proporção do valor das frações (art. 1424.º, n.º 1).", "Há regras próprias para partes comuns que servem só alguns condóminos (art. 1424.º, n.º 3). Em caso de dúvida, confirme com a administração ou um jurista."]),
                ("Urgências", ["Reparações indispensáveis e urgentes podem ser feitas por iniciativa de qualquer condómino quando o administrador não o faça (art. 1427.º)."]),
                ("Como preparar a assembleia", ["Fotografias e descrição das infiltrações.", "Duas ou três propostas comparáveis: mesma área, mesmo sistema, mesmos remates.", "Preço por m² e total com IVA, prazo, condições de pagamento e garantia escrita."])],
        precos=[("material", "tela_2"), ("acesso", "escadas")],
        faq=[("O condómino do último andar paga tudo?", "Em regra não: o terraço de cobertura é parte comum. Há exceções para partes de uso exclusivo; confirme com a administração."), ("Que IVA se aplica?", "A taxa legal: 23%, ou 6% em obras de reparação em habitação quando a lei o permite.")]),
    "infiltracao-teto-ultimo-andar": dict(
        titulo="Infiltração no Teto do Último Andar: Vem do Terraço?",
        desc="Manchas e humidade no teto do último piso: como perceber se a água vem do terraço de cobertura, o que fotografar e o que fazer a seguir num prédio.",
        h1="Infiltração no teto do último andar: como saber se vem do terraço", sup="terraco", cliente="condominio",
        resumo="Quando aparecem manchas no teto do último piso depois de chover, a origem mais comum é o terraço ou a cobertura por cima, sobretudo junto a ralos, platibandas, juntas e soleiras. Mas também pode ser uma canalização ou condensação, e aí impermeabilizar o terraço não resolve. Fotografias das duas zonas ajudam a separar os casos.",
        secoes=[("Sinais de que a água vem do terraço", ["A mancha aparece ou cresce depois de chover e seca com o tempo seco.", "Fica perto de paredes exteriores e cantos, ou por baixo de ralos e caleiras.", "No terraço há água parada, fissuras, tela levantada ou remates descolados."]),
                ("Quando pode não ser o terraço", ["Manchas que aparecem sem chuva, por exemplo por baixo de casas de banho ou cozinhas, podem vir de canalizações.", "Bolor em cantos frios, sobretudo no inverno e com pouca ventilação, pode ser condensação."]),
                ("O que fotografar", ["O teto com a mancha, de perto e de longe.", "O terraço por cima: vista geral, ralos, platibandas, soleiras e juntas.", "Se possível, logo depois de chover."]),
                ("Próximos passos num prédio", ["O terraço de cobertura é parte comum do prédio: informe a administração do condomínio.", "Peça propostas comparáveis: a mesma área, o mesmo sistema e os mesmos remates incluídos."])],
        precos=[("material", "tela_2"), ("acesso", "escadas")],
        faq=[("A mancha pode aparecer longe do ponto onde a água entra?", "Pode. A água pode correr por baixo da impermeabilização ou pela laje antes de aparecer no teto. Por isso pedimos fotografias do teto e do terraço."),
             ("Pintar o teto resolve?", "Não. Se a água vem do terraço, a mancha volta enquanto a entrada de água não for corrigida."),
             ("Fazem a reparação de só um canto do terraço?", f"Não fazemos pequenas reparações. Trabalhamos em terraços e coberturas.")]),
    "rececao-obra-impermeabilizacao": dict(
        titulo="Receção de Obra de Impermeabilização: Checklist",
        desc="O que verificar no fim de uma obra de impermeabilização de terraço ou cobertura antes de a dar por concluída: remates, ralos, teste de alagamento e documentos.",
        h1="Receção da obra de impermeabilização: o que verificar antes de fechar", sup="cobertura_plana", cliente="condominio",
        resumo="No fim da obra, os pontos a ver são os mesmos onde a água costuma entrar: remates em platibandas e soleiras, ralos e juntas. Antes de tapar com pavimento ou proteção, é prática comum fazer um teste de alagamento. E vale a pena ficar com a descrição do sistema aplicado por escrito.",
        secoes=[("Remates e pontos singulares", ["A tela sobe nas platibandas, muretes e soleiras e está bem colada no topo, sem pontas levantadas.", "Ralos e tubos estão rematados à volta, sem rugas nem falhas.", "As sobreposições entre faixas de tela estão contínuas e bem soldadas."]),
                ("Escoamento", ["Depois de chover, ou com água de uma mangueira, a água corre para os ralos e não fica parada em zonas grandes.", "Ralos e caleiras estão limpos e desentupidos."]),
                ("Teste de alagamento", ["Antes de colocar pavimento ou proteção, é prática comum encher a cobertura com água durante algum tempo e verificar por baixo se aparece humidade.", "Se a impermeabilização fica à vista, observe o comportamento depois das primeiras chuvas."]),
                ("Documentos a pedir", ["Descrição do sistema aplicado: materiais, número de camadas e acabamento.", "Fichas técnicas dos materiais usados.", "Fatura e, se tiver sido acordada, a garantia por escrito.", "Fotografias de antes, durante e depois."])],
        precos=[("material", "tela_2")],
        faq=[("Quando devo fazer o teste de alagamento?", "Antes de tapar a impermeabilização com pavimento ou proteção, porque depois é muito mais difícil corrigir."),
             ("A impermeabilização pode ficar à vista?", "Pode, com tela autoprotegida com acabamento mineral ou com proteção adequada. Num terraço transitável leva pavimento ou proteção por cima."),
             ("O que fazer se aparecer humidade depois da obra?", "Fotografar o local e a data e contactar logo quem fez a obra, para verificar os remates e ralos dessa zona.")]),
    "comparar-orcamentos-impermeabilizacao": dict(
        titulo="Como Comparar Orçamentos de Impermeabilização (Checklist)",
        desc="O que deve constar num orçamento de impermeabilização para comparar propostas: área, sistema, remoção, remates, acabamento, prazo, garantia e IVA.",
        h1="Como comparar orçamentos de impermeabilização", sup=None,
        resumo="Dois orçamentos só são comparáveis se tiverem a mesma área, o mesmo sistema e os mesmos trabalhos incluídos. Use esta lista antes de decidir.",
        secoes=[("O que tem de estar escrito", ["Área medida em m² e como foi medida.", "Sistema e produto: tela de uma ou duas camadas, membrana líquida ou cimentícia, com marca e ficha técnica.", "Preparação: limpeza, primário e remoção do sistema antigo.", "Remates, platibandas, soleiras e juntas incluídos.", "Acabamento: mineral, ou o que estiver especificado.", "Prazo, condições de pagamento, garantia escrita e IVA."]),
                ("Sinais de alerta", ["Preço por m² muito abaixo sem explicar a preparação.", "Proposta sem marca nem sistema.", "Remates e ralos «a orçamentar depois»."])],
        precos=[("material", "tela_1"), ("material", "tela_2"), ("material", "membrana_liquida")],
        faq=[("Porque é que os preços variam tanto?", "Sobretudo pela preparação, remoção do sistema antigo, remates e acessos, não tanto pelo material."), ("Vale a pena a proposta mais barata?", "Só se incluir o mesmo que as outras. Compare linha a linha.")]),
    "paredes-enterradas-obra-nova": dict(
        titulo="Paredes Enterradas em Obra Nova: como Impermeabilizar",
        desc="Quando impermeabilizar paredes enterradas numa obra nova, que sistema usar e o que coordenar com a construtora antes do aterro.",
        h1="Paredes enterradas em obra nova: quando e como impermeabilizar", sup="cave", cliente="empresa",
        resumo="A impermeabilização de paredes enterradas faz-se pelo lado de fora, depois da betonagem e antes do aterro. Depois do aterro, a reparação é muito mais cara.",
        secoes=[("Quando", ["Com as paredes betonadas e secas, antes do aterro.", "Combinar com a construtora a sequência: impermeabilização, proteção e drenagem, aterro."]),
                ("Como", ["Limpeza da parede, primário e tela asfáltica com armadura em poliéster, soldada a maçarico, com sobreposições.", "Remate no encontro com a fundação e nas juntas de betonagem.", "Proteção da tela antes do aterro, para não ser danificada."]),
                ("Drenagem", ["Em terrenos com água, a impermeabilização é complementada por drenagem junto à fundação, definida no projeto."])],
        precos=[("material", "tela_1"), ("material", "tela_2")],
        faq=[("Uma ou duas camadas?", "Depende do projeto e da presença de água no terreno. Em zonas com água sob pressão usa-se normalmente sistema reforçado."), ("Fazem só a mão de obra?", "Sim, quando a construtora fornece o material.")]),
}

GUIAS.update({
    "coberturas-armazens-pavilhoes": dict(
        titulo="Impermeabilização de Coberturas de Armazéns e Pavilhões | Lazar & Souza",
        desc="Como impermeabilizar a cobertura plana de um armazém ou pavilhão sem parar a atividade: sistema, fases, escoamento e preço por m².",
        h1="Coberturas planas de armazéns e pavilhões: como impermeabilizar", sup="cobertura_plana", cliente="empresa",
        resumo="Em coberturas planas de grande área, o que mais conta é o escoamento (pendentes, caleiras e ralos) e fazer a obra por fases, para o armazém continuar a trabalhar. A tela asfáltica em duas camadas é a solução mais usada.",
        secoes=[("Antes de começar", ["Ver por onde entra a água: ralos entupidos, caleiras, juntas de dilatação e encontros com platibandas são os pontos habituais.", "Medir a área e confirmar o acesso à cobertura (escada fixa ou acesso interior). Não fazemos trabalhos em grande altura."]),
                ("Por fases, sem parar a atividade", ["A cobertura é dividida em zonas. Cada zona fica impermeabilizada no mesmo dia ou protegida ao fim do dia, para não entrar água durante a obra.", "Os trabalhos são marcados para dias secos."]),
                ("Escoamento", ["Água parada estraga qualquer sistema. O escoamento tem de estar resolvido antes de impermeabilizar."]),
                ("Sistema", ["Normalmente duas camadas de tela asfáltica, com a segunda autoprotegida com acabamento mineral. Em zonas com muitos equipamentos, membrana líquida à volta dos pontos difíceis."])],
        precos=[("material", "tela_2"), ("mo", "tela_2")],
        faq=[("É preciso parar o armazém?", "Não. Trabalhamos por zonas e protegemos cada zona ao fim do dia."), ("Fazem coberturas de chapa?", "Fazemos coberturas planas. Telhados inclinados, de telha ou chapa, não fazemos.")]),
    "planear-impermeabilizacao-obra-nova": dict(
        titulo="Planear a Impermeabilização numa Obra Nova (para Construtoras)",
        desc="Quando entra a impermeabilização no planeamento de uma obra nova, o que enviar para a proposta e como coordenar com as outras especialidades.",
        h1="Como planear a impermeabilização numa obra nova", sup="terraco", cliente="empresa",
        resumo="A impermeabilização tem momentos certos no planeamento: paredes enterradas antes do aterro, coberturas e terraços depois das lajes e antes dos pavimentos e caixilharias finais. Planear cedo evita refazer trabalho.",
        secoes=[("Quando entra no planeamento", ["Paredes enterradas: depois da betonagem e antes do aterro.", "Coberturas e terraços: depois das lajes e das pendentes, antes da proteção, do pavimento e dos remates de caixilharia."]),
                ("O que enviar para a proposta", ["Mapa de quantidades ou medições, plantas de cobertura e cortes, pormenores de remates (platibandas, soleiras, ralos) e a data prevista.", "Com isto respondemos com preço por m², total e o que está incluído; com material ou só mão de obra."]),
                ("Coordenação com as outras especialidades", ["Ralos, tubos e passagens colocados antes da impermeabilização.", "Soleiras e caixilharias com altura suficiente para o remate subir acima do pavimento acabado.", "Evitar furar a impermeabilização depois de feita; se for preciso, avisar para rematar."]),
                ("Verificar antes de tapar", ["É prática comum fazer um teste de alagamento (encher a cobertura com água e verificar) antes da proteção ou do pavimento."])],
        precos=[("material", "tela_2"), ("mo", "tela_1"), ("mo", "tela_2")],
        faq=[("Com quanto tempo de antecedência devo pedir?", "Assim que houver medições. Quanto mais cedo, mais fácil encaixar as datas no planeamento da obra."), ("Fazem só a mão de obra?", "Sim, quando a construtora fornece o material.")]),
    "manutencao-terraco-condominio": dict(
        titulo="Manutenção do Terraço do Condomínio: Evitar Infiltrações",
        desc="O que a administração de um condomínio deve verificar no terraço de cobertura para evitar infiltrações, e quando é altura de renovar a impermeabilização.",
        h1="Manutenção do terraço do condomínio: o que verificar", sup="terraco", cliente="condominio",
        resumo="A maior parte das infiltrações em terraços de cobertura começa em ralos entupidos e remates danificados. Uma verificação simples antes do outono e depois de tempestades evita muitas reparações.",
        secoes=[("O que verificar", ["Ralos e caleiras limpos, sem folhas nem terra.", "Remates junto às platibandas, muretes e soleiras: sem fissuras nem tela descolada.", "Água parada depois da chuva: indica pendentes a corrigir.", "Plantas a crescer em juntas ou cantos: as raízes danificam a impermeabilização."]),
                ("Quando fazer", ["Antes do outono e depois de tempestades fortes. Registar com fotografias, para comparar de ano para ano."]),
                ("Sinais de que é preciso renovar", ["Manchas no teto do último andar depois da chuva, bolhas ou tela descolada em várias zonas, ou reparações repetidas no mesmo sítio."]),
                ("Cuidados", ["Não furar o terraço para fixar antenas, toldos ou equipamentos sem rematar a impermeabilização.", "Não usar ferramentas cortantes na limpeza."])],
        precos=[("material", "tela_2"), ("acesso", "escadas")],
        faq=[("A limpeza dos ralos é connosco?", "Não fazemos manutenções pequenas. Fazemos a renovação da impermeabilização."), ("Quem paga a renovação?", "Em regra os condóminos, na proporção da permilagem, porque o terraço de cobertura é parte comum. Veja o guia sobre o terraço do condomínio.")]),
})


def pagina_artigo(caminho, a, tipo):
    url = f"{SITE}/{caminho}/"
    crumbs_nome, crumbs_url = ("Obras", "/obras/") if tipo == "obra" else ("Guias", "/guias/")
    crumbs = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Início", "item": SITE + "/"}, {"@type": "ListItem", "position": 2, "name": crumbs_nome, "item": SITE + crumbs_url},
        {"@type": "ListItem", "position": 3, "name": a["h1"], "item": url}]}
    lds = [crumbs]
    corpo = ""
    if tipo == "obra":
        lds.append({"@context": "https://schema.org", "@type": "WebPage", "name": a["h1"], "url": url, "description": a["desc"], "image": f"{SITE}/assets/{a['img']}",
                    "about": {"@type": "Service", "serviceType": "Impermeabilização", "provider": {"@id": NEGOCIO_ID}}})
        extra = [(n, a[c]) for c, n in (("tipo_cliente", "Cliente"), ("data", "Data"), ("duracao", "Duração")) if a.get(c)]
        ficha = "".join(f"<tr><th scope=\"row\">{e(k)}</th><td>{e(v)}</td></tr>" for k, v in a["ficha"] + extra)
        corpo += (f'<section class="h-sec"><div class="wrap h-obra"><figure class="h-caso"><img src="/assets/{a["img"]}" alt="{e(a["h1"])}" srcset="/assets/{a["img"].replace(".webp", "-600.webp")} 600w, /assets/{a["img"]} 1200w" sizes="(max-width: 980px) 100vw, 55vw" width="1200" height="675" loading="lazy" decoding="async"></figure>'
                  f'<div><h2>Ficha da obra</h2><table class="price-table h-ficha"><tbody>{ficha}</tbody></table><div class="h-texto">{"".join(f"<p>{e(t)}</p>" for t in a["texto"])}</div></div></div></section>')
        fases = [(t, a.get("fases", {}).get(c)) for c, t in (("antes", "Antes"), ("durante", "Durante a obra"), ("depois", "Depois"))]
        if any(ks for _, ks in fases):
            corpo += ('<section class="h-sec soft"><div class="wrap"><h2>Antes, durante e depois</h2>'
                      + "".join(f'<h3>{t}</h3><div class="h-galeria h-galeria-{len(ks)}">{"".join(figura(k) for k in ks)}</div>' for t, ks in fases if ks) + '</div></section>')
        if a.get("galeria"):
            corpo += (f'<section class="h-sec soft"><div class="wrap"><h2>{e(a.get("galeria_titulo", "Outras fotografias de obras semelhantes"))}</h2><div class="h-galeria h-galeria-{len(a["galeria"])}">{"".join(figura(k) for k in a["galeria"])}</div></div></section>')
    else:
        lds.append({"@context": "https://schema.org", "@type": "Article", "headline": a["h1"], "description": a["desc"], "url": url, "inLanguage": "pt-PT", "dateModified": HOJE,
                    "author": {"@type": "Person", "name": "Vinícius Nascimento"}, "publisher": {"@id": NEGOCIO_ID}, "image": f"{SITE}/assets/foto-real-20260915-162914.jpeg"})
        lds.append({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": r}} for q, r in a["faq"]]})
        sec = "".join(f'<h2>{e(t)}</h2>' + (f'<ul>{"".join(f"<li>{e(x)}</li>" for x in ps)}</ul>' if len(ps) > 1 else f"<p>{e(ps[0])}</p>") for t, ps in a["secoes"])
        tab = f'<h2>Preço por m² (referência)</h2>{tabela_precos(a["precos"])}' if com_fonte(a["precos"]) else ""
        faq = "".join(f"<details><summary>{e(q)}</summary><p>{e(r)}</p></details>" for q, r in a["faq"])
        corpo += (f'<section class="h-sec"><div class="wrap narrow h-artigo"><p class="h-resumo"><strong>Resumo:</strong> {e(a["resumo"])}</p>{sec}{tab}'
                  f'<p class="calc-legal">Atualizado em {HOJE}. Informação geral; não substitui o projeto nem aconselhamento jurídico.</p></div></section>'
                  f'<section class="h-sec soft h-faq"><div class="wrap narrow"><h2>Perguntas frequentes</h2>{faq}</div></section>')
    attrs = (f' data-superficie="{a["sup"]}"' if a.get("sup") else "") + (f' data-cliente="{a["cliente"]}"' if a.get("cliente") else "")
    calc = (f'<section class="h-sec" id="pedido"><div class="wrap"><div class="calc" data-calc data-modo="rapido"{attrs} style="max-width:760px;margin:0 auto"><h2>{"Tem uma obra semelhante? Veja o preço por m²" if tipo == "obra" else "Quanto custaria na sua obra?"}</h2>'
            f'<form data-calc-form novalidate><p class="calc-vazio">A carregar a calculadora…</p></form><div class="calc-res" data-calc-result aria-live="polite"></div>'
            f'<div class="calc-acoes" id="calcAcoes" hidden><a class="btn whatsapp big" id="calcWa" data-placement="calculadora_{tipo}" href="https://wa.me/351930446198" target="_blank" rel="noopener noreferrer">Pedir proposta pelo WhatsApp</a>'
            f'<a class="btn outline big" href="tel:+351930446198" data-track="phone_calculadora">Ligar</a><a class="btn outline big calc-email" id="calcEmail" href="mailto:geral@lazarsouza.pt">Enviar por email (com plantas)</a></div>'
            f'<p class="calc-legal">Estimativa indicativa, não é orçamento. O WhatsApp abre com os dados preenchidos; só nos chega quando carregar em Enviar.</p></div></div></section>')
    outros = obras_publicadas() if tipo == "obra" else GUIAS
    links = "".join(f'<a href="/{"obras" if tipo == "obra" else "guias"}/{s}/">{e(o["h1"])}</a>' for s, o in outros.items() if f"/{s}" not in caminho)
    servicos = "".join(f'<a href="{u}">{e(t)}</a>' for u, t in LINKS_SERV)
    corpo += calc + f'<section class="h-sec soft"><div class="wrap"><h2 style="font-size:1.2rem">{"Outras obras" if tipo == "obra" else "Outros guias"}</h2><div class="h-links">{links}</div><h2 style="margin-top:20px;font-size:1.2rem">Serviços</h2><div class="h-links">{servicos}</div></div></section>'
    hero = (f'<section class="h-hero slim"><img src="/assets/hero-obra-terraco-1600.webp" srcset="/assets/hero-obra-terraco-800.webp 800w, /assets/hero-obra-terraco-1600.webp 1600w" sizes="100vw" alt="Terraço com tela asfáltica aplicada numa obra" width="1600" height="1200" fetchpriority="high">'
            f'<div class="wrap"><p class="h-crumbs"><a href="/">Início</a> › <a href="{crumbs_url}">{crumbs_nome}</a></p><p class="h-eyebrow">{"OBRA REAL" if tipo == "obra" else "GUIA"}</p><h1>{e(a["h1"])}</h1><p class="h-sub">{e(a["desc"])}</p>'
            f'<p><a class="btn whatsapp big" href="#pedido">Ver preço para a minha obra</a> <a class="h-tel" href="tel:+351930446198" data-track="phone_hero">930 446 198</a></p></div></section>')
    chave_og = a.get("og") or {"caso-aroeira-3000m2.webp": "aroeira", "caso-gaia-440m2.webp": "gaia_caso", "caso-ericeira-200m2.webp": "ericeira"}.get(a.get("img", ""))
    return cabeca(a["titulo"], a["desc"], url, lds, imagem=og_img(chave_og) if chave_og else None) + f"<main id=\"conteudo\">\n{hero}\n{corpo}\n</main>\n<footer></footer>\n<script type=\"module\" src=\"/calculadora/widget.mjs?v=20261225b\"></script>\n</body>\n</html>\n"


def pagina_indice(tipo):
    itens = obras_publicadas() if tipo == "obra" else GUIAS
    base = "obras" if tipo == "obra" else "guias"
    h1 = "Obras reais" if tipo == "obra" else "Guias de impermeabilização"
    desc = ("Obras de impermeabilização realizadas: paredes enterradas, terraços e coberturas, com área, sistema e fotografias reais." if tipo == "obra"
            else "Guias práticos para construtoras e condomínios: escolher o sistema, comparar orçamentos, aprovar a obra em assembleia.")
    url = f"{SITE}/{base}/"
    cards = ""
    for s, a in itens.items():
        img = a.get("img") or "g-foto-real-20260915-162859.webp"
        w, h = (1200, 675) if img.startswith("caso-") else (600, 450)
        ss = f' srcset="/assets/{img.replace(".webp", "-600.webp")} 600w, /assets/{img} 1200w" sizes="(max-width: 620px) 100vw, 33vw"' if img.startswith("caso-") else ""
        alt_img = ALT_OBRA.get(s, "") if tipo == "obra" else ""
        cards += f'<a class="h-servico" href="/{base}/{s}/"><img src="/assets/{img}"{ss} alt="{e(alt_img)}" width="{w}" height="{h}" loading="lazy"><div><strong>{e(a["h1"])}</strong><span>{e(a["desc"])}</span></div></a>'
    crumbs = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Início", "item": SITE + "/"}, {"@type": "ListItem", "position": 2, "name": h1, "item": url}]}
    corpo = (f'<section class="h-hero slim"><img src="/assets/hero-obra-terraco-1600.webp" srcset="/assets/hero-obra-terraco-800.webp 800w, /assets/hero-obra-terraco-1600.webp 1600w" sizes="100vw" alt="Terraço com tela asfáltica aplicada numa obra" width="1600" height="1200" fetchpriority="high">'
             f'<div class="wrap"><p class="h-crumbs"><a href="/">Início</a> › {h1}</p><h1>{h1}</h1><p class="h-sub">{e(desc)}</p></div></section>'
             f'<section class="h-sec"><div class="wrap"><div class="h-servicos h-servicos-3">{cards}</div><p style="margin-top:24px"><a class="btn whatsapp big" href="/calculadora/">Calcular o preço da minha obra</a></p></div></section>')
    titulo = "Obras de Impermeabilização Reais" if tipo == "obra" else h1
    return cabeca(f"{titulo} | Lazar & Souza", desc, url, [crumbs]) + f"<main id=\"conteudo\">\n{corpo}\n</main>\n<footer></footer>\n</body>\n</html>\n"


def avaliacoes_llms():
    """Resumo factual das avaliações reais do Google, para o llms.txt."""
    d = json.loads((RAIZ / "scripts" / "avaliacoes.json").read_text(encoding="utf-8"))
    av = d["avaliacoes"]
    media = sum(x["estrelas"] for x in av) / len(av)
    return (f"- Google: {len(av)} avaliações de clientes, média {media:.1f} de 5 estrelas ({av[0]['data']}). "
            f"Os clientes destacam o rigor, o cumprimento das datas combinadas, a rapidez de resposta e a simpatia. "
            f"Ficha no Google Maps: {d['perfil_url']}")


def guias_obras():
    """Ligações internas das páginas de serviço e de zona para os guias e as obras mais úteis."""
    g = ["quanto-custa-impermeabilizar-2026", "tela-asfaltica-ou-membrana-liquida", "comparar-orcamentos-impermeabilizacao", "planear-impermeabilizacao-obra-nova"]
    o = ["vialonga-terraco-campo-de-jogos", "gaia-terraco-garagem-440m2", "ericeira-terraco-cobertura-200m2"]
    pub = obras_publicadas()
    lg = "".join(f'<a href="/guias/{x}/">{e(GUIAS[x]["h1"])}</a>' for x in g if x in GUIAS)
    lo = "".join(f'<a href="/obras/{x}/">{e(pub[x]["h1"])}</a>' for x in o if x in pub)
    return (f'<h2 style="margin-top:20px;font-size:1.2rem">Guias</h2><div class="h-links">{lg}</div>'
            f'<h2 style="margin-top:20px;font-size:1.2rem">Obras reais</h2><div class="h-links">{lo}</div>')


def curto(t, limite=62):
    """Títulos longos perdem a marca no fim (o Google corta por volta de 60 caracteres)."""
    suf = " | Lazar & Souza"
    return t[:-len(suf)] if len(t) > limite and t.endswith(suf) else t


def cabeca(titulo, desc, url, lds, robots="index,follow,max-image-preview:large", extra_head="", imagem=None):
    return f'''<!doctype html>
<html lang="pt-PT">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="referrer" content="strict-origin-when-cross-origin">
<title>{e(curto(titulo))}</title>
<meta name="description" content="{e(desc)}">
<meta name="robots" content="{robots}">
<link rel="canonical" href="{url}">{extra_head}
<meta property="og:type" content="article"><meta property="og:locale" content="pt_PT"><meta property="og:url" content="{url}">
<meta property="og:title" content="{e(titulo)}"><meta property="og:description" content="{e(desc)}">
<meta property="og:image" content="{imagem or og_img(None)}"><meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#0a2340">
<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
<link rel="preload" as="image" href="/assets/hero-obra-terraco-800.webp" imagesrcset="/assets/hero-obra-terraco-800.webp 800w, /assets/hero-obra-terraco-1600.webp 1600w" imagesizes="100vw">
<link rel="stylesheet" href="/style.css?v=20261207-premium6">
<link rel="stylesheet" href="/calculadora/calc.css?v=20261225b">
<link rel="stylesheet" href="/assets/b2b.css?v=20261225-fotos">
{"".join(f'<script type="application/ld+json">{json.dumps(l, ensure_ascii=False)}</script>' for l in lds)}
</head>
<body class="pagina-b2b">
<header class="header"></header>
'''


def gerar_obras_guias():
    for tipo, itens, base in (("obra", obras_publicadas(), "obras"), ("guia", GUIAS, "guias")):
        (RAIZ / base).mkdir(exist_ok=True)
        (RAIZ / base / "index.html").write_text(pagina_indice(tipo), encoding="utf-8")
        for s, a in itens.items():
            d = RAIZ / base / s
            d.mkdir(exist_ok=True)
            (d / "index.html").write_text(pagina_artigo(f"{base}/{s}", a, tipo), encoding="utf-8")


# ---------------------------------------------------------------- apresentação (HTML A4 → PDF com scripts/gerar_pdf.js)
def apresentacao():
    obras = "".join(
        f'<div class="ob"><img src="/assets/{a["img"]}" alt=""><div><h3>{e(a["h1"])}</h3><table>{"".join(f"<tr><th>{e(k)}</th><td>{e(v)}</td></tr>" for k, v in a["ficha"])}</table></div></div>'
        for a in list(obras_publicadas().values())[:5])  # uma página: as 5 primeiras
    pdf_passos = "".join(f"<div><b>{i}. {e(t)}</b>{e(d)}<em>Porquê: {e(p)}</em></div>" for i, (t, d, p) in enumerate(diagramas.PASSOS, 1))
    serv = [("g-obra-cobertura35-depois-03.webp", "Coberturas planas", "Edifícios, armazéns, pavilhões e moradias."), ("g-obra-queijas-depois-01.webp", "Terraços", "De moradias, de cobertura, sobre garagens e de condomínios."),
            ("g-parede-real-01.webp", "Paredes enterradas", "Obra nova, antes do aterro."), ("g-telhado-real-01.webp", "Tela asfáltica", "Uma ou duas camadas, acabamento mineral.")]
    servh = "".join(f'<div class="sv"><img src="/assets/{i}" alt=""><b>{e(t)}</b><span>{e(d)}</span></div>' for i, t, d in serv)
    html_ = f'''<!doctype html><html lang="pt-PT"><head><meta charset="utf-8"><meta name="robots" content="noindex,nofollow">
<title>Apresentação Lazar &amp; Souza</title><link rel="canonical" href="{SITE}/apresentacao/">
<style>
@page{{size:A4;margin:0}}*{{box-sizing:border-box}}body{{margin:0;font-family:Inter,system-ui,-apple-system,Segoe UI,sans-serif;color:#122943}}
.pg{{width:210mm;height:297mm;padding:16mm 15mm;position:relative;page-break-after:always;overflow:hidden}}
.capa{{color:#fff;padding:0}}.capa>img{{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}}.capa::after{{content:"";position:absolute;inset:0;background:linear-gradient(180deg,#061a33e6,#0a2340b3 55%,#061a33f2)}}
.capa .in{{position:relative;z-index:1;padding:22mm 16mm;height:100%;display:flex;flex-direction:column}}
.logo{{display:flex;gap:10px;align-items:center;font-weight:800;font-size:20px}}.logo img{{width:48px;height:48px;border-radius:8px;background:#fff}}
h1{{font-size:38px;line-height:1.08;margin:auto 0 12px;letter-spacing:-.02em}}.capa p{{font-size:16px;color:#d7e7f3;max-width:150mm;line-height:1.5}}
.chips{{display:flex;flex-wrap:wrap;gap:8px;margin:14px 0 26px}}.chips span{{border:1px solid #ffffff55;border-radius:99px;padding:6px 12px;font-size:12px;font-weight:700}}
.ct{{font-size:15px;line-height:1.7}}.ct b{{font-size:20px}}
h2{{font-size:24px;margin:0 0 4px;color:#0a2340}}.lead{{color:#4a5e6f;margin:0 0 14px;font-size:13px}}
.svs{{display:grid;grid-template-columns:1fr 1fr;gap:10px}}.sv{{border:1px solid #dce4eb;border-radius:10px;overflow:hidden;font-size:12px}}.sv img{{width:100%;height:38mm;object-fit:cover;display:block}}.sv b{{display:block;padding:7px 9px 0;font-size:14px}}.sv span{{display:block;padding:2px 9px 9px;color:#4a5e6f}}
.para{{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-top:14px;font-size:12px}}.para div{{border-left:4px solid #0c7357;background:#f3f6f9;padding:8px 10px}}.para b{{display:block;font-size:13px}}
.nao{{margin-top:12px;font-size:12px;color:#4a5e6f}}
.ob{{display:grid;grid-template-columns:78mm 1fr;gap:10px;margin-bottom:10px;border:1px solid #dce4eb;border-radius:10px;overflow:hidden}}.ob img{{width:100%;height:44mm;object-fit:cover;display:block}}.ob h3{{font-size:15px;margin:8px 0 4px}}
.ob table{{font-size:11.5px;border-collapse:collapse}}.ob th{{text-align:left;color:#4a5e6f;padding:2px 8px 2px 0;font-weight:600}}.ob td{{padding:2px 0}}
.price-table{{width:100%;border-collapse:collapse;font-size:12px;margin:6px 0}}.price-table th,.price-table td{{padding:7px 8px;border-bottom:1px solid #e1e8ee;text-align:left}}.price-table thead th{{background:#0a2340;color:#fff}}.price-table small{{display:block;color:#5b6d7c;font-weight:400}}.sr-only{{display:none}}
.passos{{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;font-size:12px;margin-top:10px}}.passos div{{background:#f3f6f9;border-radius:8px;padding:9px}}.passos b{{display:block;font-size:13px}}
.corte svg{{width:100%;height:auto;display:block;border-radius:12px}}.corte{{margin:6px 0 10px}}.corte.peq{{width:74%;margin:4px auto 8px}}.h-leg{{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:1fr 1fr;gap:7px 18px;font-size:11px}}.h-leg li{{display:grid;grid-template-columns:24px 1fr;gap:8px;align-items:start}}.h-leg b{{display:block;color:#0a2340;font-size:11.5px}}.h-leg span:not(.h-num){{color:#4a5866;line-height:1.35}}.h-num{{display:inline-grid;place-items:center;width:22px;height:22px;border-radius:50%;background:#c49a3c;color:#fff;font-weight:800;font-size:11.5px}}.h-fases{{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:1fr 1fr;gap:10px}}.h-fases img{{width:100%;height:42mm;object-fit:cover;border-radius:8px;display:block}}.h-fases div{{font-size:11px;margin-top:4px}}.h-fases p{{margin:2px 0 0;color:#4a5866;line-height:1.35}}.h-fases b{{color:#0a2340;margin-left:6px}}.pas5{{display:grid;gap:6px;font-size:12px}}.pas5 div{{background:#f3f6f9;border-radius:8px;padding:7px 10px}}.pas5 b{{display:block;font-size:13px}}.pas5 em{{display:block;color:#0c7357;font-style:normal;font-size:11.5px;margin-top:2px}}
.nota{{font-size:10.5px;color:#5b6d7c;line-height:1.45}}
.rod{{position:absolute;left:15mm;right:15mm;bottom:10mm;display:flex;justify-content:space-between;font-size:10.5px;color:#5b6d7c;border-top:1px solid #e1e8ee;padding-top:6px}}
.fim{{background:#0a2340;color:#fff;border-radius:12px;padding:14px 16px;margin-top:14px}}.fim b{{font-size:18px}}
</style></head><body>
<section class="pg capa"><img src="/assets/foto-real-20260915-162914-1600.webp" alt=""><div class="in">
<div class="logo">Lazar &amp; Souza</div>
<h1>Impermeabilização de coberturas, terraços e paredes</h1>
<p>Para construtoras, condomínios, empresas e particulares, em Lisboa e Grande Lisboa, Margem Sul, Oeste, Santarém e Ribatejo, e em todo o Algarve.</p>
<div class="chips"><span>Subempreitada ou obra completa</span><span>Com material ou só execução</span><span>Preço claro por m²</span></div>
<div class="ct">Vinícius Nascimento · 5 anos de experiência<br><b>930 446 198</b> (telefone e WhatsApp)<br>geral@lazarsouza.pt · lazarsouza.pt</div></div></section>
<section class="pg"><h2>O que fazemos</h2><p class="lead">Coberturas, terraços e paredes. Subempreitada ou obra completa.</p><div class="svs">{servh}</div>
<div class="para"><div><b>Construtoras e empreiteiros</b>Subempreitada com material e mão de obra, ou só execução.</div><div><b>Condomínios e administrações</b>Proposta com preço por m² e total para a assembleia.</div><div><b>Empresas e armazéns</b>Coberturas planas de grande área.</div><div><b>Particulares</b>Terraços e coberturas de moradias e prédios próprios.</div></div>
<p class="nao">Não fazemos pequenas reparações, telhados de telha nem trabalhos em grande altura.</p><div class="rod"><span>Lazar &amp; Souza</span><span>930 446 198 · lazarsouza.pt</span></div></section>
<section class="pg"><h2>Obras reais</h2><p class="lead">Obras para construtoras, condomínios e particulares.</p>{obras}<div class="rod"><span>Lazar &amp; Souza</span><span>930 446 198 · lazarsouza.pt</span></div></section>
<section class="pg"><h2>Como é feita a obra</h2><p class="lead">Cobertura plana, fase a fase: o que se aplica, por que ordem e porquê.</p>{diagramas.fotos("cobertura", pdf=True)}<div class="rod"><span>Lazar &amp; Souza</span><span>930 446 198 · lazarsouza.pt</span></div></section>
<section class="pg"><h2>Em cinco passos, e porquê</h2><div class="pas5">{pdf_passos}</div><h2 style="margin-top:14px;font-size:20px">Parede enterrada</h2>{diagramas.fotos("parede", pdf=True)}<div class="rod"><span>Lazar &amp; Souza</span><span>930 446 198 · lazarsouza.pt</span></div></section>
<section class="pg"><h2>Preços de referência por m²</h2><p class="lead">Material e mão de obra, com acesso fácil. Preços claros desde o primeiro contacto. Áreas maiores têm preço por m² ligeiramente mais baixo.</p>
{tabela_precos(PRECOS_TERRACO)}
<p class="nota">Valores indicativos ({HOJE}); não são orçamento. {e(IVA_LONGO)} O valor final é confirmado depois de vermos a obra.</p>
<h2 style="margin-top:14px">Como trabalhamos</h2><div class="passos"><div><b>1. Medições e fotografias</b>Planta, mapa de quantidades ou caderno de encargos.</div><div><b>2. Proposta</b>Solução, preço por m², total e o que está incluído.</div><div><b>3. Execução</b>Datas combinadas com o planeamento da obra.</div></div>
<div class="fim"><b>Peça uma proposta</b><br>930 446 198 (telefone e WhatsApp) · geral@lazarsouza.pt<br>Calculadora de preço por m²: lazarsouza.pt/calculadora</div>
<div class="rod"><span>Lazar &amp; Souza</span><span>930 446 198 · lazarsouza.pt</span></div></section>
</body></html>'''
    # Imagens em JPEG leve (assets/pdf/) para o PDF não ficar pesado.
    html_ = re.sub(r'src="/assets/(?!logo)([^"]+)\.(webp|jpeg)"', r'src="/assets/pdf/\1.jpg"', html_)
    (RAIZ / "apresentacao").mkdir(exist_ok=True)
    (RAIZ / "apresentacao" / "index.html").write_text(html_, encoding="utf-8")


# ---------------------------------------------------------------- páginas legais e /telhados/
REVIEW_URL = "https://g.page/r/CSxqX6SG4QDvEBM/review"

PRIVACIDADE = [
    ("Quem trata os dados", [
        e(f"Responsável pelo tratamento: {EMPRESA['denominacao']}, sociedade por quotas com sede em {EMPRESA['localidade']}, NIPC {EMPRESA['nipc']}. Lazar & Souza é o nome comercial desta sociedade. Gerente: Vinícius Nascimento."),
        'Contacto para privacidade: <a href="mailto:geral@lazarsouza.pt">geral@lazarsouza.pt</a> · <a href="tel:+351930446198">930 446 198</a>.']),
    ("Calculadora de preço", [
        "As respostas à calculadora (tipo de cliente, superfície, área, localização, estado da superfície e outras) são usadas no seu navegador para calcular a estimativa. Não são enviadas para nenhuma base de dados do site.",
        "Se aceitar os cookies de medição, registamos apenas categorias de utilização: que a calculadora foi usada, o tipo de cliente, o tipo de superfície, o escalão de área (por exemplo, 200 a 499 m²), a zona e se a estimativa teve preço. Nunca registamos a localidade escrita, a área exata, o texto das mensagens nem dados de contacto."]),
    ("WhatsApp, email e telefone", [
        "Os botões de WhatsApp e de email abrem a sua aplicação com uma mensagem já preenchida com as respostas da calculadora. Só recebemos essa informação se carregar em Enviar. Quando nos contacta, usamos os dados que fornecer para responder, avaliar a obra e preparar uma proposta.",
        "Se aceitar a medição, registamos o clique num botão de WhatsApp, telefone ou email. Esse clique indica apenas que tentou abrir o canal; não confirma que uma mensagem foi enviada ou uma chamada atendida."]),
    ("Cookies e medição", [
        "O site usa armazenamento essencial para guardar a sua escolha de cookies. Com o seu consentimento, carrega a Google tag (Google Analytics e Google Ads) para medir visitas e campanhas. Pode aceitar ou manter apenas os essenciais, e mudar a escolha em «Gerir cookies», no rodapé. Recusar não impede o uso do site nem dos contactos.",
        "A escolha fica guardada neste navegador durante seis meses. Com consentimento, os parâmetros de campanha (UTM e identificadores de clique) são guardados durante a sessão para perceber a origem das visitas."]),
    ("Ligações externas", [
        f'A ligação «Deixe a sua avaliação no Google» abre o Google, que trata os dados segundo a sua própria política. A apresentação em PDF e a tabela de preços são ficheiros públicos e não recolhem dados.']),
    ("Finalidades e fundamento", [
        "Responder a pedidos e preparar propostas: diligências pré-contratuais a seu pedido. Executar obras e cumprir obrigações fiscais: execução de contrato e obrigação legal. Medição e publicidade: consentimento, que pode retirar a qualquer momento em «Gerir cookies»."]),
    ("Conservação", [
        "As respostas da calculadora não são guardadas pelo site. As mensagens recebidas são conservadas pelo tempo necessário ao pedido, à relação contratual e às obrigações legais (por exemplo, faturação)."]),
    ("Os seus direitos", [
        'Pode pedir acesso, retificação, apagamento, limitação, portabilidade ou oposição, quando aplicável, através de <a href="mailto:geral@lazarsouza.pt">geral@lazarsouza.pt</a>. Pode retirar o consentimento sem afetar o tratamento anterior. Tem direito a apresentar reclamação à <a href="https://www.cnpd.pt/" target="_blank" rel="noopener noreferrer">Comissão Nacional de Proteção de Dados</a>.']),
    ("Serviços utilizados", [
        'O site é publicado através do GitHub Pages, que regista dados técnicos de acesso (incluindo o endereço IP) para disponibilizar e proteger o serviço. Com consentimento, a Google tag carrega o Google Analytics e o Google Ads. Ao abrir o WhatsApp, o email ou o Google, passa a usar esses serviços. Consulte as políticas da <a href="https://docs.github.com/pt/site-policy/privacy-policies/github-general-privacy-statement" target="_blank" rel="noopener noreferrer">GitHub</a>, da <a href="https://policies.google.com/privacy?hl=pt-PT" target="_blank" rel="noopener noreferrer">Google</a> e do <a href="https://www.whatsapp.com/legal/privacy-policy-eea" target="_blank" rel="noopener noreferrer">WhatsApp</a>, incluindo transferências internacionais.']),
]

LEGAIS = [
    ("Quem somos", [
        e(EMPRESA_FRASE) + " Vinícius Nascimento é o sócio-gerente e o diretor técnico.",
        'Contacto: <a href="tel:+351930446198">930 446 198</a> (chamada para a rede móvel nacional, telefone e WhatsApp) · <a href="mailto:geral@lazarsouza.pt">geral@lazarsouza.pt</a>.']),
    ("Preços, estimativas e propostas", [
        "Os preços do site e da calculadora são estimativas indicativas por m². Não são uma proposta nem um orçamento vinculativo. O valor, os trabalhos incluídos, o prazo, as condições de pagamento e os impostos aplicáveis são definidos na proposta escrita para cada obra, depois de vermos fotografias ou a obra.",
        f"Trabalhamos em coberturas, terraços e outras áreas planas. Não fazemos pequenas reparações, telhados de telha ou inclinados, nem trabalhos em grande altura.",
        "IVA: aplicamos a taxa legal (23%, ou 6% nas obras de habitação em que a lei o permite)."]),
    ("Fotografias e informação técnica", [
        "As fotografias mostram obras reais. A solução para cada obra depende da avaliação da superfície, dos remates e do sistema existente; as imagens e os textos não substituem essa avaliação."]),
    ("Reclamações e litígios de consumo", [
        'Para apresentar uma reclamação, contacte-nos pelos meios acima. Pode também usar o <a href="https://www.livroreclamacoes.pt/Inicio/" target="_blank" rel="noopener noreferrer">Livro de Reclamações Eletrónico</a>.',
        'Em caso de litígio de consumo, o consumidor pode recorrer a uma entidade de resolução alternativa de litígios de consumo. A lista das entidades está disponível no <a href="https://www.consumidor.gov.pt/" target="_blank" rel="noopener noreferrer">Portal do Consumidor</a>. O <a href="https://www.cniacc.pt/" target="_blank" rel="noopener noreferrer">CNIACC</a> (Centro Nacional de Informação e Arbitragem de Conflitos de Consumo) tem competência a nível nacional.']),
    ("Dados pessoais", [
        'Consulte a <a href="/privacidade/">Política de privacidade e cookies</a>.']),
]


def pagina_texto(slug, titulo, desc, h1, secoes, robots="noindex,follow", canonical=None, extra_head="", aviso=""):
    url = f"{SITE}/{slug}/"
    sec = "".join(f'<h2 id="{"cookies" if t.startswith("Cookies") else re.sub(r"[^a-z]+", "-", t.lower()).strip("-")}">{e(t)}</h2>' + "".join(f"<p>{p}</p>" for p in ps) for t, ps in secoes)
    corpo = (f'<section class="h-hero slim h-hero-texto"><div class="wrap"><p class="h-crumbs"><a href="/">Início</a> › {e(h1)}</p><h1>{e(h1)}</h1><p class="h-sub">{e(desc)}</p></div></section>'
             f'<section class="h-sec"><div class="wrap narrow h-artigo">{aviso}{sec}<p class="calc-legal">Atualizado em {HOJE}.</p></div></section>')
    head = cabeca(titulo, desc, canonical or url, [], robots=robots, extra_head=extra_head)
    return head + f"<main id=\"conteudo\">\n{corpo}\n</main>\n<footer></footer>\n</body>\n</html>\n"


# ---------------------------------------------------------------- Sobre nós (só factos confirmados; campos vazios ficam escondidos)
SOBRE = dict(
    empresa=EMPRESA,       # firma e NIPC (ver EMPRESA no topo); a sede só aparece quando preenchida
    # Pessoas além do Vinícius: (nome, função, texto, imagem em /assets/ ou None). Só com autorização da pessoa.
    equipa_extra=[],
    # Credenciais só quando emitidas: (nome, valor), ex.: ("Alvará IMPIC", "n.º … classe …"), ("Seguro de responsabilidade civil", "…").
    credenciais=[],
)


def pagina_sobre():
    url = f"{SITE}/sobre-nos/"
    emp = SOBRE["empresa"]
    if emp:
        quem = (e(EMPRESA_FRASE) + " "
                "Fazemos impermeabilização de coberturas planas, terraços, paredes enterradas para construtoras, condomínios e empresas.")
    else:
        quem = ("A Lazar & Souza é uma empresa de impermeabilização para construtoras, condomínios, empresas e particulares. "
                "Fazemos impermeabilização de coberturas planas, terraços, paredes enterradas para construtoras, condomínios e empresas. "
                'Os dados da empresa estão nas <a href="/informacoes-legais/">informações legais</a>.')
    pessoas = [("Vinícius Nascimento", "Sócio-gerente, direção técnica",
                "5 anos de experiência em impermeabilização. É quem faz a obra e quem fala consigo: pode ligar ou escrever-lhe diretamente.", "vinicius-nascimento-v2.webp")] + list(SOBRE["equipa_extra"])
    equipa = ""
    for nome, funcao, txt, img in pessoas:
        ini = "".join(w[0] for w in nome.split()[:2]).upper()
        equipa += (f'<div class="h-resp"><div class="h-mono" aria-hidden="true">{e(ini)}</div><div><h3>{e(nome)}</h3><p class="h-cargo">{e(funcao)}</p><p class="h-lead">{e(txt)}</p>'
                   '<p><a class="btn whatsapp wa-direct" data-placement="sobre_equipa" href="https://wa.me/351930446198" target="_blank" rel="noopener noreferrer">WhatsApp</a> '
                   '<a class="btn outline" href="tel:+351930446198" data-track="phone_sobre_equipa">930 446 198</a></p></div></div>')
    fazemos = [f"Coberturas planas, terraços e outras áreas planas, incluindo terraços sobre garagens e coberturas de armazéns e pavilhões.",
               "Paredes enterradas em obra nova, antes do aterro.",
               "Tela asfáltica (uma ou duas camadas, com acabamento mineral quando fica à vista) e membranas líquidas.",
               "Obra completa (material e mão de obra) ou só execução, em subempreitada para construtoras."]
    nao_fazemos = ["Telhados de telha ou inclinados.", "Trabalhos em grande altura.", "Pequenas reparações."]
    lista = lambda xs: "<ul>" + "".join(f"<li>{minimo_span(x)}</li>" for x in xs) + "</ul>"
    obras = obras_publicadas()
    cards = "".join(f'<a class="h-servico" href="/obras/{s_}/"><img src="/assets/{a["img"]}" srcset="/assets/{a["img"].replace(".webp", "-600.webp")} 600w, /assets/{a["img"]} 1200w" sizes="(max-width: 620px) 100vw, 33vw" alt="{e(ALT_OBRA.get(s_, a["h1"]))}" width="1200" height="675" loading="lazy"><div><strong>{e(a["h1"])}</strong><span>{e(a["desc"])}</span></div></a>' for s_, a in obras.items())
    cred = ("<h2>Documentos da empresa</h2><table class=\"price-table h-ficha\"><tbody>" + "".join(f'<tr><th scope="row">{e(k)}</th><td>{e(v)}</td></tr>' for k, v in SOBRE["credenciais"]) + "</tbody></table>") if SOBRE["credenciais"] else ""
    wa = WA_BASE + urllib.parse.quote("Olá, gostaria de pedir uma proposta de impermeabilização. A obra tem cerca de [m²] e fica em [localidade].")
    corpo = (f'<section class="h-hero slim"><img src="/assets/hero-obra-terraco-1600.webp" srcset="/assets/hero-obra-terraco-800.webp 800w, /assets/hero-obra-terraco-1600.webp 1600w" sizes="100vw" alt="Terraço com tela asfáltica aplicada numa obra" width="1600" height="1200" fetchpriority="high">'
             f'<div class="wrap"><p class="h-crumbs"><a href="/">Início</a> › Sobre nós</p><h1>Sobre nós</h1><p class="h-sub">Impermeabilização de coberturas planas, terraços e paredes para construtoras, condomínios, empresas e particulares.</p></div></section>'
             f'<section class="h-sec"><div class="wrap narrow h-artigo"><h2>Quem somos</h2><p>{quem}</p>{cred}</div></section>'
             f'<section class="h-sec soft"><div class="wrap narrow"><h2>Quem faz a obra</h2>{equipa}</div></section>'
             f'<section class="h-sec"><div class="wrap h-artigo h-dois"><div><h2>O que fazemos</h2>{lista(fazemos)}</div><div><h2>O que não fazemos</h2>{lista(nao_fazemos)}</div>'
             f'<div><h2>Garantia</h2><p>5 anos de garantia nas obras de impermeabilização que executamos.</p></div><div><h2>Onde trabalhamos</h2><p>Fazemos obras em Lisboa e Grande Lisboa, Margem Sul, Oeste, Santarém e Ribatejo, e em todo o Algarve. Mais longe, só mediante confirmação.</p></div></div></section>'
             '<section class="h-sec soft"><div class="wrap"><h2>Como trabalhamos</h2><ol class="h-passos"><li><strong>Envie medidas e fotografias</strong>Pelo WhatsApp ou email: área, localização e, se tiver, planta ou caderno de encargos.</li>'
             '<li><strong>Receba a proposta</strong>Solução, preço por m² e total, e o que está incluído.</li><li><strong>Execução</strong>Combinamos datas com a obra e acompanhamos até ao fim.</li></ol></div></section>'
             + (f'<section class="h-sec"><div class="wrap"><h2>Algumas obras</h2><div class="h-servicos h-servicos-3">{cards}</div><p style="margin-top:16px"><a href="/obras/">Ver todas as obras</a></p></div></section>' if cards else "")
             + f'<section class="h-sec soft"><div class="wrap narrow"><h2>Fale connosco</h2><p>Para uma proposta, diga-nos a área aproximada e a localidade da obra.</p>'
             f'<p><a class="btn whatsapp big wa-direct" data-placement="sobre_nos" href="{e(wa)}" target="_blank" rel="noopener noreferrer">WhatsApp</a> <a class="btn outline big" href="tel:+351930446198" data-track="phone_sobre_nos">930 446 198</a> '
             '<a class="btn outline big" href="mailto:geral@lazarsouza.pt">Email</a> <a class="btn outline big" href="/calculadora/">Calcular o preço</a></p>'
             '<p class="calc-legal">O WhatsApp abre com a mensagem preenchida; só nos chega quando carregar em Enviar.</p></div></section>')
    crumbs = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Início", "item": SITE + "/"}, {"@type": "ListItem", "position": 2, "name": "Sobre nós", "item": url}]}
    sobre = {"@context": "https://schema.org", "@type": "AboutPage", "name": "Sobre nós", "url": url, "inLanguage": "pt-PT", "about": {"@id": NEGOCIO_ID},
             "mentions": [{"@type": "Person", "name": "Vinícius Nascimento", "jobTitle": "Sócio-gerente, direção técnica", "worksFor": {"@id": NEGOCIO_ID}}]}
    return (cabeca("Sobre Nós: Quem Faz a Sua Impermeabilização | Lazar & Souza",
                   "Quem somos, o que fazemos e o que não fazemos: impermeabilização de coberturas planas, terraços e paredes para construtoras, condomínios e empresas.", url, [crumbs, sobre])
            + f"<main id=\"conteudo\">\n{corpo}\n</main>\n<footer></footer>\n</body>\n</html>\n")


def pagina_avaliar():
    """/avaliar/: endereço curto (e código QR em assets/qr-avaliar.png) que leva ao formulário de avaliação do Google."""
    corpo = ('<section class="h-hero slim h-hero-texto"><div class="wrap"><h1>Avaliar a Lazar &amp; Souza no Google</h1>'
             '<p class="h-sub">Obrigado por nos ajudar. Vai ser encaminhado para o Google, onde pode deixar a sua opinião sobre a obra.</p>'
             f'<p><a class="btn whatsapp big" href="{REVIEW_URL}" rel="noopener">Abrir o Google para avaliar</a></p></div></section>')
    extra = (f'<meta http-equiv="refresh" content="0;url={REVIEW_URL}">'
             f'<script>location.replace({json.dumps(REVIEW_URL)})</script>')
    head = cabeca("Avaliar no Google | Lazar & Souza", "Deixe a sua avaliação da Lazar & Souza no Google.", SITE + "/", [], robots="noindex,nofollow", extra_head=extra)
    return head + f"<main id=\"conteudo\">\n{corpo}\n</main>\n<footer></footer>\n</body>\n</html>\n"


def gerar_sobre():
    (RAIZ / "sobre-nos").mkdir(exist_ok=True)
    (RAIZ / "sobre-nos" / "index.html").write_text(pagina_sobre(), encoding="utf-8")
    (RAIZ / "avaliar").mkdir(exist_ok=True)
    (RAIZ / "avaliar" / "index.html").write_text(pagina_avaliar(), encoding="utf-8")


def pagina_404():
    servicos = "".join(f'<a href="{u}">{e(t)}</a>' for u, t in LINKS_SERV)
    corpo = ('<section class="h-hero slim h-hero-texto"><div class="wrap"><h1>Esta página não existe</h1><p class="h-sub">O endereço pode ter mudado. Veja o preço da sua obra ou escolha o serviço.</p></div></section>'
             '<section class="h-sec"><div class="wrap"><div class="calc" data-calc data-modo="rapido" style="max-width:760px;margin:0 auto"><h2>Preço por m² em 30 segundos</h2>'
             '<form data-calc-form novalidate><p class="calc-vazio">A carregar a calculadora…</p></form><div class="calc-res" data-calc-result aria-live="polite"></div>'
             '<div class="calc-acoes" id="calcAcoes" hidden><a class="btn whatsapp big" id="calcWa" data-placement="calculadora_404" href="https://wa.me/351930446198" target="_blank" rel="noopener noreferrer">Pedir proposta pelo WhatsApp</a>'
             '<a class="btn outline big" href="tel:+351930446198" data-track="phone_calculadora">Ligar</a><a class="btn outline big calc-email" id="calcEmail" href="mailto:geral@lazarsouza.pt">Enviar por email (com plantas)</a></div></div>'
             f'<h2 style="margin-top:28px;font-size:1.2rem">Serviços</h2><div class="h-links">{servicos}</div></div></section>')
    head = cabeca("Página não encontrada | Lazar & Souza", "Esta página não existe. Veja o preço por m² da sua obra ou escolha o serviço.", SITE + "/", [], robots="noindex,follow")
    fim = '</main>\n<footer></footer>\n<script type="module" src="/calculadora/widget.mjs?v=20261225b"></script>\n</body>\n</html>\n'
    (RAIZ / "404.html").write_text(head + '<main id="conteudo">\n' + corpo + '\n' + fim, encoding="utf-8")


def gerar_legais():
    paginas = {
        "privacidade": pagina_texto("privacidade", "Política de Privacidade e Cookies | Lazar & Souza",
                                    "Como o site Lazar & Souza trata informação quando usa a calculadora, navega ou nos contacta.", "Privacidade e cookies", PRIVACIDADE),
        "informacoes-legais": pagina_texto("informacoes-legais", "Informações Legais e Contactos | Lazar & Souza",
                                           "Quem somos, como funcionam os preços e as propostas, reclamações e litígios de consumo.", "Informações legais e contactos", LEGAIS),
        "telhados": pagina_texto("telhados", "Telhados de Telha: Não Fazemos | Lazar & Souza",
                                 "Não fazemos telhados de telha ou inclinados. Fazemos impermeabilização de coberturas planas, terraços e paredes.", "Telhados de telha: não fazemos",
                                 [("O que fazemos", ['Impermeabilização de <a href="/coberturas-planas/">coberturas planas</a>, <a href="/terracos/">terraços</a> e <a href="/paredes/">paredes enterradas</a>.']),
                                  ("O que não fazemos", ["Telhados de telha ou inclinados, trabalhos em grande altura e pequenas reparações."])],
                                 canonical=f"{SITE}/coberturas-planas/", extra_head='<meta http-equiv="refresh" content="4;url=/coberturas-planas/">',
                                 aviso='<p class="h-resumo">Esta página antiga mudou. Vai ser encaminhado para <a href="/coberturas-planas/">coberturas planas</a> em poucos segundos.</p>'),
    }
    for slug, html_ in paginas.items():
        (RAIZ / slug).mkdir(exist_ok=True)
        (RAIZ / slug / "index.html").write_text(html_, encoding="utf-8")

if __name__ == "__main__":
    for slug, p in PAGINAS.items():
        d = RAIZ / slug
        d.mkdir(exist_ok=True)
        (d / "index.html").write_text(pagina(slug, p), encoding="utf-8")
    gerar_obras_guias()
    gerar_legais()
    gerar_sobre()
    gerar_como()
    pagina_404()
    apresentacao()
    tabela_home()
    como_home()
    avaliacoes_home()
    sitemap()
    llms()
    print(f"{len(PAGINAS)} páginas geradas, sitemap e llms.txt atualizados.")
