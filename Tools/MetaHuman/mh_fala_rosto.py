"""LIP SYNC das falas dubladas de um morador: rosto MetaHuman gerado a partir do áudio (Speech2Face do MetaHuman
Animator, offline, no editor com o PIE parado) — DOCUMENTACAO_SISTEMA_METAHUMAN_NPCS.md §3.4:
    python -I Tools/UnrealRemote/ez_remote.py Tools/MetaHuman/mh_fala_rosto.py <id> <código> [humor] [intensidade]
    python -I Tools/UnrealRemote/ez_remote.py Tools/MetaHuman/mh_fala_rosto.py <id> listar
Uma fala por chamada (o processamento bloqueia o editor alguns segundos). Mesmo fluxo dos exemplos oficiais
(MetaHumanAnimator/Content/Python/process_audio_performance.py, process_performance.py, export_performance.py):
  SoundWave /Game/EclipseZero/Audio/VO/NPCs/<id>/SW_<id>_<código>  (Tools/Audio/importar_voz_npc.py)
  -> MetaHumanPerformance /Game/EclipseZero/Animations/NPCs/<id>/Fala/PF_<id>_<código>  (entrada: áudio)
  -> start_pipeline (bloqueante)  -> AnimSequence A_<id>_fala_<código> no Face_Archetype_Skeleton do projeto
     (com o movimento da cabeça como curvas).
Humor: Auto (padrão: detectado no áudio), Neutral, Happy, Sad, Disgust, Anger, Surprise, Fear. Rosto inteiro.
A animação serve para qualquer rosto MetaHuman (rig padrão), não depende do rosto escolhido para o NPC.
Idempotente: refaz por cima. Salva. Imprime MH_FALA {json}."""
import json
import sys

import unreal

EAL = unreal.EditorAssetLibrary
AT = unreal.AssetToolsHelpers.get_asset_tools()
SKEL = '/Game/EclipseZero/Characters/MetaHumans/Common/Face/Face_Archetype_Skeleton'
HUMOR = {'Auto': 'AUTO_DETECT', 'Neutral': 'NEUTRAL', 'Happy': 'HAPPY', 'Sad': 'SAD', 'Disgust': 'DISGUST',
         'Anger': 'ANGER', 'Surprise': 'SURPRISE', 'Fear': 'FEAR'}
a = sys.argv[1:]
nid = a[0]
vo = '/Game/EclipseZero/Audio/VO/NPCs/' + nid
pasta = '/Game/EclipseZero/Animations/NPCs/%s/Fala' % nid
r = {'id': nid}
if len(a) < 2 or a[1] == 'listar':
    r['falas'] = sorted(p.split('.')[-1].split('_')[-1] for p in EAL.list_assets(vo, recursive=False) if '/SW_' in p)
    r['animacoes'] = sorted(p.split('.')[-1] for p in EAL.list_assets(pasta, recursive=False) if '/A_' in p) if EAL.does_directory_exist(pasta) else []
else:
    cod = a[1]
    humor = a[2] if len(a) > 2 else 'Auto'
    inten = float(a[3]) if len(a) > 3 else 1.0
    som = EAL.load_asset('%s/SW_%s_%s' % (vo, nid, cod))
    if not isinstance(som, unreal.SoundWave):
        r['erro'] = 'SoundWave não encontrado (rode importar_voz_npc.py)'
    else:
        nome_pf = 'PF_%s_%s' % (nid, cod)
        caminho_pf = '%s/%s' % (pasta, nome_pf)
        pf = EAL.load_asset(caminho_pf) if EAL.does_asset_exist(caminho_pf) else \
            AT.create_asset(nome_pf, pasta, unreal.MetaHumanPerformance, unreal.MetaHumanPerformanceFactoryNew())
        pf.set_editor_property('input_type', unreal.DataInputType.AUDIO)
        pf.set_editor_property('audio', som)
        ov = unreal.AudioDrivenAnimationSolveOverrides()
        ov.mood = getattr(unreal.AudioDrivenAnimationMood, HUMOR.get(humor, 'AUTO_DETECT'))
        ov.mood_intensity = inten
        pf.set_editor_property('audio_driven_animation_solve_overrides', ov)
        pf.set_editor_property('audio_driven_animation_output_controls', unreal.AudioDrivenAnimationOutputControls.FULL_FACE)
        pf.set_editor_property('head_movement_mode', unreal.PerformanceHeadMovementMode.CONTROL_RIG)
        pf.set_blocking_processing(True)
        erro = pf.start_pipeline()
        r['pipeline'] = str(erro).split('.')[-1]
        if erro is unreal.StartPipelineErrorType.NONE:
            cfg = unreal.MetaHumanPerformanceExportAnimationSettings()
            cfg.show_export_dialog = False
            cfg.package_path = pasta
            cfg.asset_name = 'A_%s_fala_%s' % (nid, cod)
            cfg.target_skeleton_or_skeletal_mesh = EAL.load_asset(SKEL)
            cfg.enable_head_movement = True
            cfg.export_range = unreal.PerformanceExportRange.PROCESSING_RANGE
            seq = unreal.MetaHumanPerformanceExportUtils.export_animation_sequence(pf, cfg)
            if seq:
                EAL.save_loaded_asset(seq, False)
                r.update({'animacao': seq.get_path_name().split('.')[0], 'duracao_s': round(seq.get_play_length(), 2),
                          'som_s': round(som.get_editor_property('duration'), 2)})
            else:
                r['erro'] = 'exportação da animação falhou'
        EAL.save_loaded_asset(pf, False)
print('MH_FALA ' + json.dumps(r, ensure_ascii=True))
