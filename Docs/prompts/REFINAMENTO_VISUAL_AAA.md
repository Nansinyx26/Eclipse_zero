# Prompt mestre — refinamento visual AAA (recebido em 2026-11-29)
Resumo fiel do pedido do usuário (texto original na conversa de 2026-11-29). Ordem obrigatória: auditoria → poderes →
muralhas → cyberpunk → cidade abandonada → otimização/testes. Documento de trabalho:
[Docs/sistemas/DOCUMENTACAO_REFINAMENTO_VISUAL_AAA.md](../sistemas/DOCUMENTACAO_REFINAMENTO_VISUAL_AAA.md).

## Problemas apontados
1. Poderes do Kael rápidos demais: a animação termina antes de o efeito aparecer.
2. Efeitos simples: faltam partículas, profundidade, iluminação e impacto.
3. Muralhas parecem grandes blocos pretos, sem arquitetura nem relevo.
4. Prédios cyberpunk poligonais, facetados e com texturas ruins.
5. Construções da cidade abandonada com geometria grosseira e materiais ruins.

Regra central: **corrigir geometria, materiais, texturas, iluminação e animações; não esconder defeitos com efeitos ou
brilho.** Unreal 5.8.4.

## 1. Auditoria antes de mexer
Mapas, poderes, animações, Niagara e materiais de efeito, muralhas, prédios cyberpunk e da cidade abandonada, arquivos-
fonte, resolução e mapas das texturas (Base Color, Normal, Roughness, AO, Height, Emissive), UVs, normais, tangentes,
importação, materiais ausentes/errados, LODs, Nanite, iluminação. Relatório com causa provável, classificado em:
geometria insuficiente · normais incorretas · modelo simplificado demais · material incorreto · textura de baixa
resolução · UV inadequado · falta de relevo · iluminação inadequada · importação · LOD/Nanite · efeitos/animações
incompletos. Não modificar antes de descobrir a origem dos defeitos.

## 2. Poderes — identidade AZUL
A magia do Kael é **azul** (azul elétrico, ciano, azul profundo, branco luminoso, detalhes cristalinos); vermelho não
é a cor principal. Cada poder com forma, movimento, intensidade e comportamento próprios (não só esfera azul ou
estouro de partículas): partículas, cristais, runas, círculos arcanos, ondas, distorção, luz dinâmica, rastros,
explosões, carga, impacto, dissipação.

## 3. Quatro fases por poder (não basta atrasar o golpe)
| Fase | O que mostra | Tempo inicial |
|---|---|---|
| Preparação | corpo se prepara, espada/mãos posicionadas, energia e partículas atraídas, runas surgindo, luz e som de carga | 0,4–0,8 s |
| Carregamento | energia concentrada, partículas intensas, espada/mãos energizadas, runas girando, luz do ambiente muda, corpo mostra esforço | 0,6–1,2 s |
| Lançamento | animação expressiva, efeito na direção do poder, rastros, fragmentos, impacto, som sincronizado | 0,3–0,7 s |
| Pós-efeito | partículas ficam, energia se dissipa, cristais somem, ondas se espalham, luz volta, animação termina natural | 0,8–1,8 s |
Duração individual por poder; especiais e teletransportes podem ser mais longos. Preservar a responsividade: ataques
básicos não ficam lentos; diferenciar poderes rápidos, carregados e especiais.

## 4. Cada poder
- **Corte Arcano:** golpe de espada mágico; energia azul na lâmina, arco luminoso que segue a trajetória da espada,
  ondas, fragmentos cristalinos, impacto, dissipação. Não um plano luminoso estático.
- **Lâmina Dimensional:** lâmina de energia lançada, com carga progressiva, geometria 3D, trajetória própria, rastro
  azul, distorção do ar, luz, colisão, impacto e fragmentação no fim. Não uma imagem plana.
- **Explosão Arcana:** acúmulo em Kael → runas no chão → círculo se expande → cristais surgem → pico → onda de choque →
  partículas lançadas → some aos poucos. Volume e camadas; não só uma luz piscando.
- **Avanço Dimensional:** preparação, distorção, desaparecimento, rastro azul, deslocamento, reaparecimento e estouro
  na chegada; rápido para o combate, mas elaborado; não parecer corrida.
