"""Rosto do MetaHuman a partir de uma imagem de referência (retrato frontal), pelo conform oficial do MetaHuman 5.8
(MetaHumanCharacterEditorSubsystem.track_face_landmarks_from_image + conform_to_target_meshes, HEAD_ONLY).
Roda no editor, PIE parado. Passos:
  pontos  <imagem.png>                  detecta contornos (olhos, lábios, filtro, sulcos) -> <imagem>.pontos.json
  exportar <MHC> <pasta Geo>            exporta só a cabeça do MetaHuman (export_geometry) para <pasta Geo>
  foto    <pasta Geo> <saida.png>       abre L_Prototipo_Movimento, põe a cabeça olhando +Y, fotografa de frente com câmera
                                        conhecida (FOV 30, 1024²) -> <saida>.png, <saida>.png.camera.json, .pontos.json
  conform <MHC> <ref.png> <render.png> <pasta Geo> [peso2d]
                                        alinha (semelhança) os contornos da referência aos do render, guarda backup
                                        <MHC>_AntesRef e roda conform_to_target_meshes (HEAD_ONLY: malha = cabeça atual,
                                        termo 2D = contornos da referência na câmera do render) e volta à pose A.
  comparar <ref.png> <render.png>       erro médio (px) entre os contornos da referência alinhados e os do render
Imprime MH_REF {json}.
"""
import json
import math
import sys

import unreal

passo = sys.argv[1]
r = {'passo': passo}
EAL = unreal.EditorAssetLibrary
EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
sub = unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem)
FOV, TAM, DIST = 30.0, 1024, 48.0
ESTAVEIS = ('eyelid', 'lip')          # curvas usadas no alinhamento por semelhança


def rastrear(imagem):
    tam, pix = unreal.PromotedFrameUtils.get_promoted_frame_as_pixel_array_from_disk(imagem)
    if tam.x <= 0:
        raise RuntimeError('imagem não carregou: ' + imagem)
    res = sub.track_face_landmarks_from_image(pix, tam.x, tam.y)
    if isinstance(res, tuple) and len(res) == 1:
        res = res[0]
    if not res or not hasattr(res, 'items'):
        raise RuntimeError('nenhum rosto detectado em ' + imagem)
    return tam, dict(res.items())


def como_lista(curvas):
    return {str(k): [[p.x, p.y] for p in v.tracking_points] for k, v in curvas.items()}


def semelhanca(orig, dest):
    """Mínimos quadrados: dest ~ s*R*orig + t (pontos 2D emparelhados). Devolve função e (s, graus)."""
    n = len(orig)
    mx = sum(p[0] for p in orig) / n; my = sum(p[1] for p in orig) / n
    nx = sum(p[0] for p in dest) / n; ny = sum(p[1] for p in dest) / n
    a = b = d = 0.0
    for (x, y), (u, v) in zip(orig, dest):
        x -= mx; y -= my; u -= nx; v -= ny
        a += x * u + y * v
        b += x * v - y * u
        d += x * x + y * y
    s = math.hypot(a, b) / d
    th = math.atan2(b, a)
    c, si = s * math.cos(th), s * math.sin(th)
    return (lambda p: [c * (p[0] - mx) - si * (p[1] - my) + nx, si * (p[0] - mx) + c * (p[1] - my) + ny]), (s, math.degrees(th))


def alinhar(ref, ren):
    pares_o, pares_d = [], []
    for k, pts in ref.items():
        if any(e in k for e in ESTAVEIS) and k in ren and len(ren[k]) == len(pts):
            pares_o += pts
            pares_d += ren[k]
    f, (s, g) = semelhanca(pares_o, pares_d)
    return {k: [f(p) for p in v] for k, v in ref.items()}, s, g


def erro(a, b):
    tot = n = 0
    por = {}
    for k in a:
        if k in b and len(a[k]) == len(b[k]):
            e = [math.hypot(p[0] - q[0], p[1] - q[1]) for p, q in zip(a[k], b[k])]
            por[k] = round(sum(e) / len(e), 1)
            tot += sum(e); n += len(e)
    return round(tot / max(n, 1), 2), por


def cabeca(pasta):
    for c in EAL.list_assets(pasta, recursive=True):
        if c.split('.')[0].endswith('_Head'):
            return EAL.load_asset(c)
    return None


