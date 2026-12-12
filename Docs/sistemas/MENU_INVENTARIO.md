# Menu principal, seleção de herói, inventário e Continuar

## Menu (`L_MenuPrincipal`, mapa inicial do jogo)
- `AEZMenuGameMode` (sem herói) + `AEZMenuPlayerController` (cursor, só interface) + `UEZMainMenuWidget` (UMG em C++).
- **NOVO JOGO** abre o elenco. Desbloqueio do `characters.js`: Kael e Orion `always`; Lyra, Drakos e Sera ficam
  "BLOQUEADO · Capítulo N" até a campanha (Fase 11) gravar o progresso.
- **CONTINUAR** fica ativo se existe `EZ_Espaco_0`; lê o herói do salvamento e aplica tudo ao entrar.
- **SAIR** fecha o jogo. Botões: `UEZPayloadButton` (identificador por botão); `HandleButton` também é usado nos testes.
- Viagem: `OpenLevel(L_Prototipo_Movimento, "Hero=<id>")`. `AEZGameMode` lê `?Hero=`, aplica `DA_Hero_<Id>` e,
  no "Continuar", carrega o salvamento no próximo quadro.

## Inventário (`UEZInventoryComponent`)
- Armas de `DT_Weapons` (9 do `WEAPON_DEFS`; o Exoesqueleto fica para as armaduras), com dono, tipo, dano, alcance,
  descrição, malha, comprimento real e empunhadura (`tools/importar_arma.py`).
- O herói começa com as armas da ficha e equipa a primeira que não é acessório (a Granada é "sempre equipada").
- Equipar troca o estilo de combate quando a arma pede: Pistola Oculta → combos `orion_pistol`.
- **Células** (no original `soulsBank`, mostrado como "células"): inimigos dão de mín a máx de `souls`; baús e vendas também.
- Mochila na tecla **B** (`UEZInventoryWidget`): células, armas (EQUIPAR/EQUIPADA/SEMPRE EQUIPADA), cápsulas (USAR) e
  relíquias (equipar/desequipar, até 3). Loja e relíquias: [LOJA_RELIQUIAS.md](LOJA_RELIQUIAS.md).

## Salvamento v4
Inclui células, itens, armas, arma equipada, baús abertos, relíquias (e equipadas), cápsulas, dia do mundo e itens
comprados do mercador. Arquivos antigos continuam carregando (almas somadas às células).

## Testes (`Tools/Testes/teste_menu.py`)
menu → `botao novo` → `botao heroi_orion` → `heroi` → `equipar modulo_stealth` → `salvar` → (parar/iniciar PIE) →
`botao continuar` → `heroi`. Resultado e capturas em `BUILD_REPORT.md` e `Docs/Evidencias/`.

## Pendente
Menu de pausa, configurações (gráficos, áudio, controles, idioma), tela de morte com botões, 5 espaços de salvamento
na interface, armaduras, fabricação, arma visível na mão.
