from pathlib import Path
from xml.etree import ElementTree as ET
from html import escape
from math import ceil
import re
base=Path('Ryoku-Sumi/scalable')
files=sorted(base.rglob('*.svg'))
known={}
labels={}
for line in Path('coverage.tsv').read_text().splitlines()[1:]:
    name,key=line.split('\t')
    labels[key]=name
labels.update(dict(zip("drive-harddisk drive-removable-media media-flash-sd application-zip text-x-script x-office-document application-pdf application-x-rpm x-office-presentation x-office-spreadsheet audio-x-generic image-x-generic text-plain video-x-generic folder-desktop folder-documents folder-download folder-home folder-music folder-network folder folder-pictures folder-templates folder-videos user-trash-full user-trash".split(), "Drive|USB drive|SD card|Archive|Code|Document|PDF|Package|Presentation|Spreadsheet|Audio|Picture|Text|Video|Desktop|Documents|Downloads|Home|Music|Network|Folder|Pictures|Templates|Videos|Full trash|Trash".split("|"))))
for key in list(labels)+[x.stem for x in files]:
    file=next(base.glob('*/'+key+'.svg'))
    text=file.read_text()
    if text not in known:
        known[text]=labels.get(key,key)
print(len(known),len(files))
def mark(s,i):
    return re.sub(r'(?<=id=")[^"]+|(?<=url\(#)[^)]+',f'gradient{i}',s.split('>',1)[1].split('</svg>')[0])
def canvas(w,h):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}"><rect width="100%" height="100%" fill="#101014"/>'
def label(x,y,s,size,col='#F6EDDC'):
    return f'<text x="{x}" y="{y}" font-family="DejaVu Sans,sans-serif" font-size="{size}" fill="{col}">{escape(s)}</text>'
def save(name,s):
    doc=s+'</svg>'
    ET.fromstring(doc)
    Path('docs/'+name+'.svg').write_text(doc)
s=canvas(1200,410)+label(54,95,'Ryoku Sumi',68)+label(58,143,'Linux icon theme   /   1.2.0',24,'#d4c8bf')+'<circle cx="1110" cy="88" r="38" fill="#ff5425"/>'
for i,key in enumerate('pure-color-amnezia org.mozilla.thunderbird kitty pure-color-zed org.gnome.Nautilus ryomanager firefox org.telegram.desktop'.split()):
    s+=f'<g transform="translate({47+140*i} 213) scale(1.28)">'+mark((base/'apps'/(key+'.svg')).read_text(),i)+'</g>'
save('cover',s)
s=canvas(1200,ceil(len(known)/8)*146+30)
for i,(icon,name) in enumerate(known.items()):
    x,y=75+i%8*150,20+i//8*146
    s+=f'<g transform="translate({x-48} {y})">'+mark(icon,i)+'</g>'
    s+=f'<g text-anchor="middle">'+label(x,y+115,name,min(14,224/len(name)))+'</g>'
save('gallery',s)
keys = Path('coverage.tsv').read_text().splitlines()[67:147]
s = canvas(1200, 1490)
for i, row in enumerate(keys):
    name, key = row.split('\t')
    icon = (base / 'apps' / (key + '.svg')).read_text()
    x, y = 75 + i % 8 * 150, 20 + i // 8 * 146
    s += f'<g transform="translate({x-48} {y})">' + mark(icon, i) + '</g>'
    s += '<g text-anchor="middle">' + label(x, y + 115, name, min(14, 224 / len(name))) + '</g>'
save('new-1.1.0', s)
