"""Fotos das PEÇAS na Metrópole (Tools/Pisos/aplicar_pecas_metropole.py) no PIE. Antes, levar o herói para perto
(ir_para.py) para o World Partition carregar as células:
    python -I Tools/UnrealRemote/ez_remote.py Tools/Testes/foto_metropole_pecas.py <pasta> [sufixo] [vistas...]
Vistas: borda (rua olhando o meio-fio, a canaleta e o LED da Praça Central), canaleta (de perto), canto (quina de
uma zona, do alto), tampa (uma tampa da rua), doca1/doca2 (plataformas de carga do Distrito Industrial).
Imprime FOTO_PECAS_METRO {json}."""
import json
import os
import sys

import unreal

RAIZ = 'C:/EclipseZero/EclipseZero_Unreal/EclipseZero/'
a = sys.argv[1:]
pasta = a[0]
suf = a[1] if len(a) > 1 else ''
nomes = a[2:] or ['borda', 'canaleta', 'canto', 'tampa', 'doca1', 'doca2']
D = json.load(open(RAIZ + 'Data/Mundo/metropole_pisos.json', encoding='utf-8'))
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
cam = next(x for x in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.SceneCapture2D) if x.get_actor_label() == 'Teste_Camera')
sc = cam.get_editor_property('capture_component2d')
sc.set_editor_property('capture_source', unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR)
rotulos = {x.get_actor_label(): x for x in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor)
           if x.get_actor_label().startswith('PecasMetro_')}
os.makedirs(pasta, exist_ok=True)
V = unreal.Vector
c = D['metro_centro']['centro_m']
cx, cy, cz, t = c[0] * 100, c[1] * 100, -25000.0, D['metro_centro']['lado_m'] * 100
borda_y = cy - t / 2
fotos, faltou = [], []
for n in nomes:
    if n == 'borda':
        pos, alvo = V(cx + 1200, borda_y - 300, cz + 170), V(cx + 2600, borda_y, cz)
    elif n == 'canaleta':
        pos, alvo = V(cx + 2000, borda_y - 140, cz + 95), V(cx + 2300, borda_y + 10, cz)
    elif n == 'canto':
        pos, alvo = V(cx + t / 2 + 700, borda_y - 700, cz + 600), V(cx + t / 2, borda_y, cz)
    elif n == 'tampa':
        ta = rotulos.get('PecasMetro_Ruas_Tampas')
        if not ta:
            faltou.append(n)
            continue
        p0 = ta.get_editor_property('transforms')[len(ta.get_editor_property('transforms')) // 2].translation
        o = ta.get_actor_location()
        q = V(o.x + p0.x, o.y + p0.y, o.z + p0.z)
        pos, alvo = V(q.x - 250, q.y - 150, q.z + 160), q
    else:
        d = rotulos.get('PecasMetro_Doca%s_Degraus' % n[-1])
        if not d:
            faltou.append(n)
            continue
        q = d.get_actor_location()
        pos, alvo = V(q.x - 500, q.y - 650, q.z + 260), V(q.x, q.y + 250, q.z + 30)
    cam.set_actor_location(pos, False, True)
    cam.set_actor_rotation(unreal.MathLibrary.find_look_at_rotation(pos, alvo), True)
    sc.set_editor_property('fov_angle', 70.0)
    rt = unreal.RenderingLibrary.create_render_target2d(w, 1600, 900, unreal.TextureRenderTargetFormat.RTF_RGBA8_SRGB)
    sc.set_editor_property('texture_target', rt)
    sc.capture_scene()
    unreal.RenderingLibrary.export_render_target(w, rt, pasta, 'pecas_%s%s.png' % (n, suf))
    fotos.append(n)
print('FOTO_PECAS_METRO ' + json.dumps({'fotos': fotos, 'faltou': faltou, 'pecas': len(rotulos)}))
