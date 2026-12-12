"""GRAMA do mundo do jogo (L_Eclipse_Mundo) pelo Landscape Grass (Docs/prompts/TERRENO_VEGETACAO_ESTRUTURAS.md, item 2):
    python -I Tools/UnrealRemote/ez_remote.py Tools/Mundo/criar_grama_mundo.py [so_mascara | desfazer]
'desfazer' tira do M_Terreno_Floresta só os nós da grama (marcados desc = 'EZ_Grama'), devolvendo o material de antes.
1) Máscara de exclusão T_EZ_MascaraGrama (1 px ≈ 1 m sobre o Landscape inteiro): pegadas reais dos atores com malha
   (casas, ruínas, praças, blocos da cidade, pisos, portais, baús...) + 1 m de margem; árvores só no tronco (1,2 m).
   Gerada em TGA (8 bits) e importada (Saved/auditoria_mundo/mascara_grama.tga). Rodar de novo quando mudar o mundo.
2) Tipos de grama (LandscapeGrassType, /Game/EclipseZero/Mundo/Vegetacao/Grama/):
   LGT_EZ_GramaBaixa  gramas do Scene_QuarrySlate de 20–30 cm, densa, some de 30 a 50 m
   LGT_EZ_GramaAlta   touceiras de 40–64 cm em manchas, some de 40 a 60 m
   LGT_EZ_Flores      flores/plantas (StyleHex com parcimônia + OvergrownFactory), raras, some de 25 a 40 m
3) M_Terreno_Floresta ganha um LandscapeGrassOutput com os 3 pesos (nó Custom): manchas por ruído de mundo, inclinação
   (some acima de ~40°), nada abaixo da água, máscara de exclusão. Backup do material antes:
   /Game/EclipseZero/Materials/Backup/M_Terreno_Floresta_antes_grama.
Imprime GRAMA {json}."""
import json
import math
import os
import struct
import sys

import unreal

RAIZ = 'C:/EclipseZero/EclipseZero_Unreal/EclipseZero/'
EAL = unreal.EditorAssetLibrary
MEL = unreal.MaterialEditingLibrary
AT = unreal.AssetToolsHelpers.get_asset_tools()
ATORES = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
MAPA = '/Game/EclipseZero/Maps/L_Eclipse_Mundo'
PASTA_G = '/Game/EclipseZero/Mundo/Vegetacao/Grama'
MAT = '/Game/EclipseZero/Materials/M_Terreno_Floresta'
so_mascara = 'so_mascara' in sys.argv[1:]
desfazer = 'desfazer' in sys.argv[1:]
if desfazer:
    m_ = EAL.load_asset(MAT)
    n_ = 0
    for e in list(MEL.get_material_expressions(m_)):
        try:
            if e.get_editor_property('desc') == 'EZ_Grama' or 'LandscapeGrassOutput' in type(e).__name__:
                MEL.delete_material_expression(m_, e)
                n_ += 1
        except Exception:
            pass
    MEL.recompile_material(m_)
    EAL.save_loaded_asset(m_, False)
    print('GRAMA ' + json.dumps({'desfeito_nos': n_}))
