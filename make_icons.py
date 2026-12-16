# アイコンと OGP 画像を作る（デザインを変えたときだけ実行）
from PIL import Image, ImageDraw, ImageFont
import os, json
os.chdir(os.path.dirname(os.path.abspath(__file__)))
os.makedirs('src', exist_ok=True)
PAPER = (246, 243, 236); INK = (29, 27, 24); RED = (155, 28, 28); INK2 = (92, 86, 76)
MIN = 'C:/Windows/Fonts/yumindb.ttf'
MINR = 'C:/Windows/Fonts/yumin.ttf'
for s, name in [(48, 'favicon-48.png'), (180, 'icon-180.png'), (192, 'icon-192.png'), (512, 'icon-512.png')]:
    im = Image.new('RGB', (s, s), PAPER); d = ImageDraw.Draw(im)
    m = int(s * 0.08); w = max(1, s // 64)
    d.rectangle([m, m, s - m, s - m], outline=INK, width=w)
    d.rectangle([m + 3 * w, m + 3 * w, s - m - 3 * w, s - m - 3 * w], outline=INK, width=w)
    d.text((s / 2, s * 0.47), 'AI', font=ImageFont.truetype(MIN, int(s * 0.44)), fill=RED, anchor='mm')
    d.rectangle([s * 0.3, s * 0.72, s * 0.7, s * 0.72 + max(1, s // 40)], fill=INK)
    im.save('src/' + name)
open('src/favicon.svg', 'w', encoding='utf-8').write(
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" fill="#f6f3ec"/>'
    '<rect x="5" y="5" width="54" height="54" fill="none" stroke="#1d1b18" stroke-width="1.5"/>'
    '<rect x="9" y="9" width="46" height="46" fill="none" stroke="#1d1b18" stroke-width="1"/>'
    '<text x="32" y="41" font-family="Yu Mincho,Hiragino Mincho ProN,serif" font-weight="700" font-size="25" text-anchor="middle" fill="#9b1c1c">AI</text>'
    '<rect x="19" y="46" width="26" height="1.6" fill="#1d1b18"/></svg>')
im = Image.new('RGB', (1200, 630), PAPER); d = ImageDraw.Draw(im)
d.rectangle([40, 40, 1160, 590], outline=INK, width=3)
d.rectangle([52, 52, 1148, 578], outline=INK, width=1)
d.text((600, 150), '仕事でAIを使う人のための、公式発表で確かめたニュース', font=ImageFont.truetype(MINR, 30), fill=INK2, anchor='mm')
d.line([150, 200, 1050, 200], fill=INK, width=1)
d.text((600, 310), 'きょうのAIニュース', font=ImageFont.truetype(MIN, 104), fill=INK, anchor='mm')
d.line([150, 410, 1050, 410], fill=INK, width=4)
d.line([150, 418, 1050, 418], fill=INK, width=1)
d.text((600, 480), '3行の要約と「仕事への影響」・朝と夕方に更新', font=ImageFont.truetype(MIN, 36), fill=RED, anchor='mm')
im.save('src/og-image.png')
json.dump({"name": "きょうのAIニュース", "short_name": "AIニュース", "start_url": "/", "scope": "/", "display": "standalone",
           "background_color": "#f6f3ec", "theme_color": "#f6f3ec", "lang": "ja",
           "icons": [{"src": "/icon-192.png", "sizes": "192x192", "type": "image/png"}, {"src": "/icon-512.png", "sizes": "512x512", "type": "image/png"}]},
          open('src/manifest.json', 'w', encoding='utf-8'), ensure_ascii=False)
print('ok')
