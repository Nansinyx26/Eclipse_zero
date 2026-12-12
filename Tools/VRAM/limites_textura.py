"""Limites de textura da etapa 2 (decisões do usuário de 2026-12-05, registradas no ESTADO_ATUAL.md).
Rodar com o PIE PARADO:
    python -I Tools/UnrealRemote/ez_remote.py Tools/VRAM/limites_textura.py listar    # só mostra o que mudaria
    python -I Tools/UnrealRemote/ez_remote.py Tools/VRAM/limites_textura.py aplicar
    python -I Tools/UnrealRemote/ez_remote.py Tools/VRAM/limites_textura.py voltar    # restaura os limites do JSON
Regras (primeira que casar com o caminho):
- Kael (Characters/Heroes/Kael/, Weapons/Kael/): 4096.
- NPCs, inimigos e fauna: 2048.
- Cenário e props (Environment/Ground/, GV_FreeShrubsPack, Environments/Props/): 1024.
Muda SÓ o Maximum Texture Size, e só quando a imagem é maior que o limite e o limite atual é maior (nunca aumenta).
Não mexe em grupo, streaming nem mipmaps. Pula: texturas sem mipmaps (dados de vento VecT do GV, que quebram se
reduzidas), texturas virtuais (pele 8K do MetaHuman: o VT só carrega os blocos visíveis) e GV_FreeShrubsPack/Demo/. A imagem
original continua no asset; os limites antigos ficam em Saved/VRAM/texturas_antes.json. Imprime EZ_TEX {json}.
Fora daqui: muralhas/prédios do refinamento AAA (Buildings/) e os outros heróis (sem decisão).
"""
import json
import os
import sys

import unreal

a = sys.argv[1:] or ['listar']
AR = unreal.AssetRegistryHelpers.get_asset_registry()
SAVED = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_saved_dir()) + 'VRAM/'
JSON = SAVED + 'texturas_antes.json'
E = '/Game/EclipseZero/'
REGRAS = [
    (E + 'Characters/Heroes/Kael/', 4096),
    (E + 'Weapons/Kael/', 4096),
    (E + 'NPCs/', 2048),
    (E + 'Characters/Enemies/', 2048),
    (E + 'Characters/Fauna/', 2048),
    (E + 'Environment/Ground/', 1024),
    ('/Game/GV_FreeShrubsPack/', 1024),
    (E + 'Environments/Props/', 1024),
]
r = {'erros': [], 'mudancas': [], 'por_regra': {}, 'sem_mip_grandes': []}
if ('aplicar' in a or 'voltar' in a) and unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world():
    print('EZ_TEX ' + json.dumps({'erros': ['PIE rodando: pare o Play antes de aplicar/voltar']}))
    raise SystemExit


def regra(p):
    for x in REGRAS:
        if p.startswith(x[0]):
            return x
    return None


def dims(d):
    t = str(d.get_tag_value('Dimensions') or '')
    try:
        w, h = t.split('x')[:2]
        return max(int(float(w)), int(float(h)))
    except Exception:
        return 0


if 'voltar' in a:
    antes = json.load(open(JSON, encoding='utf-8'))
    pk = []
    for p, v in antes.items():
        t = unreal.load_asset(p)
        if not t:
            r['erros'].append('ausente: ' + p)
            continue
        t.set_editor_property('max_texture_size', v['max'])
        pk.append(t.get_outermost())
    r['salvo'] = unreal.EditorLoadingAndSavingUtils.save_packages(pk, True) if pk else None
    r['voltou'] = len(pk)
    print('EZ_TEX ' + json.dumps(r, ensure_ascii=False))
    raise SystemExit

filtro = unreal.ARFilter(package_paths=['/Game/EclipseZero', '/Game/GV_FreeShrubsPack'], recursive_paths=True,
                         class_paths=[unreal.TopLevelAssetPath('/Script/Engine', 'Texture2D')])
antes = json.load(open(JSON, encoding='utf-8')) if os.path.exists(JSON) else {}
pk = []
for d in AR.get_assets(filtro):
    p = str(d.package_name)
    x = regra(p + '/')
    if not x or '/Demo/' in p:  # manequim de demonstração do GV não aparece no jogo
        continue
    lado = dims(d)
    c = r['por_regra'].setdefault(x[0].replace(E, ''), {'texturas': 0, 'mudam': 0})
    c['texturas'] += 1
    if lado <= x[1]:
        continue
    t = unreal.load_asset(p)
    if not t:
        r['erros'].append('nao carregou: ' + p)
        continue
    lim = t.get_editor_property('max_texture_size')
    if t.get_editor_property('mip_gen_settings') == unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS:
        r['sem_mip_grandes'].append([p.replace(E, ''), lado])  # dados (vento VecT): reduzir quebra; não mexe
        continue
    if t.get_editor_property('virtual_texture_streaming'):
        r.setdefault('virtuais', []).append([p.replace(E, ''), lado])  # VT carrega só os blocos visíveis; não mexe
        continue
    if lim != 0 and lim <= x[1]:
        continue
    c['mudam'] += 1
    r['mudancas'].append([p.replace(E, ''), lado, lim, x[1]])
    if 'aplicar' in a:
        antes.setdefault(p, {'max': lim})
        t.set_editor_property('max_texture_size', x[1])
        pk.append(t.get_outermost())
if 'aplicar' in a and pk:
    os.makedirs(SAVED, exist_ok=True)
    json.dump(antes, open(JSON, 'w', encoding='utf-8'), indent=1)
    r['salvo'] = unreal.EditorLoadingAndSavingUtils.save_packages(pk, True)
r['total_mudam'] = len(r['mudancas'])
print('EZ_TEX ' + json.dumps(r, ensure_ascii=False))
