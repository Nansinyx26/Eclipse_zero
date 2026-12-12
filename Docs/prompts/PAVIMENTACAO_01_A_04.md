# Prompt do usuário (texto colado, guardado para continuidade entre sessões)

PROMPT 01 — SISTEMA COMPLETO DE PAVIMENTAÇÃO URBANA
ECLIPSE ZERO | UNREAL ENGINE 5.8.4
Quero criar um sistema profissional de pavimentação para todas as cidades do Eclipse Zero.
O chão das cidades precisa ter qualidade visual AAA, com materiais PBR, geometria detalhada, variações de superfície e integração com a arquitetura de cada região.
Não quero simplesmente aplicar uma textura repetida sobre o terreno. Quero ruas, calçadas, praças, passagens, becos, escadarias e áreas comerciais com identidade visual própria.
1. Auditoria inicial
Antes de implementar:

* Analise todos os mapas e cidades existentes.
* Identifique os materiais de chão já utilizados.
* Analise texturas, meshes, Landscape e sistemas de estradas existentes.
* Identifique problemas de repetição, baixa resolução, falta de relevo e transições artificiais.
* Verifique os materiais medievais e cyberpunk já disponíveis.
* Reaproveite os recursos existentes sempre que possível.

Não remova construções, ruas ou elementos funcionais do mapa.
2. Criar sistema modular de pavimentação
Preparar peças reutilizáveis para:

* Ruas principais.
* Ruas secundárias.
* Calçadas.
* Becos.
* Praças.
* Escadarias.
* Passagens estreitas.
* Entradas de construções.
* Áreas comerciais.
* Pátios.
* Pontes.
* Áreas danificadas.
* Bordas e transições entre materiais.

As peças devem se encaixar corretamente, sem frestas, sobreposições ou diferenças de altura indesejadas.
3. Materiais PBR
Criar ou aprimorar materiais com:

* Base Color.
* Normal Map.
* Roughness.
* Ambient Occlusion.
* Height ou recurso de relevo compatível.
* Emissive quando realmente necessário.

Preparar materiais com resolução adequada à distância e à importância visual de cada superfície.
Evitar texturas borradas, compressão excessiva e repetição evidente.
4. Relevo e geometria
O chão deve apresentar profundidade visual.
Implementar:

* Pedras com pequenas diferenças de altura.
* Juntas entre blocos.
* Bordas desgastadas.
* Rachaduras.
* Desníveis controlados.
* Marcas de utilização.
* Pequenas imperfeições.
* Remendos.
* Desgaste nas áreas de passagem.

Utilizar geometria real quando ela contribuir para a silhueta ou para o contato com o jogador. Usar Normal Maps e técnicas de material para detalhes menores.
Não depender exclusivamente de Bump ou Normal Map para simular elementos que deveriam ter geometria.
5. Variação visual
Criar variações naturais para evitar repetição:

* Diferentes formatos.
* Diferentes tonalidades.
* Desgaste localizado.
* Pedras quebradas.
* Manchas.
* Marcas de rodas.
* Poeira.
* Sujeira acumulada nas bordas.

Utilizar variação por instância e coordenadas de mundo quando apropriado.
Não gerar padrões aleatórios exagerados.
6. Integração com o mapa
Garantir que:

* Ruas estejam niveladas e corretamente posicionadas.
* Calçadas acompanhem as construções.
* Escadarias tenham colisões funcionais.
* O personagem consiga caminhar sem tropeços artificiais.
* NPCs utilizem corretamente as áreas navegáveis.
* Não existam frestas entre os módulos.
* Não existam superfícies flutuando.
* Os materiais mantenham escala consistente.

7. Arquitetura de materiais
Organizar os recursos em:
Content/EclipseZero/Environment/Ground/

* Materials/
* Textures/
* Medieval/
* Cyberpunk/
* Roads/
* Sidewalks/
* Plazas/
* Stairs/
* Decals/
* ModularMeshes/
* MasterMaterials/

