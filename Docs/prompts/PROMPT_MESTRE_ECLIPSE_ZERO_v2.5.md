# ECLIPSE ZERO — PROMPT MESTRE PARA CLAUDE CODE (v2.5)

Projeto: Eclipse Zero | Unreal Engine 5.8.4 | Blender | Meshy MCP | Claude Code

> **Foco da v2.5: implementação no jogo.** Modelar não basta. Cada fase só termina quando o conteúdo está **funcionando dentro do jogo** (importa, aparece, colide, carrega e descarrega, persiste no save e roda no FPS alvo), com evidência. Veja a seção 1 (regras 13 a 16) e as seções 12 e 13.

**O que mudou da v2.4 para a v2.5** (a numeração das seções 0 a 11 foi mantida, para não quebrar referências):

- Novas seções **12** (implementação no jogo) e **13** (testes e evidências no jogo).
- Novas regras **13 a 16** na seção 1: entrega = funcionando no jogo, reuso antes de criar, tudo novo desligável, comparação com a linha de base.
- **Fase 0** agora também audita pontos de integração e infraestrutura de teste, e mede uma **linha de base (baseline)**.
- **Fases 2.1 e 2.2:** ordem "blockout no jogo primeiro, arte final depois"; novas subseções de implementação no jogo; critérios de aceitação medidos dentro do jogo.
- **Definição de pronto** (seção 10) exige verificação no jogo.
- **Perguntas em aberto** 9 a 13.
- Consistência: a seção 9 e os títulos das Fases 2.1 e 2.2 agora deixam claro que o trabalho inclui a integração no jogo, e que o Castelo Real fica na cidade de Lv 150.

---

## 0. LEIA PRIMEIRO — O QUE FAZER AGORA

Execute **SOMENTE a FASE 0** (seção 5). Ao terminar, **PARE** e aguarde a mensagem `APROVADO: FASE 1` do usuário.

Na Fase 0 você só pode escrever em três lugares:
1. Criar a branch Git (seção 5).
2. Criar o relatório `docs/eclipse-zero/FASE_0_RELATORIO.md`.
3. (Opcional) `docs/eclipse-zero/evidencias/FASE_0/`, apenas para logs e capturas que o relatório cita.

Todo o resto é **somente leitura**: não edite arquivos do projeto, não crie modelos 3D, não gere assets, não altere configs, não salve mapas, não mexa em Blueprints.

Abrir o editor ou rodar o jogo **apenas para medir** é permitido se nada for salvo no projeto (detalhes no item 5.2.q). Se não der para garantir isso, não rode e marque `[NÃO VERIFICADO]`.

As seções 7 e 8 (Fases 2.1 e 2.2) são especificações de fases futuras. Leia para planejar. **Não execute.**

As seções 12 e 13 são o **padrão de implementação e teste de toda fase futura**. Na Fase 0, use-as para planejar e propor (itens 5.2.p, 5.2.q e relatório), sem implementar nada.

---

## 1. REGRAS ANTI-ERRO (valem o tempo todo)

1. **Verifique, não presuma.** Nunca invente caminho, classe, função, plugin, propriedade ou comportamento. Cite o arquivo (e a linha, quando possível) de onde tirou cada afirmação. Use estas etiquetas:
   - `[VERIFICADO]` — você viu no projeto/engine (cite o caminho).
   - `[INFERIDO]` — dedução sua (explique por quê).
   - `[NÃO ENCONTRADO]` — procurou e não achou (diga onde procurou).
   - `[NÃO VERIFICADO]` — não conseguiu testar ou confirmar.
2. **Confira a engine instalada.** A versão é UE 5.8.4. Não confie na memória para APIs, nomes de plugins, módulos, comandos de console ou configurações: confirme nos headers, fontes, arquivos `.uplugin`, `.ini` e documentação locais da versão instalada.
3. **Nada de "pronto" sem evidência.** Mostre saída de build, log, comando executado, contagem, render ou captura. Se não conseguiu testar, diga.
4. **Mudanças pequenas e reversíveis.** Um assunto por commit, mensagem descritiva, sem force push, sem commitar em `main`/`master`, sem apagar ou mover arquivos existentes sem aprovação.
5. **Preserve o que existe** (lista de PROTEGIDOS na seção 3). Não refatore, renomeie nem "melhore" nada fora do escopo. Estenda por composição (novos componentes, DataAssets, subsistemas), nunca editando classes existentes.
6. **Dúvida bloqueante: pergunte e espere.** Dúvida pequena: escolha a opção mais conservadora e registre a suposição no relatório.
7. **Sem valores fixos espalhados no código.** Parâmetros ficam em DataAssets, DataTables ou Config (ex.: `CelestialIslandsConfig`). Respeite o DataAsset de desempenho (FPS alvo).
8. **Não fabrique números.** Orçamentos técnicos (polígonos, texturas, draw calls, memória) são **propostos** na Fase 0 e só valem depois de aprovados.
9. **Antes de cada commit:** rode `git status` e `git diff --stat`. Confirme que nenhum arquivo PROTEGIDO foi tocado e que nada fora do escopo entrou.
10. **Erro apareceu? Pare.** Leia a mensagem inteira e corrija a causa. Não contorne desativando checagens, avisos ou testes.
11. **Ordem de autoridade em caso de conflito:** (1) a instrução mais recente do usuário, (2) este arquivo, (3) as imagens de referência, (4) o seu julgamento. Se dois trechos deste arquivo se contradizem, **não decida sozinho**: registre em "Perguntas em aberto".
12. **Relato honesto ao fim de cada etapa:** o que foi feito, o que NÃO foi feito, o que ficou não verificado e os riscos.
13. **Entrega = funcionando no jogo.** Arquivo no disco ou modelo no Blender não é entrega. Entrega é conteúdo importado, configurado, carregável e testado dentro do jogo (seções 12 e 13).
14. **Reuso antes de criar.** Antes de criar qualquer sistema (progressão, desbloqueio, save, fast travel, clima, marcadores de mapa, IA de fauna), procure o equivalente existente (item 5.2) e integre com ele. Sistema paralelo só com aprovação.
15. **Tudo novo é desligável.** Conteúdo e lógica novos ficam atrás de uma flag em DataAsset/Config (nome proposto: `bEnableWorldExpansion`, a confirmar na Fase 0), para reverter sem apagar nada.
16. **Compare com a linha de base.** Avisos de log, FPS, memória e tempo de carregamento são sempre comparados com o baseline medido na Fase 0. "Sem avisos novos" só vale contra o baseline.

---

## 2. AMBIENTE E FERRAMENTAS

