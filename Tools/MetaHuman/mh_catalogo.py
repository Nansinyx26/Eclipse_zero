"""Catálogo do criador MetaHuman em runtime (roda no editor):
    python -I Tools/UnrealRemote/ez_remote.py Tools/MetaHuman/mh_catalogo.py bindings <Hair|Eyebrows|Beards|Mustaches>
    python -I Tools/UnrealRemote/ez_remote.py Tools/MetaHuman/mh_catalogo.py catalogo
bindings: cria um GroomBindingAsset de cada groom escolhido (MetaHuman Creator Core Data, já com cards e miniaturas)
          para o rosto montado de cada base -> .../MetaHumans/<Hair|Beards>/Bindings/<base>/<groom>_Binding.
catalogo: grava /Game/EclipseZero/Characters/MetaHumans/Presets/DA_MetaHumanCatalogo (UEZMetaHumanCatalog): bases,
          grooms (índice 0 = "Sem"/"Careca"), paletas, traços do rosto (morphs EZ_<traço>) e poses da prévia.
Imprime MH_CATALOGO {json}.
"""
import json
import sys

import unreal

EAL = unreal.EditorAssetLibrary
RAIZ = '/Game/EclipseZero/Characters/MetaHumans'
CORE = '/MetaHumanCharacter/Optional/Grooms'
BASES = [('masculino', 'Masculino', 'MH_Teste_Masculino'), ('feminino', 'Feminino', 'MH_Teste_Feminino')]

# (tipo no Core Data, pasta de saída, opção 0, [(groom, nome no jogo)])
GROOMS = {
    'Hair': ('Hair', 'Hair', 'Careca', [
        ('Hair_S_Messy', 'Curto bagunçado'), ('Hair_S_BuzzCut', 'Raspado'), ('Hair_S_SlickBack', 'Penteado para trás'),
        ('Hair_S_Casual', 'Casual'), ('Hair_S_Pixie', 'Pixie'), ('Hair_S_PulledBack', 'Preso para trás'),
        ('Hair_S_LowPonytail', 'Rabo baixo'), ('Hair_S_UpdoBraids', 'Coque trançado'), ('Hair_S_Cornrows', 'Tranças rentes'),
        ('Hair_M_BobStraight', 'Chanel liso'), ('Hair_M_Layered', 'Repicado'), ('Hair_M_Mohawk', 'Moicano'),
        ('Hair_L_Straight', 'Longo liso'), ('Hair_L_AfroCurly', 'Crespo volumoso')]),
    'Eyebrows': ('Eyebrows', 'Hair', 'Sem', [
        ('Eyebrows_M_Natural', 'Natural'), ('Eyebrows_M_Fine', 'Finas'), ('Eyebrows_M_Thick', 'Grossas'),
        ('Eyebrows_M_SlightArch', 'Arqueadas'), ('Eyebrows_M_Messy', 'Rebeldes'), ('Eyebrows_S_FlatThin', 'Retas')]),
    'Beards': ('Beard', 'Beards', 'Sem barba', [
        ('Beard_S_Stubble', 'Por fazer'), ('Beard_S_Full', 'Cheia curta'), ('Beard_L_Full', 'Cheia longa'),
        ('Beard_M_Curly', 'Cacheada'), ('Goatee_M_Pointed', 'Cavanhaque'), ('Beard_M_MuttonChops', 'Costeletas'),
        ('Beard_L_Messy', 'Desgrenhada')]),
    'Mustaches': ('Mustache', 'Beards', 'Sem bigode', [
        ('Mustache_S_Full', 'Cheio'), ('Mustache_L_Handlebar', 'Guidão'), ('Mustache_M_Gunslinger', 'Pistoleiro'),
        ('Mustache_S_Horseshoe', 'Ferradura'), ('Mustache_S_PencilThin', 'Fino')]),
}


def lin(r, g, b):
    """Cor sRGB (0..1) -> linear, como o material espera."""
    f = lambda c: c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return unreal.LinearColor(f(r), f(g), f(b), 1.0)