Criar materiais mestres reutilizáveis e instâncias para cada tipo de superfície.
Os nomes são sugestões; adaptar à estrutura real do projeto.
8. Otimização

* Evitar materiais desnecessariamente complexos.
* Controlar quantidade de instruções dos shaders.
* Utilizar LODs nas geometrias apropriadas.
* Avaliar Nanite para meshes de pavimentação quando fizer sentido.
* Evitar Nanite indiscriminadamente em peças pequenas.
* Controlar quantidade de decals.
* Utilizar instancing quando apropriado.
* Evitar excesso de materiais por objeto.

9. Testes
Criar uma área de demonstração com diferentes tipos de chão.
Testar:

* Escala das texturas.
* Relevo.
* Transições.
* Colisões.
* Iluminação.
* Distâncias de visualização.
* Desempenho.
* Compatibilidade com chuva e superfícies molhadas.

Resultado esperado
O chão das cidades deve parecer construído de verdade, com materiais de alta qualidade, relevo, desgaste, variações naturais e integração arquitetônica.
Não deixar ruas parecendo simples planos com texturas repetidas.
Implementar, testar e documentar tudo na Unreal Engine 5.8.4.


   


PROMPT 02 — PAVIMENTAÇÃO REALISTA DAS CIDADES MEDIEVAIS
ECLIPSE ZERO | UNREAL ENGINE 5.8.4
Quero aprimorar completamente o chão das cidades, vilas, castelos e fortalezas medievais do Eclipse Zero.
A referência visual deve ser de um RPG de fantasia de alto orçamento, com ruas de pedra, paralelepípedos, calçadas antigas, praças, caminhos de terra e superfícies desgastadas pelo tempo.
O ambiente deve transmitir a sensação de uma cidade medieval habitada há muitos anos.
1. RUAS MEDIEVAIS
Criar diferentes tipos de pavimentação:

* Paralelepípedos irregulares.
* Pedras grandes e antigas.
* Blocos de pedra retangulares.
* Pavimento de pedras pequenas.
* Caminhos de terra compactada.
* Mistura de terra e pedra.
* Ruas parcialmente danificadas.
* Ruas antigas com remendos de diferentes materiais.

As ruas principais devem possuir acabamento mais organizado.
Becos e áreas antigas podem apresentar pedras irregulares, desgaste e pequenas deformações.
2. PRAÇAS E ÁREAS COMERCIAIS
Criar pavimentações específicas para:

* Praça central.
* Mercado medieval.
* Áreas próximas a tavernas.
* Entrada de lojas.
* Pátios de castelos.
* Áreas de treinamento.
* Entradas de fortalezas.
* Caminhos próximos a fontes e monumentos.

Utilizar combinações de pedras e desenhos geométricos quando combinarem com a arquitetura.
3. CALÇADAS E BORDAS
Criar:

* Calçadas de pedra.
* Meio-fio de blocos.
* Escadarias de pedra.
* Rampas.
* Degraus irregulares.
* Canaletas de drenagem.
* Bordas desgastadas.
* Transições entre rua, calçada e terreno natural.

Garantir que o jogador consiga caminhar corretamente sobre todas as superfícies.
4. ENVELHECIMENTO NATURAL
Adicionar detalhes de utilização:

* Pedras desgastadas.
* Pequenas rachaduras.
* Pedras desalinhadas.
* Manchas de umidade.
* Poeira.
* Terra acumulada nas juntas.
* Musgo em áreas úmidas.
* Pequenas ervas entre as pedras.
* Marcas de rodas de carroças.
* Sujeira nas proximidades de edifícios.
* Desgaste nas áreas de maior circulação.

O envelhecimento deve ser coerente com a posição e o uso de cada rua.
Não cobrir todas as superfícies com musgo ou sujeira.
5. MATERIAIS E TEXTURAS
Criar materiais PBR independentes para:

