# PROMPT MESTRE — CORREÇÃO DO RIG, ARMADURA, ELMO, MÃOS E SISTEMA DE ESPADA DO KAEL

Recebido em 2026-12-05 (colado pelo usuário). Relatório e andamento: [Docs/sistemas/DOCUMENTACAO_RIG_ARMADURA_E_ESPADA_KAEL.md](../sistemas/DOCUMENTACAO_RIG_ARMADURA_E_ESPADA_KAEL.md).
Prompt irmão (espada + coldre do Desktop): [KAEL_ESPADA_COLDRE.md](KAEL_ESPADA_COLDRE.md).

---

ECLIPSE ZERO | UNREAL ENGINE 5.8.4 | METAHUMAN

Quero corrigir e aprimorar a integração entre o personagem Kael, seu esqueleto MetaHuman, suas peças de armadura, elmo, mãos, animações e sistema de armas.
Atualmente existem problemas que comprometem a qualidade visual e o comportamento do personagem:

1. O elmo e algumas partes da armadura apresentam deformações durante as animações.
2. A armadura não acompanha corretamente os movimentos do personagem.
3. O corpo do MetaHuman apresenta deformações indesejadas quando determinados equipamentos são utilizados.
4. Quando o personagem fica parado, uma das mãos permanece estendida para frente, em uma posição artificial.
5. Quando equipa ou pega a espada, a mão não segura corretamente o cabo.
6. A espada deve ficar guardada nas costas do Kael, como funcionava no modelo antigo do personagem.
7. As peças da armadura precisam ser independentes e corretamente integradas para permitir movimentos naturais do corpo e dos tecidos.

Quero corrigir a estrutura técnica, não apenas esconder os defeitos com alterações visuais.
O objetivo é ter um personagem MetaHuman com aparência de RPG AAA, armadura corretamente posicionada, elmo rígido, mãos naturais, espada corretamente empunhada e equipamentos modulares que acompanhem as animações sem deformações.
Manter a Unreal Engine 5.8.4.

## 1. AUDITORIA COMPLETA DO KAEL ANTIGO E ATUAL
Antes de modificar qualquer recurso:

1. Analise o personagem Kael atualmente implementado.
2. Localize a versão antiga do Kael no projeto original e nos recursos existentes da Unreal.
3. Analise como funcionava o armazenamento da espada nas costas.
4. Identifique os sockets utilizados pelo personagem antigo.
5. Verifique as animações antigas de saque e armazenamento.
6. Analise o novo MetaHuman e seu esqueleto.
7. Compare os esqueletos e hierarquias.
8. Identifique os modelos de armadura e elmo.
9. Verifique os pesos de influência dos bones.
10. Analise os Animation Blueprints, Control Rigs, IK Rigs e Physics Assets.
11. Identifique os problemas de posicionamento das mãos e dos equipamentos.
12. Verifique se existem animações que mantêm a mão em uma pose incorreta.

IMPORTANTE: utilizar o comportamento antigo do Kael como referência para recuperar o sistema de espada nas costas.
Não presumir nomes de sockets ou bones. Identificar os nomes reais nos recursos existentes.
Não descartar recursos antigos antes de verificar se podem ser reaproveitados.
Apresentar um relatório das causas identificadas antes das alterações estruturais.

## 2. CORRIGIR O ELMO
O elmo precisa acompanhar os movimentos da cabeça sem perder sua forma original.
Atualmente, algumas partes da armadura apresentam deformações indesejadas.
Quero que o elmo permaneça rígido, mantendo sua geometria, proporções e acabamento durante todas as animações.

Requisitos
* Elmo corretamente posicionado na cabeça.
* Alinhamento com o crânio do MetaHuman.
* Fixação correta ao bone ou socket apropriado.
* Preservação da geometria original.
* Nenhuma deformação indevida durante movimentos da cabeça.
* Nenhum deslocamento durante caminhada e corrida.
* Nenhum atravessamento visível do rosto.
* Nenhuma alteração indesejada de escala.
* Compatibilidade com diferentes animações.

Animações do elmo
Se o modelo possuir viseira ou partes móveis:
* Criar animação de abertura e fechamento.
* Utilizar pivôs corretamente posicionados.
* Evitar que a viseira atravesse o rosto.
* Preservar a geometria das partes rígidas.
* Sincronizar os movimentos com as animações de equipar e remover o elmo.

Se o elmo for uma peça totalmente rígida, não inventar articulações ou movimentos desnecessários.
O elmo deve acompanhar a cabeça, não deformar junto com a pele ou com as expressões faciais.

