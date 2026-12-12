"""Troca, nos atores do mundo, a malha REDUZIDA de uma estrutura pela versão HD (refinamento AAA P3/P4), com backup.
Roda no editor com o PIE PARADO e o L_Eclipse_Mundo aberto:
    python -I Tools/UnrealRemote/ez_remote.py Tools/Predios/trocar_hd.py listar  <id> [<id> ...]
    python -I Tools/UnrealRemote/ez_remote.py Tools/Predios/trocar_hd.py preparar <id> [<id> ...]
    python -I Tools/UnrealRemote/ez_remote.py Tools/Predios/trocar_hd.py trocar  <id> [<id> ...]
    python -I Tools/UnrealRemote/ez_remote.py Tools/Predios/trocar_hd.py voltar  <Saved/Backups/predios_hd/troca_*.json>
listar   : quem usa a reduzida e a HD (atores, pacotes) e a colisão das duas malhas; não muda nada.
preparar : só nos assets HD: texturas com max_texture_size 1024 (decisão do usuário 2026-12-05: cenário em 1024;
           reversível, a fonte fica no asset) e colisão igual à da reduzida (a colisão complexa vem da malha
           reduzida via complex_collision_mesh: milhões de triângulos não entram na física). Salva os assets.
trocar   : copia os pacotes dos atores (World Partition: um .uasset por ator) para Saved/Backups/predios_hd/<data>/,
           grava a lista troca_<data>.json, troca a malha nos componentes (só onde a malha é a reduzida) e salva só
           esses pacotes. A malha reduzida e os assets originais NÃO mudam.
voltar   : põe de volta a malha antiga em cada componente da lista e salva.
Imprime TROCA_HD {json}.
"""
import datetime
import json
import os
import shutil
import sys

import unreal

sys.stdout.reconfigure(encoding='utf-8')
EAL = unreal.EditorAssetLibrary
EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
SMS = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
MEL = unreal.MaterialEditingLibrary
RAIZ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
BACKUP = RAIZ + 'Saved/Backups/predios_hd/'
TEX_MAX = 1024
a = sys.argv[1:]
acao = a[0] if a else 'listar'
r = {'acao': acao, 'erros': []}
if unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world():
    print('TROCA_HD ' + json.dumps({'erros': ['PIE rodando: pare o Play antes']}))
    raise SystemExit


def caminhos(eid):
    return ('/Game/EclipseZero/Buildings/Estruturas/%s/SM_%s' % (eid, eid),
            '/Game/EclipseZero/Buildings/Estruturas_HD/%s/SM_%s_HD' % (eid, eid))


def colisao(sm):
    bs = sm.get_editor_property('body_setup')
    cc = sm.get_editor_property('complex_collision_mesh')
    return {'simples': SMS.get_simple_collision_count(sm),
            'flag': str(bs.get_editor_property('collision_trace_flag')).split('.')[-1] if bs else None,
            'complexa_de': cc.get_name() if cc else None}


def usos(sm):
    """Componentes do mundo com esta malha (fora da área de comparação, que fica como está)."""
    out = []
    for x in EAS.get_all_level_actors():
        if 'EZ_TesteAAA_Predio' in [str(t) for t in x.tags]:
            continue
        for c in x.get_components_by_class(unreal.StaticMeshComponent):
            if c.static_mesh == sm:
                out.append((x, c))
    return out


def arquivo(pacote):
    return RAIZ + 'Content/' + pacote[len('/Game/'):] + '.uasset' if pacote.startswith('/Game/') else None


def carregar(ids):
    """World Partition: só atores CARREGADOS aparecem no editor (os prédios da Metrópole e de Carmesin costumam estar
    descarregados; só os HLOD ficam). Carrega pelos descritores os atores cujo rótulo é <zona>_<id> (padrão dos
    construtores Tools/Mundo/construir_*.py). Devolve os guids carregados agora (para descarregar no fim)."""
    import re
    padroes = [re.compile(r'(^|_)%s(_\d+)?$' % re.escape(eid)) for eid in ids]
    try:
        descs = unreal.WorldPartitionBlueprintLibrary.get_actor_descs()
    except Exception as ex:
        r['erros'].append('descritores: %s' % ex)
        return []
    ja = {x.get_actor_label() for x in EAS.get_all_level_actors()}
    guids, rot = [], []
    for d in descs:
        lb = str(d.get_editor_property('label'))
        if any(p.search(lb) for p in padroes) and lb not in ja:
            guids.append(d.get_editor_property('guid'))
            rot.append(lb)
    if guids:
        unreal.WorldPartitionBlueprintLibrary.load_actors(guids)
    r['carregados_agora'] = rot
    return guids


def descarregar(guids):
    if guids:
        try:
            unreal.WorldPartitionBlueprintLibrary.unload_actors(guids)
            r['descarregados'] = len(guids)
        except Exception as ex:
            r['erros'].append('descarregar: %s' % ex)


