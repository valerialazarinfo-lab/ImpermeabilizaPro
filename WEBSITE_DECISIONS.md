# Website decisions

## User decision — 17 September 2026

No Tally forms or external form integrations. Questions stay on the website. Answers build a WhatsApp message to +351 930 446 198. The visitor reviews and sends it in WhatsApp. Opening WhatsApp must never be represented as a submitted form or a confirmed lead.

Keep this decision when making future edits. It supersedes the older master briefing's recommendation for a Tally or independent lead form.

## Conversion work — 17 September 2026

- Home, roof and terrace pages use specific service headings, real existing photography, visible geographical coverage and direct phone contact.
- Sequence: service promise, trust signals, work photography, request, situations/services, technical explanation, process, named contact, FAQ, final action.
- Request requires only surface and locality; situation defaults to unknown, area and details are optional. Roof/terrace pages preselect the corresponding surface.
- WhatsApp is explicitly named in the principal hero action and final submit button. Keep a visible retry link after preparing a message in case a new tab is blocked. Never display “request received”.
- No new ratings, guarantees, years of experience, completed-job quantities or case histories were invented. Existing photography is only 640×360: do not upscale it into a claimed high-resolution portfolio.
- Analytics emits one canonical phone or WhatsApp click event per action. Request preparation is diagnostic; no form-submitted or lead-success event is emitted. User-written details and locality never enter the dataLayer.
- Tag Manager loads after analytics/advertising consent. Denied visitors can still use every contact function. Storage failures must not break contacts.

## Competitors consulted

- https://www.monocapa.pt/ — service-specific navigation, portfolio, company identity and direct contacts. Applied: explicit service headings and clear identity/contact details. Did not copy their credentials or history.
- https://pom-lda.pt/ — prominent request, staged explanation of the work and services. Applied: understandable next steps and mobile navigation. Did not adopt their guarantee or numerical claims.
- https://impermeabilizar.pt/ — service, geography, quote CTA and FAQ coverage. Applied: visible scope, cost factors and contact choice; avoid excessive claims and repeated pressure.

These are qualitative design comparisons, not measured conversion-rate rankings. The new website cannot honestly be labelled “100% converting” or proven superior without traffic and lead-quality evidence.

## Operational follow-up

- Check which GTM/Ads triggers currently use ip_whatsapp_click and ip_phone_click; the website update does not alter an Ads account or validate that account's conversion settings.
- Assess real sent messages, qualified requests and accepted quotes. A WhatsApp click alone is not a lead.
- Add higher-resolution original photographs and verified reviews when available. Do not fabricate missing evidence.
- No live test message was sent to the business during the code tests.

## Verification and recovered issue

Automated DOM tests passed on all three landing pages: required fields, preselected service, optional/decimal/invalid area, WhatsApp URL encoding, blocked-popup fallback, consent gating, storage failures, no personal answers in analytics and no false lead events. Structural checks passed for anchors, labels and referenced assets. GitHub Pages deployed successfully; desktop hero, live validation, roof and terrace pages were inspected. No message was sent. Full mobile-device and Safari verification remains outstanding because the available browser did not support the attempted mobile viewport preview.

The inherited assets/vinicius-nascimento.webp is invalid (both browser display and image decoder verification failed; historical versions were also invalid). The visible broken portrait was replaced by a named contact panel with initials and telephone/WhatsApp. Restore photography only from a valid original. The old binary is retained for possible recovery and is not referenced by the pages.

## User corrections — 18 September 2026