## 3. CORRIGIR DEFORMAÇÕES DA ARMADURA E DO CORPO
Este requisito é prioritário.
A armadura não pode deformar o corpo do MetaHuman nem perder sua estrutura original durante as animações.
Analisar cada peça separadamente: Peitoral. Ombreiras. Braçadeiras. Luvas. Manoplas. Cinto. Calças. Joelheiras. Botas. Elmo. Capas. Tecidos pendentes. Acessórios.

Separação entre peças rígidas e flexíveis
Não tratar todas as partes da armadura como um único tecido deformável.
Peças rígidas: Elmo. Placas do peitoral. Ombreiras. Braçadeiras metálicas. Joelheiras. Placas das pernas. Botas. Proteções rígidas das mãos.
Essas peças devem preservar sua geometria e acompanhar os bones apropriados, utilizando skinning, sockets ou attachment conforme a função de cada peça.
Peças flexíveis: Capas. Tecidos. Saias. Túnicas. Abas de tecido. Partes soltas de roupas.
Essas partes podem utilizar skinning, bones adicionais e Chaos Cloth, quando apropriado.
Não aplicar simulação de tecido em placas metálicas rígidas.

Correções obrigatórias
* Corrigir Weight Paint.
* Verificar influência incorreta dos bones.
* Corrigir normais e tangentes.
* Verificar skin weights.
* Corrigir vértices deformados.
* Evitar que o peitoral acompanhe incorretamente os braços.
* Evitar que as ombreiras deformem junto com o cotovelo.
* Garantir que joelheiras acompanhem os movimentos das pernas.
* Garantir que botas não deformem durante a caminhada.
* Corrigir interseções entre armadura e corpo.

A armadura deve continuar com aparência rígida onde for rígida e flexível onde for tecido.

## 4. UTILIZAR AS PEÇAS SEPARADAS PARA MELHORAR AS ANIMAÇÕES
Quero aproveitar o fato de as peças da armadura serem separadas para melhorar a movimentação do personagem.
Cada parte deve possuir uma função e uma integração adequada com o esqueleto.
Não quero uma armadura inteira que deforma como se fosse uma roupa de borracha.

Organização modular — preparar as peças individualmente:
SM_Kael_Helmet. SM_Kael_ChestArmor. SM_Kael_Shoulder_L. SM_Kael_Shoulder_R. SM_Kael_Gauntlet_L. SM_Kael_Gauntlet_R. SM_Kael_Belt. SM_Kael_LegArmor_L. SM_Kael_LegArmor_R. SM_Kael_Boot_L. SM_Kael_Boot_R. SM_Kael_Cape.
Esses nomes são apenas sugestões. Adaptar aos arquivos reais.

A separação deve permitir: ajustar cada peça independentemente; corrigir posicionamento; ajustar colisões; aplicar materiais individualmente; substituir equipamentos; corrigir deformações específicas; integrar animações de partes rígidas e flexíveis.

Integração com o esqueleto
Quando as peças forem Skeletal Meshes, verificar a compatibilidade com o Skeleton original e os métodos adequados de atualização de pose.
Avaliar Copy Pose From Mesh, Leader Pose e os recursos de Modular Characters disponíveis, escolhendo o método que preserve corretamente os bones e as necessidades de animação de cada peça.
Para objetos rígidos, avaliar attachment aos bones ou sockets apropriados.
Não duplicar simulação e processamento desnecessariamente.

## 5. CORRIGIR A POSIÇÃO DA MÃO QUANDO O PERSONAGEM ESTÁ PARADO
Existe um problema em que a mão do Kael permanece estendida para frente quando o personagem está parado.
Quero corrigir isso completamente.
Quando o personagem terminar de se movimentar ou sair do combate, as duas mãos devem retornar a uma posição natural.

Idle de exploração — implementar: braços relaxados; mãos em posição natural ao lado do corpo; cotovelos com leve flexão; dedos naturalmente posicionados; ombros relaxados; ausência de mãos esticadas artificialmente; ausência de braços permanentemente projetados para frente.
A mão que utiliza a espada deve permanecer relaxada quando a espada estiver guardada.
A mão livre também deve permanecer em uma posição natural.

Auditoria da causa — verificar: Idle Animation. Blend Spaces. State Machines. Animation Montages. Slot de animação. Poses aditivas. Layered Blend per Bone. IK. Hand IK. Control Rig. Poses de armas. Estados de combate. Animações interrompidas.
Verificar se algum IK ou pose de combate permanece ativo quando o personagem retorna à exploração.
Não resolver o problema simplesmente desativando todo o IK.
Corrigir as transições entre os estados.

## 6. CORRIGIR A EMPUNHADURA DA ESPADA
Atualmente, quando Kael pega ou equipa a espada, a mão não segura corretamente o cabo.
Quero uma empunhadura realista e anatomicamente correta.
A mão deve fechar ao redor do cabo.

