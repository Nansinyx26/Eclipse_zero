# PROMPT MESTRE — MOVIMENTAÇÃO FÍSICA REALISTA DAS ROUPAS DOS PERSONAGENS
ECLIPSE ZERO | UNREAL ENGINE 5.8.4 | METAHUMAN | CHAOS CLOTH
(Recebido do usuário em 2026-12-05. Andamento em `Docs/sistemas/DOCUMENTACAO_FISICA_DAS_ROUPAS_CHAOS_CLOTH.md`.)

Quero implementar movimentação física realista nas roupas de todos os personagens jogáveis do Eclipse Zero, utilizando os recursos da Unreal Engine 5.8.4.
Atualmente, quero que as roupas deixem de parecer rígidas e imóveis. Capas, casacos, túnicas, saias, tecidos, lenços e outras partes soltas devem acompanhar os movimentos do personagem e reagir à gravidade, inércia e vento.
Não quero apenas animações prontas de roupa balançando. Quero simulação física de tecido, integrada ao esqueleto MetaHuman e às animações de gameplay.
O resultado deve transmitir a sensação de que as roupas possuem peso, flexibilidade e movimento natural, como em um RPG AAA.
Utilizar prioritariamente o Chaos Cloth e o Dataflow Cloth disponíveis na Unreal Engine 5.8.4.

## 1. AUDITORIA COMPLETA DAS ROUPAS
Antes de implementar:
1. Analise os MetaHumans existentes.
2. Identifique todas as roupas equipadas nos personagens.
3. Localize os Skeletal Meshes das vestimentas.
4. Identifique quais peças possuem ossos próprios.
5. Verifique quais roupas são rígidas e quais precisam de simulação.
6. Analise as capas, túnicas, casacos, saias, mantos e tecidos soltos.
7. Verifique os esqueletos, Physics Assets e Animation Blueprints.
8. Analise as animações de caminhada, corrida, salto, ataque e Idle.
9. Verifique os materiais e geometrias das roupas.
10. Identifique problemas de atravessamento entre roupas, corpo, armaduras e equipamentos.

Não recriar todas as roupas do zero. Não alterar a aparência original dos personagens. Preservar a geometria, os materiais, os detalhes e a identidade visual dos equipamentos existentes.

## 2. IMPLEMENTAR CHAOS CLOTH
Utilizar o sistema Chaos Cloth da Unreal Engine 5.8.4. Verificar os plugins e recursos necessários na instalação atual.
Utilizar o Dataflow Cloth Editor como fluxo principal de criação e configuração de simulação, quando compatível com os recursos existentes.
Implementar o tecido como parte do sistema de vestimenta dos MetaHumans. O fluxo de trabalho deverá contemplar:
malha de renderização da roupa; malha de simulação, quando necessária; transferência ou preparação de skin weights; Weight Maps;
constraints de tecido; configuração de rigidez; de massa; de amortecimento; de colisão; Physics Asset; LODs de simulação; integração com o personagem.
Preservar os recursos originais e evitar duplicar componentes de simulação sem necessidade.

## 3. QUAIS PARTES DA ROUPA DEVEM SE MOVIMENTAR
Não simular todas as partes da roupa como tecido. Identificar corretamente cada tipo de peça.
- **Capas e mantos** — movimentação física completa: balanço na caminhada; movimento mais amplo na corrida; movimento para trás na aceleração;
  continuação do movimento após parar; oscilação em giros; elevação em saltos; queda após aterrissagem; reação ao vento; movimento após ataques
  e esquivas. A capa deve apresentar peso e inércia, sem parecer uma bandeira extremamente leve.
- **Casacos e túnicas** — simular as partes soltas: bordas inferiores, abas, partes traseiras, mangas largas quando apropriado, tecidos pendentes.
  As regiões próximas ao corpo devem permanecer controladas pelo esqueleto.
- **Saias e tecidos longos** — movimento na caminhada; abertura natural na corrida; movimento em saltos; balanço em mudanças de direção;
  reação à gravidade; colisão com as pernas. Evitar que o tecido atravesse as pernas ou se deforme excessivamente.
