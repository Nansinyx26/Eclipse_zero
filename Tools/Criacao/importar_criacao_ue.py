"""Importa as peças da criação de personagem (Data/Criacao, de converter_criacao.py) na Unreal (roda no editor):
    python -I Tools/UnrealRemote/ez_remote.py Tools/Criacao/importar_criacao_ue.py <etapa> [corpo]

Etapas:
  texturas   Data/Criacao/tex → /Game/EclipseZero/Characters/Criacao/Texturas (sem sRGB: a tintura trabalha nos bytes,
             como o original; normais como mapa de normais; material e íris como máscaras)
  material   M_EZPersonagem (tintura do original num nó Custom) + MI_<peça> com as texturas e as referências
  malhas <corpo>  o corpo cria o esqueleto; cada peça é importada NO esqueleto do corpo (Leader Pose)
Peças: as da criação (4 corpos, 8 rostos, 25 cabelos, barbas e bigodes, conjunto do Iniciado).
"""
import json
import os
import sys

import unreal

EAL = unreal.EditorAssetLibrary
FERR = unreal.AssetToolsHelpers.get_asset_tools()
DADOS = 'C:/EclipseZero/EclipseZero_Unreal/EclipseZero/Data/Criacao/'
RAIZ = '/Game/EclipseZero/Characters/Criacao'
TEX = RAIZ + '/Texturas'
MATS = RAIZ + '/Materiais'
MESTRE = '/Game/EclipseZero/Materials/M_EZPersonagem'
INICIADO = ['ini_capuz', 'ini_peitoral', 'ini_armadura', 'ini_luvas', 'ini_calca', 'ini_botas', 'ini_capa']
etapa = sys.argv[1] if len(sys.argv) > 1 else 'texturas'
corpo_arg = sys.argv[2] if len(sys.argv) > 2 else 'corpo_m'
rel = {'etapa': etapa, 'erros': []}

with open(DADOS + 'catalogo.json', encoding='utf-8') as f:
    CAT = json.load(f)
with open(DADOS + 'refs.json', encoding='utf-8') as f:
    REFS = json.load(f)


def pecas_da_criacao():
    out = []
    for pid, p in CAT['pecas'].items():
        if p['tipo'] in ('rosto', 'cabelo', 'barba') or pid in INICIADO:
            out.append(pid)
    return sorted(out)


def importar_arquivo(arquivo, pasta, opcoes=None):
    t = unreal.AssetImportTask()
    t.set_editor_property('filename', arquivo)
    t.set_editor_property('destination_path', pasta)
    t.set_editor_property('automated', True)
    t.set_editor_property('replace_existing', True)
    t.set_editor_property('save', True)
    if opcoes:
        t.set_editor_property('options', opcoes)
    FERR.import_asset_tasks([t])
    return [str(p) for p in t.get_editor_property('imported_object_paths')]


# ------------------------------------------------------------------ texturas
def texturas():
    n = 0
    for arq in sorted(os.listdir(DADOS + 'tex')):
        nome = os.path.splitext(arq)[0]
        destino = '%s/T_%s' % (TEX, nome)
        if not EAL.does_asset_exist(destino):
            importar_arquivo(DADOS + 'tex/' + arq, TEX)
            antigo = '%s/%s' % (TEX, nome)
            if EAL.does_asset_exist(antigo):
                EAL.rename_asset(antigo, destino)
        t = EAL.load_asset(destino)
        if not t:
            rel['erros'].append('textura: ' + arq)
            continue
        t.set_editor_property('srgb', False)
        if nome.endswith('_nrm'):
            t.set_editor_property('compression_settings', unreal.TextureCompressionSettings.TC_NORMALMAP)
        elif nome.endswith('_mat') or nome.endswith('_iris'):
            t.set_editor_property('compression_settings', unreal.TextureCompressionSettings.TC_MASKS)
        EAL.save_loaded_asset(t, False)
        n += 1
    rel['texturas'] = n