- Portfolio now uses compact four-column desktop cards, two-column tablet cards and bounded mobile cards. Card text contrast fixed. Full-size originals can be opened in an accessible native dialog. Existing 1200px images preserved without artificial upscaling.
- Valid 720×900 Vinícius portrait is now larger, centered and shown as a 4:5 portrait. The older invalid-image note above is superseded by the valid assets in the current repository.
- Roof gallery now uses obra-real-cobertura-02.webp; hero retains hero-telhados-real.webp. The old gallery file was another encoding/crop of the hero photograph.
- Home remains focused on household needs, with distinct Particular and Business/Condominium sections leading into the same short WhatsApp builder. Client type is optional.
- Footer has legible privacy, cookies, preference management, legal/contact and official complaints-portal links. Logo's exterior white square is visually clipped; original artwork is preserved.
- Privacy expanded with purposes, rights/CNPD, storage, third-party services and withdrawal. No NIF published. Legal completeness is NOT certified: legal operator identity/address, applicable arbitration entity and specific electronic complaints registration still need business confirmation. The portal link is general, not proof of registration.
- Consent expires after 183 days. Withdrawal clears first-party Google cookie names and reloads to unload already-loaded tags. No third-party tags before consent. Removed pre-consent Google preconnect.
- Canonical URLs and existing GTM ID preserved. Intrinsic image dimensions corrected. Service/breadcrumb JSON-LD and legal-page metadata added. No fabricated reviews or guarantees.
- Validation: local assets/links/anchors, unique IDs, one H1 per page, JSON-LD parsing and JavaScript syntax pass. VM checks pass for no-consent blocking, consent expiry/withdrawal, storage failure, WhatsApp client type, exclusion of personal form answers from analytics and absence of false form-submission events. No business message sent.
- Live GA4/Ads conversion configuration and Search Console coverage are not verified by these code tests. Real-device/mobile rendering remains a separate verification item.


## Corporate presentation — 18 September 2026

- Published a consistent navy hero, quieter borders, clearer typography, compact real-work cards and simpler navigation across home, roofs and terraces. Preserved the four original project photographs and service-specific images.
- Increased the valid portrait to 224×280 desktop / 200×250 mobile, centered without artificial image enhancement.
- Improved text contrast and secondary text sizes, responsive spacing, cookie-panel overflow, active service navigation and outside-click menu closure. Native photo dialogs now lock background scrolling.
- Preserved contact numbers, WhatsApp preparation, the existing GA4/GTM configuration, consent behavior, canonical .pt URLs and all legal-page content. No Google Ads campaigns changed.
- Validation: structural checks for all three landing pages (assets, anchors, IDs, one H1 and JSON-LD), JavaScript syntax, successful GitHub Pages deployment, live desktop visual review, gallery open/close, required-field validation and service preselection. No business messages sent.
- Cloud browser cannot access the local preview and does not expose viewport resizing. Responsive CSS was updated, but a real mobile-device visual check is still outstanding.
- The prior legal/operator-data and live Ads/analytics configuration follow-ups remain outstanding; this design revision does not certify those.

## Tracking audit and access-transfer attempt — 18 September 2026

- Confirmed repository CNAME, canonical URLs, sitemap and active ad destinations use lazarsouza.pt. Do not revert to the older .blog domain.
- Connected reporting sources: Ads 396-652-0841, GA4 property 554830576, Search Console https://lazarsouza.pt/. Reporting connectivity does not establish administrator access or corporate ownership.
- Corporate account requested: proimpermeabiliza@gmail.com. No access transfer was completed: Google Tag Manager and Google Ads administration returned 502 Connection refused in this session. Preserve existing personal access until corporate administrator/publish access is verified.
- Ads campaign 24188606637 uses manual CPC, location PRESENCE, no Display and no Search partners. Existing negatives already exclude many material/product/tutorial searches. No budgets, bids, campaigns or exclusions were changed during this audit.
- Reporting for 2026-09-11 through 2026-09-18: 150 impressions, 24 clicks, 27.45 account-currency spend, 1 conversion under the historical “Pedido de Avaliação Enviado” label. The conversion settings response marks that action secondary; historical conversions may predate that change. Do not treat this metric as a confirmed received quote request.
- GA4 reporting returns page views, form_start, ip_whatsapp_click, scroll and section events. End-to-end GTM Preview, Ads conversion firing and duplicate-GA4-tag checks remain unverified.
- Fixed script.js: direct gtag custom events explicitly target G-BBSN5Z50XK; GTM dataLayer events remain available. Form start, section and scroll milestones are marked counted only after consent permits tracking. A later eligible interaction can therefore be recorded. Email and WhatsApp retry actions now participate in the existing one-per-session contact-intent counter.
- Syntax/diff checks and Node VM behavior tests passed: consent gating, late consent, form/scroll/section counts, cross-channel contact-intent deduplication, blocked storage, explicit GA4 destination, WhatsApp URL construction and exclusion of personal form answers from analytics. No message was sent. These code tests do not prove live tag delivery.
- Remaining administration work: verify company administrators on GTM, Ads, GA4 and Search Console; inspect live GTM triggers and rename obsolete submitted-request conversion terminology; verify primary/secondary conversion goals and duplicate imports; validate in Preview before publishing GTM changes. Domain/DNS ownership was not inspected.


