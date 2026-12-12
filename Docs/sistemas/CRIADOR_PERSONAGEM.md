# Criador de personagem

## O que o original tem (`js/criacao/`, lido em `Data/WebExport/runtime/PERS_*.json`)
- **5 classes** (`PERS_CLASSES`), cada uma lutando como um herói-base. Cada classe tem cor, ícone, papel,
  descrição, atributos, bônus e notas.

  | Classe | Herói-base | Vida · energia · velocidade |
  |---|---|---|
  | Guerreiro | Drakos | 150 · 90 · 210 |
  | Mago | Sera | 90 · 135 · 228 |
  | Assassino | Orion | 82 · 100 · 268 |
  | Patrulheiro | Lyra | 92 · 110 · 250 |
  | Guardião Arcano | Kael | 115 · 115 · 232 |
- **33 campos de aparência** (`PERS_APAR`):
  - Estilo do modelo (realista/estilizado).
  - **Peças GLB:** corpo (4), rosto (8), cabelo (26), barba (17), bigode.
  - **Rosto em controles deslizantes:** largura, mandíbula, queixo, nariz, boca, tamanho dos olhos, altura das sobrancelhas.
  - **Corpo:** tipo, altura (92–108%), porte.
  - **Pele, rosto, olhos e sobrancelhas:** tom de pele (8), formato do rosto, olhos (12 cores), sobrancelhas.
  - **Cabelo:** penteado e cor (11).
  - **Barba:** cor, comprimento, volume, densidade dos fios, tonalidade, grisalho.
  - **Marcas e roupa:** marcas, roupa inicial, cor da roupa (8), cor dos detalhes.
- **Prévia 3D:** girar, aproximar (corpo, busto, rosto), poses (parado, guarda, vitória, correndo, golpe), ALEATÓRIO.
- **Equipamento inicial:** conjunto do Iniciado (capuz, peitoral, luvas, calças, botas, capa e o outro peitoral na
  mochila). Arma da classe.
- **Nome:** 2–16 caracteres, sem repetir na conta. Personagem com id próprio e mundo próprio.

## Como será reconstruído
1. **Esqueleto comum** para os corpos (rig com `Tools/Blender/rig_heroi.py`, mesmo nome de ossos dos heróis).
   As peças (rosto, cabelo, barba, armaduras do Iniciado) são ligadas a ele.
2. **Encaixe sem atravessar:** cabelo, barba e capuz são posicionados pelo crânio e pela mandíbula **medidos na malha**
   (o mesmo princípio de `docs/CRIACAO_ENCAIXE.md` e `docs/BARBAS.md` do original). O encaixe é feito offline no
   Blender (pesos copiados do corpo para cada peça) e validado com capturas de frente, perfil e costas.
3. **Personagem modular na Unreal:** `SkeletalMeshComponent` líder (corpo) + peças com Leader Pose. As cores (pele,
   cabelo, barba, olhos, roupa) vão por parâmetros de material. Os controles deslizantes do rosto viram morph targets
   gerados no Blender a partir das medidas do original.
4. **Tela UMG** com abas (classe, aparência, equipamento), prévia 3D num estúdio de captura (giro, zoom
   corpo/busto/rosto, poses), nome validado, CRIAR. Salva em `UEZSaveGame` (perfil + aparência) e entra no mundo.
5. A aparência vale no mundo, nos menus, com equipamento e nas animações (mesmo esqueleto dos heróis).

## Recursos originais
227 GLB de `assets/Criar_Personagem/` (103 com Draco), 12 cabelos de `assets/cabelos/`, barbas de
`assets/personagens/barbas/`, miniaturas PNG. Os cabelos pesam 1,25 GB: reduzir no Blender antes de importar.

## Situação
⬜ Dados auditados e extraídos. Implementação começa depois da primeira região jogável (ver `ESTADO_ATUAL.md`).
