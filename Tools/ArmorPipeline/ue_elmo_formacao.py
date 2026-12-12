"""Elmo do Kael v2 que se MATERIALIZA / EVAPORA (roda no editor, PIE parado):
    python -I Tools/UnrealRemote/ez_remote.py Tools/ArmorPipeline/ue_elmo_formacao.py [aplicar]
Sem 'aplicar' só cria/confere os assets novos; com 'aplicar' põe o MI novo no slot 0 do elmo (backup do .uasset antes).

- M_EZ_ArmaduraMeshy_Formacao: CÓPIA do M_EZ_ArmaduraMeshy (o original segue em 8 peças, intocado), em modo Masked:
  máscara pela altura da posição ANTES do skinning (pescoço -> topo) com ruído 3D na frente de corte, e borda azul
  emissiva somada ao emissivo das veias. Parâmetros: Formacao (0 sem elmo .. 1 inteiro; o C++ anima), AlturaBase,
  AlturaTopo (cm, espaço da malha), Largura (borda, fração da altura), Ruido, Escala (ruído), CorBorda, BrilhoBorda.
- MI_Kael_Elmo_Corvo_Rachado_Formacao: cópia do MI do elmo com o pai novo e as alturas medidas dos limites da malha.
Com Formacao = 1 (padrão) o elmo fica igual ao de antes. Imprime ELMO_FORMACAO {json}.
"""
import json
import os
import shutil
import sys

import unreal

sys.stdout.reconfigure(encoding="utf-8")
EAL = unreal.EditorAssetLibrary
MEL = unreal.MaterialEditingLibrary
B = '/Game/EclipseZero/Characters/Heroes/Kael/Armaduras/'
ORIG_M = B + 'M_EZ_ArmaduraMeshy'
NOVO_M = B + 'M_EZ_ArmaduraMeshy_Formacao'
PASTA_ELMO = B + 'Elmo_Corvo_Rachado/'
ORIG_MI = PASTA_ELMO + 'MI_Kael_Elmo_Corvo_Rachado'
NOVO_MI = PASTA_ELMO + 'MI_Kael_Elmo_Corvo_Rachado_Formacao'
MALHA = PASTA_ELMO + 'SKM_Kael_Elmo_Corvo_Rachado'
RAIZ = 'C:/EclipseZero/EclipseZero_Unreal/EclipseZero/'
aplicar = len(sys.argv) > 1 and sys.argv[1] == 'aplicar'
r = {}

if unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world():
    print('ELMO_FORMACAO ' + json.dumps({'erro': 'PIE rodando: pare antes'}))
    raise SystemExit

RUIDO = """
float3 p = Pos * Escala;
float3 i = floor(p);
float3 f = frac(p);
f = f * f * (3.0 - 2.0 * f);
float c[8];
for (int k = 0; k < 8; k++)
{
    float3 o = float3(k & 1, (k >> 1) & 1, (k >> 2) & 1);
    c[k] = frac(sin(dot(i + o, float3(127.1, 311.7, 74.7))) * 43758.5453);
}
float n = lerp(lerp(lerp(c[0], c[1], f.x), lerp(c[2], c[3], f.x), f.y), lerp(lerp(c[4], c[5], f.x), lerp(c[6], c[7], f.x), f.y), f.z);
float h = (Pos.z - Base) / max(Topo - Base, 1.0);
float hn = h + (n - 0.5) * 2.0 * Ruido;
float T = lerp(-Largura - Ruido, 1.0 + Largura + Ruido, Formacao);
float d = T - hn;
"""
COD_MASCARA = RUIDO + "return d + 0.5;   // > 0,5 = visível (clip 0,5)"
COD_BORDA = RUIDO + "float e = saturate(1.0 - d / max(Largura, 0.001)) * step(0.0, d);\nreturn Cor * Brilho * e * e * e;"


def ligar(de, saida, para, entrada):
    """Liga dois nós; tenta os nomes de pino alternativos (o VertexInterpolator chama os pinos de VS/PS)."""
    for s in ([saida] if saida else ['', 'PS']):
        for e in ([entrada] if entrada else ['', 'VS']):
            if MEL.connect_material_expressions(de, s, para, e):
                return True
    raise RuntimeError('não liguei %s -> %s.%s' % (de.get_name(), para.get_name(), entrada))


