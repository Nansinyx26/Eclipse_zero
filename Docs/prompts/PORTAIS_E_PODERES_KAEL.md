# Prompt do usuário (texto colado, guardado para continuidade entre sessões)

**Quando:** implementar DEPOIS de terminar a aplicação das peças na cidade cyberpunk (pedido de 2026-11-28).
**Atenção:** a imagem de referência cita "Valken" e "Eldoria", que NÃO existem no original — usar só as cidades
seguras reais (regra: não inventar nomes de cidades). Portal = viagem rápida entre cidades seguras descobertas;
Retorno à Aurora = habilidade exclusiva do Kael (animação, custo e cooldown próprios).

PROMPT MESTRE — PORTAIS DE TELETRANSPORTE, RETORNO À AURORA E PODERES MÁGICOS DO KAEL
ECLIPSE ZERO | UNREAL ENGINE 5.8.4
Quero implementar no Eclipse Zero um sistema completo de teletransporte entre cidades seguras e expandir as habilidades mágicas do protagonista Kael Veyron.
O sistema deverá possuir duas funcionalidades independentes:
SISTEMA A — PORTAIS DE TELETRANSPORTE: estruturas mágicas espalhadas pelas cidades seguras que permitem viajar entre cidades desbloqueadas.
SISTEMA B — PODERES DO KAEL: conjunto de habilidades mágicas e arcanas próprias do protagonista, incluindo uma habilidade especial capaz de transportá-lo diretamente para a cidade principal Aurora.
Não quero apenas efeitos visuais. Quero sistemas funcionais, integrados ao gameplay, à interface, ao inventário, às habilidades e ao mundo explorável.
1. AUDITORIA DO PROJETO
Antes de implementar:

1. Analise o projeto original Ruínas de Carmesim.
2. Analise o projeto atual Eclipse Zero na Unreal Engine 5.8.4.
3. Identifique todas as cidades existentes.
4. Identifique quais cidades são consideradas seguras.
5. Localize a cidade principal Aurora e confirme sua identidade e posição no mapa.
6. Analise os sistemas existentes de habilidades, magia, combate e teletransporte.
7. Verifique se existem portais, pontos de viagem rápida ou habilidades de deslocamento.
8. Identifique os poderes originais do Kael no projeto Web.
9. Verifique quais poderes já foram transportados para Unreal.
10. Analise as animações, partículas, materiais, sons e efeitos mágicos existentes.

Preservar os sistemas funcionais.
Não substituir habilidades existentes por versões genéricas.
Não inventar nomes de cidades nem alterar a classificação de segurança sem consultar o projeto.
PARTE A — REDE DE PORTAIS ENTRE CIDADES SEGURAS
2. CRIAÇÃO DOS PORTAIS
Criar estruturas mágicas de teletransporte nas cidades seguras.
Os portais devem parecer construções importantes do mundo, não simples círculos luminosos colocados no chão.
Características visuais:

* Estrutura arquitetônica monumental.
* Arco ou anel mágico.
* Cristais energizados.
* Runas antigas.
* Símbolos arcanos.
* Núcleo de energia.
* Partículas suspensas.
* Energia circulando pela estrutura.
* Efeitos de luz.
* Animação de ativação.
* Superfície dimensional no interior do portal.

A estética deve combinar fantasia medieval com a tecnologia e a magia do universo Eclipse Zero.
Criar variações arquitetônicas de acordo com cada cidade.
O portal de Aurora deverá ter uma identidade visual especial, representando sua importância como cidade principal.
Funcionamento visual
Quando inativo:

* Energia circulando lentamente.
* Runas parcialmente iluminadas.
* Cristais com brilho discreto.
* Pequenas partículas.

Quando o jogador interagir:

* A estrutura começa a carregar.
* As runas são ativadas.
* O núcleo aumenta sua intensidade.
* O interior apresenta distorção dimensional.
* O portal fica disponível para utilização.

Quando estiver ativo:

* Superfície dimensional animada.
* Partículas e fluxo de energia.
* Efeitos sonoros mágicos.
* Profundidade visual dentro do arco.