Requisitos da empunhadura: palma alinhada ao cabo; polegar em posição correta; indicador envolvendo o cabo; demais dedos fechados naturalmente; sem dedos atravessando a espada; sem mão flutuando; sem afastamento entre a mão e o cabo; sem deformações exageradas dos dedos.

Criar uma pose específica de empunhadura.
Utilizar o Hand Rig do MetaHuman e os controles de dedos existentes, caso já estejam implementados.
Integrar com IK para manter a mão corretamente posicionada nas animações.
A empunhadura deve permanecer coerente durante: idle de combate; caminhada com espada equipada; corrida; ataques; combos; bloqueios; esquivas; animações especiais.
Não utilizar a mesma pose para a mão aberta e para a mão segurando a espada.

## 7. ESPADA GUARDADA NAS COSTAS DO KAEL
Este requisito é obrigatório.
A espada deve ficar nas costas do Kael quando não estiver em uso, seguindo o comportamento do Kael antigo.
Não deixar a espada na cintura, lateral da perna ou flutuando.
Primeiro, identificar a configuração da versão antiga.
Reaproveitar os sockets, as transformações e o sistema de armazenamento antigos, adaptando-os ao novo MetaHuman quando necessário.

Posição armazenada: espada presa corretamente nas costas; cabo em posição acessível à mão; lâmina com orientação natural; distância correta do corpo; sem atravessar o peitoral; sem atravessar a capa; sem flutuar; sem movimentação independente do personagem.
Verificar a compatibilidade com as ombreiras e demais partes da armadura.

Sistema de sockets — identificar ou criar, quando necessário: socket de armazenamento nas costas; socket de empunhadura na mão direita; socket adicional para IK, quando apropriado.
Não inventar nomes antes de conferir a estrutura real.
Criar documentação das posições e transformações utilizadas.

## 8. ANIMAÇÃO DE SACAR A ESPADA DAS COSTAS
Quero recuperar e aprimorar a animação de saque da espada utilizada no Kael antigo.
A sequência deverá ser:
1. Kael está em Idle de exploração.
2. Espada permanece presa nas costas.
3. O jogador solicita o saque.
4. Kael movimenta o braço em direção ao cabo.
5. A mão fecha corretamente ao redor do cabo.
6. A espada é retirada das costas durante a animação.
7. A espada é transferida para o socket da mão.
8. A mão permanece segurando a espada.
9. Kael assume o Idle de combate.

A transferência entre sockets deve acontecer no instante correto da animação, utilizando Anim Notify ou mecanismo equivalente.
Não fazer a espada desaparecer e reaparecer de maneira instantânea e perceptível.
Sincronizar: movimento do braço; posição da mão; rotação do pulso; dedos; espada; animação da capa, quando necessário.
A mão precisa encontrar o cabo da espada exatamente no momento da retirada.

## 9. ANIMAÇÃO DE GUARDAR A ESPADA NAS COSTAS
Quando o combate terminar, Kael deve guardar a espada.
Sequência:
1. Verificar se não existe ataque ou combo em andamento.
2. Kael encerra sua postura de combate.
3. O braço começa a se movimentar em direção às costas.
4. A mão posiciona a espada corretamente.
5. A espada é transferida da mão para o socket das costas.
6. Os dedos relaxam.
7. O braço retorna à postura natural.
8. Kael volta ao Idle de exploração.

Não guardar a espada imediatamente depois de cada golpe.
Respeitar: combos; ataques carregados; esquivas; bloqueios; habilidades especiais; estados de combate; interrupções de animação.
Se o jogador iniciar outro ataque durante a transição, cancelar ou interromper a sequência de forma controlada.
A espada nunca deve ficar duplicada, desaparecer ou perder sua posição.

## 10. CAMADA DE ANIMAÇÃO PARA ARMADURA E EQUIPAMENTOS
Aproveitar a estrutura modular para implementar animações mais precisas.
Criar integração entre: Animation Blueprint; Control Rig; Hand Rig; IK; Montages; Anim Notifies; sistema de equipamentos; sistema de roupa; Chaos Cloth.
As peças rígidas deverão acompanhar os bones corretos.
As peças flexíveis deverão possuir movimento próprio.
Exemplos: ombreiras acompanhando a rotação do ombro sem deformar; luvas acompanhando os movimentos das mãos; peitoral acompanhando o torso; joelheiras acompanhando os joelhos; botas acompanhando os pés; capa reagindo à caminhada, corrida e vento; tecidos reagindo a saltos e giros.
Não adicionar animações desnecessárias a elementos rígidos.