- Na Fase 0, descubra e registre: MCPs conectados (Blender, Meshy, Unreal, outros); Blender instalado (caminho, versão, se roda headless com `blender -b -P script.py`); caminho do editor UE, UnrealBuildTool e Python do editor; Git LFS ou Perforce em uso.
- Descubra também **como testar no jogo**: como abrir o editor por linha de comando, como rodar PIE, standalone e build empacotada, se há Automation Tests ou Gauntlet configurados, e se o Python do editor está habilitado. Registre os comandos exatos que funcionaram.
- Descubra se o projeto tem **código C++** (`Source/`) ou é só Blueprint. Isso decide a estratégia da seção 12.3.
- Se uma ferramenta exigida (ex.: Meshy MCP) não estiver disponível, **pare e informe**. Não simule o resultado.
- **Reprodutibilidade:** gere os modelos Blender por scripts Python versionados em `Tools/Blender/` (um script por módulo ou coleção), em vez de depender só de `.blend` binário. Salve `.blend` em versões incrementais (`_v001`, `_v002`...). A importação na UE também deve ser scriptada (seção 12.5).
- Assets binários da UE (`.uasset`, `.umap`) não se editam como texto. Alterações só via editor, Python do editor ou commandlets, sempre na branch.
- Verifique `.gitignore` e `.gitattributes`: `Saved`, `Intermediate`, `DerivedDataCache` e `Binaries` ficam fora do controle de versão; binários grandes via LFS se o projeto já usa. Relate qualquer ajuste necessário, não faça sozinho.
- Não altere `Config/*.ini`, o `.uproject` nem plugins habilitados, e não crie módulo ou plugin novo, sem mostrar o diff e ter aprovação.

---

## 3. ESCOPO PROTEGIDO

**Preservar integralmente:** classes de personagem, combate, criador de personagem, armaduras e todas as funcionalidades existentes.

- Na Fase 0, liste os caminhos concretos desses sistemas no relatório. Eles passam a ser **somente leitura**.
- Integração com eles só por interfaces, eventos, delegates ou DataAssets. Nunca por edição direta.
- As **Ilhas Celestes já existentes** são bioma oficial: preservar e expandir, não substituir.

### 3.1 Decisões confirmadas pelo usuário (09/12/2026) — prevalecem sobre qualquer trecho contraditório

1. **Local do Castelo Real:** na **cidade segura de Lv 150** (a maior capital do mapa), **não em Aurora**. Os nomes de fase e de arquivo com "Aurora" foram mantidos como o usuário definiu; não deduza daí que o castelo fica em Aurora.
2. **Altura:** a torre central tem **500 m de altura real** no mundo do jogo (parâmetro `CastleSilhouetteHeight`, padrão 500 m).
3. **Quantidade de estruturas:** **centenas** ao redor do castelo (não 100). Proponha o número exato na Fase 0, conforme o orçamento técnico, para aprovação.
4. **Capital Celeste ≠ Castelo Real:** o castelo da ilha principal das Ilhas Celestes é **outro castelo**, com identidade própria e **grandiosidade celestial**, visualmente distinto do Castelo Real (silhueta, proporções, materiais e ornamentos). Referência: `Reference/Ilhas_Celestes.png`.
5. **15 cidades seguras:** criar **Lv 30 — Vila das Brumas** e **Lv 40 — Cidade de Valdora**, que não aparecem no mapa, sem alterar as regiões existentes. Progressão de Lv 10 a Lv 150, de 10 em 10. Aurora não conta entre as 15.
   - **Vila das Brumas:** cidade segura medieval, com pontes de madeira, rios e cristais mágicos. Posição **confirmada**: **sudoeste, no caminho entre a cidade de Lv 20 e Valdora** (substitui a sugestão anterior, entre a Floresta Sombria e o Pântano Sombrio).
   - **Valdora:** muralhas de pedra, mercado, torres defensivas e grandes pontes. Região central-sudeste, perto do cruzamento dos rios, antes da cidade de Lv 50.
6. **Ruínas de Veyron:** vale `Reference/Ruinas_de_Veyron.png` (ruínas góticas em campo verde, céu azul), não o visual avermelhado do mapa.
7. **Cidade subterrânea:** **mistura** de cyberpunk neon (mapa) com fantasia gótica e cristais (`Reference/Cidade_Subterranea.png`).

---

## 4. CONTEXTO DO MUNDO E REFERÊNCIAS

**Resumo do mapa de referência (fonte: imagem do mapa):**

- Mundo ~4x maior que um mapa comum, um único continente com os biomas: Floresta Sombria, Deserto de Sáhr, Pântano Sombrio, Montanhas de Gelo, Ruínas de Veyron, Cratera Infernal e Ilhas Celestes.
- **Aurora**: cidade inicial segura, centro-sul, murada, luzes douradas, marcação "ZONA SEGURA".
- Estrada principal em espiral para fora de Aurora, com **15 cidades seguras** (escudos azuis; Lv 10, 20, 30 ... 150). O tamanho cresce por nível: Lv 10 é uma pequena vila fortificada; Lv 150 é uma enorme capital, sede do **Castelo Real**. O perigo aumenta com a distância de Aurora.
- Obeliscos azuis de fast travel em cada cidade e nos cruzamentos importantes. Vilas e estalagens ao longo das estradas.
- Lagos e rios com vida marinha (peixes, baleias, tartarugas, águas-vivas, corais luminosos), pontes de madeira, docas, cabanas de pesca.
- **Local secreto:** entrada discreta num penhasco, com brilho neon ciano, levando a uma cidade cyberpunk subterrânea (túnel longo a partir da superfície). O estilo mistura cyberpunk neon com fantasia gótica e cristais (seção 3.1).
- UI do mapa: rosa dos ventos e legenda (cidade segura, vila, viagem rápida, lago/rio, entrada secreta, castelo real).

**Imagens de referência (obrigatórias como padrão visual).** Caminhos esperados — o usuário pode ajustar:

- `Reference/Mapa_EclipseZero.png`
- `Reference/Castelo_Real_Aurora.png`
- `Reference/Ilhas_Celestes.png`
- `Reference/Salao_do_Trono_Aurora.png` (padrão do interior, seção 7.3)

Referências dos biomas (guardar para fases futuras; **não** implicam executar nada agora):

- `Reference/Floresta_Sombria.png`
- `Reference/Deserto_de_Sahr.png`
- `Reference/Pantano_Sombrio.png`
- `Reference/Montanhas_de_Gelo.png`
- `Reference/Ruinas_de_Veyron.png`
- `Reference/Cidade_Subterranea.png`

Onde uma imagem de bioma divergir do mapa ou do texto, **não escolha sozinho** (as decisões da seção 3.1 já resolvem Veyron e a cidade subterrânea).

Na Fase 0: confirme que existem e **abra cada uma**. Se faltar alguma, **pare e peça**. Não reconstrua o visual só a partir da descrição em texto.

