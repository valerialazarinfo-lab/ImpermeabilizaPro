import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { lerPrecos, calcular, minimoObra, fatorEscala } from './motor.mjs';

const csv = readFileSync(new URL('./precos.csv', import.meta.url), 'utf8');
const t = lerPrecos(csv);
const base = { cliente: 'condominio', superficie: 'cobertura_plana', area: 150, material: 'tela_2', fornecimento: 'nos', suporte: 'bom', remocao: 'nenhuma', acesso: 'facil', remates: 'normais', urgencia: 'normal', localizacao: 'lisboa' };

test('mínimo de obra lido do CSV', () => assert.equal(minimoObra(t), 1));

test('caso base: intervalo estreito (±5%) com IVA para condomínio', () => {
  const r = calcular(base, t);
  assert.equal(r.estado, 'preco');
  // médio: (32 + 3) €/m² × 150 = 5250 € s/IVA
  assert.equal(r.margem, 5);
  assert.deepEqual(r.totalSemIva, { min: 5000, max: 5500 });
  assert.equal(r.iva, 23);
  assert.deepEqual(r.m2ComIva, { min: 41, max: 45 });
  assert.ok(r.m2ComIva.max - r.m2ComIva.min <= 5, 'intervalo por m² estreito');
});

test('empresa sem habilitação IMPIC: IVA 23% (sem autoliquidação)', () => {
  const r = calcular({ ...base, cliente: 'empresa' }, t);
  assert.equal(r.autoliquidacao, false);
  assert.equal(r.iva, 23);
});

test('empresa com autoliquidação ativa: preço sem IVA', () => {
  const t1 = lerPrecos(csv.replace(/config;autoliquidacao_ativa;([^;]*);0;0/, 'config;autoliquidacao_ativa;$1;1;1'));
  const r = calcular({ ...base, cliente: 'empresa' }, t1);
  assert.equal(r.autoliquidacao, true);
  assert.equal(r.iva, 0);
  assert.deepEqual(r.m2ComIva, r.m2SemIva);
  assert.equal(calcular(base, t1).iva, 23, 'condomínio continua com IVA');
});

test('«Não sei» no estado alarga o intervalo sem passar de 40 €/m² sem IVA', () => {
  const ns = calcular({ ...base, suporte: 'nao_sei', remates: 'poucos' }, t);
  assert.equal(ns.naoSei, 1);
  assert.ok(ns.m2SemIva.max > ns.m2SemIva.min && ns.m2SemIva.max <= 40);
});

test('terraço com 2 telas nunca passa de 40 €/m² sem IVA com as perguntas do site', () => {
  for (const suporte of ['bom', 'renovacao', 'antiga', 'nao_sei']) for (const localizacao of ['lisboa', 'margem_sul', 'santarem', 'leiria']) for (const area of [80, 150, 300, 1000]) {
    const r = calcular({ ...base, superficie: 'terraco', remates: 'poucos', suporte, localizacao, area }, t);
    assert.ok(r.m2SemIva.max <= 40, `${suporte}/${localizacao}/${area}: ${r.m2SemIva.max}`);
  }
});

test('remover tela antiga: sem acréscimo de preço e com aviso de orçamento à parte', () => {
  const r = calcular({ ...base, remocao: 'tela_antiga' }, t);
  assert.deepEqual(r.totalSemIva, calcular(base, t).totalSemIva);
  assert.ok(r.notas.some((n) => /a combinar à parte/.test(n)));
});

test('economia de escala: €/m² desce com a área', () => {
  const pm = (area) => calcular({ ...base, area }, t).totalSemIva.max / area;
  const a = pm(150), b = pm(600), c = pm(2000);
  assert.ok(a > b && b >= c, `${a} > ${b} >= ${c}`);
  assert.equal(fatorEscala(99, t), 1);
  assert.equal(fatorEscala(1000, t), 0.85);
});

test('construtoras: desconto maior em áreas grandes, particulares mantêm o padrão', () => {
  const de = (cliente, area) => calcular({ ...base, cliente, area, superficie: 'terraco', remates: 'poucos' }, t).m2SemIva;
  assert.deepEqual(de('empresa', 100), de('particular', 100));
  assert.deepEqual(de('particular', 300), { min: 29, max: 32 });
  assert.deepEqual(de('empresa', 300), { min: 23, max: 25 });
  assert.ok(de('empresa', 500).max <= 23 && de('empresa', 1000).min >= 19);
});

test('abaixo do mínimo não dá preço', () => {
  const r = calcular({ ...base, area: 0.5 }, t);
  assert.equal(r.estado, 'abaixo_minimo');
  assert.equal(r.totalComIva, undefined);
});

test('exatamente no mínimo dá preço (obra com 100 m² e sem mínimo de área)', () => assert.equal(calcular({ ...base, area: 100 }, t).estado, 'preco'));