- **Lenços e faixas** — simulação mais leve, movimentos sutis, acompanhando o vento e os movimentos corporais.
- **Correias e tecidos pendentes** — verificar quais podem usar simulação de tecido e quais devem ter ossos adicionais ou animações secundárias.
  Não utilizar Chaos Cloth indiscriminadamente em peças que funcionariam melhor com animação por ossos.

## 4. MOVIMENTAÇÃO CONFORME A AÇÃO DO PERSONAGEM
- **Idle**: pequeno movimento natural; balanço suave das extremidades; reação a brisas leves; movimento residual após parar de andar;
  oscilações discretas; retorno gradual à posição natural. Não deixar a roupa imóvel; evitar movimento exagerado parado.
- **Caminhada**: oscilação moderada da capa; movimento alternado conforme as passadas; reação às pernas; balanço das extremidades;
  acompanhamento da mudança de direção.
- **Corrida**: capa puxada para trás; tecidos reagindo à velocidade; movimento mais amplo nas extremidades; oscilação natural; reação às curvas.
- **Saltos**: elevação dos tecidos; reação à aceleração vertical; balanço no ar; queda natural na aterrissagem.
- **Ataques**: roupa acompanhando a rotação do corpo; reação à aceleração dos membros; movimento da capa nos golpes; oscilação após o impacto;
  continuidade física entre ataques.
- **Esquivas e giros**: a roupa acompanha a rotação; as extremidades atrasam naturalmente; o tecido apresenta inércia; a capa não deve atravessar
  o personagem. O movimento precisa ser coerente com a velocidade e direção do personagem.

## 5. INTEGRAÇÃO COM O SISTEMA DE VENTO
Integrar o tecido ao sistema climático do Eclipse Zero. Configurações para brisa leve, vento moderado, vento forte, rajadas e tempestades
(brisa: movimentos discretos nas extremidades; moderado: balanço visível; forte: capas empurradas na direção do vento; tempestade: movimentos
intensos, com variações de direção e rajadas).
Integração técnica: verificar como controlar os parâmetros de vento do Chaos Cloth na 5.8.4; usar o mecanismo de interação do Chaos Cloth
(Cloth Interactor e Data Assets quando aplicáveis); criar integração entre o Weather Manager e os componentes de tecido.
ATENÇÃO: não presumir que WindDirectionalSource controla Chaos Cloth (a documentação da 5.8 informa que ele afeta SpeedTree). Controlar pela
simulação e pelos parâmetros de vento compatíveis com Chaos Cloth. Valores controlados pelo sistema climático, sem atualizar todos os parâmetros
a cada frame.

## 6. COLISÕES COM O CORPO E EQUIPAMENTOS (obrigatório)
As roupas não podem atravessar pernas, braços, torso, costas, ombros, cintura, armaduras, botas, armas e outros equipamentos.
Configurar Physics Assets e colisores adequados (cápsulas e outros formatos). Aprimorar Collision Thickness, Self Collision, Backstop, Skinning,
Weight Maps e restrições. Evitar colisores exagerados que afastem a roupa do corpo. Partes com rigidez estrutural: combinar simulação com ossos
ou componentes rígidos.

## 7. INTEGRAÇÃO INDIVIDUAL DOS PERSONAGENS
- **Kael**: capa na caminhada e corrida; ataques de espada; poderes mágicos azuis; Avanço Dimensional; saltos e esquivas; Idle.
- **Drako**: tecidos e partes soltas da armadura; capa/manto se existir; peso dos movimentos; ataques com martelo e machado.
- **Lyra**: partes soltas; capas/tecidos existentes; corrida e saltos; animações de arco e esquiva.
- **Orion**: tecidos e partes soltas; capuz, abas e faixas se existirem; ataques rápidos; esquivas e giros.
- **Sera**: tecidos longos; partes soltas das vestes; mangas e camadas; canalização de magia; lançamento de habilidades.
Não inventar peças de roupa que não existem. Analisar os equipamentos reais de cada personagem antes de definir as simulações.