if passo == 'pontos':
    img = sys.argv[2]
    tam, curvas = rastrear(img)
    out = como_lista(curvas)
    r['curvas'] = {k: len(v) for k, v in out.items()}
    json.dump({'tamanho': [tam.x, tam.y], 'curvas': out}, open(img + '.pontos.json', 'w'))

elif passo == 'exportar':
    mhc, pasta = sys.argv[2], sys.argv[3]
    a = EAL.load_asset(mhc)
    if not sub.try_add_object_to_edit(a):
        raise RuntimeError('não abriu para edição: ' + mhc)
    try:
        g = unreal.MetaHumanGeometryExportParams()
        g.project_path = pasta
        g.head_skeletal_mesh = True
        g.body_skeletal_mesh = False
        g.full_body_skeletal_mesh = False
        g.overwrite_existing_assets = True
        unreal.MetaHumanCharacterExportBlueprintLibrary.export_geometry(a, g)
    finally:
        if sub.is_object_added_for_editing(a):
            sub.remove_object_to_edit(a)
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    m = cabeca(pasta)
    r['cabeca'] = m.get_path_name() if m else None

elif passo == 'foto':
    pasta, saida = sys.argv[2], sys.argv[3]
    les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    mundo = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    if mundo.get_name() != 'L_Prototipo_Movimento':
        les.load_level('/Game/EclipseZero/Maps/L_Prototipo_Movimento')
        mundo = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    for x in EAS.get_all_level_actors():
        if x.get_actor_label().startswith('Ref_'):
            EAS.destroy_actor(x)
    m = cabeca(pasta)
    P0 = unreal.Vector(400, 0, 0)
    ator = EAS.spawn_actor_from_class(unreal.SkeletalMeshActor, P0, unreal.Rotator())
    ator.set_actor_label('Ref_Cabeca')
    smc = ator.skeletal_mesh_component
    smc.set_skeletal_mesh_asset(m)
    olhos = [smc.get_socket_location(b) for b in ('FACIAL_L_Eye', 'FACIAL_R_Eye') if smc.does_socket_exist(b)]
    if len(olhos) != 2:
        raise RuntimeError('ossos dos olhos não encontrados')
    meio = unreal.Vector((olhos[0].x + olhos[1].x) / 2, (olhos[0].y + olhos[1].y) / 2, (olhos[0].z + olhos[1].z) / 2)
    f = (TAM / 2) / math.tan(math.radians(FOV / 2))
    # mesmo enquadramento da referência: olhos ~72 px acima do centro numa imagem de 1024
    cam_loc = unreal.Vector(meio.x, meio.y + DIST, meio.z - 72 * DIST / f)
    cam_rot = unreal.Rotator(roll=0, pitch=0, yaw=-90)
    luz = EAS.spawn_actor_from_class(unreal.PointLight, unreal.Vector(cam_loc.x + 15, cam_loc.y + 10, cam_loc.z + 25), unreal.Rotator())
    luz.set_actor_label('Ref_Luz')
    lc = luz.get_component_by_class(unreal.PointLightComponent)
    lc.set_intensity(float(__import__("os").environ.get("EZ_LUZ", "40")))
    lc.set_attenuation_radius(300.0)
    cam = EAS.spawn_actor_from_class(unreal.SceneCapture2D, cam_loc, cam_rot)
    cam.set_actor_label('Ref_Camera')
    sc = cam.get_editor_property('capture_component2d')
    sc.set_editor_property('fov_angle', FOV)
    sc.set_editor_property('capture_source', unreal.SceneCaptureSource.SCS_FINAL_TONE_CURVE_HDR)
    rt = unreal.RenderingLibrary.create_render_target2d(mundo, TAM, TAM, unreal.TextureRenderTargetFormat.RTF_RGBA8_SRGB)
    sc.set_editor_property('texture_target', rt)
    sc.capture_scene()
    sc.capture_scene()
    import os
    d, n = os.path.split(saida)
    unreal.RenderingLibrary.export_render_target(mundo, rt, d, n)
    rel = cam_loc - P0
    json.dump({'loc': [rel.x, rel.y, rel.z], 'yaw': -90.0, 'fov': FOV, 'tam': TAM}, open(saida + '.camera.json', 'w'))
    r['camera_rel'] = [round(rel.x, 2), round(rel.y, 2), round(rel.z, 2)]
    try:
        tam, curvas = rastrear(saida)
        out = como_lista(curvas)
        json.dump({'tamanho': [tam.x, tam.y], 'curvas': out}, open(saida + '.pontos.json', 'w'))
        r['curvas'] = len(out)
    except Exception as e:
        r['erro_rastreio'] = str(e)[:200]
    r['arquivo'] = saida

