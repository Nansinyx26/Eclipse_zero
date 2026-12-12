# Rigging e animação dos heróis e dos moradores

## Pipeline (Kael feito; os outros 4 heróis pelo mesmo caminho)
1. **Rigging no Blender sem janela:** `Tools/Blender/rig_heroi.py <glb original> <glb de saída>`
   - Lê o GLB original sem alterá-lo e grava `Data/Rigged/<heroi>_rig.glb`.
   - Esqueleto de 23 ossos com nomes do manequim UE5: root, pelvis, spine_01..03, neck_01, head e
     clavicle/upperarm/lowerarm/hand/thigh/calf/foot/ball `_l/_r`.
   - Juntas medidas na malha: mãos pelos extremos laterais (pose A do Meshy), resto por proporção da altura.
   - Pesos por distância ao segmento de cada osso: 1–2 ossos por vértice, decaimento 1/d⁴. O "bone heat" do Blender
     falha nos GLB do Meshy (ver BUGS_E_SOLUCOES.md).
2. **Unreal:** `Tools/Import/retarget_heroi.py`
   - Importa o rig.
   - Cria IK Rigs automáticos (manequim e herói) e o retargeter `RTG_Mannequin_Kael`, com cadeias mapeadas por nome.
   - Redireciona as animações-base para `Animations/Retarget/Kael/` (28 assets).
3. **Ficha:** `Tools/Import/ligar_animacoes_kael.py` preenche no `DA_Hero_Kael` a malha, o ajuste da malha e as
   animações. O C++ faz o resto.

## Moradores (sessão 8)
- Os 7 modelos de morador do original (`assets/npcs/meshy`: Bardo, camponesa, comerciante, ferreiro, guarda, hacker,
  operário; 1,90 m, de 135 mil a 641 mil vértices) passam pelo mesmo `rig_heroi.py`, com duas opções novas:
  - `--mao 0.30 0.85`: a faixa onde procurar as mãos (o guarda e a camponesa estão em pose T, mãos a 73–78 % da altura).
  - `--poses`: grava no GLB as poses **sentado** (pelve desce o comprimento da coxa, coxas à frente, canelas para
    baixo, mãos nos joelhos) e **deitado** (braços ao longo do corpo). O pacote do manequim não tem essas animações.
  - Saída: `Data/Rigged/NPCs/<modelo>_rig.glb`. Todos com 0 vértices sem peso.
- `Tools/Import/retarget_moradores.py [modelo...]`: importa em `/Game/EclipseZero/NPCs/<modelo>/Rig`, cria `IK_<modelo>`
  e `RTG_Mannequin_<modelo>` (reaproveita o `IK_Mannequin` do Kael) e redireciona parado/andar/correr e o blend space
  para `Animations/Retarget/<modelo>/` (18 assets cada).
- `construir_cidade.py` e `povoar_regiao.py` ligam a malha, o blend space e as poses no morador (`esqueleto()`); sem
  rig, continua a estátua.
- `AEZNpcCharacter::UpdateAnimation`: Single Node; blend space pela velocidade; **sentado**/**deitado** só depois
  de chegar ao lugar (`Settle`: anda até o assento ou a cama e então para, sem colisão). Deitado: o corpo gira 90°
  (frente para cima) e os pés ficam em `LyingOffset` (95, 0, −25).
- Verificado no PIE: taverna às 20 h com 5 fregueses sentados, guardas deitados no quartel às 23 h, ronda e caminhos
  andando de dia (`Docs/Evidencias/2026-11-21_moradores_*.png`).

## Animação no jogo (`AEZHeroCharacter::UpdateAnimation`)
- **Modo Single Node:** blend space de locomoção (parado/andar/correr) pela velocidade; pulo e queda no ar.
- **Golpes:** animação única com a velocidade ajustada para durar `preparação + ativo + recuperação` do golpe original.
  - Leves seguem a posição no combo: 1º, 2º e 3º golpe.
  - Pesado e carregado têm animação própria.
- **Esquiva, dano e morte:** animações próprias.

## Substituição temporária (identificada)
As animações são as do **manequim UE5** (pacote oficial da engine, copiado em `Content/Characters/Mannequins`).
O original anima por código (`js/models/kael.js`, `SWING_STYLES`, idles por herói) e não tem arquivos de animação.
As animações de identidade de cada classe (golpes diagonais do Kael, machado do Drakos, arco da Lyra…) entram nos
campos do `DA_Hero_*` sem mudar código.

## Verificado
- 140.630 vértices com peso, nenhum sem.
- No PIE: pé no chão, pelve a 101 cm, cabeça a 165 cm, lados certos, braços em repouso. Evidência:
  `Docs/Evidencias/2026-11-20_kael_esqueleto_tps.png`.

## Pendente
- Arma na mão/costas: precisa de soquete no `hand_r` com orientação conferida em captura. Comprimento e empunhadura
  já estão na `DT_Weapons`.
- Lyra, Drakos, Sera e Orion: rodar o mesmo pipeline.
- Moradores: gestos do original (comer, beber, cantar, trabalhar na bancada), conversa com animação, alaúde do bardo.
- Casaco: hoje segue as pernas. Tecido (Chaos Cloth) no futuro.
- Animation Blueprint com transições suaves, para substituir o Single Node.
