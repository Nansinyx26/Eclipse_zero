# Bugs, dificuldades e soluções

Formato: data · problema · causa · solução · situação.

## 2026-11-20
### MCP só tinha 3 toolsets
- **Causa:** o plugin `EditorToolset` (atores, cena, Blueprints, assets) não estava habilitado no `.uproject`.
- **Solução:** `{"Name": "EditorToolset", "Enabled": true}` no `.uproject` e reinício do editor. Agora são 21 toolsets.
- **Situação:** resolvido.

### MCP: ECONNRESET em chamadas paralelas
- **Causa:** o servidor MCP da Unreal derruba requisições simultâneas.
- **Solução:** fazer as chamadas MCP uma de cada vez. Para lotes, usar o `ProgrammaticToolset` (várias ferramentas num script).
- **Situação:** contornado (regra no `CLAUDE.md`).

### Cópia do original em Downloads sem 429 arquivos (6,3 GB)
- **Causa:** o ZIP do GitHub traz ponteiros do Git LFS no lugar dos GLB e .blend grandes (inimigos, NPCs, estruturas
  do Meshy, cabelos, barbas, extras).
- **Solução:** clone completo com LFS em `C:\EclipseZero\EclipseZero_Original\game_ruinas_de_carmesin`.
  O Git LFS avisou de 10 arquivos que "deveriam ser ponteiros e não eram" (foram versionados sem LFS): é só um aviso,
  a árvore está limpa.
- **Situação:** resolvido. Use sempre o clone.

### UBT recusa compilar com o editor aberto
- **Mensagem:** `Unable to build while Live Coding is active.`
- **Causa:** o Live Coding do editor segura os binários do módulo.
- **Solução:** fechar o editor para compilar classes novas. Para mudanças só dentro de funções, usar o Live Coding
  (plugin `LiveCodingToolset` adicionado, permite compilar pelo MCP).
- **Situação:** contornado.

### C1083: includes por pasta de sistema não encontrados
- **Mensagem:** `fatal error C1083: ... 'Characters/EZHeroCharacter.h': No such file or directory`.
- **Causa:** na UE 5.8 a raiz do módulo não entra no caminho de includes quando o código não usa Public/Private.
- **Solução:** `PublicIncludePaths.Add(ModuleDirectory);` no `EclipseZero.Build.cs`.
- **Situação:** resolvido.

### Pawn do PIE nascia como a classe C++, sem a ficha do herói
- **Sintoma:** log "Herói sem definição pronto ... 565 cm/s", embora `BP_EZGameMode.DefaultPawnClass = BP_Hero_Kael`
  e `BP_Hero_Kael.HeroDefinition = DA_Hero_Kael` aparecessem certos no objeto padrão (CDO).
- **Causa:** o `BlueprintGeneratedClass` monta, ao compilar, a lista das propriedades que diferem da classe C++ pai,
  e só essas são copiadas para as instâncias (otimização de spawn). O script mudou o CDO DEPOIS de compilar.
- **Solução:** sempre compilar o Blueprint depois de mudar valores no CDO (MCP `compile_blueprint` ou
  `BlueprintEditorLibrary.compile_blueprint`). Corrigido no `importar_herois.py`.
- **Situação:** resolvido e verificado no PIE.

### Escala: GLB do Meshy normalizados e a unidade do jogo web
- **Sintoma:** o Edifício Cyberpunk importou com 1,84 m.
- **Causa:** os GLB do Meshy vêm normalizados (~1,8 m). O jogo web aplicava o tamanho real em código, com as
  medidas de `js/assets/estruturas/indice.js` em **unidades do jogo: 34 unidades = 1 m** (`tools/importar_prop.py`).
- **Solução:** escala = altura do índice ÷ 34 × 100 ÷ altura importada (prédio: ×9,775 → 18 m).
  A mesma regra corrigiu a velocidade dos heróis: fator 100/34 (Kael 235 u/s → 691 cm/s).
- **Situação:** resolvido. Usar o `indice.js` (e equivalentes) para toda estrutura importada.

### Orientação dos modelos importados
- **Causa:** os GLB olham para +Z do glTF; o Interchange converte (x, y, z) → (x, z, y), então chegam olhando para +Y.
- **Solução:** giro de -90° no yaw (`UnriggedMeshTransform`). Verificado no PIE (3ª pessoa mostra as costas).

### Python: `unreal.Rotator` posicional é (roll, pitch, yaw)
- **Sintoma:** o sol saiu com o giro trocado.
- **Solução:** usar sempre palavras-chave: `unreal.Rotator(roll=.., pitch=.., yaw=..)`. Corrigido no script e no mapa.

### `new_level` falhou ao recriar o mapa
- **Causa:** uma tentativa que falhou no meio deixou o pacote do mapa na memória sem salvar.
- **Solução:** `EditorLoadingAndSavingUtils.new_blank_map` + `save_map(mundo, caminho)`; apagar o mapa antigo só
  depois de abrir o mapa em branco.

### Nome de asset com acento (`Edifício_Cyberpunk`)
- **Risco:** caminhos não ASCII dão problema em empacotamento e ferramentas (Android).
- **Solução:** pastas e assets renomeados para ASCII (`Edificio_Cyberpunk`, `SM_Edificio_Cyberpunk`) pelo script/MCP.

### Lobos atordoados para sempre ao nascer (colisão de nome `ReceiveHit`)
- **Sintoma:** os lobos ficavam no estado Atordoado sem ter levado dano.
- **Causa:** a função da interface se chamava `ReceiveHit`, o mesmo nome do evento `AActor::ReceiveHit` ("Event Hit",
  disparado ao encostar em algo). Ao tocar o chão a engine chamava a função da interface com parâmetros de outro
  formato, e o atordoamento recebia lixo.
- **Solução:** renomeada para `ReceiveCombatHit`. Regra: nunca dar a UFUNCTIONs nomes de eventos do `AActor`/`APawn`
  (ReceiveHit, ReceiveDamage, ReceiveTick…).
- **Situação:** resolvido e verificado no PIE.

### GLB com níveis de detalhe vira várias malhas
- **Causa:** o `lobo_raiz.glb` traz `corpo`, `corpo_LOD1..3` como malhas separadas; o Interchange cria 4 SkeletalMesh.
- **Solução:** o script usa a malha sem `_LOD`. Juntar as outras como LODs fica para a otimização (Fase 15/16).

### Python: `teleport_to` não existe
- **Solução:** `set_actor_location_and_rotation(pos, giro, sweep=False, teleport=True)`.

### Testar o jogo sem apertar teclas
- O MCP não envia teclas. Os testes chamam pelo Python remoto as mesmas funções das teclas (`InputLight`,
  `QuickSave`, `QuickLoad`) em etapas, com o PIE rodando (`Tools/Testes/teste_jogo_pie.py`). Teclas físicas ainda
  precisam de teste manual.

### Fechar e reabrir o editor para compilar
- Classes C++ novas exigem o editor fechado. Procedimento automático: salvar tudo (MCP `save_assets`), fechar com
  `CloseMainWindow` (fechamento normal, sem forçar), compilar com o UBT e reabrir o editor. Leva ~2 minutos.

### Rigging: "Bone Heat Weighting failed" e malha sem pesos
- **Sintoma:** os pesos automáticos do Blender falharam mesmo numa cópia remalhada por voxels; a transferência
  deixou os 140.630 vértices sem peso.
- **Solução:** pesos calculados no script por distância aos segmentos dos ossos (numpy, 1–2 ossos, 1/d⁴).
  Resultado: 0 vértices sem peso, deformação correta no PIE.

### IK Retargeter na 5.8: assinatura nova
- `duplicate_and_retarget(..., suffix, target_path, use_source_path, include_referenced_assets, overwrite_existing_files)`
  (marcada como obsoleta: no futuro migrar para `run_batch_retarget`). `run_op_initial_setup` exige `op_index`.
- O lote não redirecionou o `ABP_Unarmed`. Solução: animação no modo Single Node controlada em C++.

### Câmera da 3ª pessoa colada nos lobos
- **Causa:** o braço da câmera colidia com as cápsulas e malhas dos inimigos que cercam o herói.
- **Solução:** inimigos ignoram o canal de câmera (`ECC_Camera`). Resolvido no C++.

### Fechar o editor não respondeu na primeira tentativa
- Logo depois de copiar 128 assets do manequim, o editor ignorou o primeiro `CloseMainWindow` (compilação de
  shaders). A segunda tentativa fechou normalmente. O procedimento tenta duas vezes antes de avisar.

### UHT: "shadowing is not allowed" (`Layers`, `Role`)
- `AActor` já tem `Layers` e `Role`. Renomeados para `ScatterLayers` e `NpcRole`. Regra: prefixar com o sistema.

### Python: booleanos sem o "b"
- `bBorderOnly` vira `border_only` em `set_editor_property` (na importação de DataTable por JSON vale o nome C++, `bHeavy`).

### Chão rosado no material de terreno
- O `Noise` vai de -1 a 1 e a mistura extrapolava as cores. Solução: `output_min = 0` e `output_max = 1`.

### Dados gerados em tempo de execução pelo jogo web
- **Problema:** parte do mundo (zonas de `regioes.js`/`expansao.js`) é montada por código ao carregar; ler o fonte não basta.
- **Solução:** `Tools/Extracao/extrair_runtime_web.mjs` abre `jogar.html` no Edge sem janela e lê as variáveis pelo
  protocolo de depuração (CDP). Nada instalado, nada alterado no original.

### World Partition: ~700 atores "sem salvar"
- **Causa:** cada ator é um pacote próprio; `save_all_dirty_levels` não salva todos.
- **Solução:** `EditorLoadingAndSavingUtils.save_dirty_packages(True, True)` (e conferir `get_dirty_*_packages` = 0).

### Herói nascendo fora da região / árvore flutuando
- O template Open World traz um PlayerStart próprio: o construtor remove os que não são da região.
- O traço até o chão batia em estruturas já colocadas: agora ignora os atores colocados.

### Heróis do original sem esqueleto
- **Causa:** os GLB do Meshy dos 5 heróis e das 36 armaduras são malhas estáticas. O jogo web ligava as malhas a um
  esqueleto montado em código.
- **Solução planejada:** rigging no Blender sem janela com nomes de ossos da UE5 e pesos por remalha fechada
  (`Docs/PLANO_MIGRACAO.md`, Fase 7). Até lá o herói usa a malha original como visual temporário.
- **Situação:** pendente.

### Esquiva com `LaunchCharacter` quase não andava
- **Causa:** `LaunchCharacter` põe o personagem em queda e, ao tocar o chão, o atrito de frenagem zera ~1400 cm/s em ~0,1 s.
- **Solução:** `StartBurst`: velocidade máxima e aceleração temporárias com entrada forçada na direção, pelo tempo da esquiva.
- **Situação:** resolvido no código (falta confirmar no PIE).

### Aviso do compilador
- `Visual Studio compiler version 14.52 is newer than latest preferred version 14.50`. Só um aviso; acompanhar se
  aparecer erro estranho de compilação. A toolchain 14.50 pode ser instalada pelo Visual Studio Installer se preciso.

### Moradores e baús caindo através do terreno (sessão 6)
- **Sintoma:** no teste da loja o MERCADOR estava em z = −97.000; "conversar" não achava ninguém e a loja não abria.
- **Causa:** `povoar_regiao.py` criava moradores em z fixo (120) e baús em z 0. Onde o terreno é mais alto, nasciam
  dentro dele e caíam.
- **Solução:** `chao()` em `povoar_regiao.py`: traço vertical que ignora tudo que não é `Landscape` (lista `IGNORAR`,
  inclui a mata recém-criada). Moradores nascem a chão + 100, baús a chão, rotas a chão + 100.

### Teleporte no PIE para célula da World Partition não carregada
- **Sintoma:** herói teleportado de uma ponta da região à outra cai sem fim.
- **Causa:** as células do destino (com a colisão do terreno) ainda não foram carregadas quando a gravidade age.
- **Solução no teste:** só teleportar para perto (o morador mais próximo com o nome) e zerar a velocidade
  (`character_movement.stop_movement_immediately()`). Para a viagem rápida do jogo: esperar
  `UWorldPartitionSubsystem::IsStreamingCompleted` (ou travar o movimento) antes de soltar o herói. **Pendente.**

### Python: propriedade `VisibleInstanceOnly` é somente leitura
- `set_editor_property('health', …)` falha em `UEZAttributeComponent`. Usar as funções (`revive(0.1)`, `apply_damage`).
- `EZHeroCharacter` não tem `get_character_movement()` no Python: usar `get_editor_property('character_movement')`.

### Almas e células eram moedas separadas
- **Causa:** no original `stats.soulsBank` é a mesma moeda que a tela chama de "células".
- **Solução:** `AddSouls` soma em `Cells`; o salvamento v4 migra `Cells = Cells + Souls`.

### Captura com a interface no PIE
- `HighResShot` não pega UMG. Usar o comando `shot showui` no mundo do jogo; o arquivo sai em
  `Saved/Screenshots/WindowsEditor/` (captura a janela do editor inteira).

### Interior todo preto na 3ª pessoa (sessão 7)
- **Causa:** as caixas da cidade ignoravam o canal da câmera; o braço da câmera passava pela parede da sala e a
  câmera ficava do lado de fora, olhando a face escura da parede.
- **Solução:** `AEZCityBlock` não ignora mais a câmera (paredes e prédios seguram o braço). O teto dos interiores é um
  plano virado para baixo, sem colisão: some para a câmera isométrica (que vê de cima) e aparece de dentro.

### Céu em volta das salas na vista isométrica
- As salas ficam 60 m abaixo do terreno; de cima a câmera via o céu (o terreno não tem face de baixo).
- **Solução:** bloco `interiores_fundo` escuro sob as salas (o "escuro" do tema do original) e 40 m entre as salas.

### Captura do PIE pegou a janela errada depois de reabrir o editor
- Ao reabrir, o editor abriu "Diagnóstico do Editor" e a gaveta de conteúdo flutuando; `shot showui` capturou o
  viewport do editor (cinza).
