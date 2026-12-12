"""Abrigo do clima nos INTERIORES da Aurora (taverna, hospedaria, conselho, quartel, viveiro: salas 60 m abaixo do
bairro, construir_cidade.py) no mapa L_Eclipse_Mundo (editor, PIE parado; abre o mapa se preciso):
    python -I Tools/UnrealRemote/ez_remote.py Tools/Clima/abrigo_interiores.py
Cria/atualiza um AEZAmbientZone 'aurora_interiores_abrigo' cobrindo o fundo das salas (ator 'interiores_fundo'):
dentro dele não chove nem cai raio e a MPC_Weather manda umidade/poças/neve 0 (as salas usam os mesmos materiais da
rua). A neblina de altura continua como estava (disable_height_fog = False). Idempotente; salva o pacote do ator.
Mesmo código em construir_cidade.py (construir_interiores), para a cidade reconstruída manter o abrigo.
Imprime ABRIGO {json}."""
import json

import unreal

w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
if w.get_name() != 'L_Eclipse_Mundo':
    unreal.EditorLoadingAndSavingUtils.load_map('/Game/EclipseZero/Maps/L_Eclipse_Mundo')
ATORES = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
r = {}
fundo = None
for d in unreal.WorldPartitionBlueprintLibrary.get_actor_descs():
    if str(d.get_editor_property('label')) == 'interiores_fundo':
        fundo = d.get_editor_property('bounds')
for a in ATORES.get_all_level_actors():
    if a.get_actor_label() == 'aurora_interiores_abrigo':
        ATORES.destroy_actor(a)
        r['antigo_apagado'] = True
if not fundo:
    r['erro'] = 'interiores_fundo não encontrado'
else:
    c = fundo.get_center() if hasattr(fundo, 'get_center') else (fundo.min + fundo.max) * 0.5
    ext = (fundo.max - fundo.min) * 0.5
    z_int = fundo.max.z + 60.0                     # piso das salas (o fundo fica 60 cm abaixo)
    amb = ATORES.spawn_actor_from_class(unreal.EZAmbientZone, unreal.Vector(c.x, c.y, z_int + 400.0))
    amb.get_editor_property('zone').set_box_extent(unreal.Vector(ext.x, ext.y, 1500.0), True)
    amb.set_editor_property('disable_height_fog', False)
    amb.set_actor_label('aurora_interiores_abrigo')
    amb.set_editor_property('tags', [unreal.Name('EZC_aurora'), unreal.Name('aurora_bairro')])
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    r.update({'centro': [round(c.x), round(c.y), round(z_int + 400)], 'meia_caixa': [round(ext.x), round(ext.y), 1500]})
print('ABRIGO ' + json.dumps(r, ensure_ascii=False))
