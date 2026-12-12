# Prompt do usuário (2026-11-29) — correção do terreno, da vegetação e das estruturas do mundo

**Recomendação do próprio usuário:** fazer primeiro uma VARREDURA de todos os atores e coordenadas no mapa, antes de
qualquer correção em massa. Não basta abaixar tudo no eixo Z, porque isso enterraria casas, castelos e fundações.

**Imagens de referência** (direção de arte, não texturas):
- vale com castelo e vila sob montanhas;
- ruínas de pedra tomadas pela floresta (musgo, raízes, escadarias);
- clareira com grama alta, flores e pinheiros na névoa;
- castelo com muralhas sobre rochas.

Legendas:
- "Aurora e Viralejos: vegetação contínua, árvores tridimensionais e terrenos naturais";
- "Cidade Abandonada: ruínas integradas ao solo, vegetação invadindo estruturas";
- "Vegetação: grama variada, flores, arbustos e árvores com folhagem volumétrica";
- "Estruturas: castelos, casas e muros apoiados corretamente no terreno".

"Viralejos" = os vilarejos de Velmora (Pedramusgo, Moinho). "Cidade Abandonada": conferir no projeto qual região é
(original: `cidademorta` = Cidade Morta).

## Texto (resumo fiel dos itens)
1. **Auditoria:** terrenos sem vegetação; árvores com modelos da versão Web; objetos com Z incorreto; construções sem
   contato com o terreno; escala ou transformação incorreta; regiões sem material de terreno; sistemas de vegetação
   desligados.
2. **Grama em todas as regiões**, sem cobrir tudo por igual:
   - onde: arredores de Aurora e dos vilarejos, estradas, campos, encostas, florestas, beira de rios e lagos, Cidade
     Abandonada;
   - ferramentas: Foliage, Nanite, ISM/HISM, Landscape Grass, vento e variação;
   - respeitar caminhos, pedras, construções, rios e áreas pavimentadas.
3. **Trocar as árvores antigas da versão Web** por árvores 3D de qualidade:
   - tronco, galhos e folhagem volumétrica, materiais PBR, vento, LOD e Nanite;
   - espécies por bioma;
   - nada de árvores planas ou 2D.
4. **Corrigir TODAS as estruturas flutuantes** (prioridade):
   - auditoria e correção por traços de linha, altura e colisão;
   - fundações em contato com o terreno;
   - muros acompanham o relevo;
   - estruturas grandes ajustadas uma a uma;
   - não enterrar nem destruir fundações;
   - preservar a arquitetura.
5. **Cidade Abandonada:** auditoria própria.
   - corrigir: casas e torres flutuando, ruínas sem contato, destroços, vegetação atravessando, árvores suspensas,
     grama faltando, estruturas parcialmente enterradas;
   - deve parecer abandonada (vegetação invadindo, raízes, musgo), não uma cidade normal.
6. **Integração:** transição natural entre cidades e natureza, sem bordas artificiais.
7. **Qualidade gráfica:** Nanite, Lumen, VSM, PBR, Landscape, Foliage, World Partition, LOD e HLOD.
8. **Preservação:**
   - não recriar o mapa, não excluir cidades, não mudar os limites do mundo;
   - não mexer em NPCs, combate, PORTAIS, classes e personagens;
   - não trocar asset melhor por pior;
   - **backup e registro dos objetos antes de mudança em massa**.
9. **Testes:** Aurora de vários ângulos, vilarejos, caminhos, Cidade Abandonada, árvores 3D, vegetação, nada
   flutuando, colisão e navegação, desempenho.
10. **Relatório final:**
    - árvores antigas trocadas e novas adicionadas;
    - regiões com grama;
    - estruturas corrigidas e pendentes;
    - sistemas usados;
    - o que não deu;
    - desempenho.