- **Solução:** `HighResShot 1920x1080` no mundo do jogo (`Tools/Testes/foto_hr.py`) captura a janela do jogo (sem a HUD).

### PIE em segundo plano anda devagar
- Com o editor sem foco, o PIE roda com poucos quadros: a viagem da porta (temporizador de 0,27 s) só acontece
  um pouco depois. Nos testes, conferir o estado numa chamada seguinte.

### `BAIRRO_INTERIORES` inclui o pub de Metrópole
- `js/mundo/pub_neon.js` junta `metro_pub` à lista. O construtor da Aurora usa só os interiores dos prédios do bairro.

### Registro de importados desatualizado
- `Docs/Inventario/importados.json` era editado à mão (15 itens). `Tools/Inventario/registrar_importados.py` agora lê
  da Unreal o arquivo de origem de cada malha (114 do original) antes de `gerar_manifest.py`.

### Pose "deitado" saía com as pernas sentadas (sessão 8)
- **Causa:** no Blender, a trilha NLA de "sentado" continuava ativa; ao montar "deitado", cada `view_layer.update()`
  reaplicava a pose sentada nos ossos que a segunda pose não mexe, e o quadro-chave gravava as pernas dobradas.
- **Solução:** `rig_heroi.py` silencia cada trilha logo depois de criá-la e reativa todas antes de exportar.

### Mesas da taverna vazias na captura
- Não era defeito: os sentados estavam fora do enquadramento. Conferir posições com `Tools/Testes/sentados.py`
  (atividade, animação, posição) antes de concluir que alguém sumiu.

### Editor reaberto no mapa do protótipo
- O editor abre no `EditorStartupMap` (`L_Prototipo_Movimento`); o PIE ali não tem a cidade. Abrir o
  `L_Eclipse_Mundo` antes dos testes (`Tools/Testes/abrir_mundo.py`; `construir_cidade.py` e `povoar_regiao.py` já abrem sozinhos).

### MCP sem resposta durante script Python longo (sessão 9)
- Com o editor rodando uma importação longa por `ez_remote.py` (746 texturas, ~40 min), o `list_toolsets` do MCP
  estourou o tempo: as ferramentas do MCP rodam na thread principal do editor, a mesma do script.
- **Como lidar:** dividir importações longas em lotes menores ou esperar o fim antes de usar o MCP.

### MetaHumanGenerator não aparece no MCP
- **Causa:** o `init_unreal.py` do toolset só registra se o MetaHuman Creator Core Data estiver instalado
  (`MetaHumanCharacter/Content/Optional`). Não é defeito do projeto: falta o download pelo Epic Launcher.

### MetaHuman: enum do auto-rig e exceções na montagem
- O exemplo oficial cita `MetaHumanRigType.JOINTS_AND_BLENDSHAPES`; o nome real é `JOINTS_AND_BLEND_SHAPES`.
- `build_meta_human` no Python levanta exceção quando um asset comum loga erro (Control Rig do painel facial, ARKit),
  embora o log confirme "Montagem … concluída com sucesso". Conferir o log e os assets gerados antes de concluir que falhou.
- Caminho das malhas montadas: `.../Heroes/<nome>/Body/SKM_<nome>_BodyMesh` (subpastas Body/Face).

## 2026-11-21 · sessão 10 (Kael MetaHuman)

### Structs Python do MetaHumanGenerator ignoram argumentos no construtor
- `EyeColor(brightness=0.92, temperature=0.45)` grava 0/0 (olhos escuros) sem erro. **Solução:** criar vazio e
  atribuir campo a campo (`mh_base_neutra.py`). Pelo MCP (JSON) os campos chegam certos.

### Preset do Creator mantém as próprias seleções do guarda-roupa
- `try_add_slot_selection` acrescenta e o preset Mateo continuou com franja, barba e bigode. **Solução:**
  `default_instance.set_single_slot_selection(slot, chave)` substitui; `MetaHumanPaletteItemKey()` vazio limpa o slot.

### `EditorAssetLibrary` não funciona durante o PIE
- `load_asset` devolve `None` e `does_asset_exist` dá falso com o PIE rodando. Nos testes no PIE usar
  `unreal.load_object(None, '/Game/...Asset.Asset')`.

### Captura em alta resolução do editor não grava sem foco
- `AutomationLibrary.take_high_res_screenshot` não gravou nada. **Solução:** `SceneCapture2D` + render target +
  `RenderingLibrary.export_render_target` (`mh_retrato.py`, `teste_kael_mh.py foto`). No PIE o spawn diferido não é
  exposto ao Python: deixar um `SceneCapture2D` ("Teste_Camera") no mapa. Grooms (strands) não saem na captura do
  mundo do editor, só no PIE. Para a visão do jogador, `foto_hr.py` (HighResShot) funciona no PIE.

### MetaHuman olha para +Y; LODSync segue a câmera isométrica
- Ator do MetaHuman: giro 90 para olhar para −X; no herói, giro −90 em relação à cápsula. Com a câmera isométrica
  longe, o LODSync usa LOD baixo (rosto simples e "capacete" de cabelo); para fotos de avaliação, `ForcedLOD = 0`.

### `Jump()` chamado pela execução remota do Python não pula
- A flag é limpa antes de o movimento ler. **Solução:** chamar dentro de um quadro (`register_slate_post_tick_callback`).
  O movimento contínuo dos testes usa o mesmo callback com `add_movement_input` na base da câmera (o `InputSet` do
  controle não é exposto ao Python).

### Armadura FBX do Blender rígida (não acompanhava os ossos)
- **Causa:** o objeto do esqueleto se chamava `MH_Esqueleto`; no FBX ele vira um osso-raiz extra acima de `root`. A
  Unreal só descarta a raiz quando ela se chama `Armature`. **Solução:** renomear para `Armature` antes de exportar.

### Material da armadura sumiu (malha com `None`)
- Alterar `sk.materials[i].material_interface` muda uma cópia da struct; depois, apagar o `Material_0` anulou a
  referência. **Solução:** `set_editor_property` em cada struct, regravar a lista e só apagar depois de conferir.

### Camiseta e pele atravessando a armadura
- Não era culling (o material já é de dupla face). Roupa padrão e corpo do MetaHuman atravessavam a armadura.
  **Solução:** `bHideBodyUnderArmor`: com armadura, corpo e roupa escondidos (sem propagar), continuam animando.

### Pernas da armadura afastadas das pernas do MetaHuman
- No rig automático o osso da coxa não fica no centro da geometria da perna (o casaco engana as medidas).
  **Solução:** `vestir_metahuman.py` mede o centro dos vértices de cada osso da perna e desconta o desvio lateral.
  A altura do MetaHuman vem da junta da cabeça + 18 cm (o corpo montado não tem a cabeça).

### Git Bash troca caminhos `/Game/...`
- No Bash do Windows, argumentos `/Game/...` viram `C:/Program Files/Git/Game/...`. Rodar `ez_remote.py` com
  caminhos de asset pelo PowerShell (ou `MSYS_NO_PATHCONV=1`).

### Kael "todo torto" com o corpo inteiro do MetaHuman (correção do usuário)
- O pedido era trocar **só rosto e cabelo**; vestir a armadura do Meshy no corpo do MetaHuman deformou o personagem.
- **Solução:** modo `bMetaHumanHeadOnly` na ficha: corpo, casaco e animações originais; `HideBoneByName("head")` no
  corpo e o rosto do MetaHuman (com os grooms) preso ao osso da cabeça, alinhado pela pose de referência.
- Python: propriedade `bMetaHumanHeadOnly` vira `meta_human_head_only` (sem o "b").

### Colo do rosto do MetaHuman aparecendo no decote do casaco
- O rosto do MetaHuman traz pescoço e parte do peito; no corpo original isso aparecia no decote. Apagar vértices
  quebraria o rig facial (DNA). **Solução:** morph `EZ_esconder_colo` (vértices abaixo de `neck_01` recolhidos para o
  eixo do pescoço), gravado por `mh_colo.py` e ligado pelo herói. Remontar o MetaHuman apaga o morph.


## 2026-11-22 · sessão 11 (auditoria do Kael, mundo, menu)

### Personagens deslizando sem animação de andar (Kael e moradores)
- **Causa:** os blend spaces de locomoção são 2D (X = direção −180…180, Y = velocidade 0…600); o código passava a
  velocidade no X (virava "direção") e a velocidade ficava 0 → pose parada deslizando.
- **Solução:** `EZ_PosicaoLocomocao` no herói e no morador: X = direção relativa à frente, Y = velocidade; 1D continua X.

### Cabeça do MetaHuman solta nos golpes ("ataques quebram o personagem")
- **Causa:** a cabeça estava presa ao osso `head` do corpo original, que é escondido por `HideBoneByName`; o que se prende
  a um osso escondido não recebe a animação → no golpe pesado o corpo avançava e a cabeça ficava no ar.
- **Solução:** prender ao `neck_01` (`MetaHumanAttachBone`), alinhando pela pose de referência.

### Ensure ao abrir o editor (ConfigUtilities.cpp, linha 342)
- `Scalability.ini` só aceita CVars com ECVF_Scalability; `r.DynamicGlobalIlluminationMethod` e `r.ReflectionMethod`
  disparavam o ensure. Removidas (os níveis baixos desligam o Lumen por `r.Lumen.*.Allow`).

### PIE a 3 fps com o editor fora de foco
- CsvProfile: quadro 333 ms, game thread 22 ms, GPU 15 ms. O limite vem do editor sem foco (a preferência
  `bThrottleCPUWhenNotForeground` fica em `EditorSettings.ini`, não no arquivo por projeto, e mesmo desligada o PIE
  seguiu a 3 fps sem foco). Com 3 fps o motion blur/TSR geram rastros. Testar com a janela em foco.

### Exposição: faixa EV100 8–13 deixou a cena preta
- O sol do template Open World não usa unidades físicas; a faixa fixa escureceu tudo. Exposição automática livre + viés −0,4.

### EditorAssetLibrary "não acha nada" com o PIE aberto
- Com o PIE rodando, `load_asset`/`list_assets` devolvem vazio (também logo após o usuário dar Play). Parar o PIE antes
  de mexer em assets; para leitura, `unreal.load_object` com o caminho completo funciona.

### Landscape com duas camadas de edição (template Open World)
- A importação de altura escreve na camada 0 ("Base"); a camada 1 ("Flat Middle") é somada por cima. Zerar a camada 1
  (valor neutro 32768) — `Tools/Mundo/relevo_ue.py zerar`. Com World Partition, carregar os proxies antes de exportar.

## 2026-11-22 · sessão 12 (rosto do Kael pela imagem de referência)

### Editor caiu por falta de memória durante a montagem do MetaHuman
- **Sintoma:** `Ran out of memory allocating ... O arquivo de paginação é muito pequeno` em `HairStrandsCore`
  (compilação de groom), 112 GB de memória virtual usados, 19,5 GB físicos.
- **Causa:** várias montagens HIGH + exportações de geometria + compilação de grooms na mesma sessão do editor.
- **Solução:** reabrir o editor antes de cada nova montagem quando já houve 2–3 montagens na sessão. Um ensure anterior
  (`KnownSkinnedAsset == CurrentSkinnedAsset`, componente temporário do BP durante a montagem) não derruba o editor.

### Conform do MetaHuman por imagem não mexe no rosto
- `conform_to_target_meshes` com `HEAD_ONLY` + contornos 2D: o termo 2D vai para o solver do corpo e o rosto é refeito a
  partir dele; o erro ficou igual com peso 0,2 ou 5. Usar a escultura por landmarks dirigida pela imagem
  (`mh_referencia.py ajustar`). O conform só vale com malha 3D da cabeça da referência.

### `export_geometry` não mostra a escultura recente
- Exporta a malha do último rig montado. Medir a escultura pelos landmarks (`get_face_landmarks`) ou montar antes.

### Grooms nas fotos
- `SceneCapture` no editor não desenha grooms; no PIE desenha, mas só no quadro seguinte a um giro do personagem
  (girar e fotografar em chamadas separadas). `set_groom_asset` com o PIE rodando apaga o cabelo.

### Parâmetros de instância dos pelos (melanina) pelo Python
- `get_instance_parameters` vazio na coleção interna; só aparece na coleção de pré-visualização
  (`get_preview_collection`) e o valor gravado ali não persiste. A cor dos fios vai pelos materiais montados
  (`mh_cor_cabelo.py`); a do couro cabeludo fica "assada" na textura com a melanina padrão do item.

### Crash de GPU na montagem do MetaHuman (DXGI_ERROR_DEVICE_HUNG)
- O "bake" de texturas da montagem HIGH passou do limite de tempo do Windows (TDR) com o editor carregado
  (VRAM 9,7/10,1 GB); o editor ficou travado no relatório de crash.
- **Solução:** encerrar o processo travado, reabrir o editor, abrir um nível leve (`L_Estudio_Retrato`) e montar logo.

## 2026-11-22 · sessão 12 (mundo expandido ×4)

### Python da 5.8 não cria paisagem
- Só há `LandscapeImportHeightmap/WeightmapFromRenderTarget` numa paisagem existente. Criada por C++ editor
  (`UEZWorldLibrary::CreateLandscapeWithLayers`: `ALandscapeProxy::Import` + `ULandscapeSubsystem::ChangeGridSize`),
  com `UnrealEd` e `Landscape` como dependências só no editor (`EclipseZero.Build.cs`).

### Proxies de paisagem órfãos (World Partition)
- Apagar a paisagem com células descarregadas deixou 220 proxies sem dono no mapa.
- **Solução:** carregar todos os atores (`WorldPartitionBlueprintLibrary.load_actors`) antes de apagar;
  `Tools/Mundo/limpar_paisagens.py apagar` remove proxies cujo `get_landscape_actor()` não é a `Paisagem_8k`.

### Herói nascia dentro do terreno e caía (−1.882 m)
- O `PlayerStart` do template Open World ficou abaixo do terreno novo, e o `Inicio_8k` (espacial) não estava carregado
  quando o GameMode escolheu o início.
