"""Render multi-size Windows ICO, Inno wizard BMPs and PE version metadata."""
import os
os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
from pathlib import Path
import struct,sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from PySide6.QtCore import QBuffer,QIODevice,QRectF,Qt
from PySide6.QtGui import QImage,QPainter,QColor,QFont
from PySide6.QtWidgets import QApplication
from PySide6.QtSvg import QSvgRenderer
from cpc.branding import LOGO
from cpc import __version__

def build(output):
 app=QApplication.instance() or QApplication([])
 output=Path(output);output.mkdir(parents=True,exist_ok=True);renderer=QSvgRenderer(str(LOGO));assert renderer.isValid()
 frames=[]
 for size in (16,24,32,48,64,128,256):
  image=QImage(size,size,QImage.Format_ARGB32);image.fill(Qt.transparent);p=QPainter(image);renderer.render(p,QRectF(0,0,size,size));p.end()
  buffer=QBuffer();buffer.open(QIODevice.WriteOnly);assert image.save(buffer,'PNG');frames.append((size,bytes(buffer.data())))
 offset=6+16*len(frames);entries=[]
 for size,data in frames:
  entries.append(struct.pack('<BBBBHHII',size%256,size%256,0,0,1,32,len(data),offset));offset+=len(data)
 (output/'app.ico').write_bytes(struct.pack('<HHH',0,1,len(frames))+b''.join(entries)+b''.join(data for _,data in frames))
 for name,width,height,logo_size in [('wizard.bmp',164,314,116),('wizard-small.bmp',55,58,46)]:
  image=QImage(width,height,QImage.Format_RGB32);image.fill(QColor('#13283f'));p=QPainter(image);renderer.render(p,QRectF((width-logo_size)/2,18 if height>100 else 5,logo_size,logo_size))
  if height>100:
   p.setPen(QColor('#eff5fb'));p.setFont(QFont('Segoe UI',11,QFont.Bold));p.drawText(QRectF(12,155,140,100),Qt.AlignCenter|Qt.TextWordWrap,'Construction\nProject\nCoordinator')
  p.end();assert image.save(str(output/name),'BMP')
 version=tuple(map(int,__version__.split('.')))+(0,)
 (output/'version.txt').write_text(f'''VSVersionInfo(ffi=FixedFileInfo(filevers={version!r}, prodvers={version!r}, mask=0x3f, flags=0, OS=0x40004, fileType=1, subtype=0, date=(0,0)), kids=[StringFileInfo([StringTable('040904B0', [StringStruct('CompanyName','Haluvo LLC'), StringStruct('FileDescription','Construction Project Coordinator'), StringStruct('ProductName','Construction Project Coordinator'), StringStruct('FileVersion','{__version__}'), StringStruct('ProductVersion','{__version__}'), StringStruct('OriginalFilename','ConstructionProjectCoordinator.exe')])]), VarFileInfo([VarStruct('Translation',[1033,1200])])])''',encoding='utf-8')
 return output

if __name__=='__main__':build(sys.argv[1] if len(sys.argv)>1 else 'build/branding')