def garantir_interpolador(m):
    """PreSkinnedPosition só existe no vertex shader: passa por um VertexInterpolator antes dos nós Custom (pixel).
    Corrige no lugar a cópia criada antes (log: 'PreSkinnedPosition is not available in the Pixel shader')."""
    masc = MEL.get_material_property_input_node(m, unreal.MaterialProperty.MP_OPACITY_MASK)
    soma = MEL.get_material_property_input_node(m, unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    borda = [e for e in MEL.get_inputs_for_material_expression(m, soma) if isinstance(e, unreal.MaterialExpressionCustom)
             and str(e.get_editor_property('description')) == 'BordaFormacao']   # a outra entrada é o Custom das veias
    if not isinstance(masc, unreal.MaterialExpressionCustom) or len(borda) != 1:
        raise RuntimeError('grafo inesperado: máscara %s, borda %s' % (masc, borda))
    pos = MEL.get_inputs_for_material_expression(m, masc)[0]
    if isinstance(pos, unreal.MaterialExpressionVertexInterpolator):
        return 'já tinha'
    if not isinstance(pos, unreal.MaterialExpressionPreSkinnedPosition):
        raise RuntimeError('entrada Pos inesperada: %s' % pos)
    interp = MEL.create_material_expression(m, unreal.MaterialExpressionVertexInterpolator, -1500, 1200)
    ligar(pos, '', interp, '')
    ligar(interp, '', masc, 'Pos')
    ligar(interp, '', borda[0], 'Pos')
    MEL.recompile_material(m)
    EAL.save_asset(NOVO_M, only_if_is_dirty=False)
    return 'inserido'


def criar_material():
    if EAL.does_asset_exist(NOVO_M):
        r['material'] = 'já existia (não refeito)'
        m = EAL.load_asset(NOVO_M)
        arq = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_content_dir()) + NOVO_M[len('/Game/'):] + '.uasset'
        bk = RAIZ + 'Saved/Backups/elmo_materializar/M_EZ_ArmaduraMeshy_Formacao_antes_interpolador.uasset'
        if not os.path.exists(bk):
            shutil.copy2(arq, bk)
        r['interpolador'] = garantir_interpolador(m)
        return m
    m = EAL.duplicate_asset(ORIG_M, NOVO_M)
    m.set_editor_property('blend_mode', unreal.BlendMode.BLEND_MASKED)
    m.set_editor_property('opacity_mask_clip_value', 0.5)
    emiss = MEL.get_material_property_input_node(m, unreal.MaterialProperty.MP_EMISSIVE_COLOR)

    def esc(nome, valor, y):
        e = MEL.create_material_expression(m, unreal.MaterialExpressionScalarParameter, -1800, y)
        e.set_editor_property('parameter_name', nome)
        e.set_editor_property('default_value', valor)
        e.set_editor_property('group', 'Formacao')
        return e

    pos = MEL.create_material_expression(m, unreal.MaterialExpressionPreSkinnedPosition, -1800, 1200)
    pars = {'Formacao': esc('Formacao', 1.0, 1300), 'Base': esc('AlturaBase', 150.0, 1380), 'Topo': esc('AlturaTopo', 205.0, 1460),
            'Largura': esc('Largura', 0.12, 1540), 'Ruido': esc('Ruido', 0.05, 1620), 'Escala': esc('Escala', 0.12, 1700)}
    cor = MEL.create_material_expression(m, unreal.MaterialExpressionVectorParameter, -1800, 1780)
    cor.set_editor_property('parameter_name', 'CorBorda')
    cor.set_editor_property('default_value', unreal.LinearColor(0.25, 0.62, 1.0, 1.0))
    cor.set_editor_property('group', 'Formacao')
    brilho = esc('BrilhoBorda', 60.0, 1900)

    def custom(nome, codigo, tipo, entradas, y):
        c = MEL.create_material_expression(m, unreal.MaterialExpressionCustom, -1200, y)
        c.set_editor_property('code', codigo)
        c.set_editor_property('output_type', tipo)
        c.set_editor_property('description', nome)
        lst = []
        for n in entradas:
            ci = unreal.CustomInput()
            ci.set_editor_property('input_name', n)
            lst.append(ci)
        c.set_editor_property('inputs', lst)
        MEL.connect_material_expressions(pos, '', c, 'Pos')
        for n, e in pars.items():
            MEL.connect_material_expressions(e, '', c, n)
        return c

    base_in = ['Pos', 'Formacao', 'Base', 'Topo', 'Largura', 'Ruido', 'Escala']
    masc = custom('MascaraFormacao', COD_MASCARA, unreal.CustomMaterialOutputType.CMOT_FLOAT1, base_in, 1300)
    borda = custom('BordaFormacao', COD_BORDA, unreal.CustomMaterialOutputType.CMOT_FLOAT3, base_in + ['Cor', 'Brilho'], 1600)
    MEL.connect_material_expressions(cor, '', borda, 'Cor')
    MEL.connect_material_expressions(brilho, '', borda, 'Brilho')
    MEL.connect_material_property(masc, '', unreal.MaterialProperty.MP_OPACITY_MASK)
    soma = MEL.create_material_expression(m, unreal.MaterialExpressionAdd, -500, 1000)
    if emiss:
        MEL.connect_material_expressions(emiss, '', soma, 'A')
    MEL.connect_material_expressions(borda, '', soma, 'B')
    MEL.connect_material_property(soma, '', unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    r['interpolador'] = garantir_interpolador(m)
    MEL.recompile_material(m)
    EAL.save_asset(NOVO_M, only_if_is_dirty=False)
    r['material'] = 'criado'
    r['emissivo_original_ligado'] = bool(emiss)
    return m


m = criar_material()
r['parametros'] = [str(n) for n in MEL.get_scalar_parameter_names(m)]
malha = EAL.load_asset(MALHA)
lim = malha.get_bounds()
base_z = lim.origin.z - lim.box_extent.z
topo_z = lim.origin.z + lim.box_extent.z
r['alturas_cm'] = [round(base_z, 1), round(topo_z, 1)]
if EAL.does_asset_exist(NOVO_MI):
    mi = EAL.load_asset(NOVO_MI)
    r['mi'] = 'já existia'
else:
    mi = EAL.duplicate_asset(ORIG_MI, NOVO_MI)
    r['mi'] = 'criado'
MEL.set_material_instance_parent(mi, m)
MEL.set_material_instance_scalar_parameter_value(mi, 'AlturaBase', base_z)
MEL.set_material_instance_scalar_parameter_value(mi, 'AlturaTopo', topo_z)
MEL.update_material_instance(mi)
EAL.save_asset(NOVO_MI, only_if_is_dirty=False)
r['mi_pai'] = mi.get_editor_property('parent').get_path_name()
for nome, a in (('estat_material', m), ('estat_mi', mi)):
    s = MEL.get_statistics(a)
    r[nome] = {'vs': s.num_vertex_shader_instructions, 'ps': s.num_pixel_shader_instructions}
if r['estat_material']['ps'] == 0:
    r['aviso'] = 'material NÃO compilou (ps 0): ver LogMaterial no log; slot do elmo não foi trocado'
    aplicar = False

if aplicar:
    arq = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_content_dir()) + MALHA[len('/Game/'):] + '.uasset'
    bk = RAIZ + 'Saved/Backups/elmo_materializar/SKM_Kael_Elmo_Corvo_Rachado.uasset'
    if not os.path.exists(bk):
        shutil.copy2(arq, bk)
    r['backup'] = bk
    mats = malha.get_editor_property('materials')
    r['slot0_antes'] = mats[0].get_editor_property('material_interface').get_path_name()
    s0 = mats[0]                      # o Python devolve CÓPIA da struct: altera e devolve ao array
    s0.set_editor_property('material_interface', mi)
    mats[0] = s0
    malha.set_editor_property('materials', mats)
    EAL.save_asset(MALHA, only_if_is_dirty=False)
    r['slot0_depois'] = malha.get_editor_property('materials')[0].get_editor_property('material_interface').get_path_name()
print('ELMO_FORMACAO ' + json.dumps(r, ensure_ascii=False))