# ------------------------------------------------------------------ material
CODIGO = r'''
// Tintura do original (js/criacao/montagem.js) nos bytes da textura (0–1); devolve a cor linear.
struct F {
  float h(float2 p, float s) { p = floor(p); return frac(sin(dot(p, float2(127.1, 311.7)) + s * 74.7) * 43758.5453); }
  float n(float2 p, float s) { float2 i = floor(p), f = frac(p); float2 u = f * f * (3 - 2 * f);
    return lerp(lerp(h(i, s), h(i + float2(1, 0), s), u.x), lerp(h(i + float2(0, 1), s), h(i + float2(1, 1), s), u.x), u.y); }
};
F ruido;
float3 c = Cor;
float3 L = float3(0.3, 0.59, 0.11);
if (Modo > 0.5 && Modo < 1.5) {            // pele: proporção canal a canal nos pixels de tom de pele
  float s = c.r + c.g + c.b + 1.0 / 255.0;
  float sr = Ref.r + Ref.g + Ref.b + 1e-4;
  float d = length(float2(c.r / s, c.g / s) - float2(Ref.r / sr, Ref.g / sr));
  float w = saturate(1.0 - (d - 0.035) / 0.06);
  if (s < 40.0 / 255.0) w = 0;
  float3 k = Alvo / max(Ref, 1e-3);
  c = c + (min(1.0, c * k) - c) * w;
} else if (Modo > 1.5) {                    // cabelo e barba: a luminância do fio na cor escolhida
  float f = dot(c, L) / max(Ref.r, 14.0 / 255.0);
  if (f > 1.3) f = 1.3 + 0.45 * (1 - exp(-(f - 1.3) / 0.45));
  float br = max(0, f - 1.25) * 40.0 / 255.0;
  c = min(1.0, Alvo * f + br);
  if (Modo > 2.5) {                         // barba: densidade e grisalho dos fios
    float2 px = UV * 1024.0;
    if (Dens < 0.999) {
      float nn = 0.62 * ruido.n(px / (1024.0 / 9.0), 3) + 0.38 * ruido.n(px / (1024.0 / 40.0), 7);
      float w = saturate((Dens - nn) * 6 + 0.5), sombra = 0.55 + 0.25 * (1 - w);
      c = c * w + Pele * sombra * (1 - w);
    } else if (Dens > 1.001) {
      float l2 = dot(c, L), k = min(1, (Dens - 1) * 1.6);
      if (l2 > 70.0 / 255.0) c *= 1 - k * 0.35 * min(1, (l2 - 70.0 / 255.0) / (90.0 / 255.0));
    }
    if (Gris > 0) {
      float cx = floor(px.x / 2), seg = 1024.0 / 9.0, sy = floor((px.y + ruido.h(float2(cx, 0), 21) * seg) / seg);
      if (ruido.h(float2(cx, sy), 11) < Gris * (0.55 + 0.45 * ruido.n(px / (1024.0 / 12.0), 5))) {
        float l3 = min(232.0 / 255.0, 150.0 / 255.0 + 0.4 * dot(c, L) + 50.0 / 255.0 * ruido.h(float2(cx, sy), 4));
        c = c * 0.12 + l3 * float3(0.88, 0.86, 0.82);
      }
    }
  }
}
if (IrisLigado > 0.5 && Iris > 0) {         // olhos: a íris na cor escolhida (pupila e brilho ficam)
  float f = dot(c, L) / max(IrisRef, 20.0 / 255.0);
  if (f >= 0.35 && f <= 2.2) {
    float w = Iris * min(1, min((f - 0.35) / 0.2, (2.2 - f) / 0.4));
    c += (min(1.0, IrisAlvo * (0.55 + 0.6 * f)) - c) * w;
  }
}
return pow(saturate(c), 2.2);
'''