Não utilizar uma imagem estática como superfície do portal.
Utilizar materiais animados, Niagara e recursos gráficos compatíveis com a Unreal Engine 5.8.4.
3. REDE DE TELETRANSPORTE
Criar um sistema central de viagem rápida.
Cada cidade segura deverá possuir um ponto de teletransporte próprio.
O sistema deverá permitir:

* Viajar de Aurora para outras cidades seguras.
* Viajar de outras cidades seguras para Aurora.
* Viajar entre outras cidades seguras já desbloqueadas.
* Visualizar os destinos disponíveis.
* Visualizar os destinos ainda bloqueados.
* Identificar a localização atual.
* Confirmar a viagem antes de partir.
* Retornar ao local de origem quando aplicável.

O sistema não deve permitir que cidades perigosas ou hostis sejam consideradas seguras automaticamente.
Desbloqueio de destinos
O jogador deverá desbloquear cada cidade ao descobri-la ou ativar seu portal local, de acordo com a progressão do jogo.
Regras:

* Cidades ainda não descobertas aparecem bloqueadas.
* Cidades descobertas, mas com portal ainda não ativado, possuem indicação própria.
* Cidades seguras com portal ativado ficam disponíveis para viagem.
* Aurora deverá funcionar como destino principal.
* Portais de cidades diferentes devem compartilhar a mesma rede de viagem.

Não permitir viagens para locais que ainda não foram descobertos, salvo exceções explicitamente definidas nas missões.
4. INTERFACE DE TELETRANSPORTE
Quando o jogador interagir com um portal, abrir uma interface de seleção de destinos.
Criar uma interface com identidade visual do Eclipse Zero.
Mostrar:

* Nome da cidade.
* Imagem ou miniatura do destino, se disponível.
* Região.
* Descrição.
* Estado do portal.
* Estado de desbloqueio.
* Identificação da cidade principal.
* Opção de confirmar viagem.
* Opção de cancelar.

Aurora deve aparecer destacada como cidade principal.
Organizar os destinos por região.
Criar uma animação de abertura e fechamento da interface.
Não interromper incorretamente o gameplay ao abrir o menu.
A interface deve funcionar tanto na câmera de terceira pessoa quanto na câmera isométrica.
5. SISTEMA DE VIAGEM
Quando o jogador selecionar um destino:

1. Validar se o destino está desbloqueado.
2. Verificar se a viagem é permitida no estado atual do personagem.
3. Salvar a posição e o contexto necessários.
4. Executar a animação de teletransporte.
5. Produzir efeitos de partículas e energia.
6. Executar a transição de viagem.
7. Transportar o personagem para o ponto correto da cidade de destino.
8. Restaurar os sistemas de movimentação e câmera.
9. Atualizar a localização atual do personagem.

Preservar:

* Inventário.
* Equipamentos.
* Nível.
* Experiência.
* Missões.
* Progresso.
* Estado dos personagens.
* Dados do jogador.
* Condições de desbloqueio.

Não reiniciar o personagem nem perder o progresso durante o transporte.
Se o mundo já utilizar carregamento de regiões ou World Partition, integrar o sistema a essa arquitetura.
Não transformar o sistema de teletransporte em uma sequência obrigatória de salas ou mapas isolados.
O objetivo continua sendo preservar a exploração livre do mundo.
6. POSICIONAMENTO DOS PORTAIS
Os portais devem ficar em locais importantes das cidades.
Priorizar:

* Praças principais.
* Centros urbanos.
* Santuários.
* Hubs de viagem.
* Áreas de fácil localização.

Não posicionar portais:

* Dentro de construções sem espaço.
* Em locais inacessíveis.
* Sobre obstáculos.
* Em áreas de combate.
* Dentro de paredes.
* Em regiões onde o jogador possa ficar preso.

Criar pontos de chegada adequados para cada destino.
Garantir que o personagem nunca apareça dentro de construções, fora do NavMesh ou sobre objetos.
PARTE B — PODERES MÁGICOS DO KAEL
7. IDENTIDADE MÁGICA DO KAEL
Quero expandir o conjunto de habilidades mágicas do Kael.
Kael deve continuar sendo o protagonista guerreiro que utiliza espada, mas também precisa possuir poderes arcanos próprios.
Sua magia deve parecer integrada ao combate com espada.
Identidade visual:

* Energia vermelha.
* Brilho vermelho intenso.
* Partículas arcanas.
* Cristais de energia.
* Runas mágicas.
* Distorções de energia.
* Rastos luminosos.
* Explosões controladas.
* Ondas de choque.

Não transformar Kael em um mago genérico.
Suas habilidades devem transmitir a sensação de um guerreiro que controla energia arcana e combina magia com técnicas de espada.
Primeiro, comparar as habilidades propostas com os poderes originais encontrados no projeto Web.
Preservar habilidades que já existam e aproveitar efeitos e animações desenvolvidos anteriormente.
8. HABILIDADE ESPECIAL — RETORNO À AURORA
Criar uma habilidade exclusiva do Kael:
RETORNO À AURORA
Descrição:
Kael concentra sua energia arcana e abre uma passagem dimensional que o transporta diretamente para um ponto de chegada especial na cidade principal Aurora.
Esta habilidade deve funcionar independentemente da presença de um portal de viagem rápida próximo ao personagem.
Ativação

1. O jogador seleciona a habilidade.
2. Kael assume uma postura de concentração.
3. A energia arcana vermelha começa a circular pelo corpo.
4. Runas aparecem ao redor do personagem.
5. A energia se concentra na espada ou nas mãos.
6. Um círculo mágico é formado no chão.
7. O espaço ao redor apresenta distorção.
8. Uma passagem dimensional é aberta.
9. Kael é transportado para Aurora.
10. A passagem desaparece com um efeito de partículas.

Criar animações próprias de preparação, desaparecimento e chegada.
Efeito visual
O teletransporte deve ser visualmente marcante:

* Círculo arcano vermelho.
* Runas giratórias.
* Energia concentrada.
* Cristais luminosos.
* Distorção espacial.
* Partículas sendo atraídas para o centro.
* Flash de energia na saída.
* Explosão controlada de partículas na chegada.

Não fazer o personagem simplesmente desaparecer sem animação.
Regras de utilização

* Verificar se a habilidade está desbloqueada.
* Implementar cooldown.
* Configurar custo de mana ou energia conforme o sistema existente.
* Não permitir uso durante animações incompatíveis.
* Não interromper combos de maneira indevida.
* Não permitir ativação durante estados críticos de combate, queda ou controle de movimento.
* Impedir uso em situações ou instâncias onde o teletransporte não seja permitido.
* Exibir uma mensagem explicando quando a habilidade estiver indisponível.

A habilidade deverá utilizar um ponto de chegada previamente configurado em Aurora.
Criar também uma regra para impedir que o jogador apareça em uma localização insegura ou bloqueada.
Se necessário, permitir que a chegada seja feita em um ponto de retorno seguro próximo ao portal principal de Aurora.
9. OUTROS PODERES ARCANOS DO KAEL
Auditar primeiro os poderes existentes.
Manter as habilidades originais do personagem.
Caso estejam faltando habilidades mágicas, implementar um conjunto complementar seguindo esta identidade:
PODER 1 — CORTE ARCANO
Kael concentra energia vermelha na espada e executa um golpe poderoso.
Efeitos:

* Energia envolvendo a lâmina.
* Rastro luminoso.
* Onda de energia liberada durante o golpe.
* Impacto visual.
* Partículas de energia no contato.

Criar animação específica de preparação e ataque.
PODER 2 — LÂMINA DIMENSIONAL
Kael libera uma onda de energia arcana em direção aos inimigos.
Efeitos:

* Projétil ou corte de energia.
* Movimento rápido.
* Rastro vermelho.
* Impacto com partículas e distorção.

O comportamento deve aproveitar as habilidades de espada do personagem.
PODER 3 — EXPLOSÃO ARCANA
Kael concentra energia ao redor do próprio corpo e libera uma onda de choque.
Efeitos:

* Energia acumulando nos pés e no corpo.
* Círculo mágico no chão.
* Expansão da energia.
* Partículas e ondas de impacto.
* Reação dos inimigos atingidos.

PODER 4 — AVANÇO DIMENSIONAL
Criar um deslocamento rápido de curta distância para combate.
Kael desaparece momentaneamente em uma distorção vermelha e reaparece na direção escolhida.
Efeitos:

