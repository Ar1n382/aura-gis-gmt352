from PyQt5.QtGui import QImage,QPainter,QGuiApplication
from PyQt5.QtSvg import QSvgRenderer
from pathlib import Path
import os,re
os.chdir(Path(__file__).resolve().parents[1])
app=QGuiApplication([])
for file in sorted(Path('../diagrams').glob('*.svg')):
 data=file.read_text().replace('DejaVu Sans, sans-serif','Arial')
 def arrow(m):
  row=m[0]
  pts=list(map(int,re.findall(r'\d+',row.split('stroke=')[0])))
  x,y=pts[-2:]
  dx=9 if pts[-4]>x else -9
  return row+f'<polygon points="{x},{y} {x+dx},{y-4} {x+dx},{y+4}" fill="#163a5f"/>'
 data=re.sub('<(?:line|path) [^>]*marker-end[^>]+/>',arrow,data)
 svg=QSvgRenderer(data.encode())
 im=QImage(svg.defaultSize()*4,QImage.Format_RGB32)
 im.fill(0xffffffff)
 painter=QPainter(im)
 svg.render(painter)
 painter.end()
 im.save('02_Haritalar/'+file.stem+'.png')