def material_mestre():
    if EAL.does_asset_exist(MESTRE):
        EAL.delete_asset(MESTRE)
    mel = unreal.MaterialEditingLibrary
    m = FERR.create_asset('M_EZPersonagem', '/Game/EclipseZero/Materials', unreal.Material, unreal.MaterialFactoryNew())
    m.set_editor_property('two_sided', True)   # mechas de cabelo e barba são planos de um lado só

    def tex(nome, padrao, tipo, x, y):
        e = mel.create_material_expression(m, unreal.MaterialExpressionTextureSampleParameter2D, x, y)
        e.set_editor_property('parameter_name', nome)
        e.set_editor_property('texture', EAL.load_asset(padrao))
        e.set_editor_property('sampler_type', tipo)
        return e

    def esc(nome, v, x, y):
        e = mel.create_material_expression(m, unreal.MaterialExpressionScalarParameter, x, y)
        e.set_editor_property('parameter_name', nome)
        e.set_editor_property('default_value', v)
        return e

    def vet(nome, v, x, y):
        e = mel.create_material_expression(m, unreal.MaterialExpressionVectorParameter, x, y)
        e.set_editor_property('parameter_name', nome)
        e.set_editor_property('default_value', unreal.LinearColor(*v))
        return e
    cor = tex('Cor', TEX + '/T_corpo_m_tex', unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR, -900, -300)
    mat = tex('Material', TEX + '/T_corpo_m_mat', unreal.MaterialSamplerType.SAMPLERTYPE_MASKS, -900, 200)
    nrm = tex('Normal', TEX + '/T_corpo_m_nrm', unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL, -900, 500)
    iris = tex('Iris', TEX + '/T_rosto_1_iris', unreal.MaterialSamplerType.SAMPLERTYPE_MASKS, -900, -50)
    uv = mel.create_material_expression(m, unreal.MaterialExpressionTextureCoordinate, -900, 800)
    entradas = [('Cor', cor, 'RGB'), ('Iris', iris, 'R'), ('UV', uv, ''), ('Modo', esc('Modo', 0, -600, -500), ''),
                ('Alvo', vet('Alvo', (1, 1, 1, 1), -600, -420), ''), ('Ref', vet('Ref', (0.7, 0.46, 0.35, 1), -600, -340), ''),
                ('IrisLigado', esc('IrisLigado', 0, -600, -260), ''), ('IrisAlvo', vet('IrisAlvo', (0.29, 0.17, 0.09, 1), -600, -180), ''),
                ('IrisRef', esc('IrisRef', 0.2, -600, -100), ''), ('Dens', esc('Dens', 1, -600, -20), ''),
                ('Gris', esc('Gris', 0, -600, 60), ''), ('Pele', vet('Pele', (0.82, 0.62, 0.48, 1), -600, 140), '')]
    cust = mel.create_material_expression(m, unreal.MaterialExpressionCustom, -250, -200)
    cust.set_editor_property('code', CODIGO)
    cust.set_editor_property('output_type', unreal.CustomMaterialOutputType.CMOT_FLOAT3)
    cust.set_editor_property('description', 'Tintura do original')
    ins = []
    for nome, _, _ in entradas:
        ci = unreal.CustomInput()
        ci.set_editor_property('input_name', nome)
        ins.append(ci)
    cust.set_editor_property('inputs', ins)
    for nome, expr, saida in entradas:
        mel.connect_material_expressions(expr, saida, cust, nome)
    mel.connect_material_property(cust, '', unreal.MaterialProperty.MP_BASE_COLOR)
    mel.connect_material_property(mat, 'R', unreal.MaterialProperty.MP_METALLIC)
    mel.connect_material_property(mat, 'G', unreal.MaterialProperty.MP_ROUGHNESS)
    mel.connect_material_property(nrm, 'RGB', unreal.MaterialProperty.MP_NORMAL)
    mel.recompile_material(m)
    EAL.save_loaded_asset(m, False)
    return m


