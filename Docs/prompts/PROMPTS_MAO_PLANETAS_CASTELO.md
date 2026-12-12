# PROMPTS ECLIPSE ZERO — UNREAL ENGINE 5.8.4

Compilação de todos os prompts de implementação do projeto.

## Índice

1. [Hand Rig Completo nos Personagens MetaHuman](#prompt-1--implementar-hand-rig-completo-nos-personagens-metahuman)
2. [Planetas Gigantes no Céu com Iluminação Noturna](#prompt-2--planetas-gigantes-no-céu-com-iluminação-noturna)
3. [Prompt Mestre — Castelo Real de Aurora (Blender + Unreal)](#prompt-3--prompt-mestre--construção-do-castelo-real-de-aurora)

---

# PROMPT 1 — IMPLEMENTAR HAND RIG COMPLETO NOS PERSONAGENS METAHUMAN
## ECLIPSE ZERO | UNREAL ENGINE 5.8.4

Quero implementar um sistema completo de rig nas mãos de todos os personagens jogáveis do Eclipse Zero, utilizando como referência a imagem fornecida.

A imagem demonstra uma mão com estrutura de rig visível, incluindo ossos, articulações individuais dos dedos, controle de rotação do pulso e pontos de controle.

**Não quero apenas adicionar um esqueleto visual. Quero um sistema funcional de controle das mãos e dedos, com possibilidade de criar poses, animações e movimentos independentes para cada articulação.**

O sistema precisa funcionar com os MetaHumans existentes e ser integrado às animações, armas, habilidades mágicas e equipamentos de cada personagem.

Manter a Unreal Engine 5.8.4.

## 1. AUDITORIA DO ESQUELETO EXISTENTE

Antes de modificar:

1. Analise os Skeletal Meshes dos personagens.
2. Identifique os esqueletos utilizados pelos MetaHumans.
3. Verifique os bones das duas mãos.
4. Identifique as articulações existentes nos dedos.
5. Verifique os nomes e hierarquia dos bones.
6. Analise os Animation Blueprints.
7. Verifique os Control Rigs existentes.
8. Identifique incompatibilidades entre esqueletos, animações e equipamentos.

Não criar um segundo esqueleto desnecessariamente.

Reaproveitar a estrutura original do MetaHuman sempre que possível.

Não renomear bones existentes sem avaliar as consequências para animações, retargeting e equipamentos.

## 2. RIG COMPLETO DAS DUAS MÃOS

Implementar rig funcional nas mãos esquerda e direita de todos os personagens jogáveis.

Cada mão deve possuir controle independente para:

- Pulso.
- Palma.
- Polegar.
- Indicador.
- Dedo médio.
- Anelar.
- Mínimo.

Cada dedo deverá possuir controles para suas articulações, respeitando a hierarquia real do esqueleto.

Criar controles para:

- Flexão.
- Extensão.
- Rotação.
- Abertura.
- Fechamento.
- Inclinação.
- Espalhamento lateral dos dedos.

O polegar deverá possuir movimentos próprios de oposição e posicionamento, permitindo agarrar objetos de diferentes formatos.

Não utilizar um único controle que mova todos os dedos simultaneamente.

## 3. CONTROLES VISUAIS DO CONTROL RIG

Criar controles individuais e intuitivos no Control Rig da Unreal.

A estrutura deverá permitir:

**Controle geral da mão**
- Rotação do pulso.
- Inclinação.
- Orientação da palma.
- Posicionamento da mão.

**Controles dos dedos**
- Controle individual de cada dedo.
- Controle das articulações.
- Flexão e extensão.
- Abertura e fechamento.
- Ajuste de posição.

**Controles adicionais**
- Controle de rotação do antebraço, respeitando o esqueleto original.
- Controle de posição da mão.
- Controles IK.
- Controle de pegada.
- Controles de pose da mão.

Os controles devem possuir nomes claros e organização adequada no painel de rig.

O objetivo é permitir criar poses diretamente no Editor, sem precisar alterar manualmente cada bone.

## 4. SISTEMA DE POSES PRONTAS

Criar uma biblioteca reutilizável de poses para as mãos.

Preparar as seguintes poses:

1. Mão relaxada.
2. Mão aberta.
3. Punho fechado.
4. Mão apontando.
5. Mão segurando objeto.
6. Mão segurando espada.
7. Mão segurando adaga.
8. Mão segurando martelo.
9. Mão segurando arco.
10. Mão segurando cajado.
11. Mão segurando objeto pequeno.
12. Mão realizando gesto mágico.
13. Mão canalizando energia.
14. Mão lançando magia.
15. Mão em posição de defesa.

Cada pose deverá ser configurável e reutilizável nas animações.

Criar parâmetros de mistura entre poses para evitar transições bruscas.

## 5. INTEGRAÇÃO COM AS ARMAS

Este requisito é obrigatório.

O rig precisa funcionar corretamente com todas as armas dos personagens.

**KAEL**
- Empunhadura correta da espada.
- Fechamento natural dos dedos no cabo.
- Polegar posicionado corretamente.
- Ajuste das mãos em ataques e combos.
- Poses para saque e armazenamento.

**DRAKO**
- Pegada adequada para martelo e machado.
- Controle das duas mãos quando a arma exigir.
- Posicionamento dos dedos compatível com armas pesadas.

**LYRA**
- Posição natural das mãos no arco.
- Dedos ajustados à empunhadura.
- Poses específicas para puxar a corda.
- Controle da mão que segura a flecha.

**ORION**
- Pegadas individuais para adagas.
- Controle independente das duas mãos.
- Poses para ataques duplos.
- Ajustes de dedos durante as animações de combate.

**SERA**
- Empunhadura do cajado ou catalisador.
- Gestos para canalização de energia.
- Movimentos individuais dos dedos durante a execução de magia.

Não utilizar uma única pose de mão para todas as armas.

## 6. ANIMAÇÕES DE MÃOS E DEDOS

Criar suporte para movimentos durante:

- Idle.
- Caminhada.
- Corrida.
- Ataques.
- Combos.
- Bloqueios.
- Esquivas.
- Lançamento de magia.
- Interação com objetos.
- Saque de armas.
- Armazenamento de armas.
- Diálogos e gestos.
- Animações de combate.

Os dedos não podem permanecer imóveis enquanto o restante do corpo se movimenta.

Adicionar pequenos movimentos naturais quando apropriado.

Evitar dedos rígidos, atravessamentos e deformações artificiais.

## 7. SISTEMA IK E POSICIONAMENTO DA MÃO

Implementar soluções de IK adequadas para posicionar as mãos em armas e objetos.

Verificar a compatibilidade com os sistemas de animação existentes.

Garantir:

- Mãos posicionadas corretamente nos cabos.
- Dedos acompanhando a empunhadura.
- Duas mãos sincronizadas em armas grandes.
- Ajuste correto durante animações.
- Compatibilidade com diferentes tamanhos de armas.
- Transições naturais entre pegadas.

Quando houver alteração de arma, atualizar a pose e os alvos de IK conforme necessário.

Não permitir que a mão atravesse a arma ou fique afastada do cabo.

## 8. INTEGRAÇÃO COM METAHUMAN

Utilizar a estrutura esquelética original dos MetaHumans.

Verificar a compatibilidade do rig com:

- Skeletal Mesh.
- Skeleton.
- Animation Blueprint.
- Control Rig.
- IK Rig.
- IK Retargeter.
- Animation Montages.
- Animações existentes.

Preservar a estrutura facial e corporal do personagem.

O rig das mãos não deve modificar incorretamente o antebraço, o corpo ou a estrutura original do MetaHuman.

## 9. DEFORMAÇÃO E QUALIDADE ANATÔMICA

Ajustar o comportamento das mãos para manter aparência anatômica.

Verificar:

- Deformação da palma.
- Flexão das articulações.
- Movimento do polegar.
- Deformação dos dedos.
- Interseção entre os dedos.
- Interseção entre dedos e palma.
- Proporções.
- Suavidade das rotações.
- Transições entre poses.

Os dedos devem dobrar de maneira natural.

Evitar que as articulações pareçam dobradiças rígidas.

Preservar a aparência realista da pele e dos materiais do MetaHuman.

## 10. IMPLEMENTAÇÃO REUTILIZÁVEL

Criar uma estrutura reutilizável para todos os personagens.

Sugestão de organização:

```
Content/EclipseZero/Characters/Shared/HandRig/
- ControlRigs/
- Controls/
- Poses/
- Animations/
- IK/
- Data/
- Tests/
```

Sugestões de recursos:

- CR_EZ_MetaHuman_HandRig
- CR_EZ_LeftHand
- CR_EZ_RightHand
- DA_EZ_HandPoses
- ABP_EZ_HandControl
- IK_EZ_Hand
- DT_EZ_WeaponHandPoses

Os nomes são sugestões. Adaptar à organização existente.

Evitar criar cópias desnecessárias do mesmo sistema para cada personagem.

As configurações de cada personagem devem permitir ajustes individuais.

## 11. TESTES OBRIGATÓRIOS

Criar uma área de demonstração com as mãos dos personagens.

Testar:

1. Abrir todos os dedos.
2. Fechar todos os dedos.
3. Movimentar cada dedo individualmente.
4. Flexionar cada articulação.
5. Movimentar o polegar.
6. Rotacionar o pulso.
7. Alterar a orientação da palma.
8. Aplicar as poses prontas.
9. Segurar espada.
10. Segurar arco.
11. Segurar adaga.
12. Segurar martelo.
13. Segurar cajado.
14. Executar animações completas.
15. Verificar deformações durante o combate.

Testar as duas mãos de todos os personagens.

Não considerar o sistema concluído apenas porque os controles aparecem no Editor.

## 12. DOCUMENTAÇÃO

Atualizar:

- GUIA_GERAL.md
- ESTADO_ATUAL.md
- BUGS_E_SOLUCOES.md

Criar:

DOCUMENTACAO_HAND_RIG_METAHUMAN.md

Registrar:

- Esqueletos utilizados.
- Hierarquia dos bones.
- Controles criados.
- Poses disponíveis.
- Sistemas IK.
- Integração com armas.
- Personagens compatíveis.
- Testes realizados.
- Problemas identificados.
- Próximas etapas.

Ao final de cada sessão, documentar tudo que for importante para permitir a continuação do projeto em outra conversa.

Manter GUIA_GERAL.md pequeno e referenciar a documentação específica.

## RESULTADO FINAL ESPERADO

Quero que todos os personagens MetaHuman do Eclipse Zero tenham mãos totalmente articuladas e controláveis.

Quero conseguir movimentar cada dedo, controlar as articulações, ajustar o pulso, criar poses e produzir animações naturais.

O sistema deve permitir que cada personagem segure corretamente suas armas e execute movimentos detalhados com as mãos durante o combate e as habilidades mágicas.

Utilizar como referência a imagem fornecida, especialmente a estrutura de articulações e controles individuais dos dedos.

Começar auditando os esqueletos reais, implementar um protótipo funcional e depois integrar o sistema a todos os personagens.

Não destruir animações existentes e manter a Unreal Engine 5.8.4.

---

# PROMPT 2 — PLANETAS GIGANTES NO CÉU COM ILUMINAÇÃO NOTURNA
## ECLIPSE ZERO | UNREAL ENGINE 5.8.4

> **Imagem de referência:** "Referência Visual — Mundo • Céu • Iluminação". Mostra o personagem em uma clareira de floresta observando um planeta gigantesco com nuvens e atmosfera, um planeta com anéis, luas menores e a cidade com o castelo ao fundo. Possui miniaturas em três horários: **Dia**, **Pôr do Sol** e **Noite** (com o planeta iluminando o ambiente).

Quero adicionar ao Eclipse Zero um sistema astronômico visualmente impressionante, com vários planetas e corpos celestes visíveis no céu, que brilhem e iluminem o mundo durante a noite.

A inspiração é observar um planeta gigantesco no horizonte, semelhante à presença visual de uma lua, mas com aparência de outro mundo.

**Não quero apenas esferas decorativas no céu. Quero planetas com aparência tridimensional, atmosferas próprias, detalhes de superfície, movimento orbital, brilho e integração com a iluminação do ambiente.**

O principal objetivo é que o jogador caminhe pelo mundo e veja enormes planetas no céu, com uma presença visual marcante durante o dia e especialmente à noite.

Manter a identidade visual do Eclipse Zero e a Unreal Engine 5.8.4.

## 1. AUDITORIA DO UNIVERSO DO JOGO

Antes de implementar:

1. Analise o céu atual do Eclipse Zero.
2. Verifique se já existem planetas, luas, estrelas ou modelos celestes no projeto.
3. Procure referências astronômicas nos arquivos do projeto original Ruínas de Carmesim.
4. Verifique modelos 3D, materiais, texturas e efeitos existentes.
5. Analise o ciclo dia e noite.
6. Verifique Sky Atmosphere, Directional Lights, Sky Light e Volumetric Clouds.
7. Verifique o sistema climático existente.
8. Identifique como o céu é compartilhado entre os mapas e regiões.

Preserve os elementos astronômicos já existentes e aproveite os modelos disponíveis.

Não invente nomes ou histórias de planetas como se já fossem oficiais do universo. Consulte a documentação e a narrativa existente antes de definir a identidade dos novos corpos celestes.

## 2. CRIAR PLANETAS VISÍVEIS NO CÉU

Implementar diferentes corpos celestes, com tamanhos, cores e características distintas.

Criar suporte para:

- Um planeta principal gigantesco.
- Um segundo corpo celeste luminoso.
- Planetas menores e mais distantes.
- Luas ou satélites naturais.
- Corpos celestes com anéis.
- Planetas com atmosferas coloridas.
- Planetas com superfícies rochosas.
- Planetas com oceanos e continentes.
- Planetas com tempestades atmosféricas.

Cada planeta precisa ter aparência própria.

Não utilizar a mesma esfera com cores diferentes.

### Planeta principal

Este será o elemento mais importante do céu noturno.

Características:

- Tamanho visual monumental.
- Superfície tridimensional detalhada.
- Continentes e oceanos, quando aplicável.
- Nuvens próprias.
- Atmosfera luminosa.
- Halo atmosférico.
- Variação de cores na superfície.
- Movimento orbital lento.
- Iluminação própria por luz refletida simulada.
- Aparência visível mesmo a grandes distâncias.

O planeta deve ser facilmente reconhecível durante a exploração.

### Planetas secundários

Criar outros corpos celestes com:

- Diferentes escalas aparentes.
- Colorações próprias.
- Atmosferas.
- Anéis, quando apropriado.
- Superfícies variadas.
- Movimentação orbital independente.
- Intensidade de brilho controlada.

Os corpos secundários devem enriquecer o céu sem competir excessivamente com o planeta principal.

## 3. PLANETA QUE ILUMINA A NOITE

Este é o requisito mais importante.

Quero que o planeta principal seja suficientemente luminoso para criar uma iluminação noturna especial, como uma lua brilhante.

Durante a noite, sua luz deve ser perceptível no mundo.

A iluminação precisa alcançar:

- Grama.
- Árvores.
- Flores.
- Rochas.
- Rios e lagos.
- Estradas.
- Muralhas.
- Telhados.
- Fachadas.
- Personagens.
- Armaduras.
- Construções medievais.
- Edifícios cyberpunk.

A luz deve possuir uma tonalidade própria, definida de acordo com a identidade visual do planeta.

Exemplos de possibilidades:
- Azul-claro.
- Azul-ciano.
- Branco azulado.
- Violeta suave.
- Prateado.

Não misturar todas as cores indiscriminadamente. Escolher uma identidade visual coerente.

**IMPORTANTE — ILUMINAÇÃO REAL:**

Não depender somente do Emissive Material.

Um planeta visualmente brilhante não significa que ele esteja iluminando os objetos do mundo.

Implementar uma fonte de iluminação apropriada, utilizando os recursos atmosféricos e de iluminação da Unreal Engine 5.8.4.

Avaliar uma segunda Directional Light atmosférica, configurada para representar a iluminação do corpo celeste principal, integrada com Sky Atmosphere, Volumetric Clouds e Sky Light.

Controlar sua intensidade para que ela funcione como uma iluminação lunar estilizada, sem transformar a noite em dia.

A luz deve:

- Criar sombras suaves e coerentes.
- Iluminar objetos expostos ao céu.
- Interagir com as nuvens.
- Ajudar a revelar a silhueta das construções.
- Produzir reflexos nos materiais apropriados.
- Ter intensidade variável durante o ciclo noturno.

Não adicionar uma Directional Light independente para cada planeta sem necessidade. Priorizar o planeta principal como fonte da iluminação noturna.

## 4. APARÊNCIA TRIDIMENSIONAL DOS PLANETAS

Quero que os planetas pareçam corpos celestes gigantescos de verdade.

Criar materiais e superfícies com:

- Base Color.
- Normal Map.
- Roughness.
- Bump ou Height quando necessário.
- Emissive controlado.
- Atmosfera externa.
- Nuvens volumétricas ou camadas atmosféricas apropriadas.
- Anéis tridimensionais, quando aplicável.

Adicionar detalhes como:

- Continentes.
- Oceanos.
- Montanhas.
- Crateras.
- Nuvens.
- Tempestades.
- Regiões luminosas.
- Variações naturais de superfície.

Criar uma sensação clara de volume e profundidade.

Não utilizar uma imagem plana aplicada a uma esfera sem movimento ou tratamento atmosférico.

Ajustar a escala visual e a perspectiva para que o planeta pareça distante e gigantesco.

## 5. MOVIMENTAÇÃO E ÓRBITAS

Implementar movimento lento e contínuo dos corpos celestes.

Características:

- Movimento orbital gradual.
- Rotação dos planetas em torno de seus eixos.
- Movimento independente de cada corpo.
- Variação de posição ao longo do ciclo dia/noite.
- Mudança de visibilidade conforme o horizonte.
- Ocultação parcial por nuvens quando apropriado.

Não permitir movimentos rápidos ou perceptíveis a cada segundo.

As órbitas precisam ser suaves e consistentes.

Criar configurações individuais para cada corpo celeste.

Preservar a coerência das posições entre regiões do mapa.

O jogador não deve observar o planeta mudando bruscamente de posição ao entrar em outra cidade.

## 6. CICLO DIA E NOITE

Integrar os planetas ao sistema de horário existente.

### Durante o dia

- O planeta principal permanece visível quando sua posição permitir.
- O brilho visual é reduzido pela luminosidade atmosférica.
- Atmosferas e anéis podem aparecer de forma sutil.
- Os planetas mais distantes podem ficar parcialmente apagados pela luz do céu.

### Durante o pôr do sol

- O planeta começa a ganhar contraste.
- Sua atmosfera se destaca.
- As silhuetas dos corpos celestes ficam mais visíveis.
- O céu passa por uma transição gradual.

### Durante a noite

- O planeta principal ganha destaque.
- Seu halo atmosférico fica visível.
- Sua iluminação contribui para o ambiente.
- Outros planetas aparecem no céu.
- As estrelas se tornam mais visíveis.
- Os anéis apresentam iluminação coerente.

### Durante o amanhecer

- O brilho aparente dos planetas diminui.
- A atmosfera ganha luminosidade.
- A iluminação natural do dia assume o controle.
- A transição deve ocorrer sem saltos.

## 7. INTERAÇÃO COM NUVENS E CLIMA

Integrar os corpos celestes com o sistema de clima.

Durante céu limpo:
- Planetas claramente visíveis.
- Atmosferas destacadas.
- Brilho noturno máximo dentro dos limites configurados.

Durante céu parcialmente nublado:
- Nuvens passando à frente dos planetas.
- Ocultação parcial.
- Variações visuais da luminosidade.

Durante tempestades:
- Planetas parcialmente escondidos.
- Nuvens escuras em primeiro plano.
- Relâmpagos iluminando as nuvens e revelando temporariamente os corpos celestes.

Durante neblina:
- Reduzir o contraste atmosférico no horizonte.
- Preservar a profundidade visual.

Não fazer planetas aparecerem sempre por cima das nuvens como se fossem elementos da interface.

## 8. IDENTIDADE VISUAL DAS REGIÕES

O céu deve ser compartilhado pelo universo, mas a maneira como ele aparece pode variar conforme a posição e as condições atmosféricas de cada região.

Nas cidades medievais:
- Planeta principal visível sobre torres e muralhas.
- Luz noturna projetada sobre telhados e praças.
- Reflexos em rios, fontes e armaduras.
- Atmosfera fantástica.

Nas cidades cyberpunk:
- Planetas aparecendo entre arranha-céus.
- Reflexos nas fachadas de vidro.
- Luz celeste misturada com iluminação urbana.
- Atmosfera futurista e cinematográfica.

Na cidade abandonada:
- Planeta visível sobre ruínas.
- Luz noturna revelando construções destruídas.
- Atmosfera misteriosa.
- Silhuetas de edifícios e vegetação.

Nas florestas:
- Luz passando por entre as árvores.
- Sombras suaves.
- Reflexos na vegetação e na água.
- Sensação de noite iluminada pelo corpo celeste.

## 9. ANÉIS, SATÉLITES E FENÔMENOS ASTRONÔMICOS

Adicionar suporte para fenômenos especiais:

- Planetas com anéis visíveis.
- Pequenos satélites orbitando planetas.
- Alinhamento de planetas.
- Eclipses.
- Passagem de corpos celestes.
- Eventos astronômicos raros.

Os eventos especiais devem ocorrer de maneira controlada e integrada ao universo.

Eclipses podem alterar temporariamente a iluminação do mundo.

Não executar vários fenômenos ao mesmo tempo indiscriminadamente.

Criar configurações e probabilidades para eventos especiais, caso combinem com a narrativa.

## 10. REFLEXOS E ILUMINAÇÃO NAS SUPERFÍCIES

O planeta principal deve influenciar visualmente:

- Água.
- Lagos.
- Rios.
- Superfícies metálicas.
- Vidros.
- Armaduras.
- Pedras polidas.
- Asfalto molhado.
- Construções cyberpunk.

Criar reflexos coerentes com a posição do corpo celeste.

Durante a chuva, a iluminação celeste pode ser refletida nas ruas e superfícies molhadas.

Não aplicar reflexos artificiais em todos os materiais.

## 11. ARQUITETURA TÉCNICA

Antes de implementar, verificar os componentes astronômicos existentes.

Utilizar, quando adequado:

- Sky Atmosphere.
- Directional Light.
- Sky Light.
- Volumetric Clouds.
- Exponential Height Fog.
- Materiais esféricos de planetas.
- Niagara para efeitos especiais.
- Blueprints ou sistemas C++ para controle orbital.

Criar uma arquitetura reutilizável.

Sugestão:

```
Content/EclipseZero/Environment/Celestial/
- Core/
- Planets/
- Moons/
- Materials/
- Textures/
- Atmospheres/
- Rings/
- Orbits/
- Lighting/
- Blueprints/
- Data/
- Tests/
```

Sugestões de recursos:

- BP_EZ_CelestialManager
- BP_EZ_Planet
- BP_EZ_Moon
- BP_EZ_OrbitalController
- BP_EZ_NightLightController
- DA_EZ_CelestialBody
- DA_EZ_OrbitalConfiguration

Adaptar à estrutura existente e não duplicar sistemas já funcionais.

## 12. ESCALA E DISTÂNCIAS

Os planetas devem parecer distantes e enormes.

Não colocar esferas pequenas próximas da câmera para simular planetas gigantes.

Não permitir que atravessem nuvens, montanhas ou construções de forma visualmente errada.

Separar:

- Escala visual.
- Distância astronômica simulada.
- Órbita.
- Diâmetro aparente.
- Rotação.
- Altura angular no céu.

A configuração deve manter a aparência consistente em diferentes regiões e distâncias de observação.

Quando a distância física real não for viável no mapa de jogo, utilizar uma representação celeste controlada, sem revelar artificialmente que o objeto está próximo do jogador.

## 13. OTIMIZAÇÃO

Priorizar qualidade visual no PC.

Hardware disponível:
- Ryzen 7 5700X.
- RTX 5070 12 GB.
- 32 GB RAM.

O sistema deve ser eficiente.

Avaliar:
- Complexidade dos materiais.
- Resolução das texturas.
- Quantidade de corpos celestes.
- Custo das atmosferas.
- Custo de nuvens volumétricas.
- Atualização das órbitas.
- Iluminação do planeta principal.
- Captura em tempo real do Sky Light.
- Reflexos.
- Sombras.

Não atualizar movimentos orbitais e materiais a cada Frame sem necessidade.

Manter as animações suaves, com atualização eficiente.

Criar configurações gráficas de qualidade alta, muito alta e épica, se apropriado.

## 14. ÁREA DE TESTES

Criar uma área de demonstração com:

1. Planeta principal.
2. Planeta secundário.
3. Planeta com anéis.
4. Lua ou satélite.
5. Céu diurno.
6. Pôr do sol.
7. Céu noturno.
8. Noite com iluminação do planeta.
9. Nuvens passando diante dos corpos celestes.
10. Efeito de eclipse.

Testar a iluminação em:

- Floresta.
- Cidade medieval.
- Cidade cyberpunk.
- Cidade abandonada.
- Água.
- Construções.
- Personagens.

Comparar o céu e a iluminação antes e depois da implementação.

## 15. DOCUMENTAÇÃO

Atualizar:

- GUIA_GERAL.md
- ESTADO_ATUAL.md
- BUGS_E_SOLUCOES.md

Criar:

DOCUMENTACAO_PLANETAS_E_ILUMINACAO_CELESTE.md

Registrar:
- Corpos celestes criados.
- Modelos e materiais.
- Texturas.
- Órbitas.
- Rotação.
- Direção e intensidade da iluminação noturna.
- Configuração da atmosfera.
- Integração com o ciclo dia/noite.
- Interação com nuvens e clima.
- Otimizações.
- Testes.
- Problemas encontrados.
- Próximas etapas.

Ao final de cada sessão, documentar tudo que for importante para que outra conversa possa continuar exatamente de onde paramos.

Manter GUIA_GERAL.md pequeno e referenciar os documentos específicos.

## RESULTADO FINAL ESPERADO

Quero que o céu do Eclipse Zero seja uma das características mais marcantes do jogo.

O jogador deve conseguir observar planetas gigantescos, com atmosferas, superfícies, anéis e movimentos orbitais lentos.

Durante a noite, o planeta principal deve iluminar o mundo como uma grande lua, criando uma iluminação especial sobre florestas, cidades, rios, muralhas, construções e personagens.

Não quero apenas planetas brilhantes no céu. Quero que eles participem da atmosfera e da iluminação do mundo.

Comece auditando o sistema atual, implemente primeiro o planeta principal e seu sistema de iluminação noturna, valide o resultado e depois acrescente os demais corpos celestes.

Manter Unreal Engine 5.8.4.

---

# PROMPT 3 — PROMPT MESTRE — CONSTRUÇÃO DO CASTELO REAL DE AURORA
## ECLIPSE ZERO | BLENDER + UNREAL ENGINE 5.8.4

> ## Imagem de referência — Castelo Real de Aurora
>
> A imagem apresenta o conceito do Castelo Real de Aurora, com:
> - Vista panorâmica do castelo monumental.
> - Torre central e torres secundárias.
> - Muralhas e portões fortificados.
> - Entrada principal.
> - Salão do trono.
> - Vista aérea da cidade.
> - Detalhes arquitetônicos e materiais.
> - Versões diurna, pôr do sol e noturna.
> - Integração com o planeta gigante do Eclipse Zero.
>
> **Orientação para o Claude:** use a imagem como referência arquitetônica e visual para modelar no Blender. A escala indicada na arte (~500 m) é ilustrativa; deve ser calculada conforme as dimensões reais de Aurora no projeto.
>
> **Estatísticas informadas (provavelmente da cena/modelo de referência):**
> - Polígonos: 16,415,750
> - Vértices: 17,567,262
>
> *(Esses números indicam a ordem de grandeza da complexidade de referência. A versão final para o jogo deve ser otimizada com Nanite, LODs e modularidade, sem duplicar essa contagem como malha única.)*

Quero construir no Blender o grande castelo medieval fantástico que aparece ao fundo da imagem de referência do Eclipse Zero e implementá-lo na cidade principal Aurora, dentro da Unreal Engine 5.8.4.

Esse castelo será um dos monumentos mais importantes do jogo, dominando o horizonte de Aurora e funcionando como ponto de referência visual da cidade.

**Não quero um castelo genérico, simples ou formado por algumas caixas com torres. Quero uma construção monumental, com arquitetura medieval fantástica, aparência de produção AAA, geometria detalhada e acabamento profissional.**

Utilize a imagem de referência fornecida nesta conversa como orientação visual. Observe principalmente o castelo distante, sua silhueta vertical, as torres, os pináculos e a integração com a cidade no vale.

O objetivo é construir um modelo 3D verdadeiro no Blender, preparar seus materiais e implementá-lo fisicamente no mapa de Aurora.

Não utilizar imagem plana, fachada falsa ou cenário 2D para simular o castelo.

Manter a Unreal Engine 5.8.4.

---

## 1. AUDITORIA DO PROJETO ANTES DE MODELAR

Antes de começar:

1. Analise o projeto Eclipse Zero na Unreal Engine.
2. Localize a cidade Aurora no mapa real.
3. Identifique a região onde o castelo deverá ser construído.
4. Verifique a topografia e a altura do terreno.
5. Analise as construções e muralhas existentes.
6. Identifique os pontos de observação de Aurora.
7. Verifique os caminhos de acesso ao castelo.
8. Confira a escala dos personagens e das construções.
9. Identifique os materiais de pedra, madeira, metal e telhados já disponíveis.
10. Verifique os sistemas de iluminação, céu, planetas e vegetação.

Não modificar a cidade inteira sem necessidade.

O castelo deverá ser integrado à arquitetura existente, respeitando o relevo, as ruas e os espaços já construídos.

Antes de modelar, apresentar um diagnóstico da localização e uma proposta de implantação.

## 2. CONCEITO ARQUITETÔNICO DO CASTELO

Criar um castelo medieval fantástico de proporções monumentais.

A construção deverá transmitir:

- Poder.
- Antiguidade.
- Riqueza arquitetônica.
- Importância política.
- Proteção.
- Majestade.
- Mistério.
- Identidade própria do universo Eclipse Zero.

O castelo deverá ser o elemento mais impressionante do horizonte de Aurora.

### Silhueta principal

Criar uma composição arquitetônica com:

- Uma torre central dominante.
- Torres secundárias de diferentes alturas.
- Torres circulares e poligonais.
- Pináculos altos.
- Telhados cônicos.
- Telhados inclinados.
- Grandes torres com ameias.
- Torres de observação.
- Torres com relógios ou elementos decorativos, quando apropriado.
- Grandes estruturas verticais.
- Muralhas conectando os blocos arquitetônicos.

Evitar simetria excessiva.

Utilizar diferentes alturas e volumes para criar uma silhueta rica e reconhecível mesmo a grandes distâncias.

### Referência de proporções

Utilizar como ponto de partida:

- Castelo ocupando uma área monumental dentro da cidade.
- Torre central significativamente mais alta que as demais.
- Torres secundárias distribuídas ao redor do edifício principal.
- Muralhas conectando os diferentes setores.
- Pátios e estruturas inferiores.
- Grandes entradas arquitetônicas.

As dimensões finais devem ser calculadas em relação à escala real da cidade e do personagem, não escolhidas aleatoriamente.

## 3. ESTRUTURA COMPLETA DO CASTELO

Não construir apenas a parte externa.

Criar uma composição arquitetônica coerente, dividida em setores.

### SETOR A — TORRE REAL CENTRAL

Construir a estrutura de maior destaque:

- Grande torre principal.
- Base monumental de pedra.
- Fachadas com relevo.
- Grandes janelas.
- Arcos ogivais.
- Colunas.
- Contrafortes.
- Varandas.
- Sacadas.
- Pináculos.
- Telhado ou cobertura monumental.
- Bandeiras e estandartes.
- Elementos decorativos.

A torre deverá ser reconhecível de diferentes posições da cidade.

### SETOR B — TORRES SECUNDÁRIAS

Criar torres de diferentes modelos:

- Torres circulares.
- Torres quadradas.
- Torres octogonais.
- Torres com telhados cônicos.
- Torres com ameias.
- Torres com varandas.
- Torres com passarelas.

Conectar as estruturas ao castelo de maneira arquitetonicamente coerente.

### SETOR C — PALÁCIO REAL

Criar um bloco arquitetônico de grande escala contendo:

- Fachada principal.
- Grandes portões.
- Salão real.
- Torres laterais.
- Janelas altas.
- Colunas.
- Galerias.
- Sacadas.
- Telhados detalhados.
- Decorações reais.
- Brasões de Aurora.

O palácio deverá apresentar uma aparência nobre e refinada, diferente das construções comuns da cidade.

### SETOR D — FORTIFICAÇÕES

Criar:

- Muralhas externas.
- Muralhas internas.
- Torres de defesa.
- Ameias.
- Merlões.
- Passarelas.
- Torres de observação.
- Portões fortificados.
- Escadarias.
- Postos de guarda.

As muralhas devem possuir espessura, relevo, detalhes e diferentes níveis.

Não utilizar grandes blocos pretos sem textura ou arquitetura.

### SETOR E — PÁTIOS E ÁREAS EXTERNAS

Criar:

- Pátio principal.
- Praça real.
- Jardins.
- Fontes.
- Escadarias monumentais.
- Passagens cobertas.
- Arcos.
- Colunatas.
- Jardins decorativos.
- Caminhos de pedra.
- Plataformas de observação.

Adicionar vegetação compatível com a cidade de Aurora.

### SETOR F — CONEXÃO COM A CIDADE

O castelo deve parecer parte real de Aurora.

Criar conexões visuais e arquitetônicas com:

- Ruas principais.
- Praças.
- Bairros nobres.
- Pontes.
- Muralhas externas.
- Torres de defesa.
- Edificações próximas.

Construir uma entrada monumental conectando a cidade ao castelo.

Não deixar o castelo isolado ou flutuando sobre o terreno.

## 4. DETALHAMENTO DE ALTO PADRÃO

Quero geometria arquitetônica detalhada.

Adicionar:

- Molduras de janelas.
- Colunas esculpidas.
- Capitéis.
- Arcos.
- Frisos.
- Relevos.
- Brasões.
- Ornamentos.
- Esculturas.
- Estátuas.
- Gárgulas.
- Detalhes de telhado.
- Cornijas.
- Degraus.
- Corrimãos.
- Grades metálicas.
- Portas trabalhadas.
- Dobradiças.
- Correntes.
- Ferragens.
- Bandeiras.

Os detalhes importantes devem possuir geometria verdadeira.

Não tentar resolver toda a arquitetura utilizando apenas texturas.

Utilizar Normal Maps e materiais para detalhes menores que não precisam alterar a silhueta.

Evitar superfícies grandes, lisas e sem acabamento.

## 5. MODELAGEM NO BLENDER

Utilizar o Blender para construir o modelo completo.

Primeiro, verificar a versão instalada do Blender e as possibilidades de automação disponíveis.

Verificar se existe conexão com Blender MCP.

Se houver integração funcional, utilizar os recursos disponíveis para executar a modelagem.

Caso não exista integração MCP, avaliar a automação por Python utilizando a API do Blender.

O projeto deverá ser construído de maneira organizada e editável.

### Organização do arquivo

Criar coleções:

- 00_Scene
- 01_Main_Keep
- 02_Royal_Palace
- 03_Main_Towers
- 04_Secondary_Towers
- 05_Walls
- 06_Gates
- 07_Courtyards
- 08_Stairs
- 09_Roofs
- 10_Architectural_Details
- 11_Statues
- 12_Props
- 13_Vegetation
- 14_Lighting

Os nomes poderão ser adaptados, mas a organização precisa permanecer clara.

Separar componentes arquitetônicos por função.

Não criar uma única malha gigante impossível de editar.

### Qualidade da geometria

- Manter topologia consistente.
- Corrigir normais.
- Evitar faces degeneradas.
- Evitar superfícies duplicadas.
- Controlar bevels.
- Utilizar Shade Smooth e Auto Smooth ou recursos equivalentes adequadamente.
- Evitar quinas excessivamente arredondadas.
- Criar espessura verdadeira nas estruturas que precisam dela.
- Garantir que os detalhes estejam corretamente conectados.

Construir um arquivo `.blend` organizado e editável.

## 6. MATERIAIS E TEXTURAS PBR

Criar uma identidade visual própria para o castelo de Aurora.

Utilizar materiais de pedra com qualidade elevada.

### Materiais principais

1. Pedra clara monumental.
2. Pedra cinza medieval.
3. Pedra envelhecida.
4. Pedra escura para fundações.
5. Madeira nobre.
6. Madeira envelhecida.
7. Metal trabalhado.
8. Ferro escuro.
9. Cobre ou bronze envelhecido.
10. Telhas de pedra ou ardósia.
11. Vidro das janelas.
12. Materiais decorativos.

Cada material deve possuir mapas apropriados:

- Base Color.
- Normal.
- Roughness.
- Ambient Occlusion.
- Height quando necessário.

### Acabamento

As pedras precisam apresentar:

- Variações naturais.
- Juntas.
- Relevos.
- Pequenas imperfeições.
- Desgaste localizado.
- Diferenças de tonalidade.
- Marcas do tempo.
- Detalhes próximos às bordas.

Não utilizar uma textura repetida e esticada por toda a fachada.

Criar variação entre os blocos arquitetônicos.

## 7. BANDEIRAS, BRASÕES E IDENTIDADE DE AURORA

Criar elementos visuais que identifiquem o castelo como parte da cidade principal.

Implementar:

- Bandeiras reais.
- Estandartes.
- Brasões.
- Símbolos arquitetônicos.
- Decoração de portões.
- Elementos de identidade visual.

Utilizar uma paleta coerente com o Eclipse Zero e os elementos já estabelecidos no jogo.

Não inventar um novo brasão oficial sem conferir os materiais existentes.

Preparar as bandeiras para receber animação de vento na Unreal.

## 8. ILUMINAÇÃO DO CASTELO

O castelo precisa ser impressionante durante o dia e a noite.

### Durante o dia

- Luz natural nas fachadas.
- Sombras definidas.
- Detalhamento visível das pedras.
- Iluminação dos telhados.
- Reflexos controlados nas janelas.
- Contraste arquitetônico.

### Durante o pôr do sol

- Luz quente nas fachadas.
- Sombras longas.
- Silhueta das torres.
- Destaque dos pináculos.

### Durante a noite

- Lanternas.
- Tochas.
- Janelas iluminadas.
- Iluminação arquitetônica discreta.
- Luzes próximas aos portões.
- Iluminação das torres.
- Destaque da torre central.

Integrar a iluminação ao planeta que ilumina o céu noturno do Eclipse Zero.

O castelo deverá receber a luz atmosférica noturna existente, sem depender apenas das luminárias próprias.

## 9. CRIAÇÃO DOS INTERIORES

Criar ao menos as áreas principais do interior do castelo, respeitando o planejamento de exploração existente.

Incluir:

- Salão do trono.
- Salão principal.
- Escadaria real.
- Corredores.
- Salões laterais.
- Sala de reuniões.
- Área de guarda.
- Varandas e terraços acessíveis.
- Pátio interno.

O salão do trono deverá possuir:

- Trono monumental.
- Colunas.
- Grandes janelas.
- Arcos.
- Tapetes.
- Bandeiras.
- Iluminação.
- Elementos decorativos.

Não deixar interiores vazios ou sem acabamento.

Não criar interiores inacessíveis como se fossem áreas jogáveis.

## 10. PREPARAÇÃO PARA UNREAL ENGINE 5.8.4

Depois de concluir a modelagem, preparar os recursos para importação.

Criar:

- Arquivo principal `.blend`.
- Modelos exportados em FBX.
- Texturas PBR separadas.
- Materiais organizados.
- Versões de alta e média complexidade, quando necessárias.
- LODs.
- Colisões.
- Pivôs corretos.
- Nomes padronizados.

Utilizar escala real em centímetros, conforme o padrão de importação da Unreal.

Verificar orientação dos eixos, escala e transformações.

Aplicar as transformações necessárias antes de exportar.

Evitar problemas de:

- Escala incorreta.
- Normais invertidas.
- Materiais perdidos.
- Texturas ausentes.
- Malhas duplicadas.
- Pivôs deslocados.
- Peças desconectadas.

Separar os recursos que serão estáticos dos elementos móveis.

## 11. IMPORTAÇÃO E IMPLEMENTAÇÃO NA CIDADE DE AURORA

Após a preparação no Blender:

1. Fazer backup dos recursos que serão alterados.
2. Importar o castelo para a Unreal Engine 5.8.4.
3. Criar ou atualizar os materiais.
4. Configurar colisões.
5. Configurar Nanite onde for adequado.
6. Criar LODs quando necessário.
7. Posicionar o castelo em Aurora.
8. Integrar as estruturas ao terreno.
9. Ajustar a altura da fundação.
10. Conectar as muralhas.
11. Criar acessos.
12. Ajustar iluminação.
13. Integrar caminhos e navegação.

Não posicionar o castelo apenas como uma construção decorativa no fundo.

Quero que ele seja um monumento tridimensional real, que o jogador consiga observar de vários ângulos e explorar nas partes planejadas.

Não remover ruas, praças ou construções importantes sem necessidade.

Se o local precisar ser reorganizado, apresentar a proposta antes de destruir recursos existentes.

## 12. ESCALA E VISIBILIDADE

O castelo precisa ser visualmente dominante no horizonte da cidade.

Verificar sua aparência:

- Na entrada principal de Aurora.
- Nas ruas comerciais.
- Nas praças.
- Nas muralhas externas.
- Nas áreas elevadas.
- Nas regiões próximas.
- Em pontos distantes do mapa.

A torre central deve servir como referência visual para orientação do jogador.

A distância e o tamanho devem respeitar a escala real de Aurora.

Não aumentar o modelo artificialmente até deformar a arquitetura.

Criar uma composição de horizonte que pareça uma cidade monumental construída ao redor do castelo.

## 13. OTIMIZAÇÃO

Hardware de desenvolvimento:

- Ryzen 7 5700X.
- RTX 5070 12 GB.
- 32 GB RAM.
- SSD.

Otimizar sem destruir o detalhamento.

Avaliar:

- Nanite para geometria estática compatível.
- LODs para estruturas necessárias.
- HISM para componentes repetitivos.
- Compartilhamento de materiais.
- Texture Streaming.
- Mipmaps.
- Colisões simplificadas.
- Culling.
- Sombras.
- Distância de renderização.

Não utilizar milhões de polígonos desnecessariamente.

Não reduzir a qualidade das estruturas principais apenas para economizar recursos sem medir o impacto real.

## 14. TESTES VISUAIS

Criar uma área de testes ou cenário de apresentação com o castelo completo.

Testar:

1. Vista frontal.
2. Vista lateral.
3. Vista traseira.
4. Vista aérea.
5. Vista a partir da entrada de Aurora.
6. Vista a partir das ruas.
7. Vista distante.
8. Vista próxima.
9. Durante o dia.
10. Durante o pôr do sol.
11. Durante a noite.
12. Durante a chuva.

Verificar:

- Geometria.
- Materiais.
- Texturas.
- Iluminação.
- Colisões.
- Escala.
- Integração com terreno.
- Desempenho.

Não considerar o trabalho concluído apenas porque o castelo aparece corretamente no Editor.

## 15. DOCUMENTAÇÃO OBRIGATÓRIA

Atualizar:

- GUIA_GERAL.md
- ESTADO_ATUAL.md
- BUGS_E_SOLUCOES.md

Criar:

DOCUMENTACAO_CASTELO_REAL_AURORA.md

Registrar:

- Conceito arquitetônico.
- Dimensões.
- Modelos criados.
- Organização do Blender.
- Materiais.
- Texturas.
- Arquivos FBX.
- Configurações de importação.
- Localização no mapa.
- Colisões.
- LODs.
- Nanite.
- Iluminação.
- Interiores.
- Testes.
- Problemas encontrados.
- Próximas etapas.

Salvar também o projeto `.blend` e os scripts utilizados para possibilitar alterações futuras.

Ao final de cada sessão, documentar tudo que for importante para que outra conversa consiga continuar exatamente de onde paramos.

Manter GUIA_GERAL.md pequeno e referenciar os documentos específicos.

## 16. ORDEM DE EXECUÇÃO

ETAPA 1 — Auditar Aurora e a imagem de referência.

ETAPA 2 — Definir localização, escala e implantação.

ETAPA 3 — Criar o bloco arquitetônico e validar a silhueta.

ETAPA 4 — Modelar torres, palácio, muralhas e portões no Blender.

ETAPA 5 — Criar detalhes, telhados, ornamentação e materiais.

ETAPA 6 — Criar os interiores principais.

ETAPA 7 — Preparar exportação e importar para Unreal.

ETAPA 8 — Integrar o castelo ao terreno e à cidade.

ETAPA 9 — Criar iluminação, colisões, LODs e otimização.

ETAPA 10 — Realizar testes e documentar.

Não tentar construir toda a estrutura definitiva antes de validar a escala e a silhueta arquitetônica.

## RESULTADO FINAL ESPERADO

Quero que Aurora tenha um castelo real, monumental e visualmente impressionante, inspirado naquele castelo que aparece ao fundo da imagem de referência do Eclipse Zero.

Ele deverá possuir uma torre central dominante, várias torres secundárias, palácio real, muralhas, portões monumentais, pátios, jardins, passarelas e arquitetura medieval detalhada.

O castelo deverá ser modelado no Blender, possuir arquivo editável e ser implementado no mapa real de Aurora na Unreal Engine 5.8.4.

Não quero uma estrutura formada por blocos simples, não quero fachada falsa, não quero uma imagem plana e não quero modelos com texturas borradas.

Quero um marco arquitetônico que faça Aurora parecer uma verdadeira capital de fantasia, com qualidade visual AAA.

Comece pela auditoria e pela definição da escala e localização. Depois construa o modelo no Blender, faça a importação e valide o resultado dentro do jogo.