## Tracking final cleanup — 19 September 2026

- Live website tracking now uses the direct Google tag only: GA4 `G-BBSN5Z50XK` plus Google Ads destination `AW-18418470072`, loaded only after analytics/advertising consent.
- Legacy GTM container `GTM-KTCT795B` is no longer loaded by the website. This prevents old GTM triggers and duplicate GA4/custom conversion firing from affecting live measurement.
- Contact measurement is channel-specific and truthful: `ip_whatsapp_click` means click-to-open WhatsApp, `ip_phone_click` means click-to-call, and `ip_email_click` means click-to-email. None of these claims a sent message, connected call, sent email, or confirmed lead.
- `ip_contact_intent` remains a one-per-session aggregate of the first contact-channel click. `ip_whatsapp_request_prepared` means only that the website prepared a WhatsApp message.
- WhatsApp, phone and email channel click events are each deduplicated once per session. Form validation, quote CTA, section, FAQ and scroll diagnostics remain non-lead events.
- Google Ads auto-tagging is confirmed enabled. The old Google Ads action “Pedido de Avaliação Enviado” is still present in the account as a secondary website conversion, but the live website no longer loads the legacy GTM path that could trigger it and does not emit a submitted/received-lead event.
- The current Google Ads connector supports campaign/ad mutations but does not expose conversion-action rename/remove or GA4 key-event administration. Those account-admin changes therefore remain outside this connector's writable scope.

## Conversion cleanup — 25 September 2026

- Removed emission of `ip_contact_intent` from the live website because it is an aggregate click-intent signal, not a confirmed lead, and Google Ads had counted it in the Conversions column.
- Kept `ip_whatsapp_click`, `ip_phone_click` and `ip_email_click` as channel-specific observation events only. They do not claim a sent message, connected call or sent email.
- Kept `ip_whatsapp_request_prepared` and callback-open events as diagnostics only.
- Refreshed the tracking script cache reference on Home, Telhados, Terraços, Paredes and Tela Asfáltica so the corrected bundle is loaded.
- Google Ads account-level call reporting remains enabled and the call asset uses +351 930 446 198. Website-call conversion tracking with a Google forwarding number still requires a dedicated Google Ads conversion action/snippet and is not writable through the current connector.

## Observed-contact event names — 25 September 2026

- Renamed website click events to `ip_whatsapp_click_observed`, `ip_phone_click_observed` and `ip_email_click_observed`.
- Purpose: prevent historic GA4/Google Ads key-event or conversion configurations attached to the old event names from continuing to receive simple click/open signals as if they were confirmed contacts.
- Historical data is preserved under the old names. New observed events remain available for funnel analysis but are not lead-success events.
- `ip_contact_intent` remains removed from live tracking.
- Confirmed contact conversions should be created from connected/qualified calls or imported real leads (WhatsApp, email, SMS, quote request) rather than from button clicks.

## Reposicionamento para obras grandes e empresas — 13 November 2026