---

## 5. FASE 0 — AUDITORIA (EXECUTAR AGORA)

### 5.1 Pré-condições
1. Rode `git status`. Se houver alterações não commitadas, **PARE e pergunte**. Não faça stash, commit nem reset por conta própria.
2. Informe em qual branch está e crie a branch `feature/eclipse-zero-expansao-mundo` a partir dela.

### 5.2 O que auditar (somente leitura, com evidências)
- **a.** Mapa atual e Landscape: tamanho, resolução, componentes, layers.
- **b.** World Partition: habilitado?, tamanho de célula, loading ranges, Data Layers existentes, HLOD.
- **c.** Biomas existentes, **incluindo as Ilhas Celestes atuais** (níveis, atores, Data Layers, como o jogador chega lá hoje).
- **d.** Progressão: onde vive o nível do jogador, XP, DataAssets de região e nível, e **quais eventos/delegates avisam que o nível mudou**.
- **e.** Save System: o que persiste, formato, versionamento do save, compatibilidade com saves antigos.
- **f.** UI do mapa: widgets, marcadores, fast travel já existente.
- **g.** Movimentação e navegação: habilidades (voo, planar, dash, montaria), NavMesh, nav links.
- **h.** Sistema climático e ciclo dia/noite: Sky Atmosphere, Volumetric Clouds, configurações de qualidade.
- **i.** DataAsset de desempenho (FPS alvo) e perfis de qualidade.
- **j.** Plugins e módulos: Water, PCG, Niagara, Data Layers, etc. — o que está habilitado e o que faltaria. Verifique se o Water Plugin funciona para corpos d'água em ilhas flutuantes (fora de Landscape).
- **k.** Ferramentas disponíveis (seção 2) e imagens de referência (seção 4).
- **l.** Sistemas reaproveitáveis x lacunas.
- **m.** Lista de caminhos PROTEGIDOS (seção 3).
- **n.** Tamanho do projeto, uso de LFS, risco de conflito de merge em assets binários.
- **o.** Escala do mundo: dimensões reais do mapa atual (em km) e viabilidade técnica de uma estrutura de **500 m reais** (precisão de coordenadas/LWC, distância de culling, alcance de sombras, HLOD, interação com Sky Atmosphere e nuvens, navegação). Registre riscos e proponha mitigações.
- **p.** Pontos de integração e estrutura do código (para a seção 12): projeto com C++ ou só Blueprint; módulos em `Source/`; GameMode, GameInstance, subsistemas, interfaces, delegates e DataAssets existentes; convenções de nomes e pastas; como os sistemas PROTEGIDOS expõem eventos. Preencha a tabela da seção 12.2.
- **q.** Infraestrutura de teste e **linha de base (baseline)**: os comandos que funcionaram (seção 2) e as medições abaixo, numa cena de referência que você nomeia (de preferência uma cena já existente, sem criar nada):
  - avisos e erros do log ao abrir o editor e ao iniciar PIE (contagem e categorias);
  - FPS e tempo de frame numa vista pesada, comparados com o FPS alvo do DataAsset de desempenho;
  - memória e tempo de carregamento;
  - resultado da verificação de regressão da seção 13.5 (o que funciona hoje).

  Só meça se nada for salvo no projeto (sem autosave, sem salvar mapa, sem gerar assets). Saídas em `Saved/` são aceitáveis porque ficam fora do Git. Se não der para garantir isso, **não rode** e marque `[NÃO VERIFICADO]`.
- **r.** Ferramentas de debug existentes: cheats, comandos de console, teleporte, alteração de nível do jogador. Elas serão reaproveitadas na seção 12.9.

### 5.3 Relatório `docs/eclipse-zero/FASE_0_RELATORIO.md`
Seções, nesta ordem:
1. Resumo executivo (máx. 10 linhas).
2. Inventário por item (a–r), cada achado com etiqueta e caminho.
3. Reuso x lacunas.
4. Pontos de integração (tabela da seção 12.2 preenchida) e **proposta de arquitetura de implementação** (seções 12.3 e 12.4), para aprovação.
5. Linha de base (baseline): comandos, cena de referência, números e logs.
6. Riscos (tabela: risco, impacto, probabilidade, mitigação).
7. Dependências entre fases.
8. Orçamentos técnicos **propostos** para aprovação (polígonos por módulo, resolução de texturas, draw calls, memória, tolerância de hitch no streaming), baseados no DataAsset de desempenho.
9. Plano por fase: entregáveis, **o que estará funcionando no jogo ao final**, critérios de aceitação, nível de verificação exigido (seção 13.1), como verificar, esforço estimado, como reverter.
10. Perguntas em aberto (incluir toda a seção 11).

### 5.4 Encerramento
Faça commit apenas do relatório (e da pasta de evidências, se criada). Responda com um resumo curto e a frase: **"Aguardando `APROVADO: FASE 1`."** Não prossiga, mesmo que o próximo passo pareça óbvio.

---

## 6. ORDEM DAS FASES E PORTÕES DE APROVAÇÃO

| Fase | Conteúdo | Ao final, funcionando no jogo |
|---|---|---|
| 0 | Auditoria do projeto e baseline (esta é a única liberada agora) | Relatório e medições; nada alterado no jogo |
| 1 | Expansão do mapa para 4x a área atual | Mapa 4x carregando por streaming, dentro do FPS alvo |
| 2 | Cidades seguras e expansão de Aurora | Cidades posicionadas, com zona segura e dados |
| 2.1 | Castelo Real de Aurora: blockout no jogo, modelagem no Blender (seção 7) e integração | Castelo na cidade de Lv 150, com streaming, colisão e desbloqueio |
| 2.2 | Ilhas Celestes Flutuantes: blockout no jogo, modelagem no Blender (seção 8) e integração | Arquipélago visível, com rota de acesso e streaming por ilha |
| 3 | Estradas e Fast Travel | Rede de estradas e obeliscos utilizáveis |
| 4 | Vilas nos caminhos | Vilas habitáveis nas estradas |
| 5 | Lagos, rios e vida marinha | Água e fauna aquática funcionando |
| 6 | Cidade cyberpunk subterrânea | Entrada secreta e cidade acessíveis |
| 7 | Integração e testes | Build empacotada validada de ponta a ponta |

- **Portão:** cada fase só começa após `APROVADO: FASE X`. Ao fim de cada fase, apresente relatório curto (feito, não feito, verificações, riscos) e pause.
- As dependências técnicas entre fases serão confirmadas na Fase 0.
- As especificações das Fases 1, 2 (geral), 3, 4, 5, 6 e 7 **não estão neste arquivo**. Virão em mensagens futuras. Não presuma o conteúdo. A coluna "funcionando no jogo" é só a intenção de cada fase, não uma especificação.

---

