"""Teste de COLISÃO das muralhas de Aurora com o kit (PIE rodando no L_Eclipse_Mundo):
    python -I Tools/UnrealRemote/ez_remote.py Tools/Muralhas/teste_colisao_aurora.py
- Muro: esfera de 35 cm (o tamanho da cápsula do herói) a 1 m do chão, de 6 m fora a 6 m dentro, no meio de cada
  trecho dos muros: TEM que bater num ator com a tag EZ_Muralha_Aurora.
- Portões: a mesma esfera atravessando o centro de cada portão (e 1,2 m para cada lado): NÃO pode bater em nada do kit.
Lê a posição das peças pelos rótulos (Muralha_Aurora_*_Reta*, *_Portao*). Imprime COLISAO_AURORA {json}."""
import json
import math

import unreal

TAG = 'EZ_Muralha_Aurora'
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
r = {'muros': {'ok': 0, 'falhou': []}, 'portoes': {'ok': 0, 'falhou': []}, 'erros': []}
if not w:
    r['erros'].append('sem PIE')
else:
    pecas = [a for a in unreal.GameplayStatics.get_all_actors_with_tag(w, TAG)]

    def varre(p0, p1):
        hit = unreal.SystemLibrary.sphere_trace_single(w, p0, p1, 35.0, unreal.TraceTypeQuery.ECC_VISIBILITY, True, [],
                                                       unreal.DrawDebugTrace.NONE, True)
        t = hit.to_tuple() if hit else None
        if t and t[0]:
            ator = t[9] if len(t) > 9 else None
            return ator.get_actor_label() if ator else 'algo'
        return None

    def atravessa(a, desloc_lateral=0.0):
        """Linha perpendicular ao muro (eixo +Y local = fora) passando pelo centro da peça a 1 m do chão."""
        loc, yaw = a.get_actor_location(), a.get_actor_rotation().yaw
        c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        fx, fy = -s, c          # +Y local no mundo
        lx, ly = c, s           # +X local (ao longo do muro)
        base = unreal.Vector(loc.x + lx * desloc_lateral, loc.y + ly * desloc_lateral, loc.z + 120)
        p0 = unreal.Vector(base.x + fx * 600, base.y + fy * 600, base.z)
        p1 = unreal.Vector(base.x - fx * 600, base.y - fy * 600, base.z)
        return varre(p0, p1)

    for a in pecas:
        lab = a.get_actor_label()
        if '_Reta' in lab:
            h = atravessa(a)
            if h and h.startswith('Muralha_Aurora_'):
                r['muros']['ok'] += 1
            else:
                r['muros']['falhou'].append([lab, h])
        elif '_Portao' in lab:
            for d in (0.0, -120.0, 120.0):
                h = atravessa(a, d)
                if h is None or not h.startswith('Muralha_Aurora_'):
                    r['portoes']['ok'] += 1
                else:
                    r['portoes']['falhou'].append([lab, d, h])
    r['pecas'] = len(pecas)
print('COLISAO_AURORA ' + json.dumps(r, ensure_ascii=False))