1. Paralelepípedo medieval.
2. Pedra cinza envelhecida.
3. Pedra clara de castelo.
4. Pedra escura de fortaleza.
5. Calçada de blocos.
6. Terra compactada.
7. Terra misturada com pedras.
8. Pavimento de praça.
9. Pedra úmida.
10. Madeira envelhecida para pontes e passagens.

Cada material deve possuir Base Color, Normal, Roughness, AO e Height quando necessário.
Evitar texturas excessivamente uniformes ou repetitivas.
6. VARIAÇÕES POR REGIÃO
Não utilizar a mesma pavimentação em todas as cidades.
Criar identidades próprias:

* Centro medieval: pedras organizadas e acabamento refinado.
* Vila simples: terra compactada e pedras irregulares.
* Cidade nobre: blocos grandes, claros e bem conservados.
* Fortaleza: pedras escuras, grandes e resistentes.
* Região antiga: pavimentação desgastada e parcialmente danificada.
* Áreas comerciais: ruas resistentes, com marcas de circulação.

Utilizar os estilos de arquitetura e materiais já existentes em cada região.
7. DETALHES DE AMBIENTAÇÃO
Adicionar, onde fizer sentido:

* Tampas de drenagem.
* Canaletas.
* Pedras de limite.
* Sarjetas.
* Pequenas poças.
* Restos de folhas.
* Pedras quebradas.
* Remendos.
* Marcas de carroças.
* Elementos de decoração embutidos no piso.

Não espalhar objetos aleatoriamente apenas para preencher espaço.
8. INTEGRAÇÃO COM CHUVA
Preparar os materiais para:

* Escurecimento natural quando molhados.
* Reflexos sutis.
* Poças em depressões.
* Água escorrendo pelas canaletas.
* Gotejamento próximo de construções.
* Secagem gradual após a chuva.

Integrar ao sistema climático do Eclipse Zero, caso já esteja implementado.
RESULTADO ESPERADO
Quero cidades medievais com ruas visualmente convincentes, construídas com diferentes pedras, calçadas, caminhos, praças e materiais envelhecidos.
O chão deve acompanhar o estilo arquitetônico de cada cidade e apresentar detalhes suficientes para resistir à observação próxima pela câmera em terceira pessoa.
Não criar um único material para a cidade inteira.
Criar um conjunto modular de pavimentação medieval, reutilizável e otimizado para Unreal Engine 5.8.4.


 


PROMPT 03 — PAVIMENTAÇÃO AAA DAS CIDADES CYBERPUNK
ECLIPSE ZERO | UNREAL ENGINE 5.8.4
Quero criar um sistema de pavimentação futurista para todas as cidades e distritos cyberpunk do Eclipse Zero.
O chão precisa transmitir a sensação de uma metrópole tecnológica, com superfícies industriais, concreto, asfalto, metal, painéis modulares, iluminação integrada e sinais de utilização.
Referência estética: cidades cyberpunk realistas, com materiais PBR de alta qualidade, iluminação noturna, chuva e reflexos de neon.
Não quero que todas as ruas sejam simplesmente pretas com linhas de neon.
1. RUAS FUTURISTAS
Criar:

* Asfalto urbano escuro.
* Asfalto envelhecido.
* Asfalto molhado.
* Concreto industrial.
* Concreto polido.
* Pavimentação modular.
* Placas metálicas.
* Piso tecnológico.
* Ruas com reparos.
* Pavimentação de distritos subterrâneos.

Diferenciar vias principais, vias secundárias e áreas industriais.
2. CALÇADAS CYBERPUNK
Implementar:

* Calçadas de concreto escuro.
* Painéis modulares.
* Bordas metálicas.
* Placas de piso industrial.
* Degraus tecnológicos.
* Rampas.
* Canaletas.
* Grades de drenagem.
* Tampas de manutenção.
* Passagens elevadas.

Criar transições coerentes entre a rua e a calçada.
3. PAINÉIS TECNOLÓGICOS
Criar superfícies com:

* Placas metálicas modulares.
* Texturas de circuitos.
* Linhas luminosas discretas.
* Trilhos tecnológicos.
* Marcação de segurança.
* Pequenas placas de manutenção.
* Símbolos técnicos.
* Painéis embutidos no piso.
* Iluminação de orientação.

A iluminação integrada deve ser utilizada como detalhe arquitetônico.
Não colocar neon exagerado em todas as partes do chão.
4. ÁREAS INDUSTRIAIS
Criar pisos específicos para:

* Fábricas.
* Complexos tecnológicos.
* Garagens.
* Estações.
* Túneis.
* Áreas subterrâneas.
* Centros de manutenção.
* Depósitos.
* Plataformas de carga.

Utilizar concreto, metal, grades, chapas, parafusos e placas industriais.
As superfícies devem demonstrar desgaste, peso e utilização.
5. PRAÇAS E ÁREAS COMERCIAIS FUTURISTAS
Criar pavimentações para:

* Centros comerciais.
* Praças tecnológicas.
* Entradas de edifícios.
* Calçadas de arranha-céus.
* Hubs de transporte.
* Áreas de encontro.
* Entradas de estabelecimentos.
* Distritos de entretenimento.

Utilizar diferentes combinações entre concreto, pedra polida, metal e painéis tecnológicos.
6. MATERIAIS PBR
Preparar materiais específicos:

1. Asfalto cyberpunk.
2. Asfalto molhado.
3. Concreto futurista.
4. Metal escuro.
5. Placas metálicas.
6. Piso industrial.
7. Grade de drenagem.
8. Painel tecnológico.
9. Piso de circuito.
10. Superfície holográfica.
11. Concreto rachado.
12. Piso de passagem subterrânea.

Cada material deve utilizar Base Color, Normal, Roughness, AO e Height quando necessário.
Adicionar Emissive apenas aos materiais que realmente possuem iluminação própria.
Evitar emissão excessiva e perda dos detalhes de textura.
7. REFLEXOS E NEON
Criar condições para que a iluminação urbana seja refletida no chão.

* Reflexos de letreiros.
* Reflexos de painéis.
* Reflexos de iluminação azul.
* Reflexos roxos.
* Reflexos vermelhos.
* Reflexos de vitrines.
* Reflexos de sinalização.
* Reflexos em poças.

O reflexo deve depender da Roughness, da iluminação e do estado molhado do material.
Não aplicar reflexos espelhados em todas as superfícies.
8. DETALHES E DESGASTE
Adicionar:

* Rachaduras.
* Arranhões.
* Marcas de pneus.
* Sujeira.
* Manchas de óleo.
* Poeira industrial.
* Parafusos.
* Juntas.
* Bordas desgastadas.
* Placas parcialmente danificadas.
* Marcas de manutenção.
* Resíduos tecnológicos.

Os detalhes devem variar conforme o tipo de distrito.
9. ILUMINAÇÃO INTEGRADA
Criar opções de iluminação embutida:

* Linhas de orientação.
* Pequenas faixas luminosas.
* Marcadores no piso.
* Sinalização de segurança.
* Painéis de identificação.
* Indicadores de direção.
* Elementos de energia.

Não espalhar Point Lights individualmente em milhares de pequenas peças.
Utilizar estratégias eficientes de iluminação e emissive.
10. INTEGRAÇÃO COM CLIMA
O chão precisa reagir à chuva:

* Asfalto molhado.
* Reflexos de neon.
* Poças.
* Água nas canaletas.
* Superfícies metálicas úmidas.
* Marcas de chuva.
* Secagem gradual.

11. IDENTIDADE POR DISTRITO
Criar estilos próprios:

* Distrito comercial: concreto refinado e pisos tecnológicos.
* Distrito industrial: metal, concreto pesado e grades.
* Distrito subterrâneo: pisos industriais e painéis escuros.
* Distrito residencial: asfalto, calçadas e concreto.
* Distrito corporativo: pedra polida, metal e materiais sofisticados.
* Distrito decadente: superfícies danificadas, rachaduras, sujeira e reparos.