Decisões da responsável (2026-11-13), aplicadas no PR «Calculadora com IVA, mínimo de 100 m² e melhorias do site inteiro»:
- Público principal: construtoras, condomínios e empresas; obras grandes. Mínimo de 100 m² em coberturas e áreas planas (valor único em `calculadora/precos.csv`; mudar com `scripts/definir_minimo_obra.py`). Não fazer pequenas reparações. Casas de banho: serviço à parte, sem preço automático.
- Preços (revisto a 13-11-2026): preço médio de mercado (`config;fator_preco_entrada` = 1). Com 0,9 o mínimo do intervalo dava 45–47% de margem sobre os custos conhecidos (Lumiar); com 1 dá 50–52%. Intervalo ±5%; nas respostas «Não sei», mínimo = tudo em bom estado e máximo = pior caso. Desconto por área pequeno (−1% a −3%), porque cerca de 90% do custo é variável. Não publicar custos internos (repositório público). Valores base ainda por validar com obras reais.
- IVA à taxa legal (23%; 6% quando a lei permite). **Autoliquidação desligada** (`config;autoliquidacao_ativa` = 0): desde 1-7-2026 só se aplica com alvará/certificado IMPIC (DL 97/2026; Ofício-Circulado 25117/2026), que ainda não existe. Ligar quando houver habilitação.
- Calculadora no topo de todas as páginas, com intervalo estreito (±10%, +4% por «Não sei», máx. ±20%) e desconto por área.
- Páginas de serviço, preço e zona geradas por `scripts/gerar_paginas.py`; cabeçalho e rodapé por `scripts/partials/` + `scripts/harmonizar_layout.py`; verificação em `scripts/verificar_site.py` (também no GitHub Actions).
- Novas páginas: condomínios, preços por m², Sobral de Monte Agraço, Alenquer, Arruda dos Vinhos, Vila Franca de Xira. `/simulador/` passou a `noindex` (foco em particulares e pequenas infiltrações).
- Apresentação como empresa (decisão da responsável, 13-11-2026): Lazar & Souza é o nome comercial de uma sociedade por quotas em constituição. Denominação, NIF e sede só depois do registo; alvará IMPIC (classe 2 previsto) e seguro só depois de emitidos.
- Sem avaliações, garantias, alvará ou seguro no site até existirem. Plano de visibilidade gratuita em `docs/plano-visibilidade.md`; perfil Google em `docs/google-perfil-empresa.md`.

## Ficha Google e zonas — 13 November 2026 (tarde)

- Ficha Google alinhada com o site (detalhe em `docs/google-perfil-empresa.md`, secção «Estado»). Conta: proimpermeabiliza@gmail.com.
- 4 páginas de zona novas para completar os 13 concelhos da ficha: Odivelas, Amadora, Lourinhã, Cadaval (geradas por `scripts/gerar_paginas.py`, com «na»/«no» no título). Freguesias atuais e fatores gerais, sem obras inventadas.
- Rodapé: link «Deixe a sua avaliação no Google» e as 13 zonas.
- Verificado: `scripts/verificar_site.py` sem erros (41 páginas); sem overflow em iPhone 13; sem erros JS.

## Firma da sociedade e Sobre nós — 24 November 2026

- Decisão da responsável (24-11-2026): publicar já a firma. Lazar & Souza é a marca da Lazar & Souza, Lda. (NIPC 519771311, segundo o pacto assinado), «sociedade por quotas em constituição». Substitui a regra de 13-11 de só publicar a denominação depois do registo.
- Fonte única: `EMPRESA` em `scripts/gerar_paginas.py` (Sobre nós, informações legais, privacidade, llms.txt, dados estruturados) + rodapé em `scripts/partials/footer.html` + JSON-LD de `index.html`.
- Sede: não publicada (sede provisória e mudança prevista). Quando houver certidão: `registada=True` e `sede`.
- Página `/sobre-nos/` e modelo de obra (`MODELO_OBRA`, `docs/modelo-obra.md`) publicados a 24-11-2026.
- Construtoras e condomínios: secção «Como pedir a proposta» e email pré-preenchido para anexos (24-11-2026).

## Indexação — 24 November 2026

- IndexNow: chave pública em `/<chave>.txt` na raiz; `.github/workflows/indexnow.yml` envia, 2 minutos depois de cada push para `main`, só os URLs do sitemap cujas páginas mudaram. Gratuito, sem conta. Não substitui o Search Console nem o Bing Webmaster Tools.
- Datas verdadeiras: `scripts/datas_reais.py` (depois do harmonizador) repõe páginas que só mudaram na data e põe no sitemap a data real da última alteração. Antes, todas as páginas mostravam a data do dia da geração.