## 7. FASE 2.1 — CASTELO REAL DE AURORA: BLENDER + INTEGRAÇÃO NO JOGO (especificação futura — NÃO EXECUTAR AGORA)

**Objetivo:** criar do zero, no Blender, o modelo 3D completo do Castelo Real, usando `Reference/Castelo_Real_Aurora.png` como padrão visual obrigatório, e **colocá-lo para funcionar no jogo** (seção 12). Arquitetura modular, geometria 3D real (não só fachadas), integração com UE 5.8.4.

**Local do castelo:** cidade segura de **Lv 150**, não Aurora (seção 3.1). O nome "Aurora" nas fases e nos arquivos é só nomenclatura mantida pelo usuário.

### 7.0 Ordem de execução (blockout primeiro)
Siga a seção 12.6:
1. **Blockout no jogo:** torre central de 500 m e entorno em volumes simples, na cidade de Lv 150, com `CastleConfig` e Data Layers reais. Meça culling a longa distância, sombras, HLOD, interação com Sky Atmosphere e nuvens (a torre atravessa a camada de nuvens?), navegação e FPS. **Pare e apresente o resultado para aprovação** antes de modelar.
2. **Fatia vertical:** uma torre secundária, um trecho de muralha e um módulo de fachada finais, importados e medidos.
3. **Produção em lote** dos módulos, medindo o FPS a cada lote.
4. **Salão do Trono** e interiores (carregamento separado do exterior).
5. **Cidade ao redor** (centenas de estruturas, via instancing/PCG conforme o orçamento aprovado).
6. **Desbloqueio e Save** (conforme a pergunta 7).

### 7.1 Arquitetura
- Torre central extremamente alta, com **500 m de altura real** (confirmado), parametrizável por `CastleSilhouetteHeight` (padrão 500 m). Considere na modelagem e na integração: culling a longa distância, sombras, HLOD e proporção com o resto da cidade.
- Dezenas de torres secundárias (cilíndricas, poligonais, quadrangulares), agulhas góticas, pináculos, telhados elevados.
- Fachadas de pedra branca-acinzentada; contrafortes, arcobotantes, pilares.
- Muralhas com ameias e torres de vigia; terraços e plataformas sobre penhascos; escadarias monumentais; pátios internos e jardins reais.
- Janelas góticas com vitrais azuis; arcos ogivais; colunas ornamentadas.

### 7.2 Entrada principal
Grande arco gótico; torres defensivas laterais; portas gigantes de madeira escura com metal; brasão real com estrela-bússola dourada; estátuas de anjos guardiões; colunas ornamentadas; escadaria monumental; bandeiras azuis e douradas; iluminação azul e dourada.

### 7.3 Salão do Trono (interior explorável)
Referência visual: `Reference/Salao_do_Trono_Aurora.png`.

Pé-direito elevado; colunas e arcos góticos; grande lustre central; bandeiras reais; vitrais azuis; piso de mármore polido; escadaria central elevada; trono; detalhes dourados. Mais corredores, salas de recepção, câmaras reais e acessos às torres.

### 7.4 Cidade ao redor
Casas medievais com telhado de ardósia escura; edifícios administrativos; torres residenciais; mercados e praças; oficinas e ferreiros; estalagens; portões e muralhas externas; pontes de pedra em arco; aquedutos; escadarias e caminhos; fontes e monumentos; jardins. **Sem repetição visual**: variar alturas, volumes e silhuetas. É a cidade segura de Lv 150, com **centenas de estruturas** (decisão 3.1; número exato proposto na Fase 0). Regra de desbloqueio: ver pergunta 7.

### 7.5 Penhascos e cachoeiras
Plataformas rochosas, penhascos de várias alturas, cachoeiras despencando das plataformas inferiores, rios próximos à cidade, pontes, aquedutos e canais. Água com Water Plugin, se a verificação da Fase 0 confirmar que é viável; senão, proponha alternativa.

### 7.6 Materiais PBR
| Elemento | Aparência |
|---|---|
| Fachadas | Pedra branca-acinzentada |
| Telhados | Ardósia azul-escura |
| Torres | Pedra esculpida |
| Janelas | Vitrais azuis |
| Iluminação | Azul e dourado |
| Portões | Madeira escura e ferro |
| Bandeiras | Azul real com dourado |
| Brasões | Estrela-bússola dourada |
| Pisos | Pedra trabalhada e mármore |

Mapas: Base Color, Normal, Roughness, Metallic, Ambient Occlusion e Emissive quando aplicável. Materiais separados por categoria.

### 7.7 Organização no Blender
Collections: `CASTLE_Foundation`, `CASTLE_Main_Keep`, `CASTLE_Towers`, `CASTLE_Walls`, `CASTLE_Gates`, `CASTLE_Bridges`, `CASTLE_Architecture_Details`, `CASTLE_Banners`, `CASTLE_Statues`, `CASTLE_Interiors`, `CASTLE_Royal_Hall`, `CASTLE_Roofs`, `CASTLE_Props`, `CITY_Buildings`, `CITY_Environment`. Módulos reutilizáveis. **Proibido** uma única malha gigante para o castelo inteiro.

### 7.8 Preparação para a UE 5.8.4
Escala métrica; pivôs corretos; transformações aplicadas; normais corrigidas; topologia organizada; UVs adequadas; colisões simplificadas (convenção `UCX_`/`UBX_` nos FBX, confirmada na engine); Nanite nos estáticos apropriados; LODs convencionais quando necessário; HLOD para World Partition; instancing para repetidos; geometria interna separada da externa; texturas otimizadas.

### 7.9 Progressão
Construções desbloqueiam progressivamente, com efeitos visuais; o Castelo Real desbloqueia no nível 150. A regra exata (quais estruturas, em quais níveis, em qual cidade) depende da pergunta 7: **não assuma**. Integração com DataAssets, DataTables e Save System (seção 12.8). **Não reconstruir estruturas já desbloqueadas ao carregar o save.**

### 7.10 Entregáveis
`Aurora_Castelo_Real.blend`; modelos modulares; FBX individuais ou agrupados; materiais e texturas PBR; colisões; pivôs e escala configurados; prévia renderizada; cena externa; cena do Salão do Trono; **conteúdo importado e posicionado no jogo, com `CastleConfig` e Data Layers**; **relatório de testes no jogo com evidências (seção 13.4)**; `DOC_CASTELO_REAL_AURORA.md`; scripts em `Tools/Blender/` e de importação (seção 12.5).

