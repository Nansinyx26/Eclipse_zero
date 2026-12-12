# Regras técnicas e operacionais do projeto

Complementam as três regras do `CLAUDE.md`. Responda sempre em português do Brasil.

## Começo e fim de cada sessão
- **Começo:** `GUIA_GERAL.md` → `ESTADO_ATUAL.md` → `BUGS_E_SOLUCOES.md` → documento do sistema em que vai trabalhar.
  Confira o Unreal MCP (`list_toolsets`) antes de prometer operações no editor.
- **Fim:** atualize `ESTADO_ATUAL.md` (feito, verificado, pendente, próximo passo exato), `BUGS_E_SOLUCOES.md`,
  `BUILD_REPORT.md` e `ASSET_MANIFEST.csv` (rodando `Tools/Inventario/registrar_importados.py` no editor e depois
  `Tools/Inventario/gerar_manifest.py`).

## Projeto original (fonte de referência, nunca alterar)
- Clone completo com LFS: `C:\EclipseZero\EclipseZero_Original\game_ruinas_de_carmesin` (commit `10dbf91`).
- A cópia em Downloads não tem os 429 arquivos LFS: não usar como fonte.
- Nunca apague, mova, renomeie ou sobrescreva o original. Arquivos web não entram no projeto Unreal.
- Use os recursos originais. Nada de personagens genéricos ou geometria improvisada no lugar de asset que existe.
  O que não existe no original é marcado como "novo na versão nativa"; substituições temporárias são identificadas.

## Arquitetura
- Conteúdo em `Content/EclipseZero/<categoria>/`; código em `Source/EclipseZero/<sistema>/` (`Docs/MIGRACAO_SISTEMAS.md`).
- C++ para sistemas fundamentais; Blueprints para gameplay e ligação com assets. Prefixo C++: `EZ`.
- Nunca crie .uasset falsos. Assets são criados pelo editor (MCP ou Python da Unreal).

## Ferramentas
- Unreal MCP (`unreal-mcp`, http://127.0.0.1:8000/mcp): chamadas UMA DE CADA VEZ (em paralelo dá ECONNRESET).
  Para lotes, `ProgrammaticToolset.execute_tool_script`.
- Python dentro do editor aberto: `python -I Tools/UnrealRemote/ez_remote.py <script.py>` (execução remota só local).
- Compilar classes C++ novas com o editor fechado (o Live Coding bloqueia o UBT):
  `& "C:\Program Files\Epic Games\UE_5.8\Engine\Build\BatchFiles\Build.bat" EclipseZeroEditor Win64 Development -Project="C:\EclipseZero\EclipseZero_Unreal\EclipseZero\EclipseZero.uproject" -WaitMutex`
- Inventário e manifesto: `Tools/Inventario/inventario_assets.py` e `Tools/Inventario/gerar_manifest.py`.
- Moradores: `Tools/Blender/rig_heroi.py ... --mao 0.30 0.85 --poses` e `Tools/Import/retarget_moradores.py`.
- Mundo: `Tools/Mundo/construir_regiao.py <regiao>`, `povoar_regiao.py <regiao>`, `construir_cidade.py` (Aurora).
- PIE: `Tools/Testes/abrir_mundo.py` (abre `L_Eclipse_Mundo`), `Tools/Testes/pie.py iniciar|parar|estado`;
  `Tools/Testes/sentados.py` (moradores sentados/deitados); testes `Tools/Testes/teste_velmora.py` e `teste_aurora.py` (etapas);
  captura da janela do jogo: `Tools/Testes/foto_hr.py` (HighResShot) ou a etapa `foto` (`shot showui`, com a HUD).
- Blender 5.2 / 4.5 instalados (rigging em modo sem janela).

## Regras técnicas aprendidas (detalhes em BUGS_E_SOLUCOES.md)
- **Escala do original: 34 unidades = 1 m.** Converter com ×100/34 (cm).
- GLB do Meshy vêm normalizados (~1,8 m): o tamanho real está nos índices do original (ex.: `js/assets/estruturas/indice.js`).
- GLB importados olham para +Y na Unreal: girar -90° no yaw para a frente (+X).
- Depois de mudar valores no CDO de um Blueprint, **compilar o Blueprint**, senão as instâncias ignoram.
- Python da Unreal: `unreal.Rotator(roll=, pitch=, yaw=)` sempre com palavras-chave.
- Nomes de assets e pastas só em ASCII.

## Segurança e decisões
- Chaves de API (Meshy, ElevenLabs) só no ambiente, nunca no código ou no repositório.
- Fechar o editor, gastar créditos de serviços externos, instalar ferramentas ou ação irreversível: explicar e esperar.
- Não declarar nada concluído sem verificar (compilação, MCP, PIE, captura) e registrar a evidência.
- Android só é "testado em aparelho" depois de rodar num aparelho real.
