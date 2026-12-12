# Plano de migração: 17 fases

## Critério de conclusão (adendo do dono do projeto, 2026-11-20)
O projeto **não** está pronto quando dá para controlar um personagem num mapa. Só termina quando:
- **Funcionalidades originais:** todas reconstruídas e testadas pelo comportamento (`Docs/PARIDADE.md`).
- **Mundo:** as 11 regiões e 141 zonas formam um mundo contínuo (World Partition, sem salas), com terreno, rios,
  florestas, estradas, ruínas, masmorras, pontos de interesse, NPCs e atividades (`Docs/sistemas/MUNDO_REGIOES.md`).
- **Cidades:** completas e vivas, com ruas, lojas que compram e vendem, tavernas com interior, ferreiros, NPCs com
  rotina e diálogos.
- **Criador de personagem:** completo, com os 33 campos do original, cabelo e barba sem atravessar e classes com
  equipamento inicial (`Docs/sistemas/CRIADOR_PERSONAGEM.md`).
- **Equipamento visível:** armaduras, capacetes, luvas, botas, armas na mão e nas costas.
- **Mapa mundial e navegação.**
- **Interfaces completas** para PC e Android.
- **Os 18 testes do adendo** passando.

Situação: ✅ feito e verificado · 🟡 em andamento · ⬜ não começado. Detalhes do dia a dia em `ESTADO_ATUAL.md`.

| Fase | Conteúdo | Situação |
|---|---|---|
| 1 | Verificação do MCP e do ambiente | ✅ MCP com 21 toolsets, UE 5.8.4, MSVC 14.52, Blender, Python |
| 2 | Auditoria do projeto web | ✅ nível de sistema (`AUDITORIA_WEB.md`); auditoria fina por sistema no início de cada fase |
| 3 | Documentos obrigatórios | ✅ CLAUDE, Guia Geral, Estado Atual, Bugs e Soluções, Build Report |
| 4 | Inventário de modelos e recursos | ✅ 3.273 arquivos (`INVENTARIO_ASSETS.md` + CSV) |
| 5 | Arquitetura do projeto Unreal | ✅ pastas de Content, módulo C++ por sistema, compilado |
| 6 | Importação e validação dos primeiros GLB | ✅ 5 heróis + 8 armas + 1 prédio, escala e orientação validadas no PIE |
| 7 | Primeiro personagem jogável | 🟡 Kael jogável no PIE com a malha original; falta rigging e animação |
| 8 | Movimentação e câmeras | 🟡 isométrica e 3ª pessoa verificadas no PIE; falta o teste manual das teclas |
| 9 | Combate e habilidades | 🟡 combate corpo a corpo do original, lobos com IA, XP e salvamento verificados no PIE; faltam habilidades, defesa, projéteis, efeitos |
| 10 | Primeira região explorável | ⬜ |
| 11 | NPCs, missões e interações | ⬜ |
| 12 | Inventário, armas e armaduras | ⬜ |
| 13 | Interfaces e progressão | ⬜ |
| 14 | Áudio, gráficos e efeitos | ⬜ |
| 15 | Otimização Windows | ⬜ |
| 16 | Otimização Android | ⬜ |
| 17 | Testes e empacotamento | ⬜ |

## Fase 7: rigging dos heróis (decisão técnica)
Os GLB dos heróis não têm esqueleto. Caminho escolhido (local, sem custo, sem serviço externo):
1. **Blender 5.2 sem janela** (`blender -b -P`): importar o GLB, criar uma armadura com os **nomes de ossos do
   esqueleto padrão da UE5** (pelvis, spine_01…, clavicle_l, upperarm_l…), posicionada pelas medidas da malha
   (o mesmo princípio do `tools/blender/corpo_pose_a.py` do original).
2. **Pesos automáticos numa cópia fechada da malha** (remalha por voxels) transferidos para a malha real, como o
   original já fazia nos corpos atléticos. Os GLB do Meshy não são fechados e o "bone heat" falha direto neles.
3. Exportar FBX → importar como SkeletalMesh → **IK Retargeter** para usar animações de locomoção como base.
4. Animações de identidade de cada classe (golpes, idles, poses de arma) vêm depois, na Fase 9, feitas por classe.

Alternativa registrada: o rig automático do Meshy (o GM do original foi feito assim) gasta créditos e precisa da
chave de API do dono do projeto. Só com autorização.

## Escopo da versão nativa: o que é novo (não existe no original)
- Dash separado da esquiva (Alt). Caminhar segurando Ctrl (no original, caminhar era o analógico pela metade).
- Olhar com o mouse na 3ª pessoa (no original, a câmera girava arrastando com o botão direito).