### 7.11 Critérios de aceitação (como provar que está certo)
**Arte e engine**
- **Escala:** um cubo de teste de 1 m exportado do Blender mede 100×100×100 unidades ao importar na UE.
- **Higiene dos meshes:** transformações aplicadas (escala 1, rotação 0), sem normais invertidas, sem faces degeneradas, UVs sem sobreposição indevida, nomes padronizados (`SM_Castle_...`).
- **Altura:** a torre central mede 500 m (±1%) no Blender e na UE, sem artefatos visuais a longa distância (registre a distância testada).
- **Orçamento:** nenhum mesh acima do limite de polígonos aprovado na Fase 0.
- **Identidade visual:** prévia renderizada comparada com a referência, item a item: torre central monumental, dezenas de torres góticas, fachadas claras, janelas azuis, bandeiras azuis e douradas, muralhas, cachoeiras. Marque cada um como atendido ou não.
- **Importação na UE** sem erros nem avisos novos no log (contra o baseline).

**No jogo (medido em PIE; standalone quando a fase exigir, seção 13.1)**
- **Streaming:** as Data Layers do castelo e do interior carregam e descarregam sem referência rígida quebrada e sem hitch acima da tolerância aprovada.
- **Desempenho:** FPS comparado ao alvo do DataAsset de desempenho em três vistas: castelo visto de longe, praça da cidade, Salão do Trono. Resultado registrado e comparado ao baseline.
- **Navegação e colisão:** o jogador percorre a pé o caminho da entrada ao Salão do Trono, sem atravessar paredes nem ficar preso em escadarias, comprovado por teste.
- **Desbloqueio:** com a ferramenta de debug (12.9), alterar o nível do jogador faz a estrutura aparecer **uma única vez**, com o efeito visual.
- **Save/Load:** salvar, recarregar e confirmar que estruturas desbloqueadas não são reconstruídas nem repetem o efeito. Um save antigo (de antes da expansão) abre sem erro.
- **Mapa/UI:** o marcador do Castelo Real aparece na UI do mapa existente, por dados, sem editar código protegido.
- **Regressão:** a verificação da seção 13.5 não mostra piora.

### 7.12 Implementação no jogo (como cumprir os critérios acima)
- Posicionar o castelo e a cidade no mundo por World Partition, em Data Layers separadas: exterior, cidade (por distritos, se o orçamento pedir), interiores.
- Parâmetros em `CastleConfig` (seção 12.4): altura, distâncias de culling, Data Layers, regra de desbloqueio. Nenhum número fixo no código.
- Interiores (Salão do Trono e corredores) carregam só quando o jogador se aproxima; exterior e interior não têm referência rígida entre si.
- Colisões simplificadas (`UCX_`/`UBX_`), NavMesh nas áreas caminháveis, nav links onde necessário.
- Efeito de desbloqueio em Niagara, disparado só no momento do desbloqueio, nunca no carregamento do save.
- Obelisco de fast travel e zona segura da cidade de Lv 150 ligados aos sistemas existentes (auditoria 5.2.f), por dados.

---

## 8. FASE 2.2 — ILHAS CELESTES FLUTUANTES: BLENDER + INTEGRAÇÃO NO JOGO (especificação futura — NÃO EXECUTAR AGORA)

**Objetivo:** expandir o bioma Ilhas Celestes (já existente, preservar) num arquipélago vertical explorável, seguindo `Reference/Ilhas_Celestes.png`, **funcionando no jogo** (seção 12). Não são ilhas decorativas: são terrenos 3D completos, com construções, vegetação, cachoeiras, pontes, fauna e áreas exploráveis, visíveis da superfície.

### 8.0 Ordem de execução (blockout primeiro)
Siga a seção 12.6:
1. **Blockout no jogo:** ilhas em volumes simples, nas posições, altitudes e escalas de `CelestialIslandsConfig`, cada uma em sua Data Layer, com pelo menos **uma rota de acesso testada com a movimentação existente**. Meça visibilidade da superfície, streaming, sombras, nuvens e FPS. **Pare e apresente para aprovação** antes de modelar.
2. **Fatia vertical:** uma ilha secundária completa (volume inferior, topo, vegetação, uma cachoeira, uma ponte), importada e medida.
3. **Produção em lote** das demais ilhas, medindo o FPS a cada lote.
4. **Capital Celeste** e seu castelo próprio.
5. **Fauna, rotas, portais e fast travel.**

### 8.1 Estrutura
Uma ilha principal monumental; ilhas secundárias grandes; intermediárias; pequenas; formações rochosas isoladas; plataformas naturais; fragmentos orbitando. Formas irregulares e naturais. Cada ilha tem: topo explorável; parte inferior rochosa detalhada (visível em voo); grandes formações suspensas; penhascos irregulares; cavernas; raízes e vegetação pendentes; cristais luminosos; cachoeiras que somem nas nuvens.

### 8.2 Ilha principal — Capital Celeste
Cidade medieval fantástica no topo: castelo ou fortaleza central, **diferente do Castelo Real da cidade de Lv 150**, com identidade própria e grandiosidade celestial (silhueta, proporções, materiais e ornamentos distintos; sem copiar módulos do Castelo Real), torres pontiagudas, pedra clara, telhados de ardósia azul-escura, bandeiras azuis e douradas, pontes de pedra entre distritos, arcos e passarelas sobre precipícios, jardins suspensos, fontes e lagos, praças, mercados, estalagens, residências, torres de observação. Distritos com arquitetura e identidade próprias.

### 8.3 Ilhas secundárias
Torres de magos; templos antigos; bibliotecas arcanas; observatórios; santuários; ruínas; fortalezas abandonadas; vilas suspensas; plataformas de treinamento; torres de teletransporte. Algumas ilhas só naturais (florestas, cachoeiras, montanhas, fauna); outras com ruínas e locais secretos. **Não repetir a mesma composição.**

### 8.4 Água
Rios no topo das ilhas, lagos, lagoas cristalinas, cachoeiras para o vazio, quedas entre ilhas, fontes nos templos; cachoeiras terminam visualmente nas nuvens. Water Plugin quando tecnicamente apropriado (conforme Fase 0); Niagara para névoa, respingos e partículas.

### 8.5 Conexões
Pontes suspensas de pedra e de madeira, passarelas, arcos monumentais, plataformas suspensas, elevadores mágicos, portais de teletransporte, rotas de voo. Nem todas as ilhas conectadas diretamente: algumas exigem portais, caminhos alternativos ou habilidades de movimentação.

### 8.6 Vegetação e ambiente
Árvores grandes e retorcidas, vegetação pendente, grama e flores, jardins mágicos, cogumelos luminosos, arbustos, raízes, cristais azuis e dourados, plantas emissivas. **PCG Framework** com regras por ilha e variação de tamanho, rotação e densidade.