test('mínimo de 200 m² (alteração no CSV) bloqueia 150 m²', () => {
  const t200 = lerPrecos(csv.replace(/config;minimo_obra_m2;([^;]*);1;1/, 'config;minimo_obra_m2;$1;200;200'));
  assert.equal(calcular(base, t200).estado, 'abaixo_minimo');
  assert.equal(calcular({ ...base, area: 200 }, t200).estado, 'preco');
});

test('área inválida, vazia ou negativa', () => {
  for (const area of ['', 'abc', -5, 0]) assert.equal(calcular({ ...base, area }, t).estado, 'invalido');
});

test('aceita vírgula decimal', () => assert.equal(calcular({ ...base, area: '120,5' }, t).estado, 'preco'));

test('falta o tipo de cliente: indica a pergunta', () => {
  const r = calcular({ ...base, cliente: '' }, t);
  assert.equal(r.estado, 'invalido');
  assert.equal(r.falta, 'cliente');
});

test('grande altura: excluído', () => {
  assert.equal(calcular({ ...base, acesso: 'grande_altura' }, t).estado, 'excluido');
});

test('andaime e fora da zona: avaliação sem preço', () => {
  assert.equal(calcular({ ...base, acesso: 'andaime' }, t).estado, 'avaliacao');
  assert.equal(calcular({ ...base, localizacao: 'fora' }, t).estado, 'avaliacao');
});

test('material incompatível com a superfície é recusado', () => {
  assert.equal(calcular({ ...base, superficie: 'cave', material: 'xpto' }, t).estado, 'invalido');
});

test('casa de banho: serviço à parte, sem preço e sem mínimo', () => {
  const r = calcular({ ...base, superficie: 'casa_banho', area: 8 }, t);
  assert.equal(r.estado, 'avaliacao');
  assert.match(r.motivo, /serviço à parte/);
});

test('cada agravamento sobe o preço', () => {
  const ref = calcular(base, t).totalComIva.max;
  for (const [k, v] of [['acesso', 'escadas'], ['remates', 'muitos'], ['urgencia', 'urgente'], ['localizacao', 'santarem']]) {
    assert.ok(calcular({ ...base, [k]: v }, t).totalComIva.max > ref, `${k}=${v}`);
  }
});

test('área acima do máximo automático vai para avaliação', () => assert.equal(calcular({ ...base, area: 5000 }, t).estado, 'avaliacao'));

test('todas as linhas têm origem', () => {
  for (const g of Object.values(t)) for (const i of Object.values(g)) assert.ok(i.origem.length > 5, `${i.grupo}/${i.chave}`);
});

test('fator de preço de entrada reduz o preço', () => {
  const t1 = lerPrecos(csv.replace(/config;fator_preco_entrada;([^;]*);1;1/, 'config;fator_preco_entrada;$1;0,9;0,9'));
  assert.ok(calcular(base, t1).totalSemIva.max < calcular(base, t).totalSemIva.max);
});

test('só mão de obra: preço do sistema × 0,53, extras iguais', () => {
  const com = calcular({ ...base, remates: 'poucos' }, t);
  const mo = calcular({ ...base, remates: 'poucos', fornecimento: 'cliente' }, t);
  assert.equal(mo.estado, 'preco');
  assert.ok(Math.abs(mo.totalSemIva.max / com.totalSemIva.max - 0.53) < 0.02);
  assert.ok(mo.notas.some((n) => /Só mão de obra/.test(n)));
});

test('CSV com valores errados falha de forma clara', () => {
  assert.throws(() => lerPrecos(csv.replace('tela_1;Tela asfáltica, 1 camada;20;20', 'tela_1;Tela asfáltica, 1 camada;40;20')), /inválidos/);
});

test('valor mínimo por obra (2.000 € sem IVA): abaixo disso não há preço', () => {
  const baixo = calcular({ ...base, area: 100, material: 'tela_1', fornecimento: 'cliente', remates: 'poucos' }, t);
  assert.equal(baixo.estado, 'abaixo_valor');
  assert.equal(baixo.minimoEur, 2000);
  const ok = calcular({ ...base, area: 200 }, t);
  assert.equal(ok.estado, 'preco');
  assert.ok(ok.totalSemIva.max >= 2000);
  const semRegra = lerPrecos(csv.replace(/^config;minimo_obra_eur;.*\n/m, ''));
  assert.equal(calcular({ ...base, area: 100, material: 'tela_1', fornecimento: 'cliente', remates: 'poucos' }, semRegra).estado, 'preco');
});

test('sem mínimo de área: 40 m² com preço, se passar do valor mínimo por obra', () => {
  const r = calcular({ ...base, area: 150 }, t);
  assert.equal(r.estado, 'preco');
});
