"""Tecido (Chaos Cloth) numa peça de armadura com esqueleto — protótipo no manto do Kael v2 (roda no editor, PIE parado):
    python -I Tools/UnrealRemote/ez_remote.py Tools/ArmorPipeline/ue_tecido_manto.py <slug> [preso_acima_cm] [solto_abaixo_cm] [max_cm] [ajustes.json]
Ex.: Manto_do_Abismo_Rachado 145 75 60
- Desliga o Nanite da peça (tecido simulado + Nanite de malha com esqueleto não é garantido; o manto tem 31 mil triângulos).
- UEZClothLibrary.CreateClothFromSection (C++, Source/EclipseZero/Armor): seção 0 do LOD 0 vira tecido; distância máxima pela
  altura (0 acima de preso_acima_cm, suave até max_cm em solto_abaixo_cm); colisão = PhysicsAsset do corpo do Kael v2.
- preset.json (opcional): campos do FEZClothPreset em snake_case (density, damping, use_ccd, drag...), aplicados por
  UEZClothLibrary.ApplyClothPreset em todos os tecidos da malha. Presets em Tools/ArmorPipeline/tecido/.
  Chaves especiais do preset (2026-12-06, manto preso SÓ NA NUCA):
  "_colisao": {"copia": "PHYS_Kael_Manto_Colisao", "tirar": ["hand", "lowerarm", "head"]} -> duplica o PhysicsAsset do corpo
      na pasta da peça (uma vez; o original não é tocado) e tira os corpos cujo osso contém algum texto (RemovePhysicsBodies);
      o tecido colide com a cópia (não engancha nas mãos/antebraços).
  "_nuca": {"osso": "neck_01", "raio_preso": 10, "raio_solto": 35, "max": 70, "escala": [1,1,1], "backstop_raio": 0,
      "backstop_dist": 0} -> troca a distância máxima por altura pela distância até o osso (SetMaxDistanceFromBone).
Imprime EZ_TECIDO {json} com o resumo e as propriedades disponíveis da configuração.
"""
import json
import sys

import unreal

slug = sys.argv[1]
preso = float(sys.argv[2]) if len(sys.argv) > 2 else 145.0
solto = float(sys.argv[3]) if len(sys.argv) > 3 else 75.0
maxd = float(sys.argv[4]) if len(sys.argv) > 4 else 60.0
ajustes = json.load(open(sys.argv[5], encoding='utf-8')) if len(sys.argv) > 5 else {}
EAL = unreal.EditorAssetLibrary
B = '/Game/EclipseZero/Characters/Heroes/Kael/Armaduras/'
CORPO = '/Game/EclipseZero/Characters/Heroes/Kael/MetaHuman/MHC_Kael_Veyron_Corpo/MHC_Kael_Veyron_Corpo/Body/'
r = {'slug': slug}
if unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world():
    print('EZ_TECIDO ' + json.dumps({'erro': 'PIE rodando: pare antes'}))
    raise SystemExit
malha = EAL.load_asset(B + slug + '/SKM_Kael_' + slug)
fis = None
for p in EAL.list_assets(CORPO, recursive=False):
    o = EAL.load_asset(p)
    if isinstance(o, unreal.PhysicsAsset):
        fis = o
col = ajustes.get('_colisao')
if col and fis:
    destino = B + slug + '/' + col['copia']
    if not EAL.does_asset_exist(destino):
        EAL.duplicate_asset(fis.get_path_name().split('.')[0], destino)
        copia = EAL.load_asset(destino)
        r['colisao_copia'] = unreal.EZClothLibrary.remove_physics_bodies(copia, col.get('tirar', []))
        EAL.save_asset(destino, only_if_is_dirty=False)
    else:
        r['colisao_copia'] = 'já existia (não refeita)'
    fis = EAL.load_asset(destino)
r['colisao'] = fis.get_name() if fis else None
ns = malha.get_editor_property('nanite_settings')
ns.set_editor_property('enabled', False)
malha.set_editor_property('nanite_settings', ns)
r['resumo'] = unreal.EZClothLibrary.create_cloth_from_section(malha, 0, 0, fis, preso, solto, maxd)
tecidos = list(malha.get_editor_property('mesh_clothing_assets'))
r['tecidos_na_malha'] = [t.get_name() for t in tecidos]
if ajustes:
    pre = unreal.EZClothPreset()
    for k, v in ajustes.items():
        if k.startswith('_'):
            continue
        try:
            pre.set_editor_property(k, v)
        except Exception as e:
            r.setdefault('erros_preset', []).append('%s: %s' % (k, str(e)[:60]))
    r['preset'] = unreal.EZClothLibrary.apply_cloth_preset(malha, pre)
nuca = ajustes.get('_nuca')
if nuca:
    esc = nuca.get('escala', [1, 1, 1])
    r['nuca'] = unreal.EZClothLibrary.set_max_distance_from_bone(
        malha, nuca.get('osso', 'neck_01'), nuca.get('raio_preso', 10.0), nuca.get('raio_solto', 35.0), nuca.get('max', maxd),
        unreal.Vector(*esc), nuca.get('backstop_raio', 0.0), nuca.get('backstop_dist', 0.0))
r['usa_tecido'] = unreal.EZClothLibrary.is_section_using_cloth(malha, 0, 0)
EAL.save_loaded_asset(malha, False)
print('EZ_TECIDO ' + json.dumps(r, ensure_ascii=False, default=str))