# Pele: multiplica a cor assada (base clara). Olhos: multiplica a íris clara. Roupa: cor do tecido.
PELE = [('Clara', (1.0, 0.98, 0.96)), ('Rosada', (1.0, 0.93, 0.9)), ('Bege', (0.96, 0.88, 0.8)),
        ('Dourada', (0.9, 0.78, 0.62)), ('Oliva', (0.8, 0.7, 0.56)), ('Morena', (0.68, 0.53, 0.4)),
        ('Escura', (0.5, 0.36, 0.26)), ('Retinta', (0.36, 0.25, 0.18))]
OLHOS = [('Natural', (1.0, 1.0, 1.0)), ('Azul', (0.5, 0.72, 1.0)), ('Verde', (0.58, 0.85, 0.5)),
         ('Castanho', (0.55, 0.36, 0.2)), ('Âmbar', (1.0, 0.72, 0.3)), ('Cinza', (0.78, 0.8, 0.84)),
         ('Violeta', (0.72, 0.5, 1.0)), ('Carmesim', (0.95, 0.22, 0.22))]
CABELO = [('Preto', 1.0, 0.1), ('Castanho escuro', 0.78, 0.2), ('Castanho', 0.55, 0.3), ('Ruivo', 0.35, 0.95),
          ('Loiro', 0.2, 0.3), ('Platinado', 0.04, 0.08)]
ROUPA = [('Linho', (0.86, 0.8, 0.7)), ('Carmesim', (0.55, 0.08, 0.1)), ('Noite', (0.1, 0.12, 0.2)),
         ('Musgo', (0.27, 0.36, 0.2)), ('Couro', (0.42, 0.27, 0.15)), ('Cinza', (0.46, 0.46, 0.48)),
         ('Ouro', (0.78, 0.62, 0.26)), ('Púrpura', (0.36, 0.16, 0.46))]
TRACOS = [('nariz', 'Nariz'), ('boca', 'Boca'), ('olhos', 'Olhos'), ('sobrancelhas', 'Sobrancelhas'),
          ('mandibula', 'Mandíbula'), ('queixo', 'Queixo'), ('largura', 'Largura do rosto')]
POSES = ['MM_Idle_MH', 'MF_Unarmed_Walk_Fwd_MH', 'MF_Unarmed_Jog_Fwd_MH', 'MM_Attack_01_MH', 'MM_ChargedAttack_MH']


def achar(prefixo, nome, classe):
    for p in EAL.list_assets(prefixo, recursive=True):
        if p.split('.')[-1] == nome and str(EAL.find_asset_data(p).asset_class_path.asset_name) == classe:
            return p
    return None


def miniatura(tipo, groom):
    alvo = groom.lower() + '_thumb'
    for p in EAL.list_assets('%s/Thumbnails/%s' % (CORE, tipo), recursive=False):
        if p.split('.')[-1].lower() == alvo:
            return p
    return None


def rosto(base):
    return EAL.load_asset('%s/Heroes/%s/Face/SKM_%s_FaceMesh' % (RAIZ, base, base))


def pasta_binding(saida, base):
    return '%s/%s/Bindings/%s' % (RAIZ, saida, base)


def fazer_bindings(categoria, r):
    tipo, saida, _, lista = GROOMS[categoria]
    feitos, erros = 0, []
    for groom, _ in lista:
        caminho = achar(CORE + '/GroomAssets', groom, 'GroomAsset')
        if not caminho:
            erros.append(groom + ': groom ausente')
            continue
        g = EAL.load_asset(caminho)
        for _, _, base in BASES:
            destino = '%s/%s_Binding' % (pasta_binding(saida, base), groom)
            if EAL.does_asset_exist(destino):
                feitos += 1
                continue
            b = unreal.GroomLibrary.create_new_groom_binding_asset_with_path(destino, g, rosto(base), 100, None, 0)
            if b:
                EAL.save_loaded_asset(b, False)
                feitos += 1
            else:
                erros.append('%s/%s: falhou' % (base, groom))
    r['bindings'] = {categoria: feitos}
    r['erros'] = erros


def texto(t):
    return unreal.Text(t)


