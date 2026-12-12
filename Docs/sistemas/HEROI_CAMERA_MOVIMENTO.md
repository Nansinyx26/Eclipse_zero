# Herói jogável, câmeras e movimentação

## Classes
| Classe | Arquivo | Papel |
|---|---|---|
| `UEZHeroDefinition` | `Source/EclipseZero/Characters/EZHeroDefinition.h` | DataAsset com a ficha do herói (espelha `CHARACTER_DEFS`) |
| `AEZHeroCharacter` | `Source/EclipseZero/Characters/EZHeroCharacter.*` | Personagem: câmeras, movimento, esquiva, dash, vida/energia base |
| `AEZPlayerController` | `Source/EclipseZero/PlayerController/EZPlayerController.*` | Registra o contexto de entrada |
| `UEZInputSet` | `Source/EclipseZero/PlayerController/EZInputSet.*` | Ações do Enhanced Input e teclas padrão |
| `AEZGameMode` | `Source/EclipseZero/WorldSystem/EZGameMode.*` | Herói + controlador do Eclipse Zero |

Assets: `Data/Heroes/DA_Hero_<Herói>`, `Characters/Heroes/Kael/BP_Hero_Kael`, `Blueprints/Core/BP_EZGameMode`,
mapa de teste `Maps/L_Prototipo_Movimento`.

## Controles (seguem o jogo original)
| Ação | Teclado/mouse | Controle | Origem |
|---|---|---|---|
| Mover | WASD / setas | analógico esquerdo (meia inclinação = caminhar) | original |
| Pulo | N | A / ✕ | original |
| Esquiva (invencível 0,35 s) | L / Espaço | B / ○ | original |
| Câmera isométrica ↔ 3ª pessoa | V | (Fase 13) | original |
| Girar a câmera | Z / C | D-pad ← → e analógico direito na isométrica | original |
| Aproximar/afastar | roda do mouse | — | original |
| Olhar (3ª pessoa) | mouse | analógico direito | novo |
| Caminhar | Ctrl (segurar) | — | novo |
| Dash | Alt | (Fase 9) | novo |

## Câmeras
- **Isométrica** (padrão, como o original): braço absoluto com pitch -50°, yaw 45°, distância 1500 (800–2600), sem
  colisão de câmera. O movimento é relativo ao yaw da câmera; Z/C giram o yaw.
- **3ª pessoa**: atrás do ombro direito (offset 0, 55, 65), distância 380 (180–750), com colisão. Usa a rotação do controle.
- A troca parte da vista atual e interpola distância, offset e rotação (`CameraBlendSpeed` = 7).

## Movimento
- Corrida = `WebMoveSpeed × 100/34` (o jogo web usa 34 unidades por metro): Kael 235 → 691 cm/s; Orion 265 → 779;
  Lyra 245 → 721; Sera 230 → 676; Drakos 205 → 603. Caminhar 220 cm/s.
- Esquiva: 1100 cm/s por 0,3 s, invencível por 0,35 s, recarga 0,55 s. Dash: 2400 cm/s por 0,18 s, recarga 1,2 s.
- Esquiva e dash forçam velocidade fixa numa direção (`StartBurst`) em vez de `LaunchCharacter`, que freava em ~0,1 s.
- Todos os valores são `EditAnywhere` e podem ser ajustados no `BP_Hero_*`.

## Visual temporário
Enquanto o herói não tem esqueleto, `UnriggedVisual` (StaticMesh) mostra o GLB original importado.
Quando `DA_Hero_*.SkeletalMesh` for definido, a malha com esqueleto substitui a temporária automaticamente.

## Verificado (2026-11-20)
- PIE nas duas câmeras, ficha do Kael aplicada, orientação do modelo (`UnriggedMeshTransform` yaw -90°).

## Pendências
- Teste manual das teclas (mover, V, Z/C, roda, N, L/Espaço, Alt, Ctrl).
- Rigging (Fase 7) e animações. Combate, defesa e golpes aéreos na Fase 9.