### 8.7 Fauna (orientada por DataAssets)
Aves gigantes, criaturas voadoras mágicas, dragões celestes, serpentes aéreas, pequenos animais, guardiões de templos, inimigos voadores, cardumes em lagos suspensos. Comportamento de voo adaptado; hostis com zonas de patrulha, percepção, combate e retorno ao território. Níveis, atributos e comportamento configuráveis por dados, sem valores fixos no código. Use o sistema de IA e spawn **existente** (auditoria 5.2) e não modifique o combate.

### 8.8 Exploração vertical
Rotas de acesso, portais entre pontos descobertos, fast travel, rotas de voo, plataformas de transporte, navegação vertical, pontes, áreas de pouso, pontos de interesse, locais secretos. Funciona com o **sistema de movimentação existente** (respeitando habilidades e limites do personagem). **Não modificar combate nem classes atuais.** Progressão e níveis por DataAssets; a região nunca pode ficar inacessível.

### 8.9 Localização e integração
Ilhas suspensas acima do continente, em posições e altitudes configuráveis; visíveis da superfície; escala compatível com o mundo 4x; alturas variadas; integradas a nuvens e iluminação global; sem bloquear navegação nem sistema atmosférico; identidade visual mantida à distância; carregamento independente por **Data Layers**.

`CelestialIslandsConfig` (DataAsset central) com: quantidade de ilhas, posições, altitudes, escalas, distâncias entre ilhas, níveis recomendados, pontos de acesso, rotas de transporte, pontos de fast travel, configurações de streaming. Tudo orientado por dados.

### 8.10 Efeitos e atmosfera
Nuvens volumétricas ao redor, névoa nas partes inferiores, cachoeiras atravessando nuvens, cristais com luz azul, partículas mágicas, luz solar atravessando formações, sombras entre ilhas, reflexos na água, variação dia/noite, vento em bandeiras e vegetação. Integrar ao clima dinâmico existente e às configurações de qualidade.

### 8.11 Organização no Blender
Projeto `Ilhas_Celestes_EclipseZero.blend`. Collections: `SKYLAND_Main_Island`, `SKYLAND_Secondary_Islands`, `SKYLAND_Floating_Rocks`, `SKYLAND_Cliffs`, `SKYLAND_Understructure`, `SKYLAND_Castles`, `SKYLAND_Buildings`, `SKYLAND_Bridges`, `SKYLAND_Towers`, `SKYLAND_Ruins`, `SKYLAND_Vegetation`, `SKYLAND_Crystals`, `SKYLAND_Water_Reference`, `SKYLAND_Props`. Pivôs, dimensões e organização para montagem modular. **Proibido** uma malha única para o arquipélago.

### 8.12 Requisitos técnicos UE 5.8.4
World Partition; Data Layers; HLOD; Nanite nos estáticos apropriados; PCG Framework; Instanced Static Meshes; LODs quando necessário; colisões otimizadas; NavMesh nas superfícies exploráveis e navegação vertical onde necessário; streaming independente por ilha; otimização de sombras; materiais PBR; Sky Atmosphere; Volumetric Clouds; compatibilidade com o clima dinâmico. Nem todas as ilhas e interiores podem ficar carregados ao mesmo tempo. Respeitar o FPS alvo do DataAsset de desempenho.

### 8.13 Entregáveis
`Ilhas_Celestes_EclipseZero.blend`; modelos modulares; FBX por categoria; materiais e texturas PBR; ilhas principais e secundárias; formações inferiores; pontes e construções; vegetação e cristais; configuração de PCG; DataAssets de ilhas e fauna; rotas e fast travel; prévias renderizadas em vários ângulos; cena de apresentação aérea; cena de exploração na superfície de uma ilha; **ilhas importadas e posicionadas no jogo, cada uma em sua Data Layer**; **relatório de testes no jogo com evidências (seção 13.4)**; `DOC_ILHAS_CELESTES.md`; scripts em `Tools/Blender/` e de importação (seção 12.5).

### 8.14 Critério visual obrigatório
Reproduzir a identidade da referência: grandes formações rochosas suspensas no céu, construções medievais sobre elas, cachoeiras para o vazio, pontes, vegetação, castelos e nuvens volumétricas. **Não aceitar:** montanhas apoiadas no chão, plataformas flutuantes simples, objetos decorativos sem volume inferior.

### 8.15 Critérios de aceitação
**Arte e engine**
- Cada ilha tem volume inferior detalhado, verificado em render de baixo para cima.
- O castelo da Capital Celeste é visualmente distinto do Castelo Real (renders lado a lado).
- Nenhum mesh acima do orçamento aprovado; sem malha única.
- Nenhum arquivo PROTEGIDO alterado (conferir com `git diff --stat`).

**No jogo (medido em PIE; standalone quando a fase exigir, seção 13.1)**
- **Streaming:** descarregar uma ilha por Data Layer sem referência rígida quebrada, e carregá-la de volta sem hitch acima da tolerância aprovada.
- **Navegação:** NavMesh gerado nas áreas exploráveis; pelo menos uma rota alcançável com a movimentação existente, comprovada por teste.
- **Acesso:** a região nunca fica inacessível; as ilhas que dependem de portal, elevador ou habilidade têm esse caminho testado.
- **Fauna:** criaturas aparecem por DataAsset; hostis patrulham, percebem, combatem e **voltam ao território**, comprovado em PIE, sem alterar o combate existente.
- **Visibilidade:** as ilhas são vistas da superfície e mantêm a identidade visual à distância, com captura de tela.
- **Atmosfera:** nuvens, névoa e luz funcionam no ciclo dia/noite e no clima dinâmico existente.
- **Desempenho:** FPS medido em relação ao alvo do DataAsset de desempenho (vista aérea do arquipélago e superfície de uma ilha), com o resultado registrado e comparado ao baseline.
- **Save/Load:** descobertas e desbloqueios, se houver, persistem; save antigo abre sem erro.
- **Regressão:** a verificação da seção 13.5 não mostra piora.

### 8.16 Implementação no jogo (como cumprir os critérios acima)
- Posições, altitudes, escalas, níveis recomendados, pontos de acesso, rotas e streaming em `CelestialIslandsConfig`. Nenhuma ilha com valor fixo no código.
- **Uma Data Layer por ilha**, sem referência rígida entre ilhas. Referências por soft reference ou por identificador de dados.
- As Ilhas Celestes já existentes entram no `CelestialIslandsConfig` como estão (preservar), e a expansão se soma a elas.
- Portais, elevadores e fast travel ligados ao sistema existente (auditoria 5.2.f e 5.2.g), por dados.
- PCG com regras por ilha; Water Plugin só se a Fase 0 confirmar; Niagara para névoa e partículas.

---

## 9. REGRA DE MODELOS 3D (atualização da "Regra 5")

