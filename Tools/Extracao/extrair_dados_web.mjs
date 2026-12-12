// Extrai as tabelas de dados do Eclipse Zero web para JSON (só leitura do original).
//
// Uso: node Tools/Extracao/extrair_dados_web.mjs [pasta_do_original] [pasta_de_saida]
// Padrão: C:/EclipseZero/EclipseZero_Original/game_ruinas_de_carmesin -> Data/WebExport
//
// Cada constante é isolada pelo casamento de chaves/colchetes e avaliada num escopo protegido:
// referências a outros globais viram o texto "<ref:NOME>"; funções viram "fn:<código>".
// As unidades continuam as do jogo web (34 unidades = 1 m); a conversão para cm é feita na importação.
import fs from 'node:fs';
import path from 'node:path';

const ORIGEM = process.argv[2] || 'C:/EclipseZero/EclipseZero_Original/game_ruinas_de_carmesin';
const SAIDA = process.argv[3] || path.resolve(path.dirname(new URL(import.meta.url).pathname.replace(/^\/(\w:)/, '$1')), '../../Data/WebExport');

const TABELAS = {
  'js/combat.js': ['ATTACKS', 'COMBO_TABLE', 'COMBO_REQUIRES', 'CHARACTER_COMBOS', 'TECH_UPGRADES', 'COMBO_TIERS', 'COMBO_SKILLS', 'ALLY_COMBO_SKILLS'],
  'js/enemies.js': ['ENEMY_TYPES'],
  'js/progression.js': ['UPGRADES', 'PROG', 'XP_ENEMY', 'BASE_STATS', 'SKILL_TREES', 'SKILLS'],
  'js/data/characters.js': ['CHARACTER_DEFS'],
  'js/data/weapons.js': ['WEAPON_DEFS'],
  'js/data/armors.js': ['ARMOR_DEFS'],
  'js/data/abilities.js': ['ABILITY_DEFS'],
  'js/abilities.js': ['ABILITIES'],
  'js/boss.js': ['BOSS_MOVES'],
  'js/mundo/variantes.js': ['ENEMY_VARIANTS'],
};

function isolar(fonte, nome) {
  const m = new RegExp(`(?:const|let|var)\\s+${nome}\\s*=\\s*`).exec(fonte);
  if (!m) return null;
  let i = m.index + m[0].length;
  const abre = fonte[i];
  if (abre !== '{' && abre !== '[') {               // valor simples (número, string)
    const fim = fonte.indexOf(';', i);
    return fonte.slice(i, fim);
  }
  let prof = 0, texto = null;
  for (let j = i; j < fonte.length; j++) {
    const c = fonte[j];
    if (texto) {                                     // dentro de string
      if (c === '\\') { j++; continue; }
      if (c === texto) texto = null;
      continue;
    }
    if (c === '/' && fonte[j + 1] === '/') { j = fonte.indexOf('\n', j); continue; }
    if (c === '/' && fonte[j + 1] === '*') { j = fonte.indexOf('*/', j) + 1; continue; }
    if (c === '"' || c === "'" || c === '`') { texto = c; continue; }
    if (c === '{' || c === '[') prof++;
    if (c === '}' || c === ']') { prof--; if (prof === 0) return fonte.slice(i, j + 1); }
  }
  return null;
}

const CONHECIDOS = { TAU: Math.PI * 2, PI: Math.PI, Math, Infinity, NaN, undefined, Number, String, Object, Array, JSON };
const escopo = new Proxy({}, {
  has: () => true,
  get: (_, k) => (k === Symbol.unscopables ? undefined : (k in CONHECIDOS ? CONHECIDOS[k] : `<ref:${String(k)}>`)),
});

function avaliar(src) {
  // eslint-disable-next-line no-new-func
  return new Function('escopo', `with (escopo) { return (${src}); }`)(escopo);
}

function serializar(v) {
  return JSON.stringify(v, (k, x) => (typeof x === 'function' ? 'fn:' + x.toString() : x), 1);
}

fs.mkdirSync(SAIDA, { recursive: true });
const resumo = {};
for (const [arquivo, nomes] of Object.entries(TABELAS)) {
  const fonte = fs.readFileSync(path.join(ORIGEM, arquivo), 'utf8');
  for (const nome of nomes) {
    const src = isolar(fonte, nome);
    if (!src) { resumo[nome] = 'NÃO ENCONTRADA'; continue; }
    try {
      const valor = avaliar(src);
      if (nome === 'PROG') {                         // curva de XP calculada nível a nível
        valor.xpTable = Array.from({ length: valor.maxLevel }, (_, i) => valor.xpToNext(i + 1));
        valor.pointsTable = Array.from({ length: valor.maxLevel }, (_, i) => valor.pointsAt(i + 1));
      }
      fs.writeFileSync(path.join(SAIDA, `${nome}.json`), serializar({ _origem: `${arquivo} (commit 10dbf91)`, valor }));
      resumo[nome] = Array.isArray(valor) ? `${valor.length} itens` : (typeof valor === 'object' ? `${Object.keys(valor).length} chaves` : String(valor));
    } catch (e) {
      resumo[nome] = 'ERRO: ' + e.message;
    }
  }
}
console.log(JSON.stringify(resumo, null, 1));