* Distorção espacial.
* Rastro energético.
* Partículas.
* Animação de deslocamento.
* Efeito de chegada.

Não confundir esta habilidade de combate com o Retorno à Aurora.
PODER 5 — RETORNO À AURORA
Habilidade especial de teletransporte de longa distância descrita anteriormente.
Acesso direto à cidade principal.
Importante
Os nomes e efeitos acima são propostas para habilidades complementares.
Não apagar nem substituir as habilidades originais do Kael.
Comparar os poderes com o projeto Web e com as habilidades já implementadas na Unreal antes de decidir quais precisam ser criados.
Se uma habilidade já existir, aprimorar sua implementação em vez de duplicá-la.
10. SISTEMA DE COMBINAÇÃO ENTRE ESPADA E MAGIA
Os poderes do Kael devem funcionar em conjunto com o combate existente.
Implementar integração com:

* Combos de espada.
* Ataques carregados.
* Ataques especiais.
* Esquivas.
* Bloqueio.
* Animações aéreas.
* Efeitos de impacto.
* Animações de preparação mágica.
* Animações de lançamento.

Criar transições naturais entre ataques físicos e mágicos.
As habilidades devem permitir combinações interessantes sem quebrar o ritmo de combate.
Evitar que todas as habilidades sejam apenas variações de explosões vermelhas.
Cada poder deve possuir movimento, forma, direção e comportamento próprios.
11. ANIMAÇÕES METAHUMAN DO KAEL
Aprimorar e criar as animações necessárias:

* Idle mágico.
* Preparação de magia.
* Acumulação de energia.
* Canalização.
* Lançamento de poder.
* Corte arcano.
* Explosão arcana.
* Avanço dimensional.
* Desaparecimento.
* Reaparecimento.
* Retorno à Aurora.
* Animação de chegada.

Utilizar os sistemas de animação existentes do Kael.
Preservar o rig, as características do MetaHuman e a compatibilidade com as armas.
Não deixar a espada desaparecer, atravessar as mãos ou perder sua posição durante as animações.
12. EFEITOS VISUAIS E ÁUDIO
Criar ou reaproveitar efeitos:

* Energia vermelha.
* Runas.
* Cristais.
* Ondas arcanas.
* Partículas.
* Distorções dimensionais.
* Explosões.
* Rastos mágicos.
* Sons de carregamento.
* Sons de ativação.
* Sons de desaparecimento.
* Sons de chegada.
* Sons de impacto mágico.

Utilizar Niagara e materiais compatíveis com a versão 5.8.4.
Evitar efeitos genéricos repetidos em todas as habilidades.
Cada habilidade deve ter identidade visual e sonora própria.
Reaproveitar recursos existentes de Ruínas de Carmesim quando disponíveis.
13. INTERFACE DAS HABILIDADES
Integrar as novas habilidades do Kael à interface de combate.
Criar ou aprimorar os ícones e indicadores.
Mostrar:

* Nome da habilidade.
* Ícone.
* Cooldown.
* Custo de energia ou mana.
* Estado desbloqueado.
* Estado indisponível.
* Identificação visual da habilidade Retorno à Aurora.

O jogador precisa conseguir identificar claramente a diferença entre o teletransporte de combate e o teletransporte para Aurora.
A habilidade Retorno à Aurora deve possuir ícone próprio.
Não modificar desnecessariamente a disposição da interface atual.
14. SALVAMENTO E PROGRESSÃO
Garantir que:

* Habilidades desbloqueadas permaneçam desbloqueadas.
* Cooldowns sejam controlados corretamente.
* Portais ativados sejam salvos.
* Cidades descobertas permaneçam disponíveis.
* Destino atual seja atualizado corretamente.
* Dados sejam preservados ao sair e retornar ao jogo.
* O progresso funcione após reiniciar o jogo.

Não permitir que o jogador perca portais ativados ou habilidades adquiridas.
15. ARQUITETURA TÉCNICA
Verificar os sistemas atuais antes de criar novos.
Sugestão de organização:
Content/EclipseZero/

* Systems/FastTravel/
* Systems/Portals/
* Characters/Kael/Abilities/
* Characters/Kael/Animations/
* Characters/Kael/VFX/
* Characters/Kael/Audio/
* Environment/Portals/
* UI/FastTravel/