def instancias(mestre):
    mel = unreal.MaterialEditingLibrary
    ids = list(CAT['corpos'].keys()) + pecas_da_criacao()
    n = 0
    for pid in ids:
        tipo = 'corpo' if pid in CAT['corpos'] else CAT['pecas'][pid]['tipo']
        caminho = '%s/MI_%s' % (MATS, pid)
        mi = EAL.load_asset(caminho) if EAL.does_asset_exist(caminho) else \
            FERR.create_asset('MI_' + pid, MATS, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
        mel.set_material_instance_parent(mi, mestre)
        for param, suf in (('Cor', 'tex'), ('Material', 'mat'), ('Normal', 'nrm'), ('Iris', 'iris')):
            t = TEX + '/T_%s_%s' % (pid, suf)
            if EAL.does_asset_exist(t):
                mel.set_material_instance_texture_parameter_value(mi, param, EAL.load_asset(t))
        r = REFS.get(pid, {})
        modo = {'corpo': 1, 'rosto': 1, 'cabelo': 2, 'barba': 3}.get(tipo, 0)
        if modo == 1 and 'pele' not in r:
            modo = 0
        mel.set_material_instance_scalar_parameter_value(mi, 'Modo', modo)
        if 'pele' in r:
            mel.set_material_instance_vector_parameter_value(mi, 'Ref', unreal.LinearColor(*r['pele'], 1))
        if 'fios' in r:
            mel.set_material_instance_vector_parameter_value(mi, 'Ref', unreal.LinearColor(r['fios'], 0, 0, 1))
        if 'iris' in r:
            mel.set_material_instance_scalar_parameter_value(mi, 'IrisLigado', 1)
            mel.set_material_instance_scalar_parameter_value(mi, 'IrisRef', r['iris'])
        EAL.save_loaded_asset(mi, False)
        n += 1
    rel['instancias'] = n


# ------------------------------------------------------------------ malhas
def pipeline(esqueleto):
    p = unreal.InterchangeGenericAssetsPipeline()
    p.set_editor_property('asset_type_sub_folders', False)
    sk = p.get_editor_property('common_skeletal_meshes_and_animations_properties')
    if esqueleto:
        sk.set_editor_property('skeleton', esqueleto)
    cm = p.get_editor_property('common_meshes_properties')
    cm.set_editor_property('force_all_mesh_as_type', unreal.InterchangeForceMeshType.IFMT_SKELETAL_MESH)
    mp = p.get_editor_property('mesh_pipeline')
    mp.set_editor_property('create_physics_asset', esqueleto is None)
    mp.set_editor_property('import_morph_targets', True)
    mp.set_editor_property('import_static_meshes', False)
    mat = p.get_editor_property('material_pipeline')
    mat.set_editor_property('material_import', unreal.InterchangeMaterialImportOption.DO_NOT_CREATE_MATERIAL)
    p.get_editor_property('animation_pipeline').set_editor_property('import_animations', False)
    pilha = unreal.InterchangePipelineStackOverride()
    pilha.add_pipeline(p)
    return pilha


def malha_de(pasta, nome):
    for caminho in EAL.list_assets(pasta, recursive=False):
        o = EAL.load_asset(caminho)
        if isinstance(o, unreal.SkeletalMesh) and o.get_name() == nome:
            return o
    return None


def ligar_material(sk, pid):
    mi = EAL.load_asset('%s/MI_%s' % (MATS, pid))
    if not mi:
        return
    mats = sk.get_editor_property('materials')
    for m in mats:
        m.set_editor_property('material_interface', mi)
    sk.set_editor_property('materials', mats)
    EAL.save_loaded_asset(sk, False)


def malhas(corpo):
    pasta = '%s/%s' % (RAIZ, corpo)
    corpo_sk = malha_de(pasta, corpo)
    if not corpo_sk:
        importar_arquivo(DADOS + '%s/%s.glb' % (corpo, corpo), pasta, pipeline(None))
        corpo_sk = malha_de(pasta, corpo)
    if not corpo_sk:
        rel['erros'].append('corpo não importou: ' + corpo)
        return
    ligar_material(corpo_sk, corpo)
    esq = corpo_sk.get_editor_property('skeleton')
    rel['esqueleto'] = esq.get_path_name()
    rel['secoes_corpo'] = [str(m.get_editor_property('material_slot_name')) for m in corpo_sk.get_editor_property('materials')]
    feitas, morfos = 0, {}
    for pid in pecas_da_criacao():
        if corpo not in CAT['pecas'][pid]['corpos']:
            continue
        sk = malha_de(pasta, pid)
        if not sk:
            importar_arquivo(DADOS + '%s/%s.glb' % (corpo, pid), pasta, pipeline(esq))
            sk = malha_de(pasta, pid)
        if not sk:
            rel['erros'].append('não importou: %s/%s' % (corpo, pid))
            continue
        if sk.get_editor_property('skeleton') != esq:
            rel['erros'].append('esqueleto diferente: ' + pid)
        ligar_material(sk, pid)
        if CAT['pecas'][pid]['morfos']:
            morfos[pid] = len(sk.get_editor_property('morph_targets'))
        feitas += 1
    rel['pecas'] = feitas
    rel['morfos'] = dict(list(morfos.items())[:4])


if etapa == 'texturas':
    texturas()
elif etapa == 'material':
    instancias(material_mestre())
elif etapa == 'malhas':
    malhas(corpo_arg)
unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
print('RELATORIO_CRIACAO ' + json.dumps(rel, ensure_ascii=False))