Não aplicar o mesmo material em todas as ruas.
RESULTADO ESPERADO
Quero ruas cyberpunk realistas, detalhadas e com identidade visual própria.
Durante o dia, o jogador deve perceber os materiais e os detalhes geométricos.
Durante a noite e a chuva, o chão deve interagir com as luzes da cidade e apresentar reflexos convincentes.
Criar um sistema modular de pavimentação cyberpunk completo, reutilizável e otimizado para Unreal Engine 5.8.4.


  


PROMPT 04 — ACABAMENTO FINAL DOS PISOS E INTEGRAÇÃO CLIMÁTICA
ECLIPSE ZERO | UNREAL ENGINE 5.8.4
Depois de implementar a pavimentação medieval e cyberpunk, quero aprimorar o acabamento visual e garantir integração com o sistema climático do Eclipse Zero.
1. CONTROLE DE UMIDADE
Criar parâmetros reutilizáveis para controlar:

* Intensidade de umidade.
* Roughness.
* Escurecimento da superfície.
* Intensidade dos reflexos.
* Aparência de poças.
* Variação de secagem.

O sistema climático deve controlar os parâmetros do material sem precisar substituir os materiais das ruas.
2. POÇAS E ÁGUA
Criar poças de tamanhos e formatos variados.
As poças devem aparecer principalmente:

* Em depressões do terreno.
* Próximo às canaletas.
* Nas bordas das calçadas.
* Em áreas com pavimentação irregular.
* Em locais de drenagem insuficiente.

Implementar reflexos, pequenas ondulações e respingos quando a chuva atingir a superfície.
Não criar poças sobre locais elevados ou paredes.
3. DECALS E DETALHES
Criar uma biblioteca de decals:
Medieval:

* Sujeira.
* Lama.
* Rachaduras.
* Marcas de rodas.
* Musgo.
* Manchas de água.

Cyberpunk:

* Marcas industriais.
* Sinalização.
* Óleo.
* Rachaduras.
* Marcas de pneus.
* Identificação tecnológica.
* Grafismos urbanos.

Utilizar decals com controle de distância e quantidade.
4. TRANSIÇÕES ENTRE SUPERFÍCIES
Eliminar transições bruscas entre:

* Rua e calçada.
* Pedra e terra.
* Asfalto e concreto.
* Concreto e metal.
* Piso interno e externo.
* Pavimentação e terreno natural.

Criar bordas, peças de transição e materiais de mistura quando necessário.
5. QUALIDADE VISUAL E TESTES
Testar os pisos:

* Sob luz solar.
* No pôr do sol.
* À noite.
* Durante chuva.
* Durante tempestades.
* Sob iluminação de neon.
* Em visão próxima.
* Em visão distante.
* Em câmera de terceira pessoa.
* Em câmera isométrica.

Verificar escalas, repetição, reflexos, colisão, iluminação e desempenho.
6. RESULTADO
O chão deve contribuir para a identidade da cidade e para a imersão do jogador.
Não basta ter boas texturas. É necessário que a pavimentação tenha relevo, variação, detalhes, encaixes corretos e comportamento visual coerente com o ambiente e o clima.
Executar testes no jogo real e documentar todos os resultados.


 


Minha recomendação para o Eclipse Zero
Eu implementaria nesta ordem:
Prioridade	Sistema	Resultado
1	Pavimentação modular	Base de ruas, calçadas e praças
2	Medieval	Pedra, paralelepípedo, terra e castelos
3	Cyberpunk	Asfalto, concreto, metal e painéis
4	Clima	Chuva, poças, umidade e reflexos
5	Acabamento	Decals, sujeira, desgaste e transições

Um detalhe importante: peça ao Claude para criar uma área de demonstração com todos os materiais lado a lado antes de espalhá-los pelo mapa inteiro. Assim você consegue avaliar a qualidade do chão de perto e evitar que ele substitua as ruas existentes por materiais inferiores.
