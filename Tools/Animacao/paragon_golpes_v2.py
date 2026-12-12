"""Golpes de espada do Paragon no Kael v2 (corpo MetaHuman); roda no editor com ou sem PIE (não usa o
EditorAssetLibrary, que recusa tudo durante o PIE; com o PIE rodando a ficha muda na hora):
    python -I Tools/UnrealRemote/ez_remote.py Tools/Animacao/paragon_golpes_v2.py [redirecionar] [ligar] [voltar]
Motivo: a v2 ficou com os golpes do manequim (socos MM_Attack_*_MH) porque os golpes do Paragon do Kael antigo estavam no
kael_rig (sem dedos). Aqui eles saem DIRETO dos originais do pacote "Paragon animations retargeted to Manny" (esqueleto do
manequim, com dedos fechados no cabo) para o corpo do Kael v2, pelo mesmo RTG_Mannequin_MetaHuman dos MM_*_MH.
- redirecionar: /Game/EclipseZero/Animations/Paragon/<Heroi>/Manny/... -> /Game/EclipseZero/Animations/Paragon/<Heroi>/MH/
  <nome>_MH (pasta nova; originais intactos).
- ligar: DA_Hero_Kael_V2 recebe o mesmo mapeamento do Kael antigo (ligar_paragon_kael.py: golpe pelo movimento medido),
  guarda de combate (Kwang Idle), dano e morte (Greystone); thrust = A_Kael_thrust_MH. Backup do .uasset e dos valores em
  Saved/Animacao/golpes_v2/ (uma vez). Janelas de acerto (AttackHitWindows) não mudam: mesmas animações, mesmos tempos.
- voltar: restaura os valores do JSON.
Imprime EZ_GOLPES_V2 {json}.
"""
import json
import os
import shutil
import sys

import unreal

a = sys.argv[1:] or ['redirecionar', 'ligar']
P = '/Game/EclipseZero/Animations/Paragon/'
FICHA = '/Game/EclipseZero/Data/Heroes/DA_Hero_Kael_V2'
CORPO = '/Game/EclipseZero/Characters/Heroes/Kael/MetaHuman/MHC_Kael_Veyron_Corpo/MHC_Kael_Veyron_Corpo/Body/SKM_MHC_Kael_Veyron_Corpo_BodyMesh'
RTG = '/Game/EclipseZero/Characters/MetaHumans/Animation/RTG_Mannequin_MetaHuman'
FONTES = {  # heroi -> subcaminhos em Manny/
    'GreystoneManny': ['Attack/Attack_C_Fast', 'Attack/Attack_B_Slow', 'Attack/Attack_A_Fast', 'Ability/Ability_E',
                       'Attack/Attack_C_Med', 'Attack/Attack_A_Slow', 'Ability/Ability_R', 'HitReact_Front', 'Death'],
    'KwangManny': ['Attack/PrimaryAttack_A_Slow', 'Attack/PrimaryAttack_C_Slow', 'Attack/PrimaryAttack_D_Slow',
                   'Ability/Ability_R', 'Idle'],
}
G = P + 'GreystoneManny/MH/'
K = P + 'KwangManny/MH/'
GOLPES = {
    'light1': G + 'Attack_C_Fast_MH', 'light2': G + 'Attack_B_Slow_MH', 'light3': G + 'Attack_A_Fast_MH',
    'uppercut': K + 'PrimaryAttack_A_Slow_MH', 'slam': G + 'Ability_E_MH', 'heavy': K + 'PrimaryAttack_C_Slow_MH',
    'charged': G + 'Attack_C_Med_MH', 'reverse': K + 'PrimaryAttack_D_Slow_MH', 'wave': G + 'Attack_A_Slow_MH',
    'spin': K + 'Ability_R_MH', 'finisher': G + 'Ability_R_MH',
    'thrust': '/Game/EclipseZero/Animations/Kael/Espada_MH/A_Kael_thrust_MH',
}
OUTROS = {'combat_idle_anim': K + 'Idle_MH', 'hit_anim': G + 'HitReact_Front_MH', 'death_anim': G + 'Death_MH'}
CAMPOS = ('attack_anims', 'light_attack_anims', 'heavy_attack_anim', 'charged_attack_anim') + tuple(OUTROS)
SAVED = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_saved_dir()) + 'Animacao/golpes_v2/'
r = {'erros': []}
AR = unreal.AssetRegistryHelpers.get_asset_registry()