- **Retorno à Aurora:** cinematográfico: concentração, energia no corpo, runas circulares, espada reage, círculo no
  chão, portal abre, energia cresce, Kael some, reaparece no ponto de chegada de Aurora com efeito azul. Mais longo que
  o Avanço; preservar o sistema de viagem e a chegada segura.

## 5. Efeitos AAA
Niagara + materiais: partículas principais e secundárias, cristais, fitas, ondas de choque, runas, círculos, distorção,
brilho e luz, rastros, dissipação; movimento e profundidade 3D. Bloom controlado (nada estourado em branco); silhueta
do personagem e forma do poder sempre legíveis.

## 6. Muralhas
Monumentais e detalhadas, não blocos pretos: alvenaria em grandes segmentos, alturas variadas, contrafortes, torres de
defesa e de observação, ameias, parapeitos, merlões, passarelas, arcos, bases, muralhas espessas, portões monumentais.
Geometria real (blocos variados, relevos, molduras, bordas, colunas, juntas, desgaste, escadas, plataformas) — não só
textura sobre caixa. Materiais PBR (Base Color, Normal, Roughness, AO, Height). Descobrir por que está preto (material
ausente, textura não encontrada, shader, normais invertidas, sem UV, exposição, importação) e corrigir a causa.
Variações de pedra por cidade.

## 7. Prédios cyberpunk
Fachadas com volumes, painéis, estruturas metálicas, vidro, sacadas, varandas, terraços, torres, dutos, tubulações,
plataformas, passarelas, painéis tecnológicos, entradas, sustentação — não só caixas. Investigar o facetado
(polígonos, normais, smoothing, tangentes, triangulação, bevels, quinas, importação, LOD, Nanite); corrigir superfícies
lisas que parecem trianguladas; geometria só onde precisa. Materiais: metal escuro, aço, concreto futurista, vidro,
painéis, pintura, holográfico, placas industriais, emissivo; texturas na resolução da escala; materiais diferentes por
fachada. Luz arquitetônica (neon, painéis, letreiros, entradas, janelas, sinalização) sem tornar o prédio todo
emissivo.

## 8. Cidade abandonada
Decadência com qualidade: fachadas danificadas, torres meio destruídas, estrutura metálica exposta, paredes rachadas,
telhados quebrados, janelas destruídas, sacadas e pontes danificadas, prédios desmoronados, ruínas monumentais.
Materiais: concreto envelhecido, pedra rachada, metal oxidado, madeira podre, vidro quebrado, manchas, sujeira, musgo,
infiltração, pintura descascada, queimado. Vegetação (trepadeiras, raízes, musgo, samambaias, arbustos, arvoretas)
sem esconder a arquitetura. Cinco estados: pouco danificado, abandonado/desgastado, dano estrutural, parcialmente
destruído, ruína monumental.

## 9–11. Texturas, iluminação, otimização
Auditoria de texturas (borradas, baixa resolução, esticadas, repetidas, UV, normal map, roughness, base color, sem
variação, sem height). Materiais mestres + instâncias. Resolução pela distância/tamanho/memória (nem 4K em tudo, nem
textura pequena em fachada grande). Testar sob sol, nublado, pôr do sol, noite, chuva, tempestade, luz artificial,
neblina. Otimizar (RTX 5070 12 GB, Ryzen 7 5700X, 32 GB): Nanite só onde serve, LODs, HISM, instancing, culling,
streaming, mipmaps, MIs, luzes, partículas, transparência, distorção.

## 12–13. Área de testes e ordem
Área de comparação **antes** de aplicar no mundo: um poder de cada tipo, muralha atual × nova, prédio cyberpunk atual
× novo, prédio abandonado atual × novo; perto e longe; geometria, materiais, texturas, luz, detalhe, animação, duração,
desempenho. **Aprovar o padrão antes de aplicar às demais áreas.** Prioridades: 1 poderes · 2 muralhas · 3 cyberpunk ·
4 cidade abandonada · 5 otimização e testes no jogo real. Preservar os originais e registrar as mudanças.
Observação do usuário: não substituir tudo de uma vez.

## 14. Documentação
Atualizar GUIA_GERAL.md, ESTADO_ATUAL.md, BUGS_E_SOLUCOES.md; criar DOCUMENTACAO_REFINAMENTO_VISUAL_AAA.md com
problemas, causas, modelos corrigidos, materiais, texturas, geometria, Niagara, animações, durações, desempenho antes
e depois, testes e pendências.