- **Solução:** apagar os inícios do template e marcar `Inicio_8k` e `Teste_Camera` como não espaciais
  (`is_spatially_loaded = False`).

### Platôs: estradas e regiões vizinhas mexendo no chão das cidades
- A estrada terminava no centro da região e reaplainava o platô; a transição de 350 m de uma região natural alta
  (Asterion, 206 m) levantava o miolo de Nexus.
- **Solução:** estradas param na borda dos platôs; regiões naturais são processadas antes das cidades.

### Sombras claras da neve lidas como água na arte
- **Solução:** água exige azul escuro (`v < 0.72`, `s > 0.30`) em `ler_mapa_artistico.py`.

### Spawn de ator no mundo do PIE pelo Python
- `GameplayStatics.begin_deferred_actor_spawn_from_class` não existe no Python; usar atores postos no nível pelo
  editor (não espaciais) e só movê-los no PIE.

### Editor caiu ao carregar uma animação gerada (Assertion SampleFrameTime.GetSubFrame)
- "Incompatible resampling frame rate for animation sequence A_Kael_light1, frame remainder of 0.5": animação a 60 fps
  com número ímpar de quadros; a compressão reamostra a 30 fps e cai em meio quadro.
- **Solução:** `golpes_kael.py` usa número PAR de quadros; apagar os assets defeituosos com o editor fechado e reimportar.

### Captura no editor não mostra animação
- Malha animada posta no mundo do editor fica na pose de referência na SceneCapture (o Python da 5.8 não expõe
  tick/refresh dos ossos). Conferir animação no PIE (`Tools/Testes/foto_golpe.py`, captura nos quadros seguintes ao
  golpe) ou pelos palitos (`Tools/Animacao/previa_golpe.py`).

### PowerShell: `$f` sobrescreve `$F`
- Variáveis do PowerShell não diferenciam maiúsculas: o laço `foreach ($f ...)` apagava o caminho do roteiro em `$F`
  (o remoto recebia "0" como código → SyntaxError). Usar nomes distintos.

### Teleporte no PIE caía pelo terreno (mundo de 8 km)
- Com o PIE fora de foco (~3 fps) as células do World Partition carregam depois do teleporte. `teleporte8k.py` deixa o
  herói em modo voo e `pousar` só o põe no chão quando o traço encontra o terreno; mesmo assim algumas regiões não
  carregaram a tempo — screenshots das regiões feitos pelo editor (tudo carregado).

### Fab bloqueado no navegador do app
- fab.com está bloqueado nas permissões de site do navegador embutido; assets do Fab entram pelo editor (Window → Fab).

### Importar FBX de animação pelo Python (5.8)
- Com o Interchange ligado, as opções clássicas (`FbxImportUI`, esqueleto) são ignoradas. `importar_paragon.py` desliga
  `Interchange.FeatureFlags.Import.FBX` só durante a importação. `IKRetargetBatchOperation.duplicate_and_retarget` na 5.8
  recebe: ..., sufixo, pasta de destino, usar pasta de origem, incluir referenciados, sobrescrever.

### A montagem do MetaHuman troca o nível aberto
- Depois de `mh_montar.py` o editor pode estar em outro mapa; reabrir o estúdio antes de usar o PIE do estúdio.

### Blend space criado pelo Python fica na pose de referência (braços abertos)
- `set_editor_property('sample_data', ...)` grava as amostras mas não recalcula a grade e a triangulação. No jogo, o
  herói fica em pose de referência parado e correndo. Solução: abrir o asset no editor
  (`AssetEditorSubsystem.open_editor_for_assets`), fechar e salvar. `ligar_paragon_kael.py` já faz isso.

### Testes no PIE com o editor em segundo plano
- ~3 quadros/s: golpes rápidos cabem num quadro e o encadeamento não reflete o jogo real → `Tools/Testes/fps_fundo.py livre`
  (nome da propriedade: `bThrottleCPUWhenNotForeground`; o nome Python convertido não é aceito) e `restaurar` no fim.
- Fotos pretas: (1) exportar o render target no mesmo quadro do `capture_scene` dentro de um callback de quadro →
  exportar no quadro seguinte; (2) o dia do mundo dura 10 min e à noite tudo fica preto → `Tools/Testes/hora.py 10 parar`.
- O relógio é `UEZWorldClockSubsystem`. O Python da 5.8 não tem `GetWorldSubsystem`: use
  `unreal.ObjectIterator(unreal.EZWorldClockSubsystem)` filtrando pelo mundo do PIE.
- `Unlocked` do combate é só leitura no Python: libere combos pela progressão (`restore_state` + `learn_skill`).
- Um callback de movimento (`teste_kael_mh.py mover`) continua ativo depois que o PIE para; ele volta a empurrar o herói
  no próximo PIE. Rode `teste_kael_mh.py parar`.

### Acerto pela lâmina errava com o PIE engasgando
- O traço por quadro (posição da lâmina no quadro anterior × atual, ligadas em linha reta) perdia o corte quando um
  quadro demorava 0,1–0,3 s: a lâmina "saltava" de trás para trás e o arco do corte ficava entre os quadros. Solução:
  o herói instala um amostrador que avalia a animação osso a osso (`UAnimSequence::GetBoneTransform`) e o combate varre
  a fase ativa a cada 1/120 s (`BuildBladeSweep`). Conferido: ponta amostrada = ponta real (0 cm).
- A guarda das capturas segura a espada para trás: o início do corte varria as costas e acertava quem estava atrás →
  só vale até `BladeMaxAngle` (100°) da direção do golpe.
- Corte horizontal na altura do peito passava acima do lobo (94 cm) → folga vertical `BladeVerticalReach` (80 cm).

### Python no PIE: limitações encontradas
- `GameplayStatics.begin_deferred_actor_spawn_from_class` não existe no Python da 5.8 e o EditorActorSubsystem cria no
  mundo do editor: para testes, reposicione um ator que já existe no PIE (`teste_lamina.py alvo`).
- `EditorAssetLibrary.load_asset` devolve None durante o PIE: use `unreal.load_object(None, '<caminho>.<nome>')`.
- `Health` do atributo é só leitura: use `set_max_values(vida, energia, True)`.
- `AnimSingleNodeInstance.get_current_time` não existe: `SkeletalMeshComponent.get_position()`.
- `Tools/Testes/abrir_mundo.py` aceita `L_Eclipse_Mundo_8k` como se fosse `L_Eclipse_Mundo` (mesmo prefixo).
- Pose de animação no editor sem montar a cadeia de ossos: `unreal.AnimPoseExtensions.get_anim_pose_at_frame` +
  `get_bone_pose(..., AnimPoseSpaces.WORLD)` (espaço do componente).

### Material criado pelo Python
- Máscara de componente no alfa da cor do vértice falha ("Not enough components ... 0101"): a saída padrão do
  VertexColor é RGB (3 componentes). Ligar a saída `A` do nó direto. O log diz "Failed to compile Material ... Default
  Material will be used" e o objeto aparece cinza quadriculado.
- `MaterialEditingLibrary.delete_all_material_expressions` não apagava os nós (o material acumulava nós soltos): o
  `Tools/VFX/material_rastro.py` apaga e recria o asset.
- Aditivo em cima de chão claro estoura para branco; para cor saturada use translúcido com opacidade.

### Crash do editor ao abrir o PIE com a HUD nova (2026-11-23)
- `TArray::Add(P[0])` com referência a um elemento do próprio array: se o Add realoca, a referência fica inválida
  (assert "Addr < GetData() || Addr >= GetData() + ArrayMax"). Copiar o elemento antes (`const auto First = P[0];`).
- Live Coding corrige o editor aberto, mas a DLL da próxima abertura é a da última compilação completa: depois de
  um Live Coding que conserta crash, faça a compilação completa antes de reabrir o editor.

### Fotografar a HUD
- `Shot showui` não grava nada quando a janela do editor está minimizada (o viewport não desenha) e o SceneCapture
  não mostra widgets. Solução: `UEZHUDWidget::RenderToTarget` (FWidgetRenderer sobre uma CÓPIA do widget; desenhar o
  próprio widget do viewport em outro renderizador o tiraria da tela) + composição com a cena (`foto_hud.py`).
- `FlushRenderingCommands` exige o módulo RenderCore; não é preciso (a exportação do alvo espera a GPU).

### Moradores duplicados e corpos trocados (auditoria 2026-11-23)
- Em `L_Eclipse_Mundo` há moradores da Aurora em dobro (`aurora:NOME` e `aur_nome`/`mes_nome`) e mulheres com malha
  masculina / homens com a camponesa. Detalhes em `Docs/sistemas/NPCS_FEMININOS.md`. Ainda não corrigido.

### Plugins pedidos por pacotes do Fab
- Pacotes de VFX do DrGame pedem Niagara (já ativo por padrão), Niagara Fluids (beta, ativado no .uproject; backup em
  `Saved/EclipseZero.uproject.bak_antes_niagarafluids`) e "Generate Mesh Distance Fields" (já ligado no DefaultEngine.ini).

### Crash: recarregar o mapa aberto pelo Python
- `EditorLoadingAndSavingUtils.reload_packages([mundo_aberto.get_outermost()], ...)` derruba o editor. Para testar
  algo num mapa de terceiros (ex.: demo do Free Spline VFX) sem salvar: não adicione atores no mundo do editor; se
  adicionar, feche o editor sem salvar (o pacote fica intacto) em vez de recarregar o mapa aberto.

### Megaplants (árvores realistas) sem folhas, só tronco e galhos (2026-11-27)
- As Megaplants do Procedural Vegetation Editor (amieiro-negro, aveleira, cipreste) usam **Nanite Foliage**: as folhas
  são voxelizadas (`nanite_settings.shape_preservation = VOXELIZE`). Na 5.8.4 isso depende de `r.Nanite.Foliage`
  (cvar somente leitura, **0 por padrão**, `NaniteResources.cpp`/`RenderUtils.cpp::NaniteVoxelsSupported`). Sem ele o
  tronco aparece e as folhas não. Um amieiro solto (SkeletalMeshActor) também ficava pelado: não era o espalhador.
- Solução: `r.Nanite.Foliage=1` em `[/Script/Engine.RendererSettings]` do `DefaultEngine.ini` (backup
  `Saved/DefaultEngine.ini.bak_antes_nanite_foliage`) e reiniciar o editor (as malhas Nanite são reconstruídas).
- Pista falsa: o material-mestre `MA_Foliage_Trees` (conteúdo do plugin, na instalação da engine) não tem
  "Used with Instanced Skinned Mesh". Ligar em memória não resolveu; **nunca salvar** esse material (é da engine).
  Os MI de casca do pacote receberam a flag sozinhos e foram salvos no projeto.

### Teleportar o herói no PIE do mundo 8 km: ele cai no oceano (2026-11-27)
- O traço para achar o chão roda antes de a célula do World Partition carregar (não acerta nada) e o herói cai.
  `Tools/Testes/ir_para.py`: segura o herói em modo voo até a célula chegar; `ir_para.py soltar` pousa no chão.

### `Shot showui` fotografou o viewport do editor, não o do jogo
- Com o PIE em outra aba/janela o `Shot` grava o viewport ativo (o ícone de eixos no canto denuncia). Para fotos do
  jogo: `Tools/Testes/foto_cena.py mirar ... / salvar ...` (SceneCapture2D `Teste_Camera`, exporta no quadro seguinte).

### Herói caindo do mapa (2026-11-27, pedido P-40)
- Causa: com World Partition o herói nascia/teleportava (save, porta, renascer) antes de a célula do chão carregar;
  sem chão a física cai, e o Kill Z do mapa é o padrão (−10 km): caía para sempre ou afundava no oceano.
- Solução: `UEZFallGuardComponent` (`Source/EclipseZero/WorldSystem/`) no herói. Ao nascer e depois de qualquer
  salto > 20 m num quadro, segura o herói (`DisableMovement`) até `UWorldPartitionSubsystem::IsStreamingCompleted`
  (raio 50 m, só as células em volta) e um traço achar o piso; então pousa. Caindo sem chão e área não carregada:
  segura no ar. Terreno acima e nada abaixo / nada embaixo / queda > 8 s / afundou > 25 m na água / segurando > 8 s
  sem chão: resgate para o último ponto seguro (gravado a cada 0,5 s andando em piso caminhável).
- Detalhe de compilação: `EWorldPartitionRuntimeCellState` está em `WorldPartition/WorldPartitionRuntimeCell.h`.
- Teste: `Tools/Testes/teste_queda.py` (nascer, teleporte longe a z=0, 30 m e 15 m sob o chão, oceano): todos ok.
  `MaxHoldSeconds` baixou de 20 para 8 s no código depois do teste (vale na próxima compilação completa).

### Megaplants não balançavam com o vento (2026-11-27)
- O plugin Dynamic Wind cria o subsistema sozinho, mas o `UInstancedSkinnedMeshComponent` só recebe o vento se
  `TransformProvider` apontar para um `UDynamicWindData`. Sem isso: calmaria e vento forte davam a mesma imagem e a
  amplitude misturada do subsistema ficava em −1.
- Solução: asset `/Game/EclipseZero/Mundo/Vegetacao/DA_VentoDinamico` + `AEZVegetationScatter::WindProvider`
  (aplicado ao criar e no `BeginPlay`). Vento do jogo: `UEZWindSubsystem` (`ez.Vento`). Detalhes e medições:
  `Docs/sistemas/DOCUMENTACAO_NANITE_FOLIAGE_DYNAMIC_WIND.md`.
- O header `DynamicWindSubsystem.h` inclui `DynamicWindLog.h` (pasta Internal do plugin): o projeto chama
  `UpdateWindParameters` por reflexão (`FindFunction` + `ProcessEvent`) e só inclui `DynamicWindParameters.h`.

### Ciprestes secos na neve
- `Tree_Japanese_Cypress_01_F` e `_G` não têm slot de folhagem (são secos no pacote). A receita da neve usa A–E e
  F/G com peso 0,2.

