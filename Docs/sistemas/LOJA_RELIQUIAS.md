# Loja do mercador, relíquias, cápsulas e células

Porte de `js/mundo/inventario.js` (`WorldInv`) do original. Sessão 6.

## Moeda única: células
- No original, `stats.soulsBank` aparece na tela como **"células"**. Almas e células são a mesma moeda.
- `UEZInventoryComponent::AddSouls` agora soma em `Cells`. O salvamento v4 migra: `Cells = Cells + Souls` dos arquivos antigos.
- Ganha-se células com inimigos (`souls` de `ENEMY_TYPES`), baús (`zone.chests[].cells`) e vendendo relíquias.

## Relíquias (`Source/EclipseZero/Inventory/EZRelics.h/.cpp`)
- 7 bases, 6 raridades (peso, multiplicador `k` e preço) e valores de `WORLD_ATRIB` iguais ao original.
- Nome: `<base> <adjetivo> de <região>`; atributos: vida, energia, dano, defesa, crítico, velocidade.
- Valor: `round((12 + nível·3) · raridade.preço · (1 + aprimoramento·0,25))`; venda = 40% do valor (mínimo 1).
- Nível exigido para equipar: `max(1, nível − 4)`. Até **3 equipadas**; mochila com **24** espaços (cheia → vende).
- Atributos equipados entram em `ApplyEquipmentStats` (vida/energia máx., `DamageReduction`, `DamageMult`, `CritChance`),
  chamado no fim de `UEZProgressionComponent::ApplyLevelStats`.

## Estoque do mercador
- Gerador `mulberry32` igual ao do JS. Semente: `h = dia·9973; para cada letra da região: h = h·31 + código`.
- 4 relíquias de nível `nívelDaZona + 1..4`; a 4ª tem raridade mínima 2; sorte 0,3.
- Comprado fica marcado `"<regiao>_<dia>_<i>"` (`MerchantBought`, salvo) e aparece "(vendida)".
- Cápsula de reparo: preço `20 + ordemDaRegião·10` (Velmora = 30), máximo 5, cura 40% da vida.
  O desconto por reputação do original ainda não existe (não há reputação).

## Interface
- Conversa (`UEZDialogueWidget`) mostra **Ver mercadorias** quando o morador é mercador → `AEZPlayerController::OpenShop`.
- `UEZShopWidget`: cabeçalho, células/cápsulas/mochila, 4 linhas COMPRAR, cápsula, VENDER por relíquia, SAIR.
  Botões ficam desligados sem células suficientes ou com o item vendido.
- Mochila (B): linha de cápsula (USAR) e relíquias ([ EQUIPAR ] / [EQUIPADA], clique alterna).

## Dados no mundo
- `AEZNpcCharacter`: `Region`, `ZoneLevel`, `RegionOrder`, `bMerchant` (preenchidos por `Tools/Mundo/povoar_regiao.py`).

## Teste (`Tools/Testes/teste_velmora.py`, PIE em `L_Eclipse_Mundo`)
`dar_celulas 300` → `ir_npc MERCADOR` → `conversar` → `loja` → `comprar 0` → `capsula` → `comprar 1` → `vender` →
`usar_capsula` → `dar_xp 3000` → `equipar_reliquia` → `salvar` → (parar/iniciar PIE) → `carregar` → `loja`.
Resultado em `BUILD_REPORT.md`; captura `Docs/Evidencias/2026-11-20_velmora_loja_mercador.png`.

## Pendente
Aprimorar relíquias (`ap`), reputação e desconto, ferreiro/treinador (serviços), loja de animais, fabricação, ícones.