elif passo == 'comparar':
    ref = json.load(open(sys.argv[2] + '.pontos.json'))['curvas']
    ren = json.load(open(sys.argv[3] + '.pontos.json'))['curvas']
    al, s, g = alinhar(ref, ren)
    r['erro_px'], r['por_curva'] = erro(al, ren)
    r['escala'], r['giro'] = round(s, 3), round(g, 2)

elif passo == 'ler':
    a = EAL.load_asset(sys.argv[2])
    sub.try_add_object_to_edit(a)
    try:
        P = [[round(v.x, 4), round(v.y, 4), round(v.z, 4)] for v in sub.get_face_landmarks(character=a)]
    finally:
        sub.remove_object_to_edit(a)
    json.dump(P, open(sys.argv[3], 'w'))
    r['n'] = len(P)
    r['amostra'] = P[4]

elif passo == 'ajustar':
    # Alvo fixo por landmark = posição atual + diferença (referência alinhada - render) convertida para cm na câmera
    # do render; várias rodadas de translate_face_landmarks na mesma sessão até o landmark chegar ao alvo.
    # (export_geometry usa o rig montado, então o render só muda depois de auto-rig + montagem.)
    mhc, ref_img, ren_img = sys.argv[2:5]
    rodadas = int(sys.argv[5]) if len(sys.argv) > 5 else 12
    extra = json.load(open(sys.argv[6])) if len(sys.argv) > 6 else {}   # {indice: [dx, dy, dz]} cm, medidos à mão
    campo = []
    cam = {'loc': [0, 1, 0], 'tam': 2, 'fov': 90}
    if ren_img != '-':                            # '-' = só os deslocamentos medidos à mão (extra)
        ref = json.load(open(ref_img + '.pontos.json'))['curvas']
        ren = json.load(open(ren_img + '.pontos.json'))['curvas']
        al, s, g = alinhar(ref, ren)
        cam = json.load(open(ren_img + '.camera.json'))
        for k, v in ren.items():
            if k in al and len(al[k]) == len(v):
                campo += [(p[0], p[1], q[0] - p[0], q[1] - p[1]) for p, q in zip(v, al[k])]
    f = (cam['tam'] / 2) / math.tan(math.radians(cam['fov'] / 2))
    cx = cy = cam['tam'] / 2
    a = EAL.load_asset(mhc)
    if not sub.try_add_object_to_edit(a):
        raise RuntimeError('não abriu para edição: ' + mhc)
    try:
        P = [(v.x, v.y, v.z) for v in sub.get_face_landmarks(character=a)]
        if 'largura' in extra:                    # alargamento lateral proporcional (contorno do rosto), por faixa de altura
            fixos = set(extra.get('fixos', []))
            for i, (x, y, z) in enumerate(P):
                if i in fixos:
                    continue
                for z0, z1, k in extra['largura']:
                    if z0 <= z < z1:
                        extra[str(i)] = [x * k, 0.0, 0.0]
            del extra['largura']
        alvo = {}
        for i, (x, y, z) in enumerate(P):
            prof = cam['loc'][1] - y
            u = cx + f * (x - cam['loc'][0]) / prof
            v = cy - f * (z - cam['loc'][2]) / prof
            sw = du = dv = 0.0
            for (px, py, ex, ey) in campo:
                dd = (px - u) ** 2 + (py - v) ** 2
                if dd < 30.0 ** 2:
                    w = math.exp(-dd / (2 * 12.0 ** 2))
                    du += w * ex; dv += w * ey; sw += w
            d = [0.0, 0.0, 0.0]
            if sw > 0.05:
                d = [du / sw * prof / f, 0.0, -dv / sw * prof / f]
            if str(i) in extra:
                d = [d[k] + extra[str(i)][k] for k in range(3)]
            if any(abs(c) > 1e-4 for c in d):
                alvo[i] = [P[i][k] + d[k] for k in range(3)]
        idx = sorted(alvo)
        hist = []
        for _ in range(rodadas):
            Q = [(v.x, v.y, v.z) for v in sub.get_face_landmarks(character=a)]
            err = [[alvo[i][k] - Q[i][k] for k in range(3)] for i in idx]
            hist.append(round(sum(math.sqrt(sum(c * c for c in e)) for e in err) / len(err), 3))
            if hist[-1] < 0.01:
                break
            sub.translate_face_landmarks(character=a, landmark_indices=idx, deltas=[unreal.Vector(*e) for e in err])
        sub.commit_face_state(character=a)
        Q = [(v.x, v.y, v.z) for v in sub.get_face_landmarks(character=a)]
        hist.append(round(sum(math.sqrt(sum((alvo[i][k] - Q[i][k]) ** 2 for k in range(3))) for i in idx) / len(idx), 3))
        r['landmarks'] = len(idx)
        r['residuo_cm'] = hist
        r['pedido_medio_cm'] = round(sum(math.sqrt(sum((alvo[i][k] - P[i][k]) ** 2 for k in range(3))) for i in idx) / len(idx), 3)
    finally:
        if sub.is_object_added_for_editing(a):
            sub.remove_object_to_edit(a)
    EAL.save_loaded_asset(a, False)

