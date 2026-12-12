"""Converte para PNG de verdade as texturas de Data/SwordHolster/<peça>/T_*.png que ficaram com bytes WebP.
    python Tools/SwordHolster/converter_texturas.py        (python normal: precisa de PIL)
Por quê: no preprocessar.py, Image.save() do Blender grava os bytes da imagem empacotada no GLB (WebP) mesmo com
file_format = 'PNG'; o arquivo .png sai com cabeçalho RIFF e o Interchange da Unreal lê largura 0.
Decodificação sem perdas (mesmos pixels, mesma resolução 4096²); os bytes WebP originais ficam ao lado como .webp.
Imprime CONVERTER {json}.
"""
import json
import os

from PIL import Image

RAIZ = 'C:/EclipseZero/EclipseZero_Unreal/EclipseZero/Data/SwordHolster/'
R = {}
for peca in sorted(os.listdir(RAIZ)):
    pasta = RAIZ + peca + '/'
    if not os.path.isdir(pasta):
        continue
    for f in sorted(os.listdir(pasta)):
        if not f.lower().endswith('.png'):
            continue
        arq = pasta + f
        with open(arq, 'rb') as h:
            cab = h.read(4)
        if cab != b'RIFF':
            R[f] = 'já era PNG'
            continue
        webp = arq[:-4] + '.webp'
        if not os.path.exists(webp):
            os.replace(arq, webp)
        im = Image.open(webp)
        im.load()
        modo = 'RGB' if im.mode in ('RGB', 'RGBA', 'P') else im.mode
        im.convert(modo).save(arq, 'PNG')
        R[f] = {'de': os.path.basename(webp), 'modo': modo, 'tam': list(im.size), 'kb': round(os.path.getsize(arq) / 1024)}
print('CONVERTER ' + json.dumps(R, ensure_ascii=False))