## 11. INTEGRAÇÃO COM A FÍSICA DAS ROUPAS
Integrar com o sistema Chaos Cloth existente ou planejado.
Aproveitar as peças separadas para que capas e tecidos tenham simulação independente.
Não simular todas as peças da armadura.
Elementos que podem possuir simulação: capa; pontas de tecido; abas de túnica; tecidos pendentes; elementos flexíveis.
Elementos que devem permanecer estruturalmente rígidos: elmo; peitoral; ombreiras; placas metálicas; joelheiras; manoplas rígidas; botas.
Configurar colisões entre roupas e corpo.
Garantir que a capa não atravesse a espada ou o peitoral.
Quando o Kael sacar a espada, a animação da capa deverá acompanhar o movimento sem deformações exageradas.

## 12. TESTES OBRIGATÓRIOS
Criar um ambiente de testes com o Kael utilizando a armadura completa.
- TESTE A — IDLE: deixar parado; posição dos braços; mãos; espada nas costas; elmo; todas as peças da armadura.
- TESTE B — MOVIMENTAÇÃO: caminhar; correr; girar; saltar; aterrissar; esquivar; movimento das peças.
- TESTE C — SACAR A ESPADA: iniciar o saque; posição da mão; fechamento dos dedos; retirada da espada; transferência para a mão; idle de combate.
- TESTE D — COMBATE: ataque básico; combo; ataque carregado; bloqueio; esquiva; habilidade mágica; empunhadura durante toda a sequência.
- TESTE E — GUARDAR A ESPADA: encerrar o combate; movimento do braço; armazenamento nas costas; soltura dos dedos; retorno ao idle de exploração.
- TESTE F — INTEGRIDADE VISUAL: elmo; peitoral; ombreiras; braços; pernas; botas; capa; atravessamentos e deformações.
Testar em gameplay real, não apenas no Animation Editor.

## 13. CRITÉRIOS DE CONCLUSÃO
O trabalho somente será considerado concluído quando:
* Elmo acompanhar a cabeça sem deformação.
* Armadura preservar sua geometria.
* Corpo MetaHuman não sofrer deformações indevidas.
* Peças modulares permanecerem corretamente posicionadas.
* Mãos retornarem à posição natural no Idle.
* Dedos fecharem corretamente ao pegar a espada.
* Espada ficar guardada nas costas.
* Animação de saque funcionar corretamente.
* Animação de armazenamento funcionar corretamente.
* Espada permanecer na mão durante o combate.
* Capa e tecidos reagirem ao movimento.
* Não existirem armas duplicadas ou flutuando.
* Todas as animações funcionarem sem interromper o gameplay.

## 14. DOCUMENTAÇÃO OBRIGATÓRIA
Atualizar: GUIA_GERAL.md, ESTADO_ATUAL.md, BUGS_E_SOLUCOES.md.
Criar: DOCUMENTACAO_RIG_ARMADURA_E_ESPADA_KAEL.md.
Registrar: esqueleto utilizado; hierarquia dos bones; peças modulares; configuração de sockets; posição da espada nas costas; pose de empunhadura; animação de saque; animação de armazenamento; correções de Weight Paint; configurações de IK; configurações do elmo; integração com Chaos Cloth; testes realizados; problemas encontrados; soluções aplicadas.
Preservar os recursos antigos que possam ser necessários para recuperar o comportamento original.
Ao final de cada sessão, documentar tudo que for importante para a próxima sessão de desenvolvimento.
Manter GUIA_GERAL.md pequeno e referenciar a documentação específica.

## RESULTADO FINAL ESPERADO
Quero que o Kael volte a possuir o comportamento correto do personagem antigo, mas com a qualidade visual e a estrutura MetaHuman atual.
O elmo deve permanecer rígido e corretamente posicionado.
A armadura deve ser formada por peças independentes, cada uma acompanhando a movimentação correta do personagem.
Quando estiver parado, Kael deve manter os braços relaxados e as mãos em posição natural.
Quando pegar a espada, deverá segurá-la corretamente, com os dedos envolvendo o cabo.
Quando não estiver utilizando a espada, ela deverá permanecer guardada nas costas, como acontecia no Kael antigo.
Ao iniciar o combate, Kael deve sacar a espada naturalmente.
Ao terminar, deverá guardá-la nas costas e retornar ao Idle de exploração.
As roupas flexíveis devem acompanhar as animações sem comprometer a integridade das peças rígidas.
Quero um personagem com anatomia correta, equipamentos bem encaixados e animações profissionais, sem deformações, sem mãos artificiais e sem armas posicionadas incorretamente.
Comece pela comparação entre o Kael antigo e o atual. Corrija primeiro o rig, a armadura e os sockets. Depois implemente as animações de saque, combate e armazenamento, validando cada etapa na Unreal Engine 5.8.4.
