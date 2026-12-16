# アイコンと OGP 画像を作る（1回だけ）
from PIL import Image, ImageDraw, ImageFont
import os, json
os.chdir(os.path.dirname(os.path.abspath(__file__)))
os.makedirs('src', exist_ok=True)
NAVY = (15, 42, 61); TEAL = (23, 163, 152); MINT = (169, 230, 223)
fb = 'C:/Windows/Fonts/YuGothB.ttc'
if not os.path.exists(fb): fb = 'C:/Windows/Fonts/meiryob.ttc'
for s, name in [(48, 'favicon-48.png'), (180, 'icon-180.png'), (192, 'icon-192.png'), (512, 'icon-512.png')]:
    im = Image.new('RGB', (s, s), NAVY); d = ImageDraw.Draw(im)
    m = s * 0.14
    d.rounded_rectangle([m, m, s - m, s - m], radius=s * 0.16, fill=TEAL)
    f = ImageFont.truetype(fb, int(s * 0.38))
    d.text((s / 2, s / 2), 'AI', font=f, fill=(255, 255, 255), anchor='mm')
    im.save('src/' + name)
open('src/favicon.svg', 'w', encoding='utf-8').write(
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="12" fill="#0f2a3d"/>'
    '<rect x="9" y="9" width="46" height="46" rx="10" fill="#17a398"/>'
    '<text x="32" y="42" font-family="Arial,Helvetica,sans-serif" font-weight="700" font-size="26" text-anchor="middle" fill="#fff">AI</text></svg>')
im = Image.new('RGB', (1200, 630), NAVY); d = ImageDraw.Draw(im)
d.ellipse([900, -120, 1320, 300], outline=TEAL, width=60)
d.rectangle([0, 600, 1200, 630], fill=TEAL)
d.rounded_rectangle([80, 120, 200, 240], radius=22, fill=TEAL)
d.text((140, 180), 'AI', font=ImageFont.truetype(fb, 60), fill=(255, 255, 255), anchor='mm')
d.text((80, 270), 'きょうのAIニュース', font=ImageFont.truetype(fb, 104), fill=(255, 255, 255))
d.text((84, 420), '仕事でAIを使う人のための、毎日のAIニュース', font=ImageFont.truetype(fb, 42), fill=MINT)
d.text((84, 490), '公式発表で確かめて、3行の要約と「仕事への影響」でまとめ', font=ImageFont.truetype(fb, 32), fill=(255, 255, 255))
im.save('src/og-image.png')
json.dump({"name": "きょうのAIニュース", "short_name": "AIニュース", "start_url": "/", "scope": "/", "display": "standalone",
           "background_color": "#f3f6f8", "theme_color": "#0f2a3d", "lang": "ja",
           "icons": [{"src": "/icon-192.png", "sizes": "192x192", "type": "image/png"}, {"src": "/icon-512.png", "sizes": "512x512", "type": "image/png"}]},
          open('src/manifest.json', 'w', encoding='utf-8'), ensure_ascii=False)
print('ok')