| Ferramenta | Responsabilidade |
|---|---|
| **Blender** | Modelagem autoral do Castelo Real (nomenclatura "Aurora"; o castelo fica na cidade de Lv 150); montagem arquitetônica modular; criação e montagem das Ilhas Celestes e de suas principais estruturas; ajustes de geometria, pivôs, escala, materiais, UVs e exportação |
| **Meshy MCP** | Geração dos **demais** modelos 3D novos (props e elementos secundários) |
| **Unreal Engine 5.8.4** | **Implementação no jogo** (DataAssets, subsistemas, Data Layers, desbloqueio, save, ferramentas de debug, testes); integração, colisões, materiais finais, iluminação, Nanite, LODs, PCG, World Partition e otimização |

O Castelo Real e as principais estruturas das Ilhas Celestes têm identidade própria: **sem modelos genéricos**. Se estiver em dúvida se um item é "principal" (Blender) ou "demais" (Meshy), pergunte.

---

## 10. DEFINIÇÃO DE PRONTO (qualquer fase)

- [ ] Critérios de aceitação da fase atendidos, com evidência anexada.
- [ ] **Conteúdo verificado dentro do jogo**, no nível de verificação que a fase exige (seção 13.1), com capturas, logs e FPS em `docs/eclipse-zero/evidencias/FASE_X/`.
- [ ] Build e importações sem erros nem avisos novos, **comparados com o baseline da Fase 0**.
- [ ] `git diff --stat` conferido: nenhum arquivo PROTEGIDO alterado, nada fora do escopo.
- [ ] Parâmetros em DataAssets/Config, sem números soltos no código.
- [ ] Conteúdo e lógica novos desligáveis pela flag (regra 15).
- [ ] Verificação de regressão (seção 13.5) sem piora.
- [ ] Documento da fase atualizado.
- [ ] Relatório honesto: feito, não feito, não verificado, riscos.
- [ ] Pausa para aprovação antes da próxima fase.

---

## 11. PERGUNTAS EM ABERTO (leve todas ao usuário no relatório da Fase 0)

Já respondidas pelo usuário (local do castelo, altura, quantidade de estruturas, Capital Celeste): ver seção 3.1.

1. **Caminhos das imagens de referência** (seção 4) estão corretos?
2. Este arquivo foi escrito como **adição** a um prompt mestre anterior (o texto original citava "Regra 5" e "arquitetura geral do projeto"). Existem outras regras daquele prompt que ainda valem? Se sim, o usuário deve fornecê-las.
3. Quais **habilidades de movimento** existem hoje (voo, planar, dash, montaria)? Elas bastam para alcançar as ilhas, ou portais e elevadores serão os únicos acessos?
4. **Meshy MCP e Blender** estão disponíveis e conectados neste ambiente?
5. O **Water Plugin** é viável em ilhas flutuantes (fora de Landscape) na UE 5.8.4? Se não, qual alternativa?
6. Qual é o **nome da cidade segura de Lv 150**? (para nomear assets, DataAssets e arquivos)
7. **Desbloqueio progressivo:** as estruturas da cidade de Lv 150 aparecem aos poucos conforme o nível do jogador (a partir de qual nível?), ou a cidade existe completa e só o Castelo Real desbloqueia no nível 150? A "expansão de Aurora" (Fase 2) é um processo separado, com regras próprias?
8. **Nomes de arquivo:** manter "Aurora" (`Aurora_Castelo_Real.blend`, `DOC_CASTELO_REAL_AURORA.md`, `Castelo_Real_Aurora.png`) ou renomear para refletir a cidade de Lv 150?
9. **Código novo:** o projeto tem C++? Posso propor um módulo ou plugin novo e isolado (mexe no `.uproject`, exige aprovação), ou o código novo deve ser só Blueprint, Python do editor e DataAssets?
10. **Ferramentas de debug:** existe sistema de cheats ou comandos de console para teleportar e mudar o nível do jogador? Posso reaproveitá-lo, ou devo propor um novo?
11. **FPS alvo e plataforma:** o DataAsset de desempenho cobre a plataforma de lançamento (PC, console)? Se faltar algum perfil, qual é o alvo?
12. **Saves antigos:** há jogadores ou testadores com saves que precisam continuar funcionando? Qual a compatibilidade mínima exigida?
13. **Medições na Fase 0:** posso abrir o editor e rodar PIE/standalone só para medir o baseline, sem salvar nada no projeto? Qual cena devo usar como referência?

---

## 12. IMPLEMENTAÇÃO NO JOGO (padrão de toda fase; na Fase 0, só planejar e propor)

### 12.1 Princípio
Um asset ou sistema só está **no jogo** quando:
1. foi importado sem erro nem aviso novo;
2. tem material e colisão corretos;
3. está posicionado no mundo por World Partition, em Data Layer quando aplicável;
4. carrega e descarrega por streaming sem quebrar referências;
5. respeita o DataAsset de desempenho;
6. seus parâmetros e regras vêm de dados;
7. persiste no save quando precisa;
8. foi testado em PIE e, quando a fase exigir, em standalone e em build empacotada.

### 12.2 Pontos de integração (reuso antes de criar)
Preencha na Fase 0, com caminho e etiqueta de verificação:

| Sistema | Existe? | Onde (caminho) | Como integrar (interface, evento, DataAsset) | Protegido? |
|---|---|---|---|---|
| Nível, XP e progressão do jogador | | | | |
| DataAssets de região e nível | | | | |
| Save System | | | | |
| UI do mapa e marcadores | | | | |
| Fast travel | | | | |
| Movimentação e habilidades | | | | |
| Clima e ciclo dia/noite | | | | |
| World Partition e Data Layers | | | | |
| IA, spawn e fauna | | | | |
| Cheats e debug | | | | |
| Combate, personagem, criador, armaduras | | | | **Sim (somente leitura)** |

Se o sistema existe, estenda por composição. Se não existe, **proponha antes de criar**.

### 12.3 Onde fica o código e o conteúdo novos
- Tudo o que for novo vive num lugar **isolado** e fácil de desligar. Proposta, a confirmar na Fase 0 conforme o resultado de 5.2.p:
  - **Projeto com C++:** módulo ou plugin de jogo novo (nome sugerido: `EclipseWorldExpansion`), com conteúdo em pasta própria (sugerido: `Content/EclipseZero/Expansion/`). Criar módulo ou plugin altera o `.uproject`: mostre o diff e peça aprovação.
  - **Projeto só Blueprint:** Blueprints novos, DataAssets, Python do editor e commandlets, na mesma pasta de conteúdo. Informe as limitações dessa abordagem.
  Os nomes acima são **propostas**, não fatos do projeto.
- Lógica em **subsistemas** ou **componentes** novos; comunicação por delegates e interfaces; referências a classes protegidas só por interface ou soft reference. Confirme na Fase 0 qual tipo de subsistema se encaixa no projeto.
- Nenhum número fixo no código (regra 7). Flag de desligamento (regra 15).