elif passo == 'esculpir':
    # Move os landmarks de escultura do MetaHuman (get/translate_face_landmarks) para que os contornos do render
    # (câmera conhecida) se aproximem dos contornos da referência alinhados. 'seco' só projeta e não altera nada.
    mhc, ref_img, ren_img = sys.argv[2:5]
    fator = float(sys.argv[5]) if len(sys.argv) > 5 else 0.8
    seco = 'seco' in sys.argv[6:]
    ref = json.load(open(ref_img + '.pontos.json'))['curvas']
    ren = json.load(open(ren_img + '.pontos.json'))['curvas']
    al, s, g = alinhar(ref, ren)
    cam = json.load(open(ren_img + '.camera.json'))
    f = (cam['tam'] / 2) / math.tan(math.radians(cam['fov'] / 2))
    cx = cy = cam['tam'] / 2
    # deslocamento 2D desejado em cada ponto de contorno do render
    campo = []
    for k, v in ren.items():
        if k in al and len(al[k]) == len(v):
            campo += [(p[0], p[1], q[0] - p[0], q[1] - p[1]) for p, q in zip(v, al[k])]
    a = EAL.load_asset(mhc)
    if not sub.try_add_object_to_edit(a):
        raise RuntimeError('não abriu para edição: ' + mhc)
    try:
        P = [(v.x, v.y, v.z) for v in sub.get_face_landmarks(character=a)]
        proj, idx, deltas = [], [], []
        for i, (x, y, z) in enumerate(P):
            prof = cam['loc'][1] - y
            u = cx + f * (x - cam['loc'][0]) / prof
            v = cy - f * (z - cam['loc'][2]) / prof
            proj.append([round(u, 1), round(v, 1)])
            pw = sw = du = dv = 0.0
            for (px, py, ex, ey) in campo:
                dd = (px - u) ** 2 + (py - v) ** 2
                if dd < 30.0 ** 2:
                    w = math.exp(-dd / (2 * 12.0 ** 2))
                    du += w * ex; dv += w * ey; sw += w
            if sw > 0.05:
                du, dv = du / sw, dv / sw
                idx.append(i)
                deltas.append(unreal.Vector(fator * du * prof / f, 0.0, -fator * dv * prof / f))
        r['landmarks'] = len(P)
        r['movidos'] = len(idx)
        r['maior_cm'] = round(max([abs(d.x) + abs(d.z) for d in deltas] or [0]), 3)
        json.dump({'proj': proj, 'movidos': idx}, open(ren_img + '.landmarks.json', 'w'))
        if not seco and idx:
            sub.translate_face_landmarks(character=a, landmark_indices=idx, deltas=deltas)
            sub.commit_face_state(character=a)
            Q = [(v.x, v.y, v.z) for v in sub.get_face_landmarks(character=a)]
            pedido = [abs(d.x) + abs(d.z) for d in deltas]
            feito = [abs(Q[i][0] - P[i][0]) + abs(Q[i][2] - P[i][2]) for i in idx]
            r['pedido_cm'] = round(sum(pedido) / len(pedido), 3)
            r['feito_cm'] = round(sum(feito) / len(feito), 3)
    finally:
        if sub.is_object_added_for_editing(a):
            sub.remove_object_to_edit(a)
    if not seco:
        EAL.save_loaded_asset(a, False)

