"""Importa as animações geradas (Data/Combate/anims/<nome>.json, Tools/Animacao/golpes_kael.py) como AnimSequence no
esqueleto do Kael (roda no editor, PIE parado):
    python -I Tools/UnrealRemote/ez_remote.py Tools/Animacao/importar_anims.py [nome ...]
Cria/atualiza /Game/EclipseZero/Animations/Kael/Espada/A_Kael_<nome> (60 fps), com uma trilha por osso
(AnimationDataController: set_frame_rate, set_number_of_frames, add_bone_track, set_bone_track_keys).
Imprime ANIMS {json}.
"""
import json
import os
import sys

import unreal

RAIZ = 'C:/EclipseZero/EclipseZero_Unreal/EclipseZero/'
PASTA = '/Game/EclipseZero/Animations/Kael/Espada'
EAL = unreal.EditorAssetLibrary
AT = unreal.AssetToolsHelpers.get_asset_tools()
d = unreal.load_object(None, '/Game/EclipseZero/Data/Heroes/DA_Hero_Kael_MH.DA_Hero_Kael_MH')
malha = d.get_editor_property('skeletal_mesh')
malha = malha.load_synchronous() if hasattr(malha, 'load_synchronous') else malha
esq = malha.get_editor_property('skeleton')
nomes = sys.argv[1:] or sorted(f[:-5] for f in os.listdir(RAIZ + 'Data/Combate/anims') if f.endswith('.json'))
r = {'criadas': [], 'erros': []}
for nome in nomes:
    A = json.load(open(RAIZ + 'Data/Combate/anims/%s.json' % nome))
    ativo = 'A_Kael_' + nome
    caminho = '%s/%s' % (PASTA, ativo)
    seq = EAL.load_asset(caminho) if EAL.does_asset_exist(caminho) else None
    if not seq:
        fab = unreal.AnimSequenceFactory()
        fab.set_editor_property('target_skeleton', esq)
        seq = AT.create_asset(ativo, PASTA, unreal.AnimSequence, fab)
    if not seq:
        r['erros'].append('não criou ' + ativo)
        continue
    c = seq.get_editor_property('controller')
    c.open_bracket(unreal.Text('EZ golpe ' + nome), True)
    c.remove_all_bone_tracks(True)
    c.set_frame_rate(unreal.FrameRate(A['fps'], 1), True)
    c.set_number_of_frames(unreal.FrameNumber(A['quadros'] - 1), True)
    for osso, tr in A['trilhas'].items():
        c.add_bone_track(osso, True)
        pos = [unreal.Vector(*t) for t in tr['t']]
        rot = [unreal.Quat(*q) for q in tr['q']]
        esc = [unreal.Vector(1, 1, 1)] * len(pos)
        if not c.set_bone_track_keys(osso, pos, rot, esc, True):
            r['erros'].append('%s: trilha %s' % (nome, osso))
    c.close_bracket(True)
    seq.set_editor_property('enable_root_motion', False)
    if nome == 'guarda':
        seq.set_editor_property('loop', True) if hasattr(seq, 'loop') else None
    EAL.save_loaded_asset(seq, False)
    r['criadas'].append([ativo, round(seq.get_play_length(), 3)])
print('ANIMS ' + json.dumps(r, ensure_ascii=False))