### Benchmark: CSV com cabeçalho no fim e jogo que não fecha
- O CsvProfiler regrava o cabeçalho no fim quando surgem colunas (as linhas têm tamanhos diferentes): ler o último
  cabeçalho (`Tools/Testes/resumir_bench.py`). `-csvExitOnCompletion` gravou os quadros mas o jogo não fechou: fechar
  o processo depois que o CSV tiver as N linhas. `t.MaxFPS 0, r.VSync 0` não tirou o limite de 60 fps.

### Espada nova com a ponta para o outro lado (Azure Nightblade, 2026-11-27)
- Os GLB do Meshy chegam com ±95 cm em Z, mas a espada antiga tem a ponta em −Z e a Nightblade em +Z (cabo de 70 cm).
  Medir o perfil de largura ao longo do eixo (`Saved/perfil_espadas.py`): a guarda é a fatia mais larga. Alinhar a guarda
  nova à antiga (giro 180° em Y + deslocamento) preserva a calibração de mão/costas.
- `janela_corte.py` presumia a ponta em −Z: agora usa a extremidade mais longe da mão. A base da lâmina do acerto era
  "25 % a partir do pomo" (caía dentro do cabo longo): agora é a empunhadura (posição da mão) + 12 % para a ponta.

### Cor dos efeitos do Spline VFX
- `_ColorHue` gira o matiz a partir da cor própria de cada efeito: no ParticleFollow 0 = vermelho e 0,5 = ciano; no
  Magic 0,15 = roxo, 0,3 = anil, **0,42 = azul**, 0,6 = verde. Parâmetros como tamanho/densidade só valem depois de
  `ReinitializeSystem`. O ParticleFollow quase não aparece de dia (partículas pequenas e esparsas): usar o Magic.

### Git Bash troca caminhos `/Game/...`
- Argumentos começando com `/` viram `C:/Program Files/Git/...`. Antes de chamar scripts com caminhos de asset:
  `export MSYS_NO_PATHCONV=1`.

### Horizonte pobre e fauna pesando na CPU (2026-11-27, P-41)
- O mundo de 8 km carrega tudo até 768 m (célula 252 m); além disso vale o HLOD, que estava feito com a vegetação
  antiga (64 atores). Refeito com o commandlet (`-run=WorldPartitionBuilderCommandlet -Builder=WorldPartitionHLODsBuilder`,
  5 min 39 s, 260 atores). As Megaplants (malha com esqueleto) não entram no HLOD de instâncias.
- O alcance de carga não aparece no Python: `UEZWorldLibrary::ConfigureStreaming` (reflexão em RuntimeHash →
  RuntimePartitions → MainLayer → LoadingRange); `Tools/Mundo/streaming.py [alcance_m]`. Subido para 1.536 m.
- Com 1,5 km a game thread dobrou (11,3 → 22,9 ms: TickActors, CharacterMovement, EndOfFrameUpdates): os 423 animais
  rodando IA e movimento longe do jogador. `AEZFaunaCharacter` ganhou nível de simulação por distância (completo até
  150 m; 5 Hz até 500 m; dormindo além). Resultado: 60 fps (GT 14,7 ms, GPU 10,6 ms) em 1440p na floresta.
- O commandlet terminou com código 1 por 4 atores órfãos da paisagem de exemplo do template (Failed import for
  Landscape); os HLODs foram construídos. Limpeza dos órfãos pendente.

### Metrópole subterrânea branca nas fotos (2026-11-27)
- Três causas somadas: (1) a `Teste_Camera` capturava cor HDR crua (`SCS_SCENE_COLOR_HDR`): no escuro com neon
  estoura; as ferramentas de foto agora usam `SCS_FINAL_COLOR_LDR`. (2) `AEZCityBlock` usava
  `SetCustomPrimitiveData*` (não é salvo): no PIE/jogo as caixas voltavam com a cor padrão (branca); agora grava
  `SetDefaultCustomPrimitiveData*` também (vale também para a Aurora). (3) A neblina de altura global cresce
  exponencialmente abaixo do mar e vira parede cinza a −250 m: `AEZAmbientZone` desliga a neblina enquanto a câmera
  está dentro da caverna (e `IsPlayerSheltered` serve ao clima).
- Teleporte para um ponto sem altura certa: a proteção de queda pousa no primeiro chão ABAIXO do ponto (a caverna, se
  o ponto estiver abaixo do terreno). Portas usam destinos com altura exata.

### Clima: céu "azul-noite" na chuva e na tempestade (2026-11-27)
- Causa: a Exponential Height Fog do mapa tem `FogInscatteringLuminance` = preto (a cor vem só da atmosfera). Com a
  densidade ×4..×18 do mau tempo, a neblina absorvia luz e escurecia tudo. Mexer no albedo da nuvem de tempestade e na
  luz não resolveu (testes `ajuste_chuva_a..c.png`).
- Solução: `UEZWeatherSubsystem::Apply` acinzenta a cor da neblina conforme a densidade (cinza-claro na neblina/neve,
  cinza-chumbo na tempestade, amarelo na poeira) e volta à cor original no tempo limpo (`clima3_HeavyRain.png`).
  Também corrigido: a cor amarela da poeira nunca voltava ao normal.
### Python: EditorAssetLibrary não funciona com o PIE rodando
- `load_asset` devolve None durante o PIE; o script do material falhou em `recompile_material`. Parar o PIE antes de
  editar assets.
### Fotos salvas em caminho relativo vão para a pasta da engine
- `foto_cena.py salvar Docs/...` gravou em `Engine/Binaries/Win64/Docs/...` (pasta de trabalho do editor). Usar caminho
  absoluto. As fotos foram movidas e a pasta apagada.
### Material do terreno: não rodar `material_terreno.py` de novo sem refazer grama e clima
- Ele apaga todos os nós (inclusive a saída de grama de `grama_terreno.py` e os nós de clima). Ordem para refazer:
  `material_terreno.py` → `grama_terreno.py` → `Tools/Clima/clima_terreno.py`.

### Metrópole escura: luz de 60 cd a 33 m (2026-11-27)
- `EZCityLight` usa candelas: 60 cd a 33 m dão ~0,05 lux no chão (preto). Teto agora 3.000 cd, postes 400–500 cd a
  8 m, e um PostProcessVolume só na caverna segura a exposição (0,6–2,5).
- Torres do original são largas: limitar a largura a 24 m encolhia a altura; limite subiu para 42 m.
### Testes na Metrópole
- `usar_porta.py` só acha a porta da superfície com o herói perto (World Partition): teleportar antes para (−2725, 1202).
- `foto_ponto.py` mede a altura a partir do primeiro chão de cima (a superfície), não serve dentro da caverna; usar
  `foto_cena.py`.

### Benchmark: CSV fora do projeto e Git Bash (2026-11-28)
- O jogo `-game` grava o CSV em `%LOCALAPPDATA%/UnrealEngine/5.8/Saved/Profiling/CSV`, não no `Saved` do projeto.
- No Git Bash, `/Game/...` vira `C:/Program Files/Git/Game/...` (o jogo abre uma janela "mapa não encontrado"):
  `export MSYS_NO_PATHCONV=1` no script.
- Com um jogo `-game` aberto, o `ez_remote.py` pode conectar no JOGO em vez do editor (conexão cai quando o jogo
  fecha): não usar o editor por Python durante o benchmark.
- Matar só o processo do jogo pelo PID (`/proc/<pid>/winpid`), nunca filtrar por nome/título (fecharia o editor).
### Peças do Meshy (2026-11-28)
- 3 vértices por triângulo: soldar (remove_doubles) antes do Decimate, senão a peça vira pontos soltos.
- Luva do Meshy vem com os dedos para −Z; shrinkwrap depois de remover a mão do corpo puxa os dedos da luva para o
  antebraço (faixas esticadas). Ver `Docs/sistemas/ARMADURA_KAEL.md`.

### Foto de pose de animação no editor (2026-11-28)
- No mundo do editor (PIE parado) a pose só é avaliada com `set_update_animation_in_editor(True)` +
  `override_animation_data`, e numa chamada seguinte (depois de um quadro). O componente só avalia a 1ª animação:
  recriar o ator a cada pose. No PIE, o Python 5.8 não expõe spawn de jogo nem `add_component_by_class`.
- Caminhos relativos em scripts do editor resolvem na pasta da engine (`Engine/Binaries/Win64`): usar a raiz do projeto.
- O `kael_rig` olha para +Y (contra o sol no início): o ator da foto é girado 180°.

### Guardar a espada (2026-11-28)
- Regravar trilhas numa animação existente depois de uma execução que quebrou no meio deixou 260 quadros em 1,4 s:
  as 42 poses foram para os primeiros 0,2 s. Medir sempre pelo TEMPO (`get_anim_pose_at_time`), não pelo índice;
  gerar a partir de cópia limpa (`A_Kael_guardar_espada_v2`).
- `ligar_idles_kael.py guardar=/Game/...` no Git Bash: `MSYS_NO_PATHCONV=1`, senão o caminho vira
  `C:/Program Files/Git/Game/...` e o espaço parte o argumento.
- Filmar o gesto (1,4 s) com consultas de ~1 s: pôr `slomo 0.25` logo depois do golpe e `0.04` ao detectar.
- Padrão de nome de animação em grep: incluir dígitos (`[A-Za-z0-9_]`), senão `_v2` não casa.

### "Kael clássico" aparecendo no jogo (2026-11-28)
- Causa: o boneco de teste `EZ_Pose` (SkeletalMeshActor com o corpo do Kael, sem o rosto MetaHuman, com a espada
  `EZ_Pose_Arma`) criado no MUNDO DO EDITOR por `Tools/Testes/foto_pose_editor.py`, no ponto de início de Carmesin.
  O PIE copia o mundo do editor: o usuário viu um segundo Kael com a cabeça original ao lado do herói. O objeto azul
  era a malha da `Teste_Camera` (SceneCapture2D), deixada a 1 m do início.
- Solução: atores de teste apagados; `Teste_Camera` com malha escondida no jogo e estacionada 50 m abaixo do início
  (salvo); `foto_pose_editor.py limpar` agora apaga o boneco e estaciona a câmera — rodar SEMPRE no fim. Conferido
  pela tela do PIE (`HighResShot 1` → `Saved/Screenshots/WindowsEditor/`): só o herói com o rosto MetaHuman.

## 2026-11-28 · noite (sacar/guardar v5, cabelo com vento)
### Editor abre parado no diálogo "Restaurar Pacotes"
- Causa: matar o UnrealEditor (para compilar) deixa `Saved/Autosaves/PackageRestoreData.json`; na abertura seguinte
  o editor oferece restaurar os autosaves (aqui, `EZ_Pose`/`EZ_Pose_Arma`, o boneco de teste que NÃO deve voltar).
- Solução sem clique e reversível: fechar o editor parado no diálogo e MOVER (não apagar) o json para
  `Saved/bak_autosave/PackageRestoreData.json.<data>`; os autosaves ficam onde estão, sem efeito. Reabrir o editor.
- Prevenção: salvar tudo (`Saved/salvar_sujos.py`) e conferir `Saved/sujos.py` vazio antes de matar o editor.

### Teste de golpe pulava o sacar
- Causa: `Tools/Testes/estado_idle.py golpe` chama o `UEZCombatComponent` direto; o sacar fica em
  `AEZHeroCharacter::Input_LightAttack` (caminho da tecla).
- Solução: `Tools/Testes/apertar.py <Acao>` injeta a ação no Enhanced Input (`inject_input_vector_for_action`), o mesmo
  caminho do teclado. Detalhes do Python: `unreal.SubsystemBlueprintLibrary` NÃO existe no editor — o subsistema
  `EnhancedInputLocalPlayerSubsystem` sai do `ObjectIterator` (o do LocalPlayer do controlador); as ações do
  `UEZInputSet` são Transient e sem specifier (não legíveis pelo Python) — achar por nome `IA_*` no caminho do mundo PIE.

### Foto do cabelo: diferença de pixels não serve como prova de movimento
- A câmera re-mira a cada foto (a cabeça mexe no idle) e o fundo muda: a diferença média deu maior no tempo limpo.
  Usar a comparação visual do contorno do cabelo (recorte ampliado) e a velocidade do ar lida do componente.

## 2026-11-28 · clima mudando o mundo
### Manchas brancas de "neve" no chão com tempo limpo
- Causa: na máscara da neve (`clima_terreno.py`, copiada para `clima_cidade.py`) o termo de ruído `(H − 0,5) × 0,6`
  somava até ~30 % de neve mesmo com `SnowAmount = 0`.
- Solução: multiplicar a máscara por `saturate(Snow × 4)`; reaplicado no M_Terreno_8k, M_EZCor, M_Terreno_Floresta e
  M_GLTF_EZ. A vegetação não tinha o termo.

### Raio Niagara (SplineVFX) não serve para o céu
- Em escala de km, com `_Width` grande, as faíscas laterais do `NS_Spline_ElectricLightning` viram riscos gigantes
  atravessando o céu (`AddDetail=0` não tira; `Jitter` alto some com o canal). Editar o efeito do pacote não é
  permitido. Solução: `AEZLightningBolt` em C++ (cilindros com material unlit, pulsos, galhos).

### Python no PIE
- `EditorAssetLibrary.load_blueprint_class` devolve None com o PIE rodando: usar `unreal.load_class(None, '<caminho>_C')`.
- O Python não cria atores no mundo do PIE (`GameplayStatics.begin_deferred_actor_spawn_from_class` não existe):
  `summon <classe>` (cheat do PIE) e depois mover; ou expor uma função C++ (ex.: `TriggerLightning`).
- `MaterialExpressionPreSkinnedLocalPosition` não existe no Python: o nó é `MaterialExpressionPreSkinnedPosition`.
- ffmpeg (Windows) com `MSYS_NO_PATHCONV=1` não acha `/c/...`: passar `C:/...`.

### Fechar o editor sem o diálogo "Restaurar Pacotes"
- `unreal.SystemLibrary.quit_editor()` pelo ez_remote (com `Saved/sujos.py` vazio) fecha em ~10 s e deixa o
  `PackageRestoreData.json` com `RestoreEnabled: false` (sem diálogo na volta). Preferir a matar o processo.

