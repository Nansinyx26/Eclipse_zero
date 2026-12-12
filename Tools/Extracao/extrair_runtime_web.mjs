// Extrai dados do Eclipse Zero web EM TEMPO DE EXECUÇÃO: abre o jogo original (jogar.html) no Edge sem janela e
// lê, pelo protocolo de depuração (CDP), as estruturas que o próprio jogo monta ao carregar (zonas geradas por
// js/mundo/regioes.js e expansao.js, catálogo de estruturas, cidade, criação de personagem...).
// Só leitura: nada do original é alterado; nada é instalado (usa o Edge do Windows e o WebSocket do Node).
//
// Uso: node Tools/Extracao/extrair_runtime_web.mjs [saida]   (padrão: Data/WebExport/runtime)
import { spawn } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';

const EDGE = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const PAGINA = 'file:///C:/EclipseZero/EclipseZero_Original/game_ruinas_de_carmesin/jogar.html';
const SAIDA = process.argv[2] || 'Data/WebExport/runtime';
const PORTA = 9339;

// nome do arquivo → expressão avaliada na página (o resultado precisa ser serializável)
const DADOS = {
  WORLD_REGIONS: 'WORLD_REGIONS', WORLD_FAIXAS: 'WORLD_FAIXAS', WORLD_ZONES: 'WORLD_ZONES',
  WORLD_START: 'WORLD_START', WORLD_RECURSOS: 'WORLD_RECURSOS', TILE: 'typeof TILE !== "undefined" ? TILE : null',
  WORLD_MASMORRAS: 'WORLD_MASMORRAS', WORLD_ANDARES: 'WORLD_ANDARES', WORLD_TESOUROS: 'WORLD_TESOUROS',
  ESTRUTURAS_ZONAS: 'Estruturas.ZONAS', ESTRUTURAS_INDICE: 'ESTRUTURAS_INDICE',
  CIDADE: '({ id: CIDADE_ID, recuo: CIDADE_RECUO, predios: CIDADE_PREDIOS, povo: CIDADE_POVO, glb: CIDADE_GLB, bancas: CIDADE_BANCAS })',
  BAIRRO: '({ id: BAIRRO_ID, recuo: BAIRRO_RECUO, predios: BAIRRO_PREDIOS, medidas: BAIRRO_MEDIDAS, rua: BAIRRO_RUA, interiores: BAIRRO_INTERIORES, povo: BAIRRO_POVO })',
  ROTINA: 'ROTINA', CONVERSAS: 'CONVERSAS', RESMUNGOS: 'RESMUNGOS',
  WORLD_TEMPO: '({ dia_seg: WorldTime.DIA_SEG, hora_inicial: WorldTime.hora() })',
  PERS_CLASSES: 'PERS_CLASSES', PERS_ORDEM: 'PERS_ORDEM', PERS_PELES: 'PERS_PELES', PERS_CABELOS: 'PERS_CABELOS',
  PERS_OLHOS: 'PERS_OLHOS', PERS_CORES: 'PERS_CORES', PERS_GLB: 'PERS_GLB', PERS_CABELOS_GLB: 'PERS_CABELOS_GLB',
  PERS_APAR: 'PERS_APAR',
};

const espera = (ms) => new Promise((r) => setTimeout(r, ms));
const perfil = fs.mkdtempSync(path.join(os.tmpdir(), 'ez_edge_'));
const edge = spawn(EDGE, ['--headless=new', `--remote-debugging-port=${PORTA}`, `--user-data-dir=${perfil}`,
  '--allow-file-access-from-files', '--disable-gpu', '--mute-audio', PAGINA], { stdio: 'ignore' });

let alvo = null;
for (let i = 0; i < 40 && !alvo; i++) {
  await espera(500);
  try { alvo = (await (await fetch(`http://127.0.0.1:${PORTA}/json`)).json()).find((t) => t.type === 'page'); } catch { /* ainda subindo */ }
}
if (!alvo) { console.error('Edge não respondeu'); edge.kill(); process.exit(1); }

const ws = new WebSocket(alvo.webSocketDebuggerUrl);
await new Promise((r) => ws.addEventListener('open', r));
let seq = 0;
const pendentes = new Map();
ws.addEventListener('message', (ev) => {
  const m = JSON.parse(ev.data);
  if (m.id && pendentes.has(m.id)) { pendentes.get(m.id)(m); pendentes.delete(m.id); }
});
const avaliar = (expr) => new Promise((r) => {
  const id = ++seq;
  pendentes.set(id, r);
  const corpo = `(() => { try { const v = (${expr}); return JSON.stringify(v, (k, x) => typeof x === 'function' ? undefined : x); } catch (e) { return JSON.stringify({ __erro: String(e) }); } })()`;
  ws.send(JSON.stringify({ id, method: 'Runtime.evaluate', params: { expression: corpo, returnByValue: true } }));
});

// espera os scripts do jogo definirem os dados
for (let i = 0; i < 60; i++) {
  const r = await avaliar('typeof WORLD_ZONES !== "undefined" && typeof Estruturas !== "undefined"');
  if (r.result?.result?.value === 'true') break;
  await espera(500);
}
await espera(1500);

fs.mkdirSync(SAIDA, { recursive: true });
const resumo = {};
for (const [nome, expr] of Object.entries(DADOS)) {
  const r = await avaliar(expr);
  const texto = r.result?.result?.value;
  if (!texto) { resumo[nome] = 'SEM RESULTADO'; continue; }
  const valor = JSON.parse(texto);
  fs.writeFileSync(path.join(SAIDA, nome + '.json'), JSON.stringify({ _origem: 'jogar.html em tempo de execução (commit 10dbf91)', valor }, null, 1));
  resumo[nome] = valor && valor.__erro ? 'ERRO: ' + valor.__erro
    : Array.isArray(valor) ? `${valor.length} itens` : (valor && typeof valor === 'object' ? `${Object.keys(valor).length} chaves` : String(valor));
}
ws.close();
edge.kill();
console.log(JSON.stringify(resumo, null, 1));