def cor(nome, c, melanina=0.5, vermelhidao=0.2):
    s = unreal.EZMHColor()
    s.set_editor_property('name', texto(nome))
    s.set_editor_property('color', c)
    s.set_editor_property('melanin', melanina)
    s.set_editor_property('redness', vermelhidao)
    return s


def fazer_catalogo(r):
    pasta = RAIZ + '/Presets'
    da = EAL.load_asset(pasta + '/DA_MetaHumanCatalogo')
    if not da:
        f = unreal.DataAssetFactory()
        f.set_editor_property('data_asset_class', unreal.EZMetaHumanCatalog)
        da = unreal.AssetToolsHelpers.get_asset_tools().create_asset('DA_MetaHumanCatalogo', pasta, unreal.EZMetaHumanCatalog, f)
    faltando = []
    bases = []
    for bid, nome, base in BASES:
        s = unreal.EZMHBase()
        s.set_editor_property('id', bid)
        s.set_editor_property('name', texto(nome))
        cls = EAL.load_blueprint_class('%s/Heroes/%s/BP_%s' % (RAIZ, base, base))
        if not cls:
            faltando.append('BP_' + base)
        s.set_editor_property('blueprint', cls)
        bases.append(s)
    da.set_editor_property('bases', bases)
    contagem = {}
    for categoria, prop in (('Hair', 'hairs'), ('Eyebrows', 'eyebrows'), ('Beards', 'beards'), ('Mustaches', 'mustaches')):
        tipo, saida, nada, lista = GROOMS[categoria]
        itens = []
        vazio = unreal.EZMHGroom()
        vazio.set_editor_property('name', texto(nada))
        itens.append(vazio)
        for groom, rotulo in lista:
            caminho = achar(CORE + '/GroomAssets', groom, 'GroomAsset')
            bindings = [EAL.load_asset('%s/%s_Binding' % (pasta_binding(saida, base), groom)) for _, _, base in BASES]
            if not caminho or not all(bindings):
                faltando.append(groom)
                continue
            s = unreal.EZMHGroom()
            s.set_editor_property('name', texto(rotulo))
            s.set_editor_property('groom', EAL.load_asset(caminho))
            s.set_editor_property('bindings', bindings)
            m = miniatura(tipo, groom)
            if m:
                s.set_editor_property('thumbnail', EAL.load_asset(m))
            itens.append(s)
        da.set_editor_property(prop, itens)
        contagem[prop] = len(itens)
    da.set_editor_property('skin_tones', [cor(n, lin(*c)) for n, c in PELE])
    da.set_editor_property('eye_colors', [cor(n, lin(*c)) for n, c in OLHOS])
    da.set_editor_property('hair_colors', [cor(n, unreal.LinearColor(1, 1, 1, 1), m, v) for n, m, v in CABELO])
    da.set_editor_property('cloth_colors', [cor(n, lin(*c)) for n, c in ROUPA])
    feats = []
    for tid, nome in TRACOS:
        s = unreal.EZMHFeature()
        s.set_editor_property('id', tid)
        s.set_editor_property('name', texto(nome))
        s.set_editor_property('morph', 'EZ_' + tid)
        feats.append(s)
    da.set_editor_property('features', feats)
    anims = []
    for a in POSES:
        obj = EAL.load_asset('%s/Animation/%s' % (RAIZ, a))
        if obj:
            anims.append(obj)
        else:
            faltando.append(a)
    da.set_editor_property('preview_anims', anims)
    EAL.save_loaded_asset(da, False)
    contagem.update({'bases': len(bases), 'pele': len(PELE), 'olhos': len(OLHOS), 'cabelo_cores': len(CABELO),
                     'roupa': len(ROUPA), 'tracos': len(feats), 'poses': len(anims)})
    r['catalogo'] = contagem
    r['faltando'] = faltando


r = {'modo': sys.argv[1]}
if sys.argv[1] == 'bindings':
    fazer_bindings(sys.argv[2], r)
else:
    fazer_catalogo(r)
print('MH_CATALOGO ' + json.dumps(r, ensure_ascii=False))