## 2026-11-28 · auditoria dos NPCs MetaHuman (sem editor)
### Ler NPCs da Unreal sem abrir o editor
- Os pacotes de ator do World Partition (`Content/__ExternalActors__/…/<mapa>/**/*.uasset`) guardam o `NpcId` (FName)
  e o caminho da malha como texto. Nomes ASCII aparecem em 1 byte; **nomes com acento (ÍTALO, INÊS…) ficam em
  UTF-16LE**: ler os dois (`Tools/Mundo/auditar_npcs_metahuman.py`). Sem o UTF-16, 10 dos 86 atores ficavam sem id.
- `python -I` ignora `PYTHONIOENCODING`: a saída sai em cp1252 e quebra pipes que esperam UTF-8. Ler o JSON gerado.

### Tutorial da Epic sobre NPCs MetaHuman não abre
- dev.epicgames.com/…/LZ5o só renderiza com JavaScript (a busca traz só o título) e o navegador interno bloqueou o
  site por permissão. Situação: aguardando o usuário liberar o site ou colar o texto; o plano usa só o que está
  instalado na 5.8.4.

## 2026-11-28 · pavimentação (demo de pisos)
### Bake "selecionado para ativo" lento demais no Blender
- >17 min com ~600 objetos (um BVH por objeto). Solução: juntar as peças numa malha única; cor e ruído por peça vão em
  atributos de vértice (`tom`, `loc`) para as cópias da borda ficarem iguais. Agora ~1 min por textura 2K.
### Material: textura padrão sRGB num amostrador linear
- `Sampler type is Linear Color, should be Color for WhiteSquareTexture`: o padrão do parâmetro ARH precisa ser uma
  textura linear de verdade (usei a do paralelepípedo, TC_Masks).
### Python não liga a saída Displacement
- O enum `unreal.MaterialProperty` (5.8.4) não tem `MP_DISPLACEMENT`. Solução: `use_material_attributes` +
  `MaterialExpressionMakeMaterialAttributes` (tem a entrada Displacement) ligado a `MP_MATERIAL_ATTRIBUTES`.
### `delete_all_material_expressions` não apaga tudo
- Recriar o grafo duplicava nós e parâmetros (39 → 46). Apagar um a um com `delete_material_expression`.
### "Camuflagem" nos pisos molhados
- O ruído macro usava `T_Terreno_Alturas` (relevo da ilha inteira): em 15 m vira manchas duras. Value noise em HLSL.
### Interchange põe o glTF em subpasta
- A malha importada vai para `<pasta>/<nome>/StaticMeshes/<nome>`: procurar recursivamente.

### Piso com relevo em cima de caixa visível: juntas somem
- O deslocamento desce abaixo do plano; com a caixa de chão visível, as juntas ficavam dentro dela (cor chapada da
  caixa). Solução: `FEZCityBox::bCollisionOnly` (caixa só colisão) e o piso com relevo no lugar da face de cima.
### Medir custo logo depois do teleporte
- Picos de 400 ms (p95) com o World Partition carregando células: esperar ~20 s antes de medir.

### `unreal.Color` posicional é (B, G, R, A)
- `unreal.Color(40, 220, 255, 255)` virou r=255, g=220, b=40 (amarelo, não ciano): as luzes de neon da demo saíram
  laranja. Sempre usar argumentos com nome: `unreal.Color(r=40, g=220, b=255, a=255)`.
### Heredoc do bash com código Python grande
- `python - <<'EOF'` com muitas aspas/triplas aspas deu "unexpected EOF": gravar o patch num arquivo e rodar.

## 2026-11-29 · peças modulares (P4)
### Escada com Nanite colidia como um bloco
- **Sintoma:** o herói ficava a 50 cm (topo) no meio da escada. Com Nanite, a colisão complexa sai da malha de reserva
  simplificada.
- **Solução:** escadas sem Nanite (`importar_pecas.py`), com colisão complexa como simples. Depois disso, último degrau e
  plataforma a 50,2 cm.
- Nos degraus do meio, a cápsula (raio ~35 cm) se apoia no bico do degrau seguinte. Isso é normal.

### PIE parado com tempo 0 e "max tick rate 3"
- **Causa:** a janela do editor estava minimizada (`IsIconic`). Um editor minimizado não avança o PIE, nem com
  `fps_fundo.py livre`.
- **Solução:** fechar com `quit_editor` e reabrir (a janela volta restaurada), ou pedir ao usuário para restaurar.

### Demo de peças sobre o mar
- **Sintoma:** as frestas entre as peças mostravam água e a rua não tinha chão.
- **Causa:** os trechos estavam fora do `Demo_Chao` (x −12..84 m, y −29..19 m).
- **Solução:** trechos movidos para y = +13 e −22 m, com caixa de colisão escondida sob a rua (topo 0).

### Canaleta sob um piso contínuo
- **Causa:** o piso da Metrópole é uma grade única. Não dá para furar e afundar a canaleta.
- **Solução:** canaleta 1,2 cm acima do asfalto e uma caixa escura fina (0,25–0,5 cm) sob a grade de aço. Vista de
  cima, parece vazada.

### Concreto das peças quase branco na caverna
- **Causa:** a exposição fixa da Metrópole (+0,6) estourava o concreto claro.
- **Solução:** MIs filhas só para a Metrópole, com `BaseColorFactor` 0,42 (parâmetro vetorial do M_GLTF). Aplicadas
  por `AEZPieceInstancer.Materials`, que esvazia os overrides e aplica por slot no `Rebuild`.

### Mapa de 8 km: 41% das peças da borda puladas
- **Causa:** naquele mapa as torres do horizonte avançam até 8 m além da borda das zonas. Os traços de cima as acham
  e a peça não entra.
- Resultado correto; o mapa do jogo pula só 16 de 2014.

### Scripts no ez_remote
- Não usar `raise SystemExit` em script rodado pelo ez_remote: envolver o corpo numa função.
- Patch em Python com `str.replace` numa linha indentada pode casar só um trecho dela e deixar a linha nova com menos
  recuo. Conferir com `ast.parse` antes de rodar.
- Para achar o lado da cantoneira, usar a seção de malha com o maior |Y médio|. A seção 0 é o concreto, que é
  simétrico.

## 2026-11-29 · mundo: estruturas flutuando
### Objetos com Z = altura da própria malha (até 12 m no ar)
- **Sintoma:** prédios de Carmesin, árvores de Velmora e da Aurora suspensos. 200 objetos com a mesma assinatura: o Z
  do ator é igual à altura da malha.
- **Causa:** as malhas têm pivô na base. O script de montagem somou a altura (caixa de limite desatualizada, lida antes
  de a malha entrar) ao chão, que valia 0. Depois o relevo mudou.
- **Solução:** `Tools/Mundo/corrigir_apoio.py`, objeto por objeto, pelo terreno sob a pegada (pequenos no centro,
  grandes no ponto mais baixo), com backup. 345 corrigidos. Abaixar tudo no Z não serve: enterraria casas.
- `PrimitiveComponent.line_trace_component` na 5.8 devolve `(local, normal, osso, HitResult)` **sem o bool**. Ler
  `out[0]` como o ponto e `out[3].to_tuple()[0]` como o acerto. Ler o índice errado dava "terreno = 1 cm" em tudo.
- Traços contra "o primeiro que bloquear" batem nos **HLOD0_Instancing** (proxies de longe, com colisão no editor):
  ignorar os HLOD nos traços de apoio.
- Depois de mover atores, os HLOD ficam velhos e continuam mostrando as silhuetas antigas de longe: reconstruir.
- `EditorAssetLibrary.duplicate_asset` cria a cópia só na memória: sem `save_loaded_asset`, ela some ao fechar o editor
  (aconteceu com o backup do `M_Terreno_Floresta`; a grama é reversível pelos nós marcados `EZ_Grama`).
- Commandlets pelo Git Bash: exportar `MSYS_NO_PATHCONV=1` (senão `/Game/...` vira caminho do Windows) e pôr o mapa
  DEPOIS de `-run=WorldPartitionBuilderCommandlet`.
- Landscape Grass: depois de pôr o `LandscapeGrassOutput` no material por Python, o PIE dizia "No grass data". Os
  componentes releem os tipos de grama ao carregar o mapa.