else:
    r = {'erros': []}
    w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    if w.get_path_name().split('.')[0] != MAPA:
        unreal.EditorLoadingAndSavingUtils.load_map(MAPA)
    descs = unreal.WorldPartitionBlueprintLibrary.get_actor_descs()
    unreal.WorldPartitionBlueprintLibrary.load_actors([d.get_editor_property('guid') for d in descs])
    todos = ATORES.get_all_level_actors()

    # ------------------------------------------------------------------ 1) máscara
    lands = [a for a in todos if isinstance(a, unreal.LandscapeProxy)]
    x0 = y0 = 1e18
    x1 = y1 = -1e18
    for L in lands:
        o, e = L.get_actor_bounds(False)
        x0, y0, x1, y1 = min(x0, o.x - e.x), min(y0, o.y - e.y), max(x1, o.x + e.x), max(y1, o.y + e.y)
    N = 2048
    sx, sy = (x1 - x0) / N, (y1 - y0) / N
    r['landscape_cm'] = [round(x0), round(y0), round(x1), round(y1)]
    r['px_cm'] = [round(sx), round(sy)]
    img = bytearray(N * N)          # 0 = grama livre, 255 = excluído
    agua_z = None
    for a in todos:
        if 'WaterBody' in type(a).__name__:
            o, e = a.get_actor_bounds(False)
            agua_z = max(agua_z or -1e9, o.z + e.z) if 'Ocean' in type(a).__name__ else agua_z
    r['agua_z_cm'] = round(agua_z) if agua_z is not None else None


    def marcar(cx, cy, hx, hy):
        i0, i1 = int((cx - hx - x0) / sx), int((cx + hx - x0) / sx) + 1
        j0, j1 = int((cy - hy - y0) / sy), int((cy + hy - y0) / sy) + 1
        i0, j0 = max(0, i0), max(0, j0)
        i1, j1 = min(N, i1), min(N, j1)
        if i1 <= i0 or j1 <= j0:
            return 0
        linha = b'\xff' * (i1 - i0)
        for j in range(j0, j1):
            img[j * N + i0: j * N + i1] = linha
        return (i1 - i0) * (j1 - j0)


    n_ex = 0
    for a in todos:
        if isinstance(a, (unreal.LandscapeProxy, unreal.EZVegetationScatter, unreal.Character, unreal.Light)) or 'HLOD' in a.get_actor_label():
            continue
        tem = any(c.get_editor_property('static_mesh') and c.is_visible() for c in a.get_components_by_class(unreal.StaticMeshComponent))
        if not tem:
            continue
        o, e = a.get_actor_bounds(False)
        if e.x > 30000 or e.y > 30000 or o.z < -20000:       # caverna da Metrópole e coisas gigantes
            continue
        if o.z + e.z < -1000.0:      # enterrado de propósito (interiores 60 m abaixo, 'interiores_fundo'): não tira grama
            continue
        rot = 'arvore' in a.get_actor_label().lower()
        if rot:
            marcar(o.x, o.y, 60.0, 60.0)
        else:
            marcar(o.x, o.y, e.x + 100.0, e.y + 100.0)
        n_ex += 1
    r['atores_na_mascara'] = n_ex
    # caminhos de terra (Data/Mundo/caminhos.json, traçado de projeto): núcleo 170 (0,67), borda suave, traçado sinuoso
    cj = RAIZ + 'Data/Mundo/caminhos.json'
    n_cam = 0
    if os.path.exists(cj):
        C = json.load(open(cj, encoding='utf-8'))
        meia = C.get('largura_m', 2.6) * 50.0
        for c in C['caminhos']:
            pts = c['pontos_m']
            s_acum = 0.0
            for (ax, ay), (bx, by) in zip(pts, pts[1:]):
                seg = math.hypot(bx - ax, by - ay) * 100.0
                nx_, ny_ = -(by - ay) * 100.0 / max(1.0, seg), (bx - ax) * 100.0 / max(1.0, seg)
                passos = max(1, int(seg / 50.0))
                for k in range(passos + 1):
                    t = k / passos
                    sm = s_acum + seg * t
                    desvio = 250.0 * math.sin(sm / 2300.0) + 120.0 * math.sin(sm / 730.0 + 1.3)
                    cx = (ax + (bx - ax) * t) * 100.0 + nx_ * desvio
                    cy = (ay + (by - ay) * t) * 100.0 + ny_ * desvio
                    R = meia * 2.2
                    i0, i1 = max(0, int((cx - R - x0) / sx)), min(N, int((cx + R - x0) / sx) + 1)
                    j0, j1 = max(0, int((cy - R - y0) / sy)), min(N, int((cy + R - y0) / sy) + 1)
                    for j in range(j0, j1):
                        py_ = y0 + (j + 0.5) * sy
                        for i in range(i0, i1):
                            px_ = x0 + (i + 0.5) * sx
                            d = math.hypot(px_ - cx, py_ - cy)
                            v = 170 if d < meia else int(170 * max(0.0, 1.0 - (d - meia) / (R - meia)))
                            if v > img[j * N + i]:
                                img[j * N + i] = v
                s_acum += seg
            n_cam += 1
    r['caminhos'] = n_cam
    r['fracao_excluida'] = round(sum(1 for b in img[::97] if b) / len(img[::97]), 3)
    tga = RAIZ + 'Saved/auditoria_mundo/mascara_grama.tga'
    with open(tga, 'wb') as f:
        # TGA 8 bits cinza sem compressão (tipo 3), origem EM CIMA à esquerda (bit 0x20): linha 0 do arquivo = v 0 = y mínimo
        f.write(struct.pack('<BBBHHBHHHHBB', 0, 0, 3, 0, 0, 0, 0, 0, N, N, 8, 0x20))
        f.write(bytes(img))
    t = unreal.AssetImportTask()
    t.set_editor_property('filename', tga)
    t.set_editor_property('destination_path', PASTA_G)
    t.set_editor_property('destination_name', 'T_EZ_MascaraGrama')
    t.set_editor_property('automated', True)
    t.set_editor_property('replace_existing', True)
    t.set_editor_property('save', True)
    AT.import_asset_tasks([t])
    tex = EAL.load_asset(PASTA_G + '/T_EZ_MascaraGrama')
    if tex:
        tex.set_editor_property('srgb', False)
        tex.set_editor_property('compression_settings', unreal.TextureCompressionSettings.TC_GRAYSCALE)
        tex.set_editor_property('address_x', unreal.TextureAddress.TA_CLAMP)
        tex.set_editor_property('address_y', unreal.TextureAddress.TA_CLAMP)
        EAL.save_loaded_asset(tex, False)
    else:
        r['erros'].append('máscara não importada')

    if not so_mascara and tex:
        # ------------------------------------------------------------------ 2) tipos de grama
        Q = '/Game/Scene_QuarrySlate/Assets/MS/3D_Plants/Qua_Lim_Grass_Thatching_Common_Set_01/SM_Qua_Lim_Grass_Thatching_Common_Set_01_'
        SH = '/Game/StyleHex_Studio/'
        flores_sh = [p.split('.')[0] for p in EAL.list_assets(SH, recursive=True)
                     if p.split('.')[0].split('/')[-1].startswith('SM_Fol_Flower_Clump')]
        # v2 (2026-11-29): o capim do Quarry é seco (escuro na névoa) e pequeno: o gramado vem da grama VERDE do
        # OvergrownFactory (touceiras de 50 cm), bem mais densa; o Quarry entra tingido (MI própria, Color Overlay).
        OFG = '/Game/OvergrownFactoryENV/Meshes/Foliage/'
        TIPOS = {
            # a engine corta em 65 536 instâncias por variedade e por componente do terreno (~126 m): no máximo
            # ~4 por m² por variedade (40 / 10 m²); mais que isso some calado (grass.MaxInstancesPerComponent)
            'LGT_EZ_GramaBaixa': [([OFG + 'SM_B_Grass_01', OFG + 'SM_B_Grass_02', OFG + 'SM_B_Grass_Leaf_01'], 120.0, 3000, 5000, (0.9, 1.5)),
                                  ([Q + x for x in 'GIJ'], 75.0, 2500, 4000, (1.0, 1.6))],
            'LGT_EZ_GramaAlta': [([Q + x for x in 'CEFK'], 45.0, 3500, 5000, (0.9, 1.6))],
            # v3: manchas de flores silvestres nas clareiras e campos (referência do usuário: campo florido)
            # custo medido (PIE): 100 flores/10 m² até 45 m = +4 ms de GPU; 64 até 32 m fica perto do anterior
            'LGT_EZ_Flores': [(flores_sh[:4], 64.0, 2000, 3200, (0.6, 1.0)),
                              (['/Game/OvergrownFactoryENV/Meshes/Foliage/SM_Plant_A_0%d' % i for i in (1, 2, 3)], 18.0, 2000, 3200, (0.6, 1.0))],
        }

        # Quarry tingido de verde (o material tem Color Overlay e vento)
        cam_mi = PASTA_G + '/MI_EZ_GramaQuarry_Verde'
        mi_q = EAL.load_asset(cam_mi) if EAL.does_asset_exist(cam_mi) else             AT.create_asset('MI_EZ_GramaQuarry_Verde', PASTA_G, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
        MEL.set_material_instance_parent(mi_q, EAL.load_asset('/Game/Scene_QuarrySlate/Assets/MS/3D_Plants/Qua_Lim_Grass_Thatching_Common_Set_01/MI_Qua_Lim_Grass_Thatching_Common_Set_01'))
        MEL.set_material_instance_vector_parameter_value(mi_q, 'Color Overlay', unreal.LinearColor(0.32, 0.52, 0.16, 1.0))
        MEL.set_material_instance_scalar_parameter_value(mi_q, 'Overlay Intensity', 0.6)
        MEL.set_material_instance_scalar_parameter_value(mi_q, 'Wind Intensity', 1.0)
        MEL.update_material_instance(mi_q)
        EAL.save_loaded_asset(mi_q, False)

        def tipo_grama(nome, grupos):
            cam = PASTA_G + '/' + nome
            if EAL.does_asset_exist(cam):
                gt = EAL.load_asset(cam)
            else:
                fab = getattr(unreal, 'LandscapeGrassTypeFactory', None)
                gt = AT.create_asset(nome, PASTA_G, unreal.LandscapeGrassType, fab() if fab else None)
            vs = []
            for malhas, dens, c0, c1, esc in grupos:
                for m in malhas:
                    sm = EAL.load_asset(m)
                    if not sm:
                        r['erros'].append('malha de grama ausente: ' + m)
                        continue
                    v = unreal.GrassVariety()
                    v.set_editor_property('grass_mesh', sm)
                    if '/Scene_QuarrySlate/' in m:
                        try:
                            v.set_editor_property('override_materials', [mi_q])
                        except Exception as ex:
                            r['erros'].append('override_materials: %s' % ex)
                    gd = v.get_editor_property('grass_density')
                    try:
                        gd.set_editor_property('default', dens / max(1, len(malhas)))
                        v.set_editor_property('grass_density', gd)
                    except Exception:
                        v.set_editor_property('grass_density', dens / max(1, len(malhas)))
                    for k, val in (('start_cull_distance', c0), ('end_cull_distance', c1)):
                        pv = v.get_editor_property(k)
                        try:
                            pv.set_editor_property('default', val)
                            v.set_editor_property(k, pv)
                        except Exception:
                            v.set_editor_property(k, val)
                    v.set_editor_property('scaling', unreal.GrassScaling.UNIFORM)
                    v.set_editor_property('scale_x', unreal.FloatInterval(esc[0], esc[1]))
                    v.set_editor_property('random_rotation', True)
                    v.set_editor_property('align_to_surface', True)
                    v.set_editor_property('use_grid', True)
                    v.set_editor_property('placement_jitter', 1.0)
                    v.set_editor_property('cast_dynamic_shadow', True)
                    vs.append(v)
            gt.set_editor_property('grass_varieties', vs)
            EAL.save_loaded_asset(gt, False)
            return gt, len(vs)

        gts = {}
        for nome, grupos in TIPOS.items():
            try:
                gts[nome], n = tipo_grama(nome, grupos)
                r.setdefault('tipos', {})[nome] = n
            except Exception as e:
                r['erros'].append('%s: %s' % (nome, e))

        # ------------------------------------------------------------------ 3) material do terreno
        mat = EAL.load_asset(MAT)
        bk = '/Game/EclipseZero/Materials/Backup/M_Terreno_Floresta_antes_grama'
        if not EAL.does_asset_exist(bk):
            dup = EAL.duplicate_asset(MAT, bk)
            if dup:
                EAL.save_loaded_asset(dup, False)      # sem salvar, a cópia some ao fechar o editor
            r['backup_material'] = bk
        for e in list(MEL.get_material_expressions(mat)):
            if 'LandscapeGrassOutput' in type(e).__name__ or (type(e).__name__ == 'MaterialExpressionCustom' and
                                                                e.get_editor_property('description') == 'EZ_Grama_Pesos') or \
                    (type(e).__name__ in ('MaterialExpressionTextureObjectParameter', 'MaterialExpressionTextureObject', 'MaterialExpressionScalarParameter',
                                          'MaterialExpressionVectorParameter') and str(e.get_editor_property('desc') if False else '') == 'x'):
                MEL.delete_material_expression(mat, e)
        # nós do grafo de grama marcados pelo comentário (desc) 'EZ_Grama' para poder refazer
        for e in list(MEL.get_material_expressions(mat)):
            try:
                if e.get_editor_property('desc') == 'EZ_Grama':
                    MEL.delete_material_expression(mat, e)
            except Exception:
                pass

        def no(classe, x, y):
            n = MEL.create_material_expression(mat, classe, x, y)
            try:
                n.set_editor_property('desc', 'EZ_Grama')
            except Exception:
                pass
            return n

        wp = no(unreal.MaterialExpressionWorldPosition, -1400, 1400)
        nrm = no(unreal.MaterialExpressionVertexNormalWS, -1400, 1500)
        tob = no(unreal.MaterialExpressionTextureObject, -1400, 1600)
        tob.set_editor_property('texture', tex)
        cus = no(unreal.MaterialExpressionCustom, -1000, 1450)
        cus.set_editor_property('description', 'EZ_Grama_Pesos')
        cus.set_editor_property('output_type', unreal.CustomMaterialOutputType.CMOT_FLOAT3)
        ents = []
        for n in ('WP', 'N', 'Mask'):
            ci = unreal.CustomInput()
            ci.set_editor_property('input_name', n)
            ents.append(ci)
        cus.set_editor_property('inputs', ents)
        agua = (agua_z if agua_z is not None else -1e9) + 30.0
        cus.set_editor_property('code', '''
    float2 uv = (WP.xy - float2(%.1f, %.1f)) / float2(%.1f, %.1f);
    float ex = Mask.SampleLevel(MaskSampler, uv, 0).r;            // 1 = estrutura, praça, piso
    float livre = saturate(1.0 - ex * 1.6);                    // estrutura (1,0) e caminho (0,67) sem grama; borda suave
    float plano = saturate((normalize(N).z - 0.74) / 0.12);        // some acima de ~40 graus
    float seco = step(%.1f, WP.z);                                  // nada abaixo da água
    // manchas: value noise de mundo (12 m e 3,5 m)
    float2 q1 = WP.xy / 1200.0; float2 i1 = floor(q1); float2 f1 = frac(q1); f1 = f1 * f1 * (3.0 - 2.0 * f1);
    float m1 = lerp(lerp(frac(sin(dot(i1, float2(127.1, 311.7))) * 43758.5453), frac(sin(dot(i1 + float2(1, 0), float2(127.1, 311.7))) * 43758.5453), f1.x),
                    lerp(frac(sin(dot(i1 + float2(0, 1), float2(127.1, 311.7))) * 43758.5453), frac(sin(dot(i1 + float2(1, 1), float2(127.1, 311.7))) * 43758.5453), f1.x), f1.y);
    float2 q2 = WP.xy / 350.0 + 9.7; float2 i2 = floor(q2); float2 f2 = frac(q2); f2 = f2 * f2 * (3.0 - 2.0 * f2);
    float m2 = lerp(lerp(frac(sin(dot(i2, float2(269.5, 183.3))) * 43758.5453), frac(sin(dot(i2 + float2(1, 0), float2(269.5, 183.3))) * 43758.5453), f2.x),
                    lerp(frac(sin(dot(i2 + float2(0, 1), float2(269.5, 183.3))) * 43758.5453), frac(sin(dot(i2 + float2(1, 1), float2(269.5, 183.3))) * 43758.5453), f2.x), f2.y);
    float base = livre * plano * seco;
    float baixa = base * saturate(0.55 + m2 * 0.6);                 // quase em todo lugar, com falhas
    float alta = base * saturate((m1 - 0.45) * 3.0) * saturate(m2 * 1.4);   // manchas de capim alto
    float flores = base * saturate((m2 - 0.5) * 3.0) * saturate(1.35 - m1);  // manchas de flores nas clareiras e campos
    return float3(baixa, alta, flores);
    ''' % (x0, y0, x1 - x0, y1 - y0, agua))
        MEL.connect_material_expressions(wp, '', cus, 'WP')
        MEL.connect_material_expressions(nrm, '', cus, 'N')
        MEL.connect_material_expressions(tob, '', cus, 'Mask')
        out = no(unreal.MaterialExpressionLandscapeGrassOutput, -500, 1450)
        gis = []
        for nome in ('LGT_EZ_GramaBaixa', 'LGT_EZ_GramaAlta', 'LGT_EZ_Flores'):
            gi = unreal.GrassInput()
            gi.set_editor_property('name', unreal.Name(nome))
            gi.set_editor_property('grass_type', gts.get(nome))
            gis.append(gi)
        out.set_editor_property('grass_types', gis)
        for k, (nome, canal) in enumerate((('LGT_EZ_GramaBaixa', 'R'), ('LGT_EZ_GramaAlta', 'G'), ('LGT_EZ_Flores', 'B'))):
            msk = no(unreal.MaterialExpressionComponentMask, -750, 1400 + k * 80)
            for c in 'rgba':
                msk.set_editor_property(c, c == canal.lower())
            MEL.connect_material_expressions(cus, '', msk, '')
            if not MEL.connect_material_expressions(msk, '', out, nome):
                r['erros'].append('ligação grama ' + nome)
        MEL.recompile_material(mat)
        EAL.save_loaded_asset(mat, False)
        r['material'] = MAT
    print('GRAMA ' + json.dumps(r, ensure_ascii=False))
