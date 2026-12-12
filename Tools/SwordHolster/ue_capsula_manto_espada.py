"""Colisão manto × espada nas costas (2026-12-06, pedido do usuário "Sim, colisão"):
    MSYS_NO_PATHCONV=1 python -I Tools/UnrealRemote/ez_remote.py Tools/SwordHolster/ue_capsula_manto_espada.py usar|voltar|estado [raio_cm]
O tecido do manto _fix colide com PHYS_Kael_Manto_Colisao (cópia do PhysicsAsset do corpo, só do manto). Sem colisão com a
espada, no giro e na parada brusca o manto balançava e passava por cima da metade de baixo da lâmina.
- usar: backup do .uasset em Saved/Backups/espada_costas_2026-12-06/; corpo vazio em spine_05 (o osso do socket Sword_Back;
  o PhysicsAsset não tinha) e uma cápsula "Espada_Costas" ao longo da lâmina, da base (BladeBase 16,46 cm) até 85 cm
  (ponta 87,71), na posição da espada nas costas (socket Sword_Back × WeaponBackTransform do DA, no espaço de spine_05).
  Raio RAIO_CM (padrão 1,0): o tecido soma a espessura de colisão do preset (4 cm), então a cápsula vale ~5 cm do eixo
  da lâmina; na pose de referência o manto fica a ~4,5-5 cm do eixo no ponto mais perto (folga 4,0 cm da superfície).
- voltar: tira a cápsula e o corpo spine_05 (se foi este script que criou).
Ferramenta: PhysicsAssetToolset (plugin PhysicsToolsets do editor) via call_method. PIE precisa estar parado.
Imprime EZ_CAPSULA {json}.
"""
import json
import os
import shutil
import sys

import unreal

sys.stdout.reconfigure(encoding="utf-8")
EAL = unreal.EditorAssetLibrary
ML = unreal.MathLibrary
RAIZ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
PA_PATH = '/Game/EclipseZero/Characters/Heroes/Kael/Armaduras/Manto_do_Abismo_Rachado_fix/PHYS_Kael_Manto_Colisao'
FICHA = '/Game/EclipseZero/Data/Heroes/DA_Hero_Kael_V2'
CORPO = '/Game/EclipseZero/Characters/Heroes/Kael/MetaHuman/MHC_Kael_Veyron_Corpo/MHC_Kael_Veyron_Corpo/Body/SKM_MHC_Kael_Veyron_Corpo_BodyMesh'
BK_DIR = RAIZ + 'Saved/Backups/espada_costas_2026-12-06/'
MEMO = BK_DIR + 'capsula_manto.json'
FORMA = 'Espada_Costas'
BASE_CM, FIM_CM = 16.46, 85.0
args = [a for a in sys.argv[1:] if a != '--']
modo = args[0] if args else 'estado'
RAIO_CM = float(args[1]) if len(args) > 1 else 1.0
r = {'modo': modo}

if unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world():
    print('EZ_CAPSULA ' + json.dumps({'erro': 'PIE rodando: pare antes'}))
    raise SystemExit

pa = EAL.load_asset(PA_PATH)
d = EAL.load_asset(FICHA)
corpo = EAL.load_asset(CORPO)
T = unreal.PhysicsAssetToolset.get_default_object()


def chamar(nome, *a):
    return T.call_method(nome, a)


def formas():
    if 'spine_05' not in list(chamar('GetBodyNames', pa)):
        return None
    out = []
    for f in chamar('GetBodyShapes', pa, 'spine_05'):
        c, q = f.get_editor_property('center'), f.get_editor_property('rotation')
        out.append({'nome': str(f.get_editor_property('shape_name')), 'tipo': str(f.get_editor_property('shape_type')),
                    'centro': [round(c.x, 2), round(c.y, 2), round(c.z, 2)],
                    'rot_roll_pitch_yaw': [round(q.roll, 2), round(q.pitch, 2), round(q.yaw, 2)],
                    'raio': round(f.get_editor_property('radius'), 2), 'comprimento': round(f.get_editor_property('length'), 2)})
    return out


r['corpos'] = [str(b) for b in chamar('GetBodyNames', pa)]
r['antes'] = formas()

# lâmina no espaço local de spine_05 = WeaponBackTransform × socket Sword_Back (relativo a spine_05)
s = corpo.find_socket(d.get_editor_property('weapon_back_bone'))
osso = str(s.get_editor_property('bone_name'))
sock = unreal.Transform(s.get_editor_property('relative_location'), s.get_editor_property('relative_rotation'),
                        s.get_editor_property('relative_scale'))
esp = ML.compose_transforms(d.get_editor_property('weapon_back_transform'), sock)
g = ML.transform_location(esp, unreal.Vector(BASE_CM, 0, 0))
t = ML.transform_location(esp, unreal.Vector(FIM_CM, 0, 0))
eixo = (t - g).normal()
centro = (g + t) * 0.5
rot = ML.make_rot_from_z(eixo)          # eixo longo da cápsula = Z local
comp = (t - g).length()
r['capsula'] = {'osso': osso, 'centro': [round(centro.x, 2), round(centro.y, 2), round(centro.z, 2)],
                'rot_roll_pitch_yaw': [round(rot.roll, 2), round(rot.pitch, 2), round(rot.yaw, 2)],
                'raio': RAIO_CM, 'comprimento': round(comp, 2)}
mod = unreal.SkeletonModifier()
mod.set_skeletal_mesh(corpo)
ref = mod.get_bone_transform(osso, True)          # conferência no componente do corpo (pose de referência)
cc, ee = ML.transform_location(ref, centro), ML.transform_direction(ref, eixo)
r['capsula']['centro_comp_ref'] = [round(cc.x, 2), round(cc.y, 2), round(cc.z, 2)]
r['capsula']['eixo_comp_ref'] = [round(ee.x, 3), round(ee.y, 3), round(ee.z, 3)]

if modo == 'usar':
    os.makedirs(BK_DIR, exist_ok=True)
    arq = RAIZ + 'Content/' + PA_PATH[len('/Game/'):] + '.uasset'
    bk = BK_DIR + 'PHYS_Kael_Manto_Colisao.uasset'
    if not os.path.exists(bk):
        shutil.copy2(arq, bk)
    r['backup'] = bk
    criado = False
    if osso not in r['corpos']:
        chamar('AddBody', pa, osso)
        criado = True
    if not os.path.exists(MEMO):
        with open(MEMO, 'w', encoding='utf-8') as f:
            json.dump({'corpo_criado': criado, 'osso': osso}, f)
    chamar('SetCapsule', pa, osso, FORMA, centro, rot, RAIO_CM, comp)
    r['salvo'] = EAL.save_asset(PA_PATH, only_if_is_dirty=False)
elif modo == 'voltar':
    memo = json.load(open(MEMO, encoding='utf-8')) if os.path.exists(MEMO) else {'corpo_criado': False, 'osso': osso}
    if osso in [str(b) for b in chamar('GetBodyNames', pa)]:
        try:
            chamar('RemoveShape', pa, osso, FORMA)
        except Exception as e:     # noqa: BLE001
            r['aviso'] = str(e)[:200]
        if memo.get('corpo_criado'):
            chamar('RemoveBody', pa, osso)
    r['salvo'] = EAL.save_asset(PA_PATH, only_if_is_dirty=False)
r['depois'] = formas()
print('EZ_CAPSULA ' + json.dumps(r, ensure_ascii=False))
