"""Liga os idles do Kael (T-040) e o guardar da arma (T-041) às fichas DA_Hero_Kael_MH e DA_Hero_Kael (editor, PIE parado):
    python -I Tools/UnrealRemote/ez_remote.py Tools/Animacao/ligar_idles_kael.py [guardar=<AnimSequence> tempo=<s>] [intervalo=7,14]
Exploração (personalidade do Kael: firme, atento): desconfiado/observando (Thief suspicious), alternando com o idle-base.
  Fora desde 2026-11-28 (pedido do usuário "trocar idle estranho", poses conferidas em
  Docs/Evidencias/Idles/folha_idles_exploracao.png): Looter (mão no rosto, corpo torcido) e Guard (braço dobrado
  segurando uma lança que não existe); Tavern também saiu: entre 55 % e 67 % curva o tronco e baixa a cabeça
  (Docs/Evidencias/Idles/seq_tavern_thief.png e jogo_idle_novo.png).
Combate: segurando a espada (Sword idle) e guarda de combate (Combat idle); o idle-base de combate é Idle_Kael.
Animações redirecionadas por Tools/Animacao/retarget_idles.py. Imprime IDLES_KAEL {json}.
"""
import json
import sys

import unreal

EAL = unreal.EditorAssetLibrary
I = '/Game/EclipseZero/Animations/Idles/Kael/'
args = dict(a.split('=', 1) for a in sys.argv[1:])
exploracao = [EAL.load_asset(I + n) for n in ('A_Thief_suspicious_idle_Kael',)]
combate = [EAL.load_asset(I + n) for n in ('A_Sword_idle_Kael', 'A_Combat_idle_Kael')]
r = {}
for f in ('/Game/EclipseZero/Data/Heroes/DA_Hero_Kael_MH', '/Game/EclipseZero/Data/Heroes/DA_Hero_Kael'):
    d = EAL.load_asset(f)
    d.set_editor_property('idle_variations', [x for x in exploracao if x])
    d.set_editor_property('combat_idle_variations', [x for x in combate if x])
    if 'intervalo' in args:
        a, b = args['intervalo'].split(',')
        d.set_editor_property('idle_variation_interval', unreal.Vector2D(float(a), float(b)))
    if 'guardar' in args:
        d.set_editor_property('sheathe_anim', EAL.load_asset(args['guardar']) if args['guardar'] != 'nenhum' else None)
        d.set_editor_property('sheathe_attach_time', float(args.get('tempo', 0.5)))
    EAL.save_loaded_asset(d, False)
    r[f.split('/')[-1]] = {
        'exploracao': [x.get_name() for x in d.get_editor_property('idle_variations')],
        'combate': [x.get_name() for x in d.get_editor_property('combat_idle_variations')],
        'intervalo': [d.get_editor_property('idle_variation_interval').x, d.get_editor_property('idle_variation_interval').y],
        'guardar': str(d.get_editor_property('sheathe_anim')), 'raio_inimigo': d.get_editor_property('weapon_keep_drawn_enemy_radius')}
print('IDLES_KAEL ' + json.dumps(r, ensure_ascii=False))
