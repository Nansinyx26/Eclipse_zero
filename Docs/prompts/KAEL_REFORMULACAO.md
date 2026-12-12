# TAREFA: Reformular o personagem KAEL VEYRON (Eclipse Zero, UE 5.8.4)

## Objetivo
Reconstruir o Kael para ficar idêntico às 6 imagens de referência (anexas), montando as peças GLB geradas na Meshy como camadas modulares sobre um corpo base único.

## Referências visuais (ordem das imagens)
1. Base mesh/wireframe: proporções, topologia, rosto, cabelo e barba (frente, costas, 3 vistas da cabeça).
2. Visual base: subarmadura preta tecnológica, calça cargo preta, luvas, botas.
3. Armadura completa: couraça, ombreiras com espinhos, faldas, grevas, manoplas.
4. Armadura + manto rasgado + espada na mão.
5. Armadura + manto (sem espada).
6. Armadura + manto + espada nas costas com arnês cruzado no peito.

## Aparência do corpo base
- Homem atlético, ~1,85 m, pose A (A-pose), rosto sério, pele morena.
- Cabelo curto, espetado no topo, laterais com degradê (fade), cor azul-marinho escuro (#0B1E5B) com leve brilho.
- Barba cheia aparada, escura.
- Usar UMA malha de corpo + cabeça (Skeletal Mesh) no esqueleto padrão do projeto; todas as peças compartilham esse esqueleto.

## Mapeamento de peças (slots)

| Slot | Arquivo GLB | Observação |
|---|---|---|
| Subarmadura (torso+braços) | Subarmadura Tecno.glb | camada base, sempre visível |
| Calça | fantasy_pants.glb | camada base |
| Botas | Botins da Fenda Silenciosa.glb | padrão; Botas Alta-Fenda.glb = variante |
| Grevas | Greva da Rachadura Azul.glb | sobre as botas/calça |
| Couraça + ombreiras | Fantasy Armor.glb | ombreiras com espinhos (se não vierem junto, gerar/usar "Ombreira do Eclipse Eterno" na Meshy) |
| Manoplas | Spiked Gauntlet.glb (+ Armored Gauntlet.glb) | antebraço com espinhos; luvas pretas por baixo |
| Faldas | Faldas da Noite.glb | cintura/quadril |
| Tassetes | Tassete Asa-de-Corvo.glb | coxas, sobre as faldas |
| Manto | Manto do Abismo Rachado.glb | costas, barra rasgada, forro azul |
| Elmo (opcional, toggle) | Elmo Corvo-Rachado.glb | oculto por padrão |
| Espada | frostmourne.glb | lâmina azul com runas |
| Arnês da espada | sword_harness (1).glb | tiras cruzadas no peito |

## Regras obrigatórias
1. **Manter 100% dos polígonos originais** (~1.500.000 por peça). Não reduzir, não decimar, não gerar LOD que substitua o LOD0.
2. Importar cada GLB como Skeletal Mesh separado, com o mesmo esqueleto do corpo base (retarget/skin transfer se necessário) e usar **Leader Pose Component** para todas as peças seguirem a animação do corpo.
3. Ajustar escala e posição de cada peça ao corpo base (pivô na origem do personagem, Z para cima, 1 uu = 1 cm). Corrigir qualquer intersecção (mesh clipping) entre camadas, usando masks de corpo para ocultar a pele por baixo da armadura.
4. Cada slot deve ser um componente independente, com função Equip/Unequip por slot (preparar para o sistema de armaduras modulares e para as 5 classes).
5. Materiais: preto/grafite desgastado + veios emissivos azuis (#2A3FFF). Emissive controlado por um parâmetro único `EmissiveIntensity` (Material Instance), para animar pulso/efeito de poder.
6. Manto com simulação (Chaos Cloth), com colisão contra corpo, ombreiras e espada; pesos de pintura para evitar atravessar.
7. Espada: dois estados — **mão** (socket `hand_r`, empunhadura alinhada à palma) e **costas** (socket nas costas, inclinada na diagonal como na imagem 6, presa pelo arnês). Criar sockets `Sword_Hand` e `Sword_Back` e a animação/transição de sacar e guardar.
8. Cabelo e barba: Groom (Hair) ou cards de cabelo, com a cor azul-marinho da referência.

## Entregáveis
- Blueprint `BP_Kael_Veyron` com todos os slots montados.
- Master Material + Material Instances por peça.
- Level de teste com Kael em A-pose, vista frente/costas, e rodando idle/walk/run para validar skinning e cloth.
- Lista do que foi feito, do que ficou pendente e de qualquer peça que precisou de ajuste.

## Critério de aceite
Comparar lado a lado com as imagens 3, 4, 5 e 6 (frente e costas). Todas as peças presentes, sem clipping visível, emissivo azul funcionando, manto reagindo ao movimento, espada alternando entre mão e costas, e polígonos originais preservados.
