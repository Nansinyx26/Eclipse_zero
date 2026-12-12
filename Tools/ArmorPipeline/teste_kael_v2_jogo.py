"""Kael v2 no herói jogável (roda no editor com o PIE do L_Eclipse_Mundo rodando):
    python -I Tools/UnrealRemote/ez_remote.py Tools/ArmorPipeline/teste_kael_v2_jogo.py <etapa>
  aplicar   troca a ficha do herói do jogador para DA_Hero_Kael_V2 (corpo inteiro + armadura + elmo) e informa o estado
  elmo      aperta o "H" (ToggleHelmet) e informa
  estado    peças criadas, elmo, animação atual, posição
Imprime EZ_V2 {json}.
"""
import json
import sys

import unreal

etapa = sys.argv[1] if len(sys.argv) > 1 else 'estado'
mundo = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
heroi = unreal.GameplayStatics.get_player_pawn(mundo, 0) if mundo else None
r = {'etapa': etapa}
if not heroi:
    print('EZ_V2 ' + json.dumps({'erro': 'sem PIE/herói'}))
    raise SystemExit
if etapa == 'aplicar':
    d = unreal.load_asset('/Game/EclipseZero/Data/Heroes/DA_Hero_Kael_V2.DA_Hero_Kael_V2')
    heroi.apply_hero_definition(d)
elif etapa == 'elmo':
    heroi.toggle_helmet()
r['ficha'] = heroi.get_hero_definition().get_name() if heroi.get_hero_definition() else None
r['pecas'] = heroi.get_armor_piece_count()
r['elmo'] = heroi.is_helmet_on()
r['trocando'] = heroi.is_helmet_swapping()
r['anim'] = heroi.get_current_anim_name()
l = heroi.get_actor_location()
r['pos'] = [round(l.x), round(l.y), round(l.z)]
mh = heroi.get_meta_human_actor()
r['metahuman'] = mh.get_class().get_name() if mh else None
print('EZ_V2 ' + json.dumps(r, ensure_ascii=False))
