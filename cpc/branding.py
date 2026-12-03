"""Original vector branding shared by source, executable and installer."""
from pathlib import Path
from PySide6.QtCore import Qt,QRectF
from PySide6.QtGui import QIcon,QPixmap,QPainter
from PySide6.QtSvg import QSvgRenderer

LOGO=Path(__file__).with_name('assets')/'cpc-logo.svg'

def application_icon():
 renderer=QSvgRenderer(str(LOGO))
 if not renderer.isValid():raise RuntimeError('Application logo resource is missing or invalid')
 icon=QIcon()
 for size in (16,24,32,48,64,128,256):
  pixmap=QPixmap(size,size);pixmap.fill(Qt.transparent);painter=QPainter(pixmap);renderer.render(painter,QRectF(0,0,size,size));painter.end();icon.addPixmap(pixmap)
 return icon
