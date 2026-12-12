"""Elmo do Kael sem movimento (2026-12-06, pedido do usuário: "só ele surgindo já tá bom").
    MSYS_NO_PATHCONV=1 python -I Tools/UnrealRemote/ez_remote.py Tools/ArmorPipeline/ue_elmo_sem_anim.py usar|voltar|estado
- usar: backup do DA_Hero_Kael_V2.uasset em Saved/Backups/elmo_sem_anim_2026-12-06/ e HelmetAnim = nenhum.
  Sem HelmetAnim, AEZHeroCharacter::ToggleHelmet chama BeginHelmetForm na hora: o elmo se materializa
  (parâmetro "Formacao" em HelmetFormSeconds) e o efeito HelmetFormFx/HelmetEvaporateFx toca, sem as mãos irem à cabeça.
  Liga também HelmetEvaporateFx = NS_Kael_Elmo_Evaporar (partículas ao tirar) se estiver vazio.
  O caminho da animação anterior fica em anim_anterior.json (para "voltar").
- voltar: devolve a animação anterior (o arquivo de backup também pode ser copiado de volta com o editor fechado).
PIE precisa estar parado. Imprime EZ_ELMO_SEM_ANIM {json}.
"""
import json
import os
import shutil
import sys

import unreal

sys.stdout.reconfigure(encoding="utf-8")
EAL = unreal.EditorAssetLibrary
RAIZ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
FICHA = '/Game/EclipseZero/Data/Heroes/DA_Hero_Kael_V2'
BK_DIR = RAIZ + 'Saved/Backups/elmo_sem_anim_2026-12-06/'
MEMO = BK_DIR + 'anim_anterior.json'
FX_EVAPORAR = '/Game/EclipseZero/VFX/Kael/NS_Kael_Elmo_Evaporar'
modo = sys.argv[1] if len(sys.argv) > 1 else 'estado'
r = {'modo': modo}

if unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world():
    print('EZ_ELMO_SEM_ANIM ' + json.dumps({'erro': 'PIE rodando: pare antes'}))
    raise SystemExit

d = EAL.load_asset(FICHA)


def estado():
    a = d.get_editor_property('helmet_anim')
    fx1 = d.get_editor_property('helmet_form_fx')
    fx2 = d.get_editor_property('helmet_evaporate_fx')
    return {'helmet_anim': a.get_path_name() if a else None,
            'helmet_form_seconds': d.get_editor_property('helmet_form_seconds'),
            'helmet_form_fx': fx1.get_path_name() if fx1 else None,
            'helmet_evaporate_fx': fx2.get_path_name() if fx2 else None}


r['antes'] = estado()
if modo == 'usar':
    os.makedirs(BK_DIR, exist_ok=True)
    arq = RAIZ + 'Content/' + FICHA[len('/Game/'):] + '.uasset'
    bk = BK_DIR + 'DA_Hero_Kael_V2.uasset'
    if not os.path.exists(bk):
        shutil.copy2(arq, bk)
    r['backup'] = bk
    if r['antes']['helmet_anim'] and not os.path.exists(MEMO):
        with open(MEMO, 'w', encoding='utf-8') as f:
            json.dump({'helmet_anim': r['antes']['helmet_anim']}, f)
    d.set_editor_property('helmet_anim', None)
    # partículas ao TIRAR (pedido anterior do usuário: "como se evaporasse"); ao colocar só materializa
    if not r['antes']['helmet_evaporate_fx'] and EAL.does_asset_exist(FX_EVAPORAR):
        d.set_editor_property('helmet_evaporate_fx', EAL.load_asset(FX_EVAPORAR))
        r['fx_evaporar'] = 'ligado'
    r['salvo'] = EAL.save_asset(FICHA, only_if_is_dirty=False)
elif modo == 'voltar':
    if not os.path.exists(MEMO):
        r['erro'] = 'sem anim_anterior.json'
    else:
        with open(MEMO, encoding='utf-8') as f:
            p = json.load(f)['helmet_anim']
        d.set_editor_property('helmet_anim', EAL.load_asset(p.split('.')[0]))
        d.set_editor_property('helmet_evaporate_fx', None)   # antes de 2026-12-06 estava vazio
        r['salvo'] = EAL.save_asset(FICHA, only_if_is_dirty=False)
r['depois'] = estado()
print('EZ_ELMO_SEM_ANIM ' + json.dumps(r, ensure_ascii=False))