## 2026-11-29 · textura do terreno
### Landscape com o xadrez do material padrão depois de trocar o material
- Duas causas de falha de compilação (log: `Failed to compile Material ... Default Material will be used`):
  1. **Textura virtual** (as superfícies Megascans do Scene_QuarrySlate) ligada num nó Custom: "Bad type
     TextureVirtual". Usar textura comum.
  2. **Ray tracing ligado:** `T.Sample(TSampler, uv)` num nó Custom não compila nos shaders de raio ("Opcode Sample
     not valid in shader model lib_6_6(closesthit)"). Usar `Texture2DSample(T, TSampler, uv)` (ou `SampleLevel`).
- Esperar os shaders não resolve: conferir o log depois de aplicar (a partir da linha do script).
- Encostas lilás no terreno: textura marrom pouco saturada sob o céu azul (Lumen) vira lilás de longe. Pedra cinza
  neutra resolveu.
- Flores do Landscape Grass são caras: 100 touceiras/10 m² até 45 m custaram +4 ms de GPU no PIE. Com 64 até 32 m, o
  custo voltou ao anterior.

## 2026-11-29 · poderes do Kael
### Energia não muda pelo Python
`set_editor_property('energy')` falha (propriedade só leitura). Usar `add_energy` / `spend_energy` do
`EZAttributeComponent` (`teste_poderes.py energia <v>`).

### `line_trace_single` devolve None quando não acerta
`.to_tuple()` direto quebra o script; testar `hit.to_tuple() if hit else None`.

### Onda crescente aparecia de lado ("(" deslocado)
No `/Engine/BasicShapes/Plane` o U corre ao longo do X local; com o plano de pé (pitch 90) o X vira a altura. O shader
usava U como largura. Solução: `float2 p = float2(UV.y, 1.0 - UV.x)` no `M_EZ_OndaArcana` (serve para o plano de pé e
o deitado).

### Cena inteira rosa / bolhas de 3 m na frente da câmera
Luzes fortes demais (onda 60 cd, impacto 90 cd, choque 160 cd com raio Radius×3+300 = 24 m) e a esfera de impacto com
raio 120 (elipsoide de 3,5 m). Solução: onda 8 cd/4 m, faísca de impacto sem luz e raio 35, choque 30 cd, raio da luz
≤ Radius×1,5+200; explosão 120 e avanço 110; brilho da esfera 1,8.

### Onda da Lâmina morria ao subir morro
O traço contra o chão contava terreno como parede. Agora a onda segue o relevo a 1 m e só pára em superfície com
normal Z < 0,6.

### Picos de 65–130 ms de GPU ao usar Lâmina/Explosão
Componentes criados em C++ com `UStaticMeshComponent` ficam com mobilidade Static por padrão; as ondas e os efeitos
mudam posição/escala a cada quadro e isso invalidava o cache das sombras virtuais (~1.200 chamadas de sombra).
Solução: `SetMobility(Movable)` em raiz, malhas e luz de `EZArcaneWave`, `EZArcaneFx` e `EZLightColumn` (portais).
Resto: ~1 em 3 disparos ainda redesenha o cache (36–54 ms num quadro). Testes que descartaram outras causas
(`Tools/Testes/custo_poderes.py`): anel SplineVFX do herói, som, nome do golpe, luzes e planos animados por Python.

### Foto com `Shot` pedida num tique do Slate saía do viewport do editor
Usar câmera lenta (`slomo`) e tirar a foto numa chamada separada, repetindo até a imagem ter a largura da janela do
jogo: `Tools/Testes/foto_poder.sh`.

### Esc pelo inspetor do Slate encerra o PIE
Para fechar a gaveta de conteúdo que abriu sozinha depois da importação: `Ctrl+SpaceBar`
(SlateInspectorToolset.PressKey), não Esc.

### Câmera atravessa troncos e moitas
O braço da câmera não colide com algumas árvores e folhagens (fotos de dentro da moita). Anotado para o sistema de
câmera; nas fotos o `alvo` agora exige linha livre até a posição da câmera.

### Memória de vídeo estourada no editor
"Video memory has been exhausted (300–980 MB over budget)" no PIE com o mundo carregado. As medidas de GPU no editor
oscilam muito (base 20 → 37 ms na mesma sessão). Medir desempenho no jogo empacotado.

## 2026-11-29 · refinamento AAA dos poderes
### Partículas como quadrados escuros (material padrão)
`Cor.a` no nó Custom: o pino padrão da Particle Color é RGB (float3) → "vector swizzle 'a' is out of bounds", o
material não compila e o Niagara usa o material padrão. Solução: ligar a saída **A** num pino separado (`Alfa`).
Conferir o log: `Failed to compile Material ... Default Material will be used in game`.

### Niagara pelo MCP (NiagaraToolset_System)
- Nomes de script são os do `ENiagaraScriptUsage`: `EmitterUpdateScript`, `ParticleSpawnScript`,
  `ParticleUpdateScript` (não "ParticleSpawn").
- Entradas escondidas por chave não aceitam valor: o laço do emissor só aparece com `Life Cycle Mode` = Self;
  `AdjustHue` some quando `Color Mode` = Direct Set.
- O modelo `UpwardMeshBurst` sorteia cores (cristais coloridos): `Color Mode` = Direct Set + `Color` ligado a `User.Cor`.
- As fitas do `RadialBurst` têm cor própria (fios brancos): ligar `Color` de `Ribbon_Trail_Leader` e
  `RibbonTrailFollower` a `User.Cor`.
- Usar o `ProgrammaticToolset.execute_tool_script` para agrupar chamadas: as leituras do Niagara devolvem dezenas de
  milhares de caracteres.
- `save_loaded_asset` de sistema Niagara durante o PIE devolve False: salvar com o PIE parado.

### Animação de conjuração cortada pelo movimento
O herói corta a animação avulsa quando anda a mais de 150 cm/s; durante preparação/carga `bPowerCasting` impede o corte
e a velocidade cai para a fração do poder (`CastMoveScale`).

### Explosão Arcana cara no editor (aberto)
Ver `Docs/sistemas/DOCUMENTACAO_REFINAMENTO_VISUAL_AAA.md` §3.5.

### MetaHuman: caminho relativo em script remoto vai para a pasta da engine (2026-12-04)
`mh_miniaturas.py` com pasta relativa gravou em `Engine/Binaries/Win64/Saved/...` (diretório de trabalho do editor).
Solução: passar caminho absoluto (`$(pwd -W)/...`). Arquivos movidos para `Saved/ArmorPipeline/miniaturas`.

### MetaHuman: setters de material "retornam False" mas gravam (2026-12-04)
`MaterialEditingLibrary.set_material_instance_*_parameter_value` devolveu False nos MI_WI_* dos grooms; o valor foi
gravado (conferido com `get_material_instance_*_parameter_value`). Conferir lendo de volta, não pelo retorno.

### Cor azul nos pelos do MetaHuman (2026-12-04)
Melanina só dá preto/castanho/loiro. Para azul-marinho: vetor `hairDye` (multiplica a fibra) + melanina baixa (0,1).
`Tools/MetaHuman/mh_tingir_pelos.py`. A montagem recria os materiais: rodar de novo depois de montar.

### Turntables vazios no Blender (2026-12-04)
A câmera ficava do lado oposto olhando para fora (`centro - d*r` com rotação para `-d`). Corrigido para `centro + d*r`.

### MetaHuman: mudar o corpo não muda a montagem sem refazer o auto-rig (2026-12-04)
`set_body_shape`/medidas gravam no asset, mas `build_meta_human` reaproveita o rig salvo (DNA do auto-rig antigo):
ossos e malha saíram idênticos em 3 remontagens. Solução: `mh_preparar.py <asset> rig texturas` (auto-rig na nuvem da
Epic) depois de mudar o corpo, e só então `mh_montar.py`. Medidas pelo Python precisam de `commit_body_state` +
`reset_neck_to_body` (`Tools/MetaHuman/mh_medidas_corpo.py`); `end_edit` do toolset não fecha a edição: chamar
`remove_object_to_edit`, senão a montagem responde "asset já aberto para edição".

### MetaHuman: corpo montado sem tronco (2026-12-04)
O pipeline OPTIMIZED apaga a pele coberta pela roupa padrão (`WI_DefaultGarment`): o corpo exportado só tinha braços e
pernas. Armadura vestida nele pegava pesos dos braços. Solução: `mh_guarda_roupa.py <asset> Outfits=-` e remontar.

### Editor caiu exportando FBX com o PIE rodando (2026-12-04)
Com o PIE ativo, `load_asset` devolveu None e `Exporter.run_asset_export_task(None)` derrubou o editor (assert em
UnrealExporter.cpp:119). `mh_exportar_corpo.py` agora sai se o asset não carregar. Parar o PIE antes de exportar/importar.

### Blender: corpo do FBX da Unreal em cm (escala 0,01) (2026-12-04)
(1) `BVHTree.find_nearest(co, distância)` em coordenadas locais do corpo: o limite precisa ser dividido pela escala
(6 cm viravam 0,6 mm). (2) Ao prender a peça na armadura importada (escala 0,01 + giro), guardar e reaplicar
`matrix_world`, senão a peça encolhe e gira. Ambos corrigidos em `Tools/ArmorPipeline/vestir_exportar.py`.

### Editor caiu por falta de memória de vídeo (2026-12-04, 21h42 UTC)
D3D12 `E_OUTOFMEMORY` em `CreateHeap` durante uma reimportação, depois de várias montagens de MetaHuman, ~6 M triângulos
Nanite com esqueleto, texturas 4K e muitos PIEs na mesma sessão do editor. Reabrir o editor libera a VRAM; em sessões
longas de importação pesada, reabrir o editor entre etapas grandes.

### Encaixe de peças de membro (2026-12-04)
O eixo longo da luva do Meshy vem inclinado no GLB (girar em volta de Z deitava a peça): usar PCA. As caudas dos ossos
no FBX da Unreal não apontam ao longo do osso: direção pela junta seguinte (`direcao_osso`). A mão do MetaHuman em pose A
fica dobrada: encaixar numa pose de vestir (mão/dedos retos) e voltar com `desfazer_skin` (`Tools/ArmorPipeline/encaixe_comum.py`).

### Tecido (Chaos Cloth) por script: a ligação sumia (2026-12-05)
`UClothingAssetCommon::BindToSkeletalMesh` + `PostEditChange` → `is_section_using_cloth` falso: a reconstrução refaz a seção.
Solução: `FSkeletalMeshClothingSystemUtilities::AssignClothingToSection` (módulo SkeletalMeshEditor), que também grava os
dados de usuário da seção original. As propriedades do `UChaosClothConfig` não aparecem no Python (vê `ClothConfigBase`):
preset aplicado em C++ (`UEZClothLibrary::ApplyClothPreset`). Detalhes: DOCUMENTACAO_FISICA_DAS_ROUPAS_CHAOS_CLOTH.md.

### Componentes de instância criados pelo SubobjectDataSubsystem não aceitam nome (2026-12-05)
`rename_subobject` falha em componentes de instância (ficam `SkeletalMesh3`...) e eles não têm nome de variável: a limpeza
de `ue_armadura_estudio.py` passou a remover qualquer malha com esqueleto além de Body/Face (antes sobravam duplicatas em pose A).

### Bota do Meshy apertada no pé do corpo musculoso (2026-12-05)
O pé escapava pela lateral (pele visível). Espelhar a bota piorou. Solução: `alargar_pe` em `encaixe_comum.py` (só a parte
abaixo do tornozelo: largura ×1,32, comprimento ×1,07, suave até o cano) + folga de colisão 8 mm.

### Teste de tecido em movimento no estúdio (2026-12-05)
(1) Luzes estacionárias não se movem no PIE → as do `L_Estudio_Retrato` viraram móveis. (2) A luz movida só vale no quadro
seguinte → câmera e luzes acompanham o personagem em todo quadro. (3) PIE com o editor em segundo plano roda a ~8 quadros/s
(opção "usar menos CPU em segundo plano", não acessível pelo Python; `EditorPerformanceSettings` não existe no `unreal`).
(4) Grooms no SceneCapture aparecem atrasados com o personagem andando (posição do quadro anterior) — artefato da captura.

### Kael v2 caído no chão ao aplicar a ficha (2026-12-05)
A ficha v2 (cópia da _MH) herdou animações do `kael_rig` (`StowedLocomotionBlendSpace`, sacar/guardar, idles); tocadas no corpo
MetaHuman desmontaram a pose. Solução: `Tools/ArmorPipeline/ue_ficha_v2_anims.py` (troca por *_MH ou limpa) +
`AEZHeroCharacter::IsAnimCompatible` (ignora animação de outro esqueleto em toda chamada de PlayAnimation).

### PIE parado com o editor minimizado: fotos na pose A (2026-12-05)
Com a janela do editor **minimizada**, o mundo do PIE não avança (`get_real_time_seconds` = 0, idade do pawn = 0): a
animação aplicada por Python (`set_animation`/`set_position`) nunca é avaliada e as fotos do SceneCapture saem na pose de
referência. Diagnóstico: `Tools/Testes/pie.py estado` agora imprime `PIE_TEMPO` (se não sobe entre chamadas, o mundo está
parado). Solução: restaurar a janela sem roubar o foco (`ShowWindow(hwnd, 4)` = SW_SHOWNOACTIVATE, PowerShell + user32).

### Peças da armadura cortadas ao meio nos closes (limites presos na pose de referência) (2026-12-05)
Com a câmera perto e o corpo animado, metade das peças sumia (peito/braço/coxa aparecendo pela armadura); de longe, inteiras.
Causa: as peças seguem o corpo por leader pose e **não têm physics asset**; `USkinnedMeshComponent::CalcMeshBound` calcula os
limites com os ossos da própria peça, que não são atualizados (ela só copia a pose do líder) → limites presos na pose de
referência e o Nanite descartava o que saía deles. Não tem relação com os pesos rígidos (camisa e calça, não repesadas,
também sumiam). Solução: `bUseBoundsFromLeaderPoseComponent = true` + `BoundsScale 1,15` nas peças sem tecido simulado
(o manto mantém os próprios limites) em `AEZHeroCharacter::SetupArmorPieces`, no `ArmorVisual` e em
`UEZAppearanceComponent::SetPiece`; no estúdio, `mh_foto_avulso.py animar` e `ue_armadura_estudio.py seguir/vestir`.
Aplicado por Live Coding: **fazer a compilação completa antes de reabrir o editor**. Evidência:
`Docs/Evidencias/Kael_Rig_Auditoria/pesos_rigidos_closes.png` e `jogo_limites_folha.png`.

### Estúdio: peças paradas na pose de referência depois de recarregar o nível (2026-12-05)
Ao abrir o `L_Estudio_Retrato` do disco, as peças `EZ_Arm_*` do `Estudio_Avulso` entram no PIE sem líder (`leader_pose = None`):
o corpo anima e sai de dentro da armadura parada. Rodar `Tools/ArmorPipeline/ue_armadura_estudio.py seguir` **a cada PIE novo**
antes das fotos (liga o leader pose e os limites do corpo).

### Interchange "Textura has zero width" nas texturas da espada/coldre (2026-12-05)
Os `T_*_cor.png` e `T_*_orm.png` extraídos dos GLB eram **WebP com extensão .png**; o Interchange lê pela extensão e
falha. Solução: `Tools/SwordHolster/converter_texturas.py` (converte para PNG real sem perdas, pixels conferidos; o
original fica como `.webp`). Conferir sempre a assinatura do arquivo (`RIFF....WEBP`) antes de importar.

### Sockets por Python: propriedades só leitura (2026-12-05)
`SkeletalMeshSocket.socket_name`/`bone_name`/transformação são só leitura no Python: criar com
`unreal.SkeletalMeshSocket(malha)` + `malha.add_socket(s, False)` + `malha.rename_socket(antigo, novo)` e posicionar com
`s.set_socket_parent(malha, osso)` (o argumento da malha é obrigatório) e `s.set_socket_local_transform(T)`. Na
`StaticMesh` a lista `sockets` é protegida: `find_socket`/`remove_socket`/`add_socket(StaticMeshSocket)`. O
`get_reference_pose` do esqueleto dá as proporções genéricas do MetaHuman; para a pose da malha usar
`unreal.SkeletonModifier().set_skeletal_mesh(m)` + `get_bone_transform(osso, True)`. Ver `Tools/SwordHolster/ue_sockets_corpo.py`.

### "Video memory has been exhausted" na cidade e no campo (2026-12-05, etapa 2)
Aviso do D3D12 **só na tela** (não vai para o log): o total residente passou do orçamento (10.767 MB de 10.076 MB).
Causa principal: **multidões sem LOD**. 64 NPCs com malhas do Meshy de 135 mil a 647 mil vértices (~25 milhões no
total) e 252 lobos, todos com 1 LOD; o GPU Skin Cache guarda 2 cópias por instância (2,3 GB) e
`r.SkinCache.SceneMemoryLimitInMB=0` não limita. As texturas não eram a causa: streaming pedia 403 MB de um pool de
1.000 MB. Aplicado: LODs extras (LOD1-3) gerados da LOD0, que não muda, nas 8 malhas de multidão
(`Tools/VRAM/lods_multidao.py`, asset `Data/LOD/SKLOD_Multidao`, backups em `Saved/VRAM/backup/`). Depois: limites de
textura pela decisão do usuário (`Tools/VRAM/limites_textura.py listar|aplicar|voltar`; 121 texturas: chão, props e
GV a 1024, Bardo a 2048; valores antigos em `Saved/VRAM/texturas_antes.json`). O script **pula** as texturas sem
mipmaps (dados de vento `VecT` do GV: reduzir quebra a animação das folhas), as virtuais (pele 8K do MetaHuman) e o
`GV_FreeShrubsPack/Demo`. Nanite: 162 de 197 malhas do nível já tinham; nada a ligar.
**Medida** (`memreport -full` no PIE; pelo ez_remote os argumentos com `-` vão depois de `--`:
`ez_remote.py Saved/cmd.py -- memreport -full`; resumo das linhas de VRAM: `STAT_D3DUsedVideoMemory`,
`STAT_D3DTotalVideoMemory`, "Non-Transient" do `rhi.DumpResourceMemory`):
| | antes (03:57) | praça Aurora (14600,-22300) | campo (10500,-25500) |
|---|---|---|---|
| Orçamento | 10.076 | 9.835 | 9.579 |
| Usada (D3D) | 9.417 | 8.202 | 7.807 |
| Residente não transitório | 10.767 | 9.795 | 9.609 |
| Texture 2D | 1.050 | 481 | 480 |
| Skin Cache (RHI) | 2.301 | 2.387 | 2.397 |
Sem o aviso na tela nas duas fotos (`Docs/Evidencias/Antes_Depois/vram_*_depois.png`). O "antes" foi numa sessão do
editor com vários PIEs; o "depois", com o editor recém-aberto. **Ainda no limite:** o residente fica ~no orçamento.
Dois motivos achados: (1) no PIE o mundo do editor mantém os próprios recursos (2 reservas de sombra virtual de 512 MB,
Lumen, campo de distância e SceneColor duplicados; Skin Cache dos 252 lobos do editor + 214 do PIE, 3 buffers cada):
no jogo empacotado isso não existe; (2) o Skin Cache das multidões continua em LOD0 (~2 GB): os NPCs visíveis trocam
de LOD (`get_predicted_lod_level()` no PIE), mas os que estão fora da tela (100 m+) e todos os lobos (470–940 m) nunca
são desenhados, ficam na LOD0 inicial e mesmo assim têm entrada no Skin Cache. Peças do Kael: ~250 MB (fica).
Para somar o Skin Cache por malha/LOD: `ez_remote.py Saved/cmd.py -- rhi.DumpResourceMemory all name=SkinCache` e ler
as linhas `Owner: ... [LODn]` no `Saved/Logs/EclipseZero.log`.

### Python: LODs de malha esquelética (2026-12-05)
`SkeletalMesh.lod_info` não existe no Python. Para gerar LODs: criar um `SkeletalMeshLODSettings` (DataAssetFactory com
`data_asset_class`), preencher `lod_groups` (`screen_size.default`, `reduction_settings.num_of_triangles_percentage`),
`malha.set_editor_property('lod_settings', asset)` e `SkeletalMeshEditorSubsystem.regenerate_lod(malha, n, False, False)`
(o último `False` = não regenera a LOD0). `to_dict()` dessas structs vem vazio, mas `get/set_editor_property` funciona.
Tempo: ~40 s para 135 mil vértices, ~2 min para 365 mil.

## 2026-12-05 · muralhas AAA (P2, kit de muralha)
### Material não compila: "Sampler type is Normal, should be Linear Color" (T_Stone_01_NAOR)
- **Sintoma:** `M_EZ_PedraMuralha` ficava com 0 instruções e o jogo usava o material padrão.
- **Causa:** o `T_Stone_01_NAOR` do FC_Coastal não é um normal map comprimido. É cor linear empacotada: R,G = normal XY,
  B = AO, A ≈ rugosidade.
- **Solução:**
  - amostrar com `SAMPLERTYPE_LINEAR_COLOR`;
  - pegar o RG, aplicar `ConstantBiasScale` (−0,5; ×2) e `DeriveNormalZ`.
- **Atenção:** o XY desse mapa chega a ±0,95, porque é relevo de chão. Multiplique o XY pela força (0,4) **antes** do
  `DeriveNormalZ`; com o lerp depois, a parede fica granulada.

### glTF → Unreal descarta as cores de vértice
- **Sintoma:** o GLB tinha `COLOR_0`, mas a malha importada ficava com `has_vertex_colors = false`.
- **Solução:** gravar os mesmos dados em UVs extras (`TEXCOORD_1` = tom e sujeira, `TEXCOORD_2` = musgo). No material,
  ler com `TextureCoordinate coordinate_index 1/2` + `ComponentMask`.
- **Conferência:** `StaticMeshEditorSubsystem.get_num_uv_channels(m, 0)` deve dar 3.

### Editor sem VRAM (D3D12 E_OUTOFMEMORY) ao importar o kit inteiro
- **Sintoma:** com o `L_Eclipse_Mundo` aberto (~1 GB acima do orçamento), importar as 6 peças Nanite de uma vez
  derrubava o editor.
- **Solução:**
  - abrir o editor no mapa vazio `/Engine/Maps/Entry`;
  - importar em partes: `importar_kit_muralha.py materiais` e depois uma peça por chamada.

### Paredes pretas na sombra (Lumen) e albedo baixo
- **Sintoma:** com o kit na sombra, placas inteiras ficavam pretas.
- **Causas:**
  - **campo de distância e cards (malhas grandes):** resolução 1× e só 12 cards → `distance_field_resolution_scale`
    2 e `max_lumen_mesh_cards` 32 em Reta, Portão e Torre (`SMS.set_lod_build_settings`);
  - **albedo (detalhe × tom × 2):** dava ~0,15–0,3 → detalhe normalizado pela média medida da textura (cinza linear
    0,26; medir exportando o TGA e calculando com numpy);
  - **luz do próprio mundo:** de manhã o sol ilumina as faces −Y (norte), à tarde as +Y (sul), e ao meio-dia fica
    quase a pino; toda face vertical na sombra fica quase preta, em qualquer prédio. Fotografar faces −Y às 9 h e +Y
    às 17 h. Revisar a luz de céu/GI à parte. (Convenção do `construir_cidade.py`: −Y = norte, +X = leste.)

### Torre redonda saía quadrada e lisa
- **Causa:** o núcleo de argamassa era uma caixa de 2R − 0,3. As quinas (raio 4,6 m) atravessavam o anel de pedras
  (até 3,43 m).
- **Solução:** núcleo cilíndrico (`Malha.cilindro`, raio R − 0,3, 48 lados).

### Peças da área de comparação montadas em cima do portão
- **Causa:** o traço vertical que acha o chão batia nas peças já colocadas, então folhas, grade e tochas iam para o
  topo.
- **Solução:** `line_trace_single(..., actors_to_ignore=meus())`.

### Fotos: caminho relativo no `foto_ponto.py salvar`
- **Causa:** o caminho é resolvido a partir da pasta do executável do editor.
- **Solução:** sempre passar o caminho absoluto `C:/EclipseZero/...`.

### Medida de custo com 333 ms por quadro
- **Causa:** o editor em segundo plano limita a 3 qps.
- **Solução:** `fps_fundo.py livre` antes de `perfil_quadro.py` e `restaurar` depois.

## 2026-12-05/06 · prédios HD (refinamento AAA P3/P4)
### Prédios "derretidos" ou em cacos (Metrópole e Carmesin)
- **Causa:** o Unreal recebeu as versões REDUZIDAS do jogo web. O Decimate COLLAPSE do
  `tools/blender/cenario/estruturas.py` leva tudo a 16 mil tri; o `bloco_17` caiu de 6,6 M para 16 mil.
- **Solução:**
  - versão HD a partir da fonte inteira: `Tools/Blender/estruturas_hd.py` → `Tools/Predios/importar_hd.py`, com Nanite;
  - as malhas são NOVAS, em `/Buildings/Estruturas_HD/`; ver DOCUMENTACAO_REFINAMENTO_VISUAL_AAA §5.

### GLBs do clone em `Downloads` com "version https://git-lfs..."
- **Causa:** ponteiros do Git LFS, sem o arquivo.
- **Solução:** usar o clone completo `C:/EclipseZero/EclipseZero_Original/game_ruinas_de_carmesin`.

### Unreal não importa o GLB do original
- **Causa:** o arquivo usa compressão Draco e texturas WebP, e o Unreal não lê nenhum dos dois.
- **Solução:** reexportar no Blender sem Draco e com `export_image_format='JPEG'` (qualidade 95).

### MI da HD sem chuva, poças e neve
- **Causa:** o Interchange cria a MI com o pai `/InterchangeAssets/gltf/Substrate/M_GLTF`.
- **Solução:** `MEL.set_material_instance_parent(mi, M_GLTF_EZ)`. Já está no `importar_hd.py`.

### WinError 10054 logo no início da importação
- **Causa:** o editor ainda validava o salvamento anterior.
- **Solução:** nada foi importado (conferido no log). Esperar, conferir o estado e repetir.

### `ir_para.py` com z = null durante o PIE
- **Causa:** no PIE, `get_editor_world()` volta None.
- **Solução:** passar a altura à mão: `ir_para.py <x> <y> <yaw> <pitch> z=<cm>`.

### CSV do `CsvProfile` com dois cabeçalhos
- **Causa:** estatísticas novas no meio da captura acrescentam colunas e um 2º cabeçalho no fim.
- **Solução:** ler pelo 1º cabeçalho (as colunas novas vão para o fim) e descartar as linhas que contêm "FrameTime".

### Pico de GPU (~95 ms) na primeira vez que a HD aparece
- **Causa:** streaming do Nanite e dos campos de distância no editor.
- **Solução:** medir só depois de uma rodada de aquecimento (A/B alternado duas vezes).

### Texturas HD residentes em 1024/256 mesmo de perto
- **Causa:** o pool de streaming (~210 MB) está cheio.
- **Conclusão:** 4096 não aparece hoje. O ganho visível vem da geometria.

## 2026-12-06 · céu com 6 astros e manto _fix do Kael
### Planetas e luas invisíveis/pálidos de dia
- **Causa:** perspectiva aérea do SkyAtmosphere sobre os corpos (não é neblina nem luz de céu).
- **Solução parcial:** halo só do lado iluminado, `BrilhoDia`; decisão de arte pendente (reduzir a perspectiva aérea do mundo).
- `bIsSky` não serve: exige Unlit e desliga o desenho do céu do SkyAtmosphere (`SkyAtmosphereRendering.cpp`).
### Teste de material "sem efeito"
- **Causa:** PIE iniciado logo após recompilar o material usa shaders antigos. **Solução:** reiniciar o PIE depois.
### Manto ia para a frente / abria como asa / "caixa" na nuca
- **Causa:** forma de repouso do manto Meshy (sino de 1,3 m que dá a volta nas pernas) + pesos na pelve.
- **Solução:** cópia `_fix` remodelada (`drapear_manto.py`), ver `Docs/sistemas/DOCUMENTACAO_FISICA_DAS_ROUPAS_CHAOS_CLOTH.md` §7.
### Blender: pano com colisão no corpo explodiu / levou 19 min e 13 GB
- **Causa:** corpo MetaHuman denso com armadura reavaliada a cada quadro; vértices começando dentro da margem de colisão.
- **Solução:** não usar simulação; forma calculada (envelope do corpo).
### "Falha ao gerar malha de simulação de vestuário devido a triângulo degenerado"
- **Causa:** `ClothingAssetFactory.cpp` recusa triângulo com |(B-A)x(C-A)|² <= 1e-8 (cm); a projeção da gola na pele juntou vértices.
- **Solução:** mover pelo raio (função injetiva) e afastar 0,3 mm o vértice de triângulo quase colinear; conferir 0 antes de exportar.
### Editor sem responder ao ez_remote
- **Causa:** outra sessão montando MetaHuman (Interchange + texturas) no mesmo editor.
- **Solução:** combinar a vez por mensagem; esperar com laço de `pie.py estado`.
### Manopla: "dedos fundidos" e material chapado (brief P1)
- **Causa:** a mão da manopla Meshy não coincide com a mão do MetaHuman (dedos ~4 cm maiores e girados) e os pesos estão
  errados (indicador/polegar presos a `hand_*`, só a ponta dobra; palma com triângulos esticados do ajuste de colisão).
- **Solução:** cópia `Armored_Gauntlet_fix` com máscara (cor de vértice R=0 em tudo depois do pulso, 31,8 % dos vértices;
  nenhum triângulo apagado) + peça nova `Luvas_MetaHuman` = mão real do corpo MetaHuman (dedos separados, pesos originais)
  com couro escuro e veias azuis assadas (`Tools/ArmorPipeline/luva_mh.py`, `ue_luvas_mh.py`).
### Blender: textura procedural virou "chuvisco" ao assar
- **Causa:** `TexCoord.Object` do corpo importado do FBX está em centímetros (objeto em escala 0,01): escala 380 = grão de 0,03 mm.
- **Solução:** usar `Geometry.Position` (mundo, metros) no padrão.
### Elmo: mãos iam à cabeça ao apertar H
- **Pedido do usuário:** "só ele surgindo já tá bom". **Solução:** `HelmetAnim` vazio na ficha (`ue_elmo_sem_anim.py usar`):
  o C++ já chama `BeginHelmetForm` direto quando não há animação. `HelmetEvaporateFx` = `NS_Kael_Elmo_Evaporar` (estava vazio).
### PIE "congelado": tempo de jogo 0,0, herói em pose A, elmo parado no meio da formação
- **Causa:** janela do editor MINIMIZADA (o log mostra "max tick rate 3", mas o mundo do PIE não avança; a proteção de queda
  nunca solta o herói). Não é pausa (`IsGamePaused` = falso) nem breakpoint.
- **Solução:** restaurar a janela sem roubar o foco (`ShowWindow(h, 4)` = SW_SHOWNOACTIVATE) antes do teste e minimizar de novo
  depois (`ShowWindow(h, 7)`); conferir com `pie.py estado` que o tempo anda.
### Espada nas costas atravessava o manto e encostava nas ombreiras (brief P2)
- **Medida** (`Tools/SwordHolster/medir_espada_costas.py`): manto `_fix` −16,1 cm (lâmina enterrada de z 76 a 154 cm),
  `Fantasy_Armor` 1,3 cm. Causa: socket provisório com o cabo a 27 cm atrás do centro e a ponta vindo 6° para a FRENTE,
  enquanto o manto solto (6 cm do corpo) abre para trás embaixo.
- **Solução:** sem mexer no socket, `WeaponBackTransform` do DA com cabo 6,7 cm mais para trás e ponta 4° para trás
  (`ue_espada_costas_fix.py usar`): folga mínima 4,0 cm no manto e 11 cm nas ombreiras.
### Python da Unreal 5.8: chamadas que não existem ou mudaram (2026-12-06)
- `unreal.Transform` não tem `transform_vector`: usar `unreal.MathLibrary.transform_direction(t, v)` e
  `MathLibrary.transform_location(t, p)`.
- `SceneComponent.set_relative_transform(t, sweep, teleport)` aceita só 3 argumentos (o hit-result de saída não entra).
- No PIE, `EditorAssetLibrary.load_asset` da ficha voltou `None`: ler a ficha pelo herói (`h.get_editor_property('hero_definition')`).
- `ez_remote.py` com `MSYS_NO_PATHCONV=1`: script fora do projeto precisa de caminho Windows (`C:/...`); `/c/...` falha calado.
### Manto passava por cima da espada no giro/parada brusca
- **Causa:** o tecido só colidia com o PhysicsAsset do corpo; a espada (StaticMesh no socket) não entra na colisão do tecido.
- **Solução:** cápsula ao longo da lâmina no PhysicsAsset de colisão do manto (`ue_capsula_manto_espada.py usar`).
- **Como editar PhysicsAsset pelo Python na 5.8:** `skeletal_body_setups` NÃO é exposto ao Python. Usar o
  `unreal.PhysicsAssetToolset.get_default_object().call_method('SetCapsule', (pa, osso, nome, centro, rot, raio, comp))`
  (também `AddBody`, `GetBodyNames`, `GetBodyShapes`, `RemoveShape`, `RemoveBody`); o eixo longo da cápsula é o Z local
  (`MathLibrary.make_rot_from_z`). O osso precisa ter corpo no asset (`AddBody` cria um vazio). Vale no PIE seguinte, sem
  refazer o tecido.

## 2026-12-06 · muralhas de Aurora (aplicação do kit P2)
### O script de pisos usa índices de caixa: não dá para apagar os muros antigos do `EZCityBlock`
- **Sintoma:** apagar as caixas de muro de `aurora_praca`/`aurora_bairro_base` mudaria os índices que o
  `Tools/Pisos/aplicar_pisos_aurora.py` usa (praça [0],[6–9]; bairro [0],[4,5]).
- **Solução:** neutralizar em vez de apagar (1 cm, 3 m abaixo do chão, sem colisão) e guardar as caixas originais em
  `Saved/bak_muralhas/muros_aurora_original.json`. O `aplicar` lê o plano do backup, e o `desfazer` devolve as caixas.
### Lado sul aberto
- **Sintoma:** o usuário viu Aurora "ainda faltando muralha". O kit só trocava os muros existentes, e o
  `construir_cidade.py` deixa o sul da praça e do bairro abertos para as ruas.
- **Solução:** `SUL` no `aplicar_muralhas_aurora.py` cria muros só do kit (sem caixa nova no bloco), de quina a quina do
  piso, com portão aberto onde as ruas cruzam (praça x = 0,5; bairro x = 0,3).
### Torre de quina tapando a passagem praça → bairro
- **Sintoma:** no teste de colisão, as 3 travessias do portão leste da praça (passagem para o bairro) bateram na torre
  da quina sudoeste do bairro: entre os dois muros há só 5,2 m, e a torre tem ~4,6 m de raio. As fotos não mostravam.
- **Solução:** nenhuma torre a < 8 m do centro de um portão; ali a quina fica em ângulo reto.
- **Lição:** rodar `teste_colisao_aurora.py` depois de qualquer mudança no plano.
### PIE parado com a janela do editor minimizada; custo "antes" sem comparação
- **Sintoma:** com a janela do editor minimizada, o tempo do PIE fica parado (aviso da sessão do Kael), e a GPU marca
  ~22 ms. Com a janela restaurada, a mesma cena marca ~115–130 ms.
- **Solução:** restaurar a janela sem foco (`ShowWindow(h, 4)`) antes do PIE e minimizar de novo (`7`) ao terminar.
  Comparar custo só dentro da mesma sessão de PIE (`custo_aurora.sh <rotulo> alternar`: kit visível × escondido).
### Pacotes `__ExternalObjects__` sujos depois de criar atores numa pasta nova
- **Sintoma:** depois do `aplicar`, 3 pacotes `/Game/__ExternalObjects__/.../L_Eclipse_Mundo/...` ficaram sujos.
- **Causa:** no World Partition, as pastas de ator (`EclipseZero/Aurora/Muralhas`) são objetos externos.
- **Solução:** salvar só esses pacotes (`EditorLoadingAndSavingUtils.save_packages`), nunca "save all". Nas
  aplicações seguintes, as pastas já existem e nada fica sujo.

## 2026-12-11
### Fab: "Not signed in to Fab" no FabToolset
- **Causa:** sem sessão Epic salva no plugin Fab (`LogFab: EOS_InvalidAuth`, depois `EOS_Auth_ExchangeCodeNotFound`).
- **Solução:**
  - chamar `FabSignIn`, que abre o portal da Epic no navegador, e o usuário concluir o login lá;
  - ou, no editor, Window → Fab → Sign in.
  - Conferir com `SearchFabMyLibrary`.
- **Situação:** aguardando o login do usuário.

### Assets "não carregam" pelo Python (load_asset devolve None, list_assets vazio)
- **Causa:** o PIE estava rodando. O EditorAssetLibrary recusa com `LogUtils: Error: The Editor is currently in a play
  mode`, e o `get_editor_world()` também volta vazio. Os assets estavam bons: o registro achou os 222.
- **Solução:** rodar scripts de asset só com o PIE parado. Com outras sessões usando o PIE, esperar o editor ficar livre.
- **Situação:** entendido.

### Git Bash troca `/Game/...` por `C:/Program Files/Git/Game/...` nos argumentos
- **Causa:** conversão automática de caminhos do MSYS ao chamar programas do Windows (python).
- **Solução:** `MSYS_NO_PATHCONV=1 python -I Tools/UnrealRemote/ez_remote.py script.py /Game/...`, ou rodar pelo PowerShell.
- **Situação:** resolvido.

### 2026-12-11 · editor fechou no meio do trabalho dos Prédios HD (CORRIGIDO: não foi o Fab)
- **Sintoma:** `Cmd: QUIT_EDITOR`, seguido de "Engine exit requested (UUnrealEdEngine::CloseEditor())", no meio do
  trabalho de outras sessões.
- **Causa real (corrigida pela sessão do Kael):** a sessão do Kael mandou `unreal.SystemLibrary.quit_editor()` pelo
  ez_remote para compilar o inventário (essa função executa exatamente `QUIT_EDITOR`). Ela tinha checado só pacotes sujos
  e avisado a sessão da calça, mas não os Prédios. A busca MCP `FabToolset.SearchFabMyLibrary` sem login (`EOS_InvalidAuth`
  → "Reading exchange code from commandline") caiu no mesmo quadro por coincidência: falha sem login, mas não há prova de
  que feche o editor. **Regra:** antes de `quit_editor`/compilação, avisar TODAS as sessões vivas e esperar resposta.
  - Log: `Saved/Logs/EclipseZero-backup-2026.12.11-20.04.19.log`, linhas ~3297–3305.
- **Solução:**
  - não usar o `FabToolset` pelo MCP enquanto o Fab não estiver logado no editor;
  - o login é feito pelo usuário (autenticação externa);
  - antes de qualquer chamada do Fab, salvar e avisar as outras sessões.

## 2026-12-11 · mãos do Kael e inventário de armadura
### Manopla com "dedos muito grandes" por cima da luva MetaHuman
- **Causa:** a máscara de cor de vértice (R) do `MI_Kael_Armored_Gauntlet_fix` (pai `M_EZ_ArmaduraMeshy_MantoMascara`) parou
  de esconder a mão da manopla no jogo (em 06/12 escondia). Prova com cada camada ligada/desligada só em tempo de jogo:
  `Docs/Evidencias/Kael_Luvas/maos_camadas_folha.png`.
- **Solução (pedido do usuário):** a manopla saiu da ficha (`Tools/ArmorPipeline/ue_so_mao_mh.py usar|voltar`); fica só a
  `Luvas_MetaHuman`. A causa da máscara não foi investigada. Ver antes de reusar a manopla.
### Teste do inventário: peça trocando "sozinha"
- Com o PIE na frente, cliques do mouse no viewport (botões do inventário ou o golpe do botão esquerdo) mudam o estado no
  meio do teste. `teste_inventario_armadura.py` marca `mudou_depois_do_botao`; na 2ª rodada os 11 passos ficaram corretos.
### Fotos em silhueta
- O sol do `L_Eclipse_Mundo` anda mesmo com `ez.celeste.velocidade 0` e chegou quase ao horizonte. Para foto, a câmera
  deve ficar do lado do sol, com o herói girado para ela (já está no teste do inventário).
## 2026-12-12 · editor fechando no meio do trabalho, Fab e Git
### O editor fechou duas vezes logo depois de chamadas do Fab
- **Sintoma:** `Cmd: QUIT_EDITOR` 1 s depois de um `InstallFabListing` (05:51 UTC); às 20:04 do dia 11, logo depois de um
  `SearchFabMyLibrary`.
- **Causa:** em nenhum dos dois casos foi o Fab. Foi **outra sessão** fechando o editor para compilar C++:
  - a outra sessão roda o `Saved/sujos.py` (imprime `SUJOS [] []`) e depois `quit_editor()`;
  - o `UnrealBuildTool` estava compilando o `EZHeroCharacter.cpp` logo em seguida.
- **Efeito:** o download em andamento se perde, e a importação ainda não salva também.
- **Solução:** depois que o editor voltar, conferir o `LogFab` e repetir a instalação. O login persistiu entre as
  reinicializações (o `SearchFabMyLibrary` funcionou sem um novo login).
- **Situação:** contornado. Quem for fechar o editor deve olhar o `SUJOS`: pacotes de `/Game/Fab` sujos indicam uma
  importação do Fab que ainda não foi salva.

### Importação do Fab não grava em disco
- **Sintoma:** depois de 21 importações concluídas (`Fab workflow completed`), não havia nada em `Content/Fab/Megascans`.
- **Causa:** o Fab importa para a memória do editor; os pacotes ficam sujos até alguém salvar.
- **Solução:** `Tools/Fab/megascans_pos_importacao.py aplicar` salva só os pacotes sujos de `/Game/Fab`, com o PIE
  desligado.

### Git: repositório remoto público
- O `github.com/Nansinyx26/Eclipse_zero` é **público**: o conteúdo do Fab/Marketplace (licença sem redistribuição) e o
  plugin VolumetricSuperStorm ficaram fora pelo `.gitignore`. O LFS gratuito do GitHub dá ~10 GiB.

## 2026-12-12 · compilação: colisão no unity build e fechar o editor sem diálogo (Fase 1)
- **Erro:** `Build.bat EclipseZeroEditor` falhou com C2374/C2086 (redefinição) em `Combat/EZPowerFx.cpp(24)`
  (`RunesMat`) e `WorldSystem/EZLightColumn.cpp(13)` (`RingMat`). Log: `Docs/eclipse-zero/evidencias/FASE_1/build_unity_falhou.txt`.
- **Causa:** `Combat/EZArcaneFx.cpp` define `RunesMat` e `RingMat` em `namespace {}`, assim como `EZPowerFx.cpp` e
  `EZLightColumn.cpp`. No unity build, os 3 caem no mesmo bloco (`Module.EclipseZero.2.cpp`) e os nomes colidem.
  O código é de 29/11 e compilava: o agrupamento muda conforme os arquivos crescem.
  - `-DisableUnity`: o UBT 5.8 ignorou (só existe a pasta `UnrealEditor`, sem `NonUnity`). Log em
    `evidencias/FASE_1/build_disableunity_ignorado.txt`.
  - `-DisableAdaptiveUnity`: o mesmo erro. Então não é o Git.
- **Correção (autorizada pelo usuário em 2026-12-12, apesar de `Combat/` ser protegido):** as constantes de
  `EZArcaneFx.cpp` viraram `ArcaneRunesMat`/`ArcaneRingMat`. São 3 linhas, e o comportamento é o mesmo.
- **Regra:** constantes em `namespace {}` precisam de nome único no módulo inteiro, porque o unity junta arquivos.
- **Também aplicado** (sessão Kael, com escolha do usuário naquela sessão): `bUseUnity = false;` no
  `EclipseZero.Build.cs`. Backup em `Saved/Backups/unity_build_2026-12-12/`. Sozinho, ele já evita a colisão.
  - Custo: a compilação completa fica mais lenta, e pode aparecer `#include` que faltava e era "emprestado" do bloco.
  - As duas correções são compatíveis e **ficam as duas**. A sessão Kael achou mais 4 pares de nomes internos
    repetidos, todos em pastas protegidas, que quebrariam o unity do mesmo jeito:
    - `EZ_PosicaoLocomocao`: `EZHeroCharacter.cpp:53` × `EZNpcCharacter.cpp:28`;
    - `SomCarga`: `EZAbilityComponent.cpp:26` × `EZTravelSubsystem.cpp:31`;
    - `ZoomDist`/`ZoomHeight`: `EZCreatorPreview.cpp:16-17` × `EZMetaHumanStudio.cpp:17-18`.
    O `bUseUnity = false` evita todos sem tocar nesses arquivos.
  - **Verificado (build da sessão Quixel, 2026-12-12 22:33):** `Result: Succeeded`, com `UnrealEditor-EclipseZero.dll` de 22:33.
    Sem unity: cada `.cpp` virou o seu próprio `.obj` (64 no total, entre eles `EZArcaneFx`, `EZPowerFx` e `EZLightColumn`).
    Os `Module.EclipseZero.N.cpp` são de antes (17:03). Nenhum include faltando.
    - O 1º build com a mudança falhou só no link: `UEZWorldExpansionSettings` (Fase 1) herda de `UDeveloperSettings`.
      Solução: `PrivateDependencyModuleNames.Add("DeveloperSettings")` no `EclipseZero.Build.cs`.
- **Fechar o editor com pacotes vazios sujos:**
  - Sobras do MetaHuman (`T_PreBakedGroom_*_LOD5to7`, sem nenhum objeto) não descarregam (`unload_packages` recusa
    pacote modificado).
  - `EditorAssetSubsystem.set_dirty_flag` exige um asset (`IsAsset()`, `EditorAssetSubsystem.cpp:1164`).
  - `unreal.SystemLibrary.quit_editor()` (`QUIT_EDITOR` → `UUnrealEdEngine::CloseEditor` → `RequestEngineExit`) fecha
    **sem** o diálogo de salvar e descarta o que estiver sujo: confira `Saved/sujos.py` antes.
- **Git Bash:** com `MSYS_NO_PATHCONV=1`, `tasklist //FI ...` dá "argumento inválido". Para saber se o editor está aberto,
  use `powershell (Get-Process UnrealEditor).Count`.
- **Memória do editor depois de criar um mundo grande:**
  - Ao criar o `L_Eclipse_Mundo_20k` (676 proxies, 278 mil plantas, 1.468 animais), o pico de RAM foi de ~19 GB.
  - Horas depois, o editor tinha **54,5 GB reservados (commit)**, e o Windows só 0,6 GB de folga de 66 GB.
  - Os atores carregados pelos scripts continuam na memória.
  - Risco: o editor fecha sozinho por falta de memória no meio do trabalho de outra sessão. A sessão Prédios HD chegou
    a 67,4 de 70 GB depois de 18 importações.
  - Solução: reiniciar o editor (`Saved/sujos.py` vazio → `quit_editor()` → `Start-Process`) antes de trabalho pesado.
  - O `Tools/Mundo/fase1_mundo.sh` agora para se a folga de commit cair abaixo de 6 GB
    (`(Get-CimInstance Win32_OperatingSystem).FreeVirtualMemory`).