if acao == 'listar':
    carregados = carregar(a[1:])
    r['pecas'] = {}
    for eid in a[1:]:
        red_p, hd_p = caminhos(eid)
        red, hd = EAL.load_asset(red_p), (EAL.load_asset(hd_p) if EAL.does_asset_exist(hd_p) else None)
        p = {'reduzida': colisao(red) if red else None, 'hd': colisao(hd) if hd else None}
        p['usos_reduzida'] = [[x.get_actor_label(), x.get_package().get_name(), c.get_name(),
                               [round(v, 2) for v in (c.get_world_scale().x, c.get_world_scale().z)],
                               [round(v / 100, 1) for v in (x.get_actor_location().x, x.get_actor_location().y,
                                                            x.get_actor_location().z)]]
                              for x, c in usos(red)] if red else []
        p['usos_hd'] = [x.get_actor_label() for x, c in usos(hd)] if hd else []
        r['pecas'][eid] = p
    descarregar(carregados)

elif acao == 'preparar':
    r['pecas'] = {}
    for eid in a[1:]:
        red_p, hd_p = caminhos(eid)
        red, hd = EAL.load_asset(red_p), EAL.load_asset(hd_p)
        if not red or not hd:
            r['erros'].append('%s: falta %s' % (eid, 'reduzida' if not red else 'HD'))
            continue
        p = {'texturas': []}
        for s in hd.get_editor_property('static_materials'):
            mi = s.get_editor_property('material_interface')
            if not isinstance(mi, unreal.MaterialInstance):
                continue
            for n in MEL.get_texture_parameter_names(mi):
                t = MEL.get_material_instance_texture_parameter_value(mi, n)
                # só as texturas da própria HD (não mexe nas padrão do plugin glTF)
                if t and t.get_path_name().startswith('/Game/EclipseZero/Buildings/Estruturas_HD/%s/' % eid):
                    antes = t.get_editor_property('max_texture_size')
                    if antes != TEX_MAX:
                        t.set_editor_property('max_texture_size', TEX_MAX)
                        EAL.save_loaded_asset(t, False)
                    p['texturas'].append([t.get_name(), t.blueprint_get_size_x(), antes, TEX_MAX])
        # colisão: complexa a partir da reduzida (mesma forma e espaço, ±0,7 cm) e a mesma regra de traço
        hd.set_editor_property('complex_collision_mesh', red)
        bs_r, bs_h = red.get_editor_property('body_setup'), hd.get_editor_property('body_setup')
        if bs_r and bs_h:
            bs_h.set_editor_property('collision_trace_flag', bs_r.get_editor_property('collision_trace_flag'))
        p['salvo'] = EAL.save_loaded_asset(hd, False)
        p['colisao_hd'] = colisao(hd)
        p['colisao_reduzida'] = colisao(red)
        r['pecas'][eid] = p

elif acao == 'trocar':
    data = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
    pasta = BACKUP + data + '/'
    lista, pacotes, feitos = [], {}, set()
    carregados = carregar(a[1:])
    for eid in a[1:]:
        red_p, hd_p = caminhos(eid)
        red, hd = EAL.load_asset(red_p), (EAL.load_asset(hd_p) if EAL.does_asset_exist(hd_p) else None)
        if not red or not hd:
            r['erros'].append('%s: falta %s' % (eid, 'reduzida' if not red else 'HD'))
            continue
        for x, c in usos(red):
            pk = x.get_package()
            nome = pk.get_name()
            f = arquivo(nome)
            if nome not in feitos:            # backup do pacote ANTES de mudar
                if f and os.path.exists(f):
                    dst = pasta + nome[len('/Game/'):] + '.uasset'
                    os.makedirs(os.path.dirname(dst), exist_ok=True)
                    shutil.copy2(f, dst)
                else:
                    r['erros'].append('sem arquivo para backup: %s (%s)' % (nome, x.get_actor_label()))
                    continue
                feitos.add(nome)
            c.set_static_mesh(hd)
            lista.append({'id': eid, 'ator': x.get_path_name(), 'rotulo': x.get_actor_label(), 'componente': c.get_name(),
                          'pacote': nome, 'antes': red_p, 'depois': hd_p})
            pacotes[nome] = pk
    os.makedirs(pasta, exist_ok=True)
    js = BACKUP + 'troca_' + data + '.json'
    json.dump({'data': data, 'backup_pacotes': pasta, 'trocas': lista}, open(js, 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1)
    r['salvo'] = unreal.EditorLoadingAndSavingUtils.save_packages(list(pacotes.values()), False) if pacotes else None
    descarregar(carregados)
    r['lista'] = js
    r['trocas'] = len(lista)
    r['por_id'] = {}
    for t in lista:
        r['por_id'][t['id']] = r['por_id'].get(t['id'], 0) + 1

elif acao == 'voltar':
    js = a[1] if os.path.isabs(a[1]) else RAIZ + a[1]
    d = json.load(open(js, encoding='utf-8'))
    carregados = carregar(sorted({t['id'] for t in d['trocas']}))
    por_ator = {x.get_path_name(): x for x in EAS.get_all_level_actors()}
    pacotes, n = {}, 0
    for t in d['trocas']:
        x = por_ator.get(t['ator'])
        if not x:
            r['erros'].append('ator não carregado: ' + t['rotulo'])
            continue
        antes = EAL.load_asset(t['antes'])
        for c in x.get_components_by_class(unreal.StaticMeshComponent):
            if c.get_name() == t['componente']:
                c.set_static_mesh(antes)
                n += 1
                pacotes[x.get_package().get_name()] = x.get_package()
    r['salvo'] = unreal.EditorLoadingAndSavingUtils.save_packages(list(pacotes.values()), False) if pacotes else None
    descarregar(carregados)
    r['voltaram'] = n

print('TROCA_HD ' + json.dumps(r, ensure_ascii=False))
