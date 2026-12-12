"""Preenche a pose de referência ('ref') de um <prefixo>_poses.json gravado por teste_calca_jogo.py. Só leitura no editor,
FORA do PIE (no PIE o EditorAssetLibrary.load_asset volta None e a referência saía toda identidade):
    MSYS_NO_PATHCONV=1 python -I Tools/UnrealRemote/ez_remote.py Tools/ArmorPipeline/ue_calca_preencher_ref.py C:/.../calca_antes_poses.json
Mesmo cálculo de ue_sockets_corpo.py: unreal.SkeletonModifier na malha do corpo do Kael v2, get_bone_transform(osso, True)
(espaço do componente). Formato [x, y, z, qx, qy, qz, qw, sx, sy, sz]. Imprime EZ_REF {json}.
"""
import json
import sys

import unreal

CORPO = '/Game/EclipseZero/Characters/Heroes/Kael/MetaHuman/MHC_Kael_Veyron_Corpo/MHC_Kael_Veyron_Corpo/Body/SKM_MHC_Kael_Veyron_Corpo_BodyMesh'
arq = [a for a in sys.argv[1:] if a != '--'][0]
if unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world():
    print('EZ_REF ' + json.dumps({'erro': 'PIE rodando: pare antes'}))
    raise SystemExit
malha = unreal.EditorAssetLibrary.load_asset(CORPO)
mod = unreal.SkeletonModifier()
mod.set_skeletal_mesh(malha)


def tf(t):
    p, q, s = t.translation, t.rotation, t.scale3d
    return [round(p.x, 4), round(p.y, 4), round(p.z, 4), round(q.x, 6), round(q.y, 6), round(q.z, 6), round(q.w, 6),
            round(s.x, 4), round(s.y, 4), round(s.z, 4)]


P = json.load(open(arq, encoding='utf-8'))
P['ref'] = [tf(mod.get_bone_transform(n, True)) for n in P['ossos']]
P['ref_malha'] = malha.get_path_name()
json.dump(P, open(arq, 'w', encoding='utf-8'))
o = P['ossos']
print('EZ_REF ' + json.dumps({'ossos': len(o), 'pelvis': P['ref'][o.index('pelvis')][:3],
                              'thigh_l': P['ref'][o.index('thigh_l')][:3], 'calf_r': P['ref'][o.index('calf_r')][:3]}))
