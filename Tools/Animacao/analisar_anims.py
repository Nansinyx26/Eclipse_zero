"""Analisa o movimento real de animações do Kael (roda no editor): duração, trajetória da mão direita no espaço do
personagem (frente = +Y, esquerda = +X), giro do quadril e deslocamento do quadril/raiz. Classifica o tipo de golpe
pelo movimento (não pelo nome do arquivo).
    python -I Tools/UnrealRemote/ez_remote.py Tools/Animacao/analisar_anims.py <pasta> [<pasta> ...]
Saída: Data/Combate/ANIMATION_MANIFEST.csv (uma linha por animação) e imprime ANALISE {json} resumido.
"""
import csv
import json
import math
import sys

import unreal

RAIZ = 'C:/EclipseZero/EclipseZero_Unreal/EclipseZero/'
EAL = unreal.EditorAssetLibrary
AL = unreal.AnimationLibrary
CADEIA = ['root', 'pelvis', 'spine_01', 'spine_02', 'spine_03', 'clavicle_r', 'upperarm_r', 'lowerarm_r', 'hand_r']
N = 24


def comp(seq, quadro):
    t = unreal.Transform()
    out = {}
    for b in CADEIA:
        loc = AL.get_bone_pose_for_frame(seq, b, quadro, False)
        t = loc.multiply(t)              # filho * pai -> espaço do componente
        out[b] = t
    return out


def classificar(f):
    dx, dy, dz = f['mao_dx'], f['mao_dy'], f['mao_dz']
    if abs(f['giro_quadril']) > 200:
        return 'giro'
    if f['mao_amplitude'] < 25:
        return 'pose/parado'
    if dy > 45 and abs(dx) < 35 and abs(dz) < 40:
        return 'estocada'
    if dz < -55 and abs(dx) < 35:
        return 'vertical_descendente'
    if dz > 45 and abs(dx) > 25:
        return 'diagonal_ascendente'
    if dz < -35 and abs(dx) > 25:
        return 'diagonal_descendente'
    if dx > 30:
        return 'horizontal_dir_para_esq'
    if dx < -30:
        return 'horizontal_esq_para_dir'
    return 'outro'


linhas = []
resumo = {}
for pasta in sys.argv[1:]:
    for c in sorted(EAL.list_assets(pasta, recursive=True)):
        seq = EAL.load_asset(c)
        if not isinstance(seq, unreal.AnimSequence):
            continue
        nq = AL.get_num_frames(seq)
        if nq < 2:
            continue
        idx = [int(round(i * (nq - 1) / (N - 1))) for i in range(N)]
        mao, pelv, yaw = [], [], []
        for q in idx:
            T = comp(seq, q)
            m = T['hand_r'].translation
            p = T['pelvis'].translation
            mao.append((m.x, m.y, m.z))
            pelv.append((p.x, p.y, p.z))
            yaw.append(T['pelvis'].rotation.rotator().yaw)
        # momento do golpe: maior velocidade da mão
        vel = [math.dist(mao[i], mao[i + 1]) for i in range(N - 1)]
        k = max(range(N - 1), key=lambda i: vel[i])
        a = max(0, k - 3)
        b = min(N - 1, k + 4)
        giro = sum(((yaw[i + 1] - yaw[i] + 180) % 360) - 180 for i in range(N - 1))
        f = {
            'mao_dx': round(mao[b][0] - mao[a][0], 1), 'mao_dy': round(mao[b][1] - mao[a][1], 1),
            'mao_dz': round(mao[b][2] - mao[a][2], 1),
            'mao_amplitude': round(max(math.dist(mao[i], mao[j]) for i in range(0, N, 3) for j in range(0, N, 3)), 1),
            'giro_quadril': round(giro, 1),
            'desloc_quadril_cm': round(math.dist(pelv[0][:2], pelv[-1][:2]), 1),
            'pico_frac': round((k + 0.5) / (N - 1), 2),
        }
        tipo = classificar(f)
        nome = c.split('/')[-1].split('.')[0]
        linha = {'nome': nome, 'asset': c.split('.')[0], 'duracao_s': round(seq.get_play_length(), 3), 'quadros': nq,
                 'tipo_pelo_movimento': tipo, 'root_motion_ou_no_lugar': 'desloca' if f['desloc_quadril_cm'] > 40 else 'no lugar'}
        linha.update(f)
        linhas.append(linha)
        resumo[nome] = [linha['duracao_s'], tipo, f['pico_frac'], linha['root_motion_ou_no_lugar']]
with open(RAIZ + 'Data/Combate/ANIMATION_MANIFEST.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.DictWriter(fh, fieldnames=list(linhas[0].keys()))
    w.writeheader()
    w.writerows(linhas)
print('ANALISE ' + json.dumps(resumo, ensure_ascii=False))