Sugestões de recursos:

* BP_EZ_FastTravelManager
* BP_EZ_CityPortal
* BP_EZ_PortalDestination
* DA_EZ_CityTravelData
* BP_EZ_Kael_ReturnToAurora
* BP_EZ_Kael_ArcaneAbility
* NS_EZ_Kael_ArcaneEffects

Os nomes são sugestões. Reaproveitar a arquitetura existente quando possível.
Utilizar Data Assets, componentes e interfaces para evitar dependências desnecessárias.
16. TESTES OBRIGATÓRIOS
Testes dos portais

1. Ativar portal em Aurora.
2. Desbloquear outra cidade segura.
3. Ativar o portal da segunda cidade.
4. Viajar de Aurora para a segunda cidade.
5. Retornar para Aurora.
6. Testar viagem entre outras cidades seguras.
7. Tentar viajar para cidade não desbloqueada.
8. Tentar utilizar portal em estado inválido.
9. Verificar posicionamento após chegada.
10. Verificar salvamento dos destinos.

Testes dos poderes do Kael

1. Executar cada habilidade individualmente.
2. Testar combinações entre espada e magia.
3. Verificar animações.
4. Verificar efeitos.
5. Verificar colisões.
6. Verificar cooldowns e custos.
7. Usar Retorno à Aurora em local seguro.
8. Tentar usar Retorno à Aurora durante combate.
9. Verificar a chegada correta em Aurora.
10. Salvar e recarregar o jogo.

Testar no gameplay real.
Não considerar concluído apenas porque os Blueprints ou partículas foram criados.
17. DOCUMENTAÇÃO OBRIGATÓRIA
Atualizar:

* GUIA_GERAL.md
* ESTADO_ATUAL.md
* BUGS_E_SOLUCOES.md

Criar:
DOCUMENTACAO_PORTAIS_E_TELETRANSPORTE.md
DOCUMENTACAO_PODERES_MAGICOS_KAEL.md
Registrar:

* Cidades conectadas.
* Portais construídos.
* Destinos desbloqueáveis.
* Pontos de chegada.
* Habilidades do Kael.
* Animações.
* Efeitos visuais.
* Áudios.
* Custos e cooldowns.
* Sistemas de salvamento.
* Testes.
* Problemas encontrados.
* Próximas tarefas.

Ao final de cada sessão, documentar tudo que for importante para que uma nova conversa continue exatamente de onde paramos.
Manter GUIA_GERAL.md pequeno e referenciar os documentos específicos.
RESULTADO FINAL ESPERADO
Quero que o Eclipse Zero tenha uma rede funcional de portais mágicos nas cidades seguras.
O jogador poderá descobrir e ativar os portais e viajar entre as cidades seguras já desbloqueadas.
Aurora será a cidade principal e terá um portal central especial.
Kael terá poderes arcanos próprios, integrados ao seu combate com espada, incluindo uma habilidade exclusiva para retornar diretamente a Aurora mesmo quando estiver em outra região do mundo.
A magia deve ter qualidade visual AAA, animações próprias, efeitos diferenciados e integração completa com o gameplay.
Comece auditando os recursos reais do projeto. Implemente primeiro a rede de teletransporte, depois as habilidades do Kael, testando cada sistema individualmente.
Não destruir sistemas existentes, não criar habilidades duplicadas e manter o projeto na Unreal Engine 5.8.4.


 Detalhe importante: a rede de portais funciona como viagem rápida entre cidades seguras descobertas. Já o Retorno à Aurora é uma habilidade exclusiva do Kael, com animação, custo e cooldown próprios. Assim, os dois sistemas têm utilidades diferentes e não ficam redundantes. Referência visual criada para o Eclipse Zero, mostrando os dois sistemas:

* Portal azul: estrutura monumental para viajar entre Aurora e outras cidades seguras desbloqueadas.
* Teletransporte vermelho do Kael: habilidade exclusiva para retornar diretamente a Aurora.
* Poderes arcanos: Corte Arcano, Lâmina Dimensional, Explosão Arcana, Avanço Dimensional e Retorno à Aurora.

A imagem também apresenta uma proposta de interface para selecionar destinos
