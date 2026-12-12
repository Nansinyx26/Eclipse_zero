"""Importa o KIT DE MURALHA e cria os materiais PBR (refinamento AAA, prioridade 2; editor, PIE parado):
    python -I Tools/UnrealRemote/ez_remote.py Tools/Muralhas/importar_kit_muralha.py [materiais|<Peca> ...]
Sem argumento faz tudo. "materiais" refaz só os materiais; nomes de peça importam só essas peças, usando as MIs que já
existem (importar em partes evita estourar a VRAM do editor).
Origem: Data/Muralhas/SM_Muralha_*.glb (Tools/Muralhas/gerar_kit_muralha.py). Destino:
/Game/EclipseZero/Buildings/Muralhas/<Peca>/SM_Muralha_<Peca> (Nanite, colisão pela malha, materiais por slot).
Materiais em /Game/EclipseZero/Buildings/Muralhas/Materiais:
  M_EZ_PedraMuralha   mestre de alvenaria: detalhe da textura 4K T_Stone_01 (FC_Coastal) em cinza × cor da pedra
                      (CorA→CorB pelo tom sorteado de cada bloco, UV1.x), sujeira perto do chão (UV1.y), musgo (UV2.x),
                      normal da pedra (NAOR em cor linear, Z reconstruído), rugosidade alta, AO da sujeira × AO da textura
  MI_EZ_Pedra_Aurora  calcário claro e quente (Refúgio da Aurora) · MI_EZ_Pedra_Cinza (cinza envelhecida, vilas)
  MI_EZ_Pedra_Escura  basalto escuro (fortalezas) · MI_EZ_Argamassa (juntas)
  M_EZ_SuperficiePBR  textura + normal + tom, metal e rugosidade: MI_EZ_FerroVelho (T_OldRust), MI_EZ_MadeiraPortao
                      (T_Wood_Walnut)
Imprime KIT_MURALHA {json}."""
import json
import os
import sys

import unreal

EAL = unreal.EditorAssetLibrary
MEL = unreal.MaterialEditingLibrary
AT = unreal.AssetToolsHelpers.get_asset_tools()
SMS = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
RAIZ = 'C:/EclipseZero/EclipseZero_Unreal/EclipseZero/'
BASE = '/Game/EclipseZero/Buildings/Muralhas'
MATS = BASE + '/Materiais'
r = {'erros': [], 'malhas': {}, 'materiais': []}
LC = unreal.LinearColor


def novo_material(nome):
    cam = MATS + '/' + nome
    if EAL.does_asset_exist(cam):
        mat = EAL.load_asset(cam)
        for _ in range(5):
            velhos = list(MEL.get_material_expressions(mat))
            if not velhos:
                break
            for e in velhos:
                MEL.delete_material_expression(mat, e)
        return mat
    return AT.create_asset(nome, MATS, unreal.Material, unreal.MaterialFactoryNew())


def no(mat, cls, x, y, **props):
    e = MEL.create_material_expression(mat, cls, x, y)
    for k, v in props.items():
        e.set_editor_property(k, v)
    return e


def liga(a, sa, b, sb):
    if not MEL.connect_material_expressions(a, sa, b, sb):
        r['erros'].append('ligação %s.%s -> %s.%s' % (a.get_name(), sa, b.get_name(), sb))


def escalar(mat, nome, valor, x, y):
    return no(mat, unreal.MaterialExpressionScalarParameter, x, y, parameter_name=nome, default_value=valor)


def vetor(mat, nome, cor, x, y):
    return no(mat, unreal.MaterialExpressionVectorParameter, x, y, parameter_name=nome, default_value=cor)


def textura(mat, nome, caminho, x, y, normal=False):
    t = EAL.load_asset(caminho)
    e = no(mat, unreal.MaterialExpressionTextureSampleParameter2D, x, y, parameter_name=nome, texture=t)
    if normal:
        e.set_editor_property('sampler_type', unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL)
    return e