## 8. MATERIAIS E COMPORTAMENTO DOS TECIDOS
Configurações diferentes para: seda/tecidos leves (menor resistência, mais movimento, resposta rápida ao vento); tecido comum (peso intermediário,
oscilação natural, estabilidade); couro flexível (movimento limitado, menos deformação, mais rigidez); tecidos pesados e mantos (mais massa,
movimento lento, mais inércia, menos oscilação nas extremidades); partes rígidas de armaduras (sem tecido convencional; ossos, animação secundária
ou física adequada). Não aplicar a mesma configuração em todas as roupas.

## 9. QUALIDADE DAS SIMULAÇÕES
Natural e cinematográfica. Evitar: tremor; exagero; oscilação constante sem motivo; atravessar corpo/pernas; roupas flutuando; partes rígidas
deformando; mudanças bruscas; explosões de tecido; instabilidade nas animações. Ajustar restrições, amortecimento, massa, colisões e parâmetros
de cada peça; movimentos suaves, com inércia e peso visual.

## 10. OTIMIZAÇÃO DE DESEMPENHO (PC: Ryzen 7 5700X, RTX 5070 12 GB, 32 GB RAM, SSD)
Níveis: alta (jogador e personagens importantes próximos), intermediária (NPCs próximos, menos frequência/complexidade), baixa (NPCs distantes,
simplificada ou animação aproximada), fora da área de interesse (suspender sem visibilidade). LODs de roupa e de simulação. Monitorar CPU, GPU,
memória e estabilidade do solver.

## 11. TESTES OBRIGATÓRIOS
Área de testes com os personagens e suas roupas originais. Testar: parado; respiração em Idle; caminhada; corrida; mudança de direção; giro rápido;
salto; aterrissagem; esquiva; rolamento; ataques; combos; habilidades especiais; vento leve; vento forte; tempestade; colisões com o corpo;
colisões com armaduras e equipamentos. Comparar antes e depois. Testar cada personagem e depois vários simultâneos. Não considerar concluído só
porque a roupa se mexe no Editor.

## 12. IMPLEMENTAÇÃO E ORGANIZAÇÃO
Estrutura reutilizável sugerida: `Content/EclipseZero/Characters/ClothingPhysics/` (Core, ChaosCloth, Dataflow, Configs, Wind, PhysicsAssets,
Materials, LODs, Tests). Recursos sugeridos (adaptar ao projeto): DA_EZ_ClothPresets, DA_EZ_ClothWindSettings, BP_EZ_ClothController,
BP_EZ_ClothWeatherBridge, DF_EZ_Cloth_Base. Não duplicar sistemas nem criar componentes desnecessários em cada personagem.

## 13. DOCUMENTAÇÃO OBRIGATÓRIA
Atualizar GUIA_GERAL.md, ESTADO_ATUAL.md, BUGS_E_SOLUCOES.md. Criar DOCUMENTACAO_FISICA_DAS_ROUPAS_CHAOS_CLOTH.md com: roupas identificadas; peças
com simulação; peças rígidas; Dataflow Graphs; Chaos Cloth Assets; Physics Assets; configurações por tecido; vento; animações; LODs; testes;
problemas; soluções; próximas tarefas. Manter fontes editáveis; documentar ao fim de cada sessão; GUIA_GERAL pequeno.

## RESULTADO FINAL ESPERADO
Kael caminha: a capa balança. Corre: a capa é puxada para trás. Salta: o tecido reage à gravidade e à aceleração. Para: a roupa continua se
movendo alguns instantes antes de estabilizar. Com vento: capas, mantos e tecidos soltos reagem à intensidade e direção. Todos os personagens com
movimentos próprios. Qualidade AAA, simulações estáveis, integração com MetaHuman, animações e clima.
**Começar pela auditoria, implementar primeiro uma capa do Kael como protótipo e validar todas as situações de movimento; depois integrar às
roupas dos outros personagens.** Não destruir os modelos existentes, não substituir roupas por versões simplificadas, manter a UE 5.8.4.
