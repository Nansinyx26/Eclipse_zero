"""Nanite nos static meshes pesados que estão no L_Eclipse_Mundo. Rodar com o PIE PARADO:
    python -I Tools/UnrealRemote/ez_remote.py Tools/VRAM/nanite_estaticos.py listar [min_tri]   # padrão 50000
    python -I Tools/UnrealRemote/ez_remote.py Tools/VRAM/nanite_estaticos.py aplicar [min_tri]
Critério: malha usada no nível, LOD0 >= min_tri triângulos, Nanite desligado e nenhum material translúcido (Nanite não
desenha translúcido). Só liga o Nanite (a geometria original fica; o fallback é gerado pela engine). Backup do .uasset
em Saved/VRAM/backup_nanite/<caminho> antes. Imprime EZ_NANITE {json}.
"""
import json
import os
import shutil
import sys

import unreal

a = sys.argv[1:] or ['listar']
MIN = int(a[1]) if len(a) > 1 else 50000
SAVED = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_saved_dir()) + 'VRAM/backup_nanite/'
CONTENT = unreal.Paths.convert_relative_path_to_full(unreal.SystemLibrary.get_project_content_directory())
w = unreal.UnrealEditorSubsystem().get_editor_world()
sms = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
r = {'erros': [], 'min_tri': MIN}
if 'aplicar' in a and unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world():
    print('EZ_NANITE ' + json.dumps({'erros': ['PIE rodando: pare o Play antes de aplicar']}))
    raise SystemExit
uso = {}
for ator in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor):
    for c in ator.get_components_by_class(unreal.StaticMeshComponent):
        m = c.static_mesh
        if m:
            k = m.get_path_name().split('.')[0]
            n = c.get_instance_count() if isinstance(c, unreal.InstancedStaticMeshComponent) else 1
            uso[k] = uso.get(k, 0) + n


def translucido(m):
    for s in m.static_materials:
        mi = s.material_interface
        if mi:
            b = mi.get_base_material()
            if b and b.get_editor_property('blend_mode') in (unreal.BlendMode.BLEND_TRANSLUCENT,
                                                              unreal.BlendMode.BLEND_ADDITIVE,
                                                              unreal.BlendMode.BLEND_MODULATE):
                return True
    return False


lista, pk = [], []
for k, n in uso.items():
    if not k.startswith('/Game/'):
        continue
    m = unreal.load_asset(k)
    if not m:
        continue
    tri = m.get_num_triangles(0)
    ns = m.get_editor_property('nanite_settings')
    if tri < MIN or ns.get_editor_property('enabled'):
        continue
    tr = translucido(m)
    lista.append([k.replace('/Game/', ''), tri, n, tr])
    if 'aplicar' in a and not tr:
        arq = CONTENT + k.replace('/Game/', '') + '.uasset'
        dst = SAVED + k.replace('/Game/', '') + '.uasset'
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        if not os.path.exists(dst):
            shutil.copy2(arq, dst)
        ns.set_editor_property('enabled', True)
        if hasattr(sms, 'set_nanite_settings'):
            sms.set_nanite_settings(m, ns, True)
        else:
            m.set_editor_property('nanite_settings', ns)
        pk.append(m.get_outermost())
lista.sort(key=lambda x: -x[1])
r['candidatas'] = len(lista)
r['tri_total'] = sum(x[1] for x in lista)
r['lista'] = lista[:50]
if pk:
    r['salvo'] = unreal.EditorLoadingAndSavingUtils.save_packages(pk, True)
    r['ligadas'] = len(pk)
print('EZ_NANITE ' + json.dumps(r, ensure_ascii=False))
