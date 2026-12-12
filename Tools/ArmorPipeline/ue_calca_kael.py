"""Calça nova do Kael (calça_kael.glb -> Calca_Kael) + bota mais fina (Botas_Alta_Fenda_fix) na ficha do Kael v2 (2026-12-11).
Pedido do usuário: "calça do kael tirar armadura antiga por baixo", "ajustar a bota ela tá muito gorda", "essa parte preta não
existe na armadura completa". Roda no editor, PIE parado, DEPOIS de importar as duas peças:
    python -I Tools/UnrealRemote/ez_remote.py Tools/ArmorPipeline/ue_importar_peca.py Calca_Kael
    python -I Tools/UnrealRemote/ez_remote.py Tools/ArmorPipeline/ue_importar_peca.py Botas_Alta_Fenda_fix
    python -I Tools/UnrealRemote/ez_remote.py Tools/ArmorPipeline/ue_calca_kael.py usar|voltar|estado
- Backup (1ª vez) de DA_Hero_Kael_V2.uasset em Saved/Backups/calca_kael_2026-12-11/ (nunca sobrescreve) e memo JSON com
  as listas e o ArmorMesh de antes ('voltar' usa o memo).
- 'usar': em armor_pieces e skin_layer_armor_pieces, fantasy_pants(_fix) -> Calca_Kael e Botas_Alta_Fenda -> Botas_Alta_Fenda_fix,
  NA MESMA POSIÇÃO; ArmorMesh (armadura antiga inteira, n1) -> vazio se estiver preenchido. MIs novos recebem os parâmetros
  escalares/vetoriais do MI da peça antiga (mesmo brilho das veias).
- 'voltar': listas e ArmorMesh voltam ao memo. Assets novos ficam (sem uso); nada original é apagado.
Imprime EZ_CALCA_KAEL {json}.
"""
import json
import os
import shutil
import sys

import unreal

modo = sys.argv[1] if len(sys.argv) > 1 else 'estado'
EAL = unreal.EditorAssetLibrary
MEL = unreal.MaterialEditingLibrary
B = '/Game/EclipseZero/Characters/Heroes/Kael/Armaduras/'
FICHA = '/Game/EclipseZero/Data/Heroes/DA_Hero_Kael_V2'
RAIZ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
BAK = RAIZ + 'Saved/Backups/calca_kael_2026-12-11/'
MEMO = BAK + 'ficha_antes.json'
TROCAS = [(('fantasy_pants', 'fantasy_pants_fix'), 'Calca_Kael'), (('Botas_Alta_Fenda',), 'Botas_Alta_Fenda_fix')]
LISTAS = ('armor_pieces', 'skin_layer_armor_pieces')
r = {'modo': modo}


def malha(slug):
    return EAL.load_asset(B + slug + '/SKM_Kael_' + slug) if EAL.does_asset_exist(B + slug + '/SKM_Kael_' + slug) else None


def nomes(lista):
    return [p.get_name() if p else None for p in lista]


if unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world():
    print('EZ_CALCA_KAEL ' + json.dumps({'erro': 'PIE rodando: pare antes'}))
    raise SystemExit
ficha = EAL.load_asset(FICHA)
listas = {}
for prop in LISTAS:
    try:
        listas[prop] = [p for p in ficha.get_editor_property(prop)]
    except Exception:
        pass
am = ficha.get_editor_property('armor_mesh')
r['antes'] = {k: nomes(v) for k, v in listas.items()}
r['armor_mesh_antes'] = am.get_path_name() if am else None
if modo == 'usar':
    novos = {novo: malha(novo) for _, novo in TROCAS}
    if not all(novos.values()):
        print('EZ_CALCA_KAEL ' + json.dumps({'erro': 'importe antes', 'faltam': [k for k, v in novos.items() if not v]}))
        raise SystemExit
    os.makedirs(BAK, exist_ok=True)
    if not os.path.exists(BAK + 'DA_Hero_Kael_V2.uasset'):
        shutil.copy2(RAIZ + 'Content/EclipseZero/Data/Heroes/DA_Hero_Kael_V2.uasset', BAK + 'DA_Hero_Kael_V2.uasset')
        r['backup'] = BAK + 'DA_Hero_Kael_V2.uasset'
    if not os.path.exists(MEMO):
        json.dump({'listas': {k: [p.get_path_name() if p else None for p in v] for k, v in listas.items()},
                   'armor_mesh': r['armor_mesh_antes']}, open(MEMO, 'w', encoding='utf-8'), indent=1)
    r['parametros'] = {}
    for velhos, novo in TROCAS:
        mi_o = next((EAL.load_asset(B + v + '/MI_Kael_' + v) for v in velhos if EAL.does_asset_exist(B + v + '/MI_Kael_' + v)), None)
        mi_n = EAL.load_asset(B + novo + '/MI_Kael_' + novo) if EAL.does_asset_exist(B + novo + '/MI_Kael_' + novo) else None
        if mi_o and mi_n:
            c = {}
            for p in mi_o.get_editor_property('scalar_parameter_values'):
                n = str(p.get_editor_property('parameter_info').get_editor_property('name'))
                MEL.set_material_instance_scalar_parameter_value(mi_n, n, p.get_editor_property('parameter_value'))
                c[n] = round(p.get_editor_property('parameter_value'), 3)
            for p in mi_o.get_editor_property('vector_parameter_values'):
                n = str(p.get_editor_property('parameter_info').get_editor_property('name'))
                v = p.get_editor_property('parameter_value')
                MEL.set_material_instance_vector_parameter_value(mi_n, n, v)
                c[n] = [round(v.r, 3), round(v.g, 3), round(v.b, 3)]
            MEL.update_material_instance(mi_n)
            EAL.save_loaded_asset(mi_n, False)
            r['parametros'][novo] = c
        nomes_velhos = {'SKM_Kael_' + v for v in velhos}
        for prop, lst in listas.items():
            listas[prop] = [novos[novo] if (p and p.get_name() in nomes_velhos) else p for p in lst]
    for prop, lst in listas.items():
        ficha.set_editor_property(prop, lst)
    if am:
        ficha.set_editor_property('armor_mesh', None)
    r['salvo'] = EAL.save_asset(FICHA, only_if_is_dirty=False)
elif modo == 'voltar':
    if not os.path.exists(MEMO):
        print('EZ_CALCA_KAEL ' + json.dumps({'erro': 'sem memo: nada a voltar'}))
        raise SystemExit
    m = json.load(open(MEMO, encoding='utf-8'))
    for prop, caminhos in m['listas'].items():
        ficha.set_editor_property(prop, [EAL.load_asset(c.split('.')[0]) if c else None for c in caminhos])
    ficha.set_editor_property('armor_mesh', EAL.load_asset(m['armor_mesh'].split('.')[0]) if m['armor_mesh'] else None)
    r['salvo'] = EAL.save_asset(FICHA, only_if_is_dirty=False)
ficha = EAL.load_asset(FICHA)
r['depois'] = {k: nomes(ficha.get_editor_property(k)) for k in listas}
am = ficha.get_editor_property('armor_mesh')
r['armor_mesh_depois'] = am.get_path_name() if am else None
print('EZ_CALCA_KAEL ' + json.dumps(r, ensure_ascii=False))