def salvar(obj):
    unreal.EditorLoadingAndSavingUtils.save_packages([obj.get_outermost()], True)


corpo = unreal.load_asset(CORPO)
esq = corpo.get_editor_property('skeleton')


def carregar(c):
    x = unreal.load_asset(c)
    if not x:
        r['erros'].append('ausente: ' + c)
    elif x.get_editor_property('skeleton') != esq:
        r['erros'].append('esqueleto errado: ' + c)
        return None
    return x


if 'redirecionar' in a:
    manny = unreal.load_asset('/Game/Characters/Mannequins/Meshes/SKM_Manny_Simple')
    rtg = unreal.load_asset(RTG)
    r['novas'] = []
    for heroi, itens in FONTES.items():
        dados = []
        for i in itens:
            c = P + heroi + '/Manny/' + i
            d = AR.get_asset_by_object_path(c + '.' + c.split('/')[-1])
            if d and d.is_valid():
                dados.append(d)
            else:
                r['erros'].append('fonte ausente: %s/%s' % (heroi, i))
        novos = unreal.IKRetargetBatchOperation.duplicate_and_retarget(dados, manny, corpo, rtg, '', '', '', '_MH',
                                                                      P + heroi + '/MH', False, True, True)
        r['novas'] += [str(n.get_editor_property('package_name')).replace(P, '') for n in novos]
        pacotes = [unreal.load_package(str(n.get_editor_property('package_name'))) for n in novos]
        unreal.EditorLoadingAndSavingUtils.save_packages([x for x in pacotes if x], True)

if 'ligar' in a or 'voltar' in a:
    da = unreal.load_asset(FICHA)
    os.makedirs(SAVED, exist_ok=True)
    arq = unreal.Paths.convert_relative_path_to_full(unreal.SystemLibrary.get_project_content_directory()) + \
        FICHA.replace('/Game/', '') + '.uasset'
    if not os.path.exists(SAVED + os.path.basename(arq)):
        shutil.copy2(arq, SAVED + os.path.basename(arq))
    if not os.path.exists(SAVED + 'antes.json'):
        v = {}
        for c in CAMPOS:
            x = da.get_editor_property(c)
            if c == 'attack_anims':
                v[c] = {str(k): w.get_path_name() for k, w in x.items() if w}
            elif c == 'light_attack_anims':
                v[c] = [w.get_path_name() for w in x if w]
            else:
                v[c] = x.get_path_name() if x else None
        json.dump(v, open(SAVED + 'antes.json', 'w', encoding='utf-8'), indent=1)
    if 'voltar' in a:
        v = json.load(open(SAVED + 'antes.json', encoding='utf-8'))
        L = lambda p: unreal.load_asset(p) if p else None  # noqa: E731
        da.set_editor_property('attack_anims', {unreal.Name(k): L(p) for k, p in v['attack_anims'].items()})
        da.set_editor_property('light_attack_anims', [L(p) for p in v['light_attack_anims']])
        for c in ('heavy_attack_anim', 'charged_attack_anim') + tuple(OUTROS):
            da.set_editor_property(c, L(v[c]))
        r['voltou'] = True
    else:
        mapa = {k: carregar(c) for k, c in GOLPES.items()}
        outros = {c: carregar(p) for c, p in OUTROS.items()}
        if r['erros']:
            print('EZ_GOLPES_V2 ' + json.dumps(r, ensure_ascii=False))
            raise SystemExit
        da.set_editor_property('attack_anims', {unreal.Name(k): x for k, x in mapa.items()})
        da.set_editor_property('light_attack_anims', [mapa['light1'], mapa['light2'], mapa['light3']])
        da.set_editor_property('heavy_attack_anim', mapa['heavy'])
        da.set_editor_property('charged_attack_anim', mapa['charged'])
        for c, x in outros.items():
            da.set_editor_property(c, x)
    salvar(da)
    r['ficha'] = {str(k): (w.get_name() if w else None) for k, w in da.get_editor_property('attack_anims').items()}
    for c in ('heavy_attack_anim', 'charged_attack_anim') + tuple(OUTROS):
        x = da.get_editor_property(c)
        r['ficha'][c] = x.get_name() if x else None
print('EZ_GOLPES_V2 ' + json.dumps(r, ensure_ascii=False))