## Página «Terraço sobre garagem» — 24 November 2026

- Nova página `/impermeabilizacao-terraco-garagem/` para pesquisas de infiltrações no teto da garagem (condomínios e construtoras). Só factos já publicados: obra de Vila Nova de Gaia (440 m², duas camadas, mineral em xisto). Lajes com circulação de viaturas: avaliação caso a caso, sem sistema prometido.
- Ligações: «Outros serviços» de todas as páginas, rodapé e menu móvel (não no menu principal do computador).

## Sem «em constituição» — 24 November 2026

- Decisão da responsável: não dizer «em constituição» em lado nenhum (site, ficha Google, textos). A firma aparece como «Lazar & Souza, Lda. (NIPC 519771311)». Ponto fraco registado: até haver certidão de registo, a sociedade ainda não está registada. Sede continua só depois do registo.

## Horário — 24 November 2026

- Horário de atendimento igual ao da ficha Google (todos os dias, 08:00–22:00, confirmado a 13-11-2026): rodapé e `openingHoursSpecification` nos dados estruturados da página inicial. Se mudar na ficha, mudar aqui também.

## Sociedade registada e email da empresa — 26 November 2026

- LAZAR & SOUZA, LDA com registo definitivo (AP. 18/20261123, entregue a 23-11-2026) e certidão permanente de 25-11-2026. Capital do pacto social (artigo 4.º): 1.000 €.
- Identificação legal completa (firma, tipo, sede, NIPC e matrícula, conservatória, capital) nas informações legais, na privacidade e nos dados estruturados (art. 171.º CSC; art. 10.º DL 7/2004). Rodapé curto (decisão de 26-11): firma, NIPC e ligação «Dados legais» em todas as páginas.
- Por confirmar: se o capital já foi depositado; se não, o art. 171.º pode exigir indicar o capital realizado.
- Email do site passa de proimpermeabiliza@gmail.com para geral@lazarsouza.pt (testado a 26-11: SPF, DKIM e DMARC PASS). A ficha Google continua gerida pela conta proimpermeabiliza. O backend de pedidos (não ativo) mantém a configuração antiga.
- Por confirmar na certidão permanente: o nome exato da conservatória (o site diz «Conservatória do Registo Comercial», como as assinaturas).

## Marca única Lazar & Souza — 30 novembro 2026

Decisão da Valeria: o site deixa de ter duas marcas. O nome é Lazar & Souza (nome comercial da LAZAR & SOUZA, LDA), com «Impermeabilização» à frente dos títulos e na etiqueta do cabeçalho para manter as palavras-chave.
- Passo A (feito no código): nome, títulos, dados estruturados, textos legais, apresentação PDF, mensagem da calculadora e assinaturas. O logótipo antigo (traz «Lazar & Souza» escrito) saiu do cabeçalho, rodapé e apresentação até haver o logótipo novo; o ícone do separador ainda é o antigo.
- Passo B (por fazer): mudar o domínio para lazarsouza.pt com `scripts/mudar_dominio.py`. Só com o DNS apontado e o 301 de lazarsouza.pt ativo (Cloudflare; o GitHub Pages não faz redirecionamentos entre domínios e o `_redirects` não tem efeito aí). Atualizar no mesmo dia Search Console (mudança de endereço), GA4, Google Ads, ficha do Google e Bing.
- Os nomes dos ficheiros em /assets (logo-impermeabilizapro.webp, apresentacao-impermeabilizapro.pdf) mantêm-se para não partir ligações; renomear com o logótipo novo.

## Sem morada no site — 26 novembro 2026

- Decisão da Valeria: a morada da sede não aparece no site nem no repositório. Fica só «sede em Sobral de Monte Agraço». Ponto fraco registado: o art. 171.º do CSC pede a sede em sítios na Internet.


## Logótipo LS — 4 dezembro 2026