def pedra_mestre():
    mat = novo_material('M_EZ_PedraMuralha')
    uv = no(mat, unreal.MaterialExpressionTextureCoordinate, -1600, 0)
    esc = escalar(mat, 'Escala', 0.75, -1600, 100)
    uvm = no(mat, unreal.MaterialExpressionMultiply, -1400, 40)
    liga(uv, '', uvm, 'A'); liga(esc, '', uvm, 'B')
    cor = textura(mat, 'TexCor', '/Game/FC_Coastal_Landscape/Landscape/LandscapeTextures/T_Stone_01_BCD', -1200, -200)
    # T_Stone_01_NAOR NÃO é um normal map comprimido (é cor linear empacotada: R,G = normal XY, B = AO): amostrar
    # como cor linear e reconstruir o Z (com o amostrador Normal o material não compilava; ver BUGS 2026-11-30)
    nor = textura(mat, 'TexNormal', '/Game/FC_Coastal_Landscape/Landscape/LandscapeTextures/T_Stone_01_NAOR', -1200, 300)
    nor.set_editor_property('sampler_type', unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
    liga(uvm, '', cor, 'UVs'); liga(uvm, '', nor, 'UVs')
    # dados por pedra vêm dos UVs extras (a importação descartou as cores de vértice): UV1 = (tom, sujeira), UV2.x = musgo
    uv1 = no(mat, unreal.MaterialExpressionTextureCoordinate, -1400, 650, coordinate_index=1)
    uv2 = no(mat, unreal.MaterialExpressionTextureCoordinate, -1400, 780, coordinate_index=2)
    vtom = no(mat, unreal.MaterialExpressionComponentMask, -1250, 620, r=True, g=False, b=False, a=False)
    vsuj = no(mat, unreal.MaterialExpressionComponentMask, -1250, 700, r=False, g=True, b=False, a=False)
    vmus = no(mat, unreal.MaterialExpressionComponentMask, -1250, 780, r=True, g=False, b=False, a=False)
    liga(uv1, '', vtom, ''); liga(uv1, '', vsuj, ''); liga(uv2, '', vmus, '')
    # detalhe da textura NORMALIZADO pela média (cinza linear médio de T_Stone_01_BCD = 0,26, medido em 2026-12-05):
    # detalhe = lerp(1, cinza / 0,26, Contraste) → a cor média da parede é a cor da pedra (CorA→CorB pelo tom do bloco)
    des = no(mat, unreal.MaterialExpressionDesaturation, -900, -200)
    liga(cor, '', des, '')
    inv = no(mat, unreal.MaterialExpressionConstant, -900, -280, r=1.0 / 0.26)
    dn = no(mat, unreal.MaterialExpressionMultiply, -780, -240)
    liga(des, '', dn, 'A'); liga(inv, '', dn, 'B')
    um = no(mat, unreal.MaterialExpressionConstant, -600, 150, r=1.0)
    contraste = escalar(mat, 'Contraste', 0.7, -780, -320)
    det1 = no(mat, unreal.MaterialExpressionLinearInterpolate, -650, -260)
    liga(um, '', det1, 'A'); liga(dn, '', det1, 'B'); liga(contraste, '', det1, 'Alpha')
    ca = vetor(mat, 'CorA', LC(0.62, 0.57, 0.48, 1), -900, -50)
    cb = vetor(mat, 'CorB', LC(0.48, 0.44, 0.38, 1), -900, 50)
    tom = no(mat, unreal.MaterialExpressionLinearInterpolate, -700, 0)
    liga(ca, '', tom, 'A'); liga(cb, '', tom, 'B'); liga(vtom, '', tom, 'Alpha')
    det = no(mat, unreal.MaterialExpressionMultiply, -600, -150)
    liga(det1, '', det, 'A'); liga(tom, '', det, 'B')
    ganho = escalar(mat, 'Ganho', 1.0, -600, -60)
    base = no(mat, unreal.MaterialExpressionMultiply, -450, -150)
    liga(det, '', base, 'A'); liga(ganho, '', base, 'B')
    # sujeira (perto do chão, juntas de baixo)
    sujo = escalar(mat, 'Sujeira', 0.6, -600, 220)
    fs = no(mat, unreal.MaterialExpressionLinearInterpolate, -450, 150)
    liga(um, '', fs, 'A'); liga(sujo, '', fs, 'B'); liga(vsuj, '', fs, 'Alpha')
    base2 = no(mat, unreal.MaterialExpressionMultiply, -300, -100)
    liga(base, '', base2, 'A'); liga(fs, '', base2, 'B')
    # musgo localizado (mesmo detalhe normalizado)
    mc = vetor(mat, 'CorMusgo', LC(0.16, 0.22, 0.08, 1), -450, 350)
    mdet = no(mat, unreal.MaterialExpressionMultiply, -300, 350)
    liga(mc, '', mdet, 'A'); liga(det1, '', mdet, 'B')
    final = no(mat, unreal.MaterialExpressionLinearInterpolate, -100, -50)
    liga(base2, '', final, 'A'); liga(mdet, '', final, 'B'); liga(vmus, '', final, 'Alpha')
    MEL.connect_material_property(final, '', unreal.MaterialProperty.MP_BASE_COLOR)
    # rugosidade: pedra fosca, musgo mais fosco
    rb = escalar(mat, 'Rugosidade', 0.84, -300, 550)
    rm = no(mat, unreal.MaterialExpressionConstant, -300, 620, r=0.96)
    rl = no(mat, unreal.MaterialExpressionLinearInterpolate, -100, 560)
    liga(rb, '', rl, 'A'); liga(rm, '', rl, 'B'); liga(vmus, '', rl, 'Alpha')
    MEL.connect_material_property(rl, '', unreal.MaterialProperty.MP_ROUGHNESS)
    # normal da pedra: o NAOR é relevo de chão (XY chega a ±0,95); atenua o XY ANTES de reconstruir o Z
    fn = escalar(mat, 'ForcaNormal', 0.4, -1000, 400)
    nrg = no(mat, unreal.MaterialExpressionComponentMask, -1000, 300, r=True, g=True, b=False, a=False)
    liga(nor, '', nrg, '')
    nbs = no(mat, unreal.MaterialExpressionConstantBiasScale, -900, 300, bias=-0.5, scale=2.0)
    liga(nrg, '', nbs, '')
    nxy = no(mat, unreal.MaterialExpressionMultiply, -800, 340)
    liga(nbs, '', nxy, 'A'); liga(fn, '', nxy, 'B')
    nz = no(mat, unreal.MaterialExpressionDeriveNormalZ, -680, 340)
    liga(nxy, '', nz, 'InXY')
    MEL.connect_material_property(nz, '', unreal.MaterialProperty.MP_NORMAL)
    # AO: juntas de baixo (suave) × AO da textura pela metade (a oclusão grande vem da geometria/Lumen)
    ao0 = no(mat, unreal.MaterialExpressionConstant, -300, 720, r=0.7)
    ao = no(mat, unreal.MaterialExpressionLinearInterpolate, -100, 700)
    liga(um, '', ao, 'A'); liga(ao0, '', ao, 'B'); liga(vsuj, '', ao, 'Alpha')
    nao = no(mat, unreal.MaterialExpressionComponentMask, -300, 800, r=False, g=False, b=True, a=False)
    liga(nor, '', nao, '')
    meio = no(mat, unreal.MaterialExpressionConstant, -300, 880, r=0.5)
    naol = no(mat, unreal.MaterialExpressionLinearInterpolate, -150, 820)
    liga(um, '', naol, 'A'); liga(nao, '', naol, 'B'); liga(meio, '', naol, 'Alpha')
    aof = no(mat, unreal.MaterialExpressionMultiply, 0, 720)
    liga(ao, '', aof, 'A'); liga(naol, '', aof, 'B')
    MEL.connect_material_property(aof, '', unreal.MaterialProperty.MP_AMBIENT_OCCLUSION)
    try:
        mat.set_editor_property('used_with_nanite', True)
    except Exception:
        pass
    MEL.recompile_material(mat)
    EAL.save_loaded_asset(mat, False)
    r['materiais'].append(['M_EZ_PedraMuralha', MEL.get_statistics(mat).num_pixel_shader_instructions])
    return mat


def superficie_mestre():
    mat = novo_material('M_EZ_SuperficiePBR')
    uv = no(mat, unreal.MaterialExpressionTextureCoordinate, -1200, 0)
    esc = escalar(mat, 'Escala', 1.0, -1200, 100)
    uvm = no(mat, unreal.MaterialExpressionMultiply, -1000, 40)
    liga(uv, '', uvm, 'A'); liga(esc, '', uvm, 'B')
    cor = textura(mat, 'TexCor', '/Game/OvergrownFactoryENV/Textures/Tilable/T_OldRust_BC', -800, -150)
    nor = textura(mat, 'TexNormal', '/Game/OvergrownFactoryENV/Textures/Tilable/T_OldRust_N', -800, 250, normal=True)
    liga(uvm, '', cor, 'UVs'); liga(uvm, '', nor, 'UVs')
    tint = vetor(mat, 'Tom', LC(1, 1, 1, 1), -600, -250)
    b = no(mat, unreal.MaterialExpressionMultiply, -400, -150)
    liga(cor, '', b, 'A'); liga(tint, '', b, 'B')
    MEL.connect_material_property(b, '', unreal.MaterialProperty.MP_BASE_COLOR)
    MEL.connect_material_property(nor, '', unreal.MaterialProperty.MP_NORMAL)
    MEL.connect_material_property(escalar(mat, 'Metalico', 0.0, -400, 100), '', unreal.MaterialProperty.MP_METALLIC)
    MEL.connect_material_property(escalar(mat, 'Rugosidade', 0.7, -400, 180), '', unreal.MaterialProperty.MP_ROUGHNESS)
    try:
        mat.set_editor_property('used_with_nanite', True)
    except Exception:
        pass
    MEL.recompile_material(mat)
    EAL.save_loaded_asset(mat, False)
    r['materiais'].append(['M_EZ_SuperficiePBR', MEL.get_statistics(mat).num_pixel_shader_instructions])
    return mat


def instancia(nome, pai, vetores=None, escalares=None, texturas=None):
    cam = MATS + '/' + nome
    mi = EAL.load_asset(cam) if EAL.does_asset_exist(cam) else AT.create_asset(nome, MATS, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    MEL.set_material_instance_parent(mi, pai)
    for k, v in (vetores or {}).items():
        MEL.set_material_instance_vector_parameter_value(mi, k, LC(*v, 1.0))
    for k, v in (escalares or {}).items():
        MEL.set_material_instance_scalar_parameter_value(mi, k, v)
    for k, v in (texturas or {}).items():
        MEL.set_material_instance_texture_parameter_value(mi, k, EAL.load_asset(v))
    EAL.save_loaded_asset(mi, False)
    r['materiais'].append(nome)
    return mi


def importar(peca):
    glb = RAIZ + 'Data/Muralhas/SM_Muralha_%s.glb' % peca
    pasta = BASE + '/' + peca
    final = pasta + '/SM_Muralha_' + peca
    if EAL.does_asset_exist(final):
        EAL.delete_asset(final)
    t = unreal.AssetImportTask()
    t.set_editor_property('filename', glb)
    t.set_editor_property('destination_path', pasta)
    t.set_editor_property('automated', True)
    t.set_editor_property('replace_existing', True)
    t.set_editor_property('save', True)
    AT.import_asset_tasks([t])
    malha = None
    for p in EAL.list_assets(pasta, recursive=True):
        a = EAL.load_asset(p)
        if isinstance(a, unreal.StaticMesh):
            if p.split('.')[0] != final:
                EAL.rename_asset(p, final)
            malha = EAL.load_asset(final)
            break
    return malha


PECAS = ('Reta', 'Contraforte', 'Torre_Redonda', 'Portao', 'Portao_Folhas', 'Portao_Grade')
ARGS = sys.argv[1:]
FAZ_MAT = not ARGS or 'materiais' in ARGS
FAZ_PECAS = [p for p in PECAS if not ARGS or p in ARGS]
NOMES_MI = {'Aurora': 'MI_EZ_Pedra_Aurora', 'Cinza': 'MI_EZ_Pedra_Cinza', 'Escura': 'MI_EZ_Pedra_Escura',
            'Argamassa': 'MI_EZ_Argamassa', 'Ferro': 'MI_EZ_FerroVelho', 'Madeira': 'MI_EZ_MadeiraPortao'}


def instrucoes(mat):
    try:
        st = MEL.get_statistics(mat)
        return st.get_editor_property('num_pixel_shader_instructions')
    except Exception as ex:
        return 'erro: %s' % ex


try:
  if FAZ_MAT:
    pedra = pedra_mestre()
    sup = superficie_mestre()
    MI = {
        'Aurora': instancia('MI_EZ_Pedra_Aurora', pedra, {'CorA': (0.66, 0.6, 0.5), 'CorB': (0.52, 0.47, 0.4)}),
        'Cinza': instancia('MI_EZ_Pedra_Cinza', pedra, {'CorA': (0.5, 0.5, 0.48), 'CorB': (0.36, 0.36, 0.35)}, {'Sujeira': 0.4}),
        'Escura': instancia('MI_EZ_Pedra_Escura', pedra, {'CorA': (0.24, 0.23, 0.24), 'CorB': (0.15, 0.15, 0.16)}, {'Sujeira': 0.6, 'Rugosidade': 0.78}),
        'Argamassa': instancia('MI_EZ_Argamassa', pedra, {'CorA': (0.3, 0.28, 0.25), 'CorB': (0.26, 0.24, 0.22)}, {'Escala': 1.6, 'Rugosidade': 0.95, 'ForcaNormal': 0.25, 'Contraste': 0.5}),
        'Ferro': instancia('MI_EZ_FerroVelho', sup, {'Tom': (0.55, 0.5, 0.48)}, {'Metalico': 0.75, 'Rugosidade': 0.62, 'Escala': 1.0}),
        'Madeira': instancia('MI_EZ_MadeiraPortao', sup, {'Tom': (0.62, 0.5, 0.38)}, {'Metalico': 0.0, 'Rugosidade': 0.72, 'Escala': 0.5},
                             {'TexCor': '/Game/A_Surface_Footstep/Environment_Assets/Textures/T_Wood_Walnut_D',
                              'TexNormal': '/Game/A_Surface_Footstep/Environment_Assets/Textures/T_Wood_Walnut_N'}),
    }
    r['instrucoes'] = {'M_EZ_PedraMuralha': instrucoes(pedra), 'M_EZ_SuperficiePBR': instrucoes(sup)}
  else:
    MI = {k: EAL.load_asset(MATS + '/' + v) for k, v in NOMES_MI.items() if EAL.does_asset_exist(MATS + '/' + v)}
except Exception as ex:
    r['erros'].append('materiais: %s' % ex)
    MI = {}

SLOT = {'PedraMuralha': 'Aurora', 'Argamassa': 'Argamassa', 'Ferro': 'Ferro', 'Madeira': 'Madeira'}
for peca in FAZ_PECAS:
    try:
        m = importar(peca)
        if not m:
            r['erros'].append('não importou ' + peca)
            continue
        ns = m.get_editor_property('nanite_settings')
        ns.set_editor_property('enabled', peca not in ('Portao_Grade',))
        m.set_editor_property('nanite_settings', ns)
        lb = SMS.get_lod_build_settings(m, 0)
        lb.set_editor_property('distance_field_resolution_scale', 2.0 if peca in ('Reta', 'Portao', 'Torre_Redonda') else 1.0)
        lb.set_editor_property('max_lumen_mesh_cards', 32 if peca in ('Reta', 'Portao', 'Torre_Redonda') else 12)
        SMS.set_lod_build_settings(m, 0, lb)
        bs = m.get_editor_property('body_setup')
        if bs:
            bs.set_editor_property('collision_trace_flag', unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
        slots = []
        for i, sm in enumerate(m.get_editor_property('static_materials')):
            nome = str(sm.get_editor_property('material_slot_name'))
            chave = next((v for k, v in SLOT.items() if k.lower() in nome.lower()), 'Aurora')
            if chave in MI:
                m.set_material(i, MI[chave])
            slots.append([nome, chave])
        EAL.save_loaded_asset(m, False)
        b = m.get_bounds()
        r['malhas'][peca] = {'slots': slots, 'cores_vertice': SMS.has_vertex_colors(m) if hasattr(SMS, 'has_vertex_colors') else None,
                             'uvs': SMS.get_num_uv_channels(m, 0),
                             'tam_m': [round(b.box_extent.x / 50, 1), round(b.box_extent.y / 50, 1), round(b.box_extent.z / 50, 1)]}
    except Exception as ex:
        r['erros'].append('%s: %s' % (peca, ex))
print('KIT_MURALHA ' + json.dumps(r, ensure_ascii=False))
