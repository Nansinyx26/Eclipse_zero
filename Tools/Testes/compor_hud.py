"""Junta a cena e a HUD de Tools/Testes/foto_hud.py (roda fora do Unreal: python Tools/Testes/compor_hud.py <prefixo>)."""
import sys

from PIL import Image

P = 'C:/EclipseZero/EclipseZero_Unreal/EclipseZero/Saved/Screenshots/Retratos/'
pre = sys.argv[1]
cena = Image.open(P + pre + '_cena.png').convert('RGBA')
hud = Image.open(P + pre + '_hud.png').convert('RGBA').resize(cena.size)
Image.alpha_composite(cena, hud).convert('RGB').save(P + pre + '_tela.png')
print('COMPOR ok', P + pre + '_tela.png')