- Símbolo LS dourado (ficheiro «Assinatura logotipo Lazar e Souza.png», Drive) refeito em vetor: assets/logo-ls.svg. Favicon, ícones (assets/favicon.svg, favicon-48/192, apple-touch-icon, icon-512, favicon.ico) e identidade das assinaturas (scripts/gerar_assinatura_identidade.py) usam-no. Logótipo antigo removido.
- O texto «Engenharia & Tecnologia» do ficheiro original não foi usado: o site mantém «Impermeabilização» junto ao nome por causa das pesquisas.
- Publicação do logótipo confirmada no site real a 04/12/2026 (ver verificação no PR seguinte).

## Publicação e avaliações — 4 dezembro 2026

- A Valeria autorizou publicar sem pedir de novo tudo o que melhore o site (ver skill site-impermeabilizapro). Continuam a pedir aprovação: preços, afirmações novas (garantia, alvará, seguro, certificações, números), texto legal e qualquer custo.
- Prazo de resposta anunciado: 8 a 24 horas (rodapé, página inicial, calculadora, llms.txt).
- Avaliações: pedir pessoalmente na entrega da obra e enviar a mensagem do guia (`docs/google-perfil-empresa.md`) nesse mesmo dia, com o endereço lazarsouza.pt/avaliar. Fotografias antes, durante e depois de cada obra.

## Zona e tipo de obra — 4 dezembro 2026
- Zona de atuação: até 150 km de Sobral de Monte Agraço (substitui os distritos de Lisboa, Santarém, Setúbal e Leiria). Perfil Google: 20 localidades dentro do raio, morada de casa escondida.
- Foco: coberturas e paredes em obra nova ou em construção; substituição de impermeabilização só em obras maiores.
- Não queremos: pequenos trabalhos, pequenas reparações, nem obras com muitos remates e pouca margem. Casas de banho só em obras maiores (vários apartamentos ou remodelações completas), nunca uma isolada.

## Preços da calculadora — 6 dezembro 2026 (pedido do Vinícius, a aprovar)
- Os preços das telas (1 e 2 camadas), da parede enterrada e da parede exterior deixam de seguir preços de concorrentes e passam a ser definidos a partir dos custos internos confirmados (Drive, «Custos e margem»; não publicados aqui, o repositório é público). Mantêm-se os preços de mercado só onde ainda não há custo confirmado (membrana líquida, cimentícia).
- Respostas «Não sei» em suporte e remoção deixam de somar valores de trabalhos que não fazemos (regularização, pendentes): o pior caso automático é mais baixo e a remoção de tela antiga é orçamentada à parte, depois de ver fotografias.
- Texto «preço médio de mercado» retirado das páginas.
- Por decidir (Vinícius/Valeria): retirar da calculadora e das tabelas o que não fazemos (regularização, pendentes, ralos, XPS, pintura UV, proteção pesada, levantar cerâmico); preço mínimo de 1 camada; preço da membrana líquida e cimentícia.

## 2026-12-16: sem área mínima por enquanto
- A responsável pediu para tirar o mínimo de 100 m² «por enquanto». `minimo_obra_m2` passa a 1 em `calculadora/precos.csv` (mecanismo mantido, fácil de repor com `scripts/definir_minimo_obra.py <m²>`) e os textos do site deixam de falar em 100 m².
- Mantém-se o valor mínimo por obra de 2.000 € sem IVA (a calculadora não dá preço abaixo disso, ou seja, em obras abaixo de cerca de 80 m²) e o «não fazemos pequenas reparações pontuais».
- Atenção: a tabela de preços por m² foi calculada para obras de 100 m² ou mais. Em obras pequenas o custo real por m² é mais alto; confirmar com a conversa de custos antes de baixar o valor mínimo de 2.000 €.