### 12.4 Dados: contratos mínimos (propostos)
Se a auditoria (5.2.d e 5.2.f) achar equivalentes, **reuse ou estenda**.

| Dado (nome proposto) | Conteúdo mínimo | Quem usa |
|---|---|---|
| `CelestialIslandsConfig` | Campos da seção 8.9 | Ilhas Celestes |
| `CastleConfig` | `CastleSilhouetteHeight` (padrão 500 m), módulos, distâncias de culling, Data Layers, regra de desbloqueio | Castelo Real |
| `SafeCitiesTable` | Por cidade: nível (10 a 150), nome, posição, faixa de tamanho, quantidade de estruturas, Data Layer, nó de fast travel, zona segura | Cidades seguras |
| `StructureUnlockRules` | Estrutura, condição (nível, cidade, evento), efeito visual, ordem | Desbloqueio (depende da pergunta 7) |

**Validação:** dado inválido (referência nula, valor ≤ 0, nível fora de 10 a 150, nome ou nível duplicado) deve ser pego por validação de editor ou teste automático, não só em runtime.

### 12.5 Pipeline Blender → Unreal (repetível)
1. Script Python versionado em `Tools/Blender/` exporta os FBX com configurações fixas (escala métrica, eixos, transformações aplicadas, colisões `UCX_`/`UBX_`).
2. Script de editor versionado (pasta sugerida: `Tools/Unreal/`) importa com configurações fixas (escala, colisão, Nanite, LODs, materiais) e roda validações: prefixo `SM_`, triângulos contra o orçamento aprovado, pivô e escala, colisão presente, UVs, ausência de erros no log.
3. **Repetível:** rodar a importação duas vezes não duplica assets nem quebra referências.
4. Cada importação gera um relatório (o que entrou, o que falhou, avisos) anexado à evidência da fase.

### 12.6 Ordem de implementação: blockout primeiro (fatia vertical)
Para cada entrega grande (castelo, cidade, arquipélago, estrada, vila):
1. **Blockout no jogo:** formas simples em escala real, com dados reais e Data Layer real. Valida escala, streaming, culling, sombras, HLOD, navegação e FPS **antes** de gastar tempo com arte final.
2. **Fatia vertical:** um módulo final completo (modelo, material, colisão, LOD ou Nanite), integrado e medido.
3. **Produção em lote** dos demais módulos, medindo o FPS a cada lote.
4. **Polimento** (efeitos, luz), ainda medindo.

Se o blockout reprovar em desempenho ou escala, **pare e relate** antes de modelar. A decisão é do usuário.

### 12.7 Mundo e streaming
- World Partition com Data Layers: **sem referência rígida** entre camadas. Descarregar uma não pode quebrar outra.
- HLOD gerado e verificado para as estruturas grandes.
- Para a torre de 500 m: culling a longa distância, alcance de sombras, precisão de coordenadas (LWC) e interação com Sky Atmosphere e nuvens, conforme o item 5.2.o. Registre a distância testada.
- Tolerância de hitch no streaming: proposta na Fase 0, vale depois de aprovada.

### 12.8 Desbloqueio e Save
- **Idempotente:** aplicar a mesma regra duas vezes dá o mesmo estado.
- **Efeito visual só no momento do desbloqueio**, nunca ao carregar o save. O que já está desbloqueado aparece direto, sem reconstruir.
- Save com versão; campo novo entra com valor padrão seguro; migração de save antigo testada. Siga o formato e o versionamento encontrados na auditoria (5.2.e).
- A regra exata de desbloqueio depende da pergunta 7. **Não assuma.**

### 12.9 Ferramentas de debug (somente builds fora de lançamento)
Para testar sem jogar por horas: teleportar para cada cidade e ilha, definir o nível do jogador, desbloquear e bloquear estruturas, ligar e desligar Data Layers, mostrar estatísticas. Reaproveite o que existir (5.2.r); se não houver, proponha. Não entra em build de lançamento e não altera classes protegidas.

### 12.10 Desempenho no jogo
- O alvo vem do DataAsset de desempenho, **nunca** de um número fixo.
- Meça nas piores vistas: castelo visto de longe, cidade de Lv 150 cheia, arquipélago visível, Salão do Trono.
- Registre em cada medição: cena, build, hardware, resultado e comparação com o baseline.

---

## 13. TESTES E EVIDÊNCIAS NO JOGO

### 13.1 Níveis de verificação
| Nível | O que é | Quando exigir |
|---|---|---|
| N1 | Editor e PIE | Toda fase com conteúdo no jogo |
| N2 | Standalone (comando confirmado na Fase 0) | Fases com streaming, save ou desempenho |
| N3 | Build empacotada (Development) | Fase 7 e onde o plano da Fase 0 indicar |

Cada fase declara no plano (relatório da Fase 0, item 9) quais níveis exige. O que não foi testado no nível exigido fica `[NÃO VERIFICADO]`.

### 13.2 Testes automatizados (propostos; confirme o framework disponível na Fase 0)
- Validação de DataAssets (regras da seção 12.4).
- Validação de assets importados (nomes, triângulos, colisão, pivô).
- Desbloqueio idempotente.
- Save, load e migração de save antigo.
- Carga e descarga de Data Layer sem referência quebrada.
- Alcance por NavMesh dos pontos-chave (entrada ao Salão do Trono; rota até uma ilha).

### 13.3 Checklist de playtest (por fase)
| Item | Como verificar | Evidência |
|---|---|---|
| Chegar ao local | Teleporte de debug e caminhada | Captura de tela |
| Ver a distância | Vista de longe da estrutura | Captura e FPS |
| Entrar e sair | Caminhar por portas e escadas | Log sem erros |
| Desbloquear | Mudar o nível com a ferramenta de debug | Captura antes e depois |
| Salvar e recarregar | Salvar, sair, carregar | Captura e log |
| Descarregar e recarregar camada | Ligar e desligar a Data Layer | Log sem referência quebrada |
| Fast travel e rotas | Usar obelisco, portal ou elevador | Captura e log |
| Desempenho | `stat`s e ferramentas confirmadas na engine | Tabela de FPS e memória |

### 13.4 Evidência
Pasta `docs/eclipse-zero/evidencias/FASE_X/` com logs, capturas (nome com data e build) e a tabela de FPS. O relatório da fase cita cada evidência. **Sem evidência, o item é `[NÃO VERIFICADO]`.**

### 13.5 Verificação de regressão
Ao fim de cada fase, repita **só observando, sem editar**: o editor abre; PIE inicia; o personagem se move; o combate básico funciona; o criador de personagem abre; um save antigo carrega. Compare com o baseline da Fase 0. **Qualquer piora numa área PROTEGIDA: pare e reporte.**