elif passo == 'conform':
    mhc, ref_img, ren_img, pasta = sys.argv[2:6]
    peso2d = float(sys.argv[6]) if len(sys.argv) > 6 else None
    _, ref_c = rastrear(ref_img)
    tam, ren_c = rastrear(ren_img)
    ref, ren = como_lista(ref_c), como_lista(ren_c)
    al, s, g = alinhar(ref, ren)
    r['antes_px'], _ = erro(al, ren)
    r['escala'], r['giro'] = round(s, 3), round(g, 2)
    cam = json.load(open(ren_img + '.camera.json'))
    # contornos da referência, já alinhados à câmera do render, no formato do rastreador
    alvo = {}
    for k, v in ref_c.items():
        tp = ren_c.get(k, v)
        tipo = type(tp.tracking_points[0])
        novo = unreal.TrackingPoints() if hasattr(unreal, 'TrackingPoints') else tp
        novo.tracking_points = [tipo(x=p[0], y=p[1]) for p in al[str(k)]]
        alvo[k] = novo
    m = cabeca(pasta)
    verts, idx, *_ = sub.get_mesh_data_for_conforming(m)
    r['malha'] = [len(verts), len(idx) // 3]
    backup = mhc + '_AntesRef'
    if not EAL.does_asset_exist(backup):
        EAL.duplicate_asset(mhc, backup)          # primeira vez: guarda o rosto original
    else:                                         # tentativas seguintes partem sempre do original
        unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
        EAL.delete_asset(mhc)
        EAL.save_loaded_asset(EAL.duplicate_asset(backup, mhc), False)
    a = EAL.load_asset(mhc)
    if not sub.try_add_object_to_edit(a):
        raise RuntimeError('não abriu para edição: ' + mhc)
    try:
        p = unreal.ConformTargetParams()
        p.conform_target_mesh.target_parts_type = unreal.TargetPartsType.HEAD_ONLY
        p.conform_target_mesh.head_vertices = verts
        p.conform_target_mesh.head_vertex_indices = idx
        p.estimate_body_joints_from_mesh = False
        p.auto_solve = False
        st = p.body_conform_solve_settings
        def peso(campo, v):
            w = st.get_editor_property(campo)
            w.start = w.end = v
            st.set_editor_property(campo, w)
        if peso2d is not None:
            peso('face_landmark2d_weight', peso2d)
        if len(sys.argv) > 7:
            peso('face_icp_weight', float(sys.argv[7]))
        def ler(k):
            v = st.get_editor_property(k)
            return [round(v.start, 3), round(v.end, 3)] if hasattr(v, 'start') else str(v)
        r['ajustes'] = {k: ler(k) for k in ('face_landmark2d_weight', 'face_icp_weight', 'face_iterations', 'model_regularization')}
        p.body_conform_solve_settings = st
        vi = unreal.MinimalViewInfo()
        vi.location = unreal.Vector(*cam['loc'])
        vi.rotation = unreal.Rotator(roll=0, pitch=0, yaw=cam['yaw'])
        vi.fov = cam['fov']
        vi.aspect_ratio = 1.0
        vi.projection_mode = unreal.CameraProjectionMode.PERSPECTIVE
        p.curve_tracking_points = alvo
        p.camera_view_info = vi
        p.image_size = unreal.IntPoint(tam.x, tam.y)
        chave = unreal.MetaHumanCharacterTargetMeshKey()
        chave.head_mesh = m
        r['conform'] = bool(sub.conform_to_target_meshes(a, chave, p))
        if r['conform']:
            sub.commit_posed_state_as_a_pose(a, chave)
    finally:
        if sub.is_object_added_for_editing(a):
            sub.remove_object_to_edit(a)
    EAL.save_loaded_asset(a, False)
    r['backup'] = backup
print('MH_REF ' + json.dumps(r, ensure_ascii=False))