## 2026-12-20: topo da home, preços médios, garantia e zona (pedido da Valeria)
- Garantia passa de 8 para 5 anos em todo o site, no PDF, no llms.txt e nos dados estruturados.
- Zona: deixa de se citar Sobral de Monte Agraço e o raio de 150 km. Texto: Lisboa e Grande Lisboa, Margem Sul, Oeste, Santarém e Ribatejo, e todo o Algarve. A sede continua só nos dados legais.
- Topo da home sem «sem área mínima» repetido, sem «até mais de 3.000 m²», sem «fotografias nossas» e sem contar as avaliações. A tabela de preços médios sobe para logo a seguir ao topo, com botão para a calculadora.
- Preço médio publicado: tela asfáltica 1 camada 15–20 €/m², 2 camadas 20–35 €/m² (`PUBLICO` em `scripts/gerar_paginas.py`). As restantes linhas (membrana líquida, acessos) saem da tabela da home até haver valores. A calculadora continua a usar o CSV: em 2 camadas dá 35–38 €/m² por defeito, acima do intervalo publicado. Por decidir com a conversa de custos.
- «Caves» deixa de ser usado nos textos (passa a «paredes enterradas»). O endereço /paredes/ mantém-se.
- Clientes particulares: nova secção na home (Queijas e Sesimbra) e «Cliente: Particular» nas fichas das obras. Fotos diferentes em Coberturas planas (Sesimbra) e Terraços (Queijas).

## 2026-12-20: «Como é feita a obra» (didática com desenhos)
- Pedido da Valeria, inspirado na didática de um catálogo de fabricante: mostrar com desenhos como a tela é aplicada, sem detalhe de instalador.
- Desenhos SVG próprios em `scripts/diagramas.py` (cobertura, terraço com pavimento, parede enterrada), com camadas numeradas, tabela «camada / para que serve» e 5 passos com «Porquê».
- Página nova `/como-e-feita-a-obra/`, bloco na home, blocos nas páginas de coberturas planas, terraços, paredes, tela asfáltica e terraço sobre garagem, e 2 páginas novas no PDF (agora 6 páginas).
- Só conteúdo que o site já afirma. Esquemas ilustrativos, sem escala. A validar com o Vinícius: remates na parede, pendentes, teste de alagamento («pode fazer-se»).

## 2026-12-20 (tarde): desenhos 3D premium e composição
- Cortes 3D isométricos próprios (`scripts/diagramas.py`): camadas descascadas, texturas, números e lista «para que serve». Substituem os esquemas 2D, que a Valeria considerou pouco profissionais.
- Fotografia do Vinícius retirada do site (parecia gerada e a camisola mostrava a marca antiga). Em `/sobre-nos/` e na home passou a cartão de contacto com iniciais. Só voltar a pôr fotografia real.
- «sem área mínima» retirado dos textos públicos (decisão de 16-12-2026: não anunciar mínimo).
- Composição: secções mais compactas, conteúdo alinhado, obras e particulares sem vazios.

## 2026-12-25: preços competitivos e filtro simples (aprovado pela Valeria para publicar e testar)
- Calculadora com perguntas básicas: superfície, área, estado, zona, cliente; material opcional. Acesso, remates, prazo, remoção e fornecimento deixam de ser perguntados.
- Terraço/cobertura com 2 camadas: cerca de 30–34 €/m² sem IVA (até 199 m²), 29–32 (200–499), 27–30 (500+). Máximo abaixo de 40.
- Parede exterior passa a avaliação, sem preço automático.

## 2026-12-25: tabela revista e desconto em áreas grandes (decisão da Valeria)
- Tabela pública (sem IVA): 1 camada 15–20; 2 camadas 18–32; só mão de obra 1 camada 6–8, 2 camadas 12–14.
- Calculadora: particulares e condomínios mantêm o padrão, com pequeno desconto a partir de 500 m²; empresas e construtoras têm escala própria (`escala_empresa`) a partir de 150 m².

## 2026-12-25: «Como é feita a obra» com fotografias reais (pedido da Valeria)
- Os desenhos em corte foram substituídos por fotografias de obra, fase a fase (site e PDF).

## 2026-12-25: obra de Via Longa em primeiro (pedido da Valeria)
- Via Longa é a primeira obra real (início, /obras/, PDF). A Aroeira sai da página inicial e do PDF; a página própria mantém-se, no fim da lista. Fotografias sem metadados.
