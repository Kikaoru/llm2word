import os
os.environ['QT_QPA_PLATFORM']='offscreen'
import main as m
m.WIN=False
app=m.QApplication([])
app.setFont(m.QFont('Noto Sans CJK SC' if os.name!='nt' else 'Microsoft YaHei UI'))
dark=m.QPalette()
for role in [m.QPalette.Base,m.QPalette.Window,m.QPalette.Button]:
    dark.setColor(role,m.QColor('#1e1e1e'))
app.setPalette(dark)
m.apply_theme(app)
w=m.Window()
w.on=True
w.dest=(1,'文档 1 - Word')
w.destination()
for t in ['请将下列结果代入原方程。','离散傅里叶变换  $X[k]$','实验记录 · 对比不同采样频率下的信号频谱','最小二乘法  $A^T A x = A^T b$']:
    m.push(w.items,t,'',50)
w.refresh()
w.resize(784,568)
w.move(0,0)
w.show()
app.processEvents()
def check(widget,label):
    app.processEvents()
    image=widget.grab().toImage()
    samples=[image.pixelColor(x,y).lightness() for x in range(1,image.width(),3) for y in range(1,image.height(),3)]
    ratio=sum(v>195 for v in samples)/len(samples)
    print(label,image.size(),ratio)
    assert ratio>.74
    if os.getenv('SHOW_CASES'):image.save(os.environ['SHOW_CASES']+'/'+label+'.png')
for j,c in enumerate([w.kind,w.combo]):
    w.tab(j)
    app.processEvents()
    c.showPopup()
    app.processEvents()
    c.view().setCurrentIndex(c.model().index(1,0))
    check(c.view().window(),'popup'+str(j))
    if j==0 and os.getenv('SHOW_CASES'):
        from PySide6.QtGui import QPainter
        pix=w.grab()
        popup=c.view().window()
        painter=QPainter(pix)
        painter.drawPixmap(w.mapFromGlobal(popup.mapToGlobal(m.QPoint(0,0))),popup.grab())
        painter.end()
        pix.save(os.environ['SHOW_CASES']+'/lightPopup.png')
    c.hidePopup()
w.tab(0)
for k,menu in enumerate([w.menu,w.area.widget().findChild(m.QMenu),w.search.createStandardContextMenu()]):
    menu.popup(w.pos())
    menu.setActiveAction(menu.actions()[0])
    check(menu,'menu'+str(k))
    menu.hide()
dialog=m.QMessageBox(m.QMessageBox.Question,'清空历史','删除本软件内的全部记录？系统剪贴板不变。',m.QMessageBox.Yes|m.QMessageBox.No,w)
dialog.show()
check(dialog,'dialog')
dialog.hide()
from PySide6.QtTest import QTest
from PySide6.QtCore import Qt,QPoint
import tempfile
def screenshot(key):
    app.processEvents()
    if os.getenv('SHOW_CASES'):
        w.grab().save(os.environ['SHOW_CASES']+'/'+key+'.png')
w.tab(1)
app.processEvents()
with tempfile.TemporaryDirectory() as folder:
    w.prefs=m.QSettings(folder+'/appearance.ini',m.QSettings.IniFormat)
    QTest.mouseClick(w.theme,Qt.LeftButton,pos=QPoint(155,22))
    assert w.night and w.prefs.value('mode')=='dark'
    screenshot('settingsDark')
    w.resize(730,485)
    screenshot('small')
    w.resize(784,568)
    QTest.mousePress(w.theme,Qt.LeftButton,pos=QPoint(152,22))
    QTest.mouseMove(w.theme,QPoint(45,22))
    QTest.mouseRelease(w.theme,Qt.LeftButton,pos=QPoint(45,22))
    assert not w.night and w.prefs.value('mode')=='light'
    screenshot('settingsLight')
    m.system_dark=lambda:True
    QTest.mouseClick(w.theme,Qt.LeftButton,pos=QPoint(250,22))
    assert w.night and w.prefs.value('mode')=='system'
    screenshot('settingsSystem')
    m.system_dark=lambda:False
    w.sync_theme()
    assert not w.night
    QTest.keyClick(w.theme,Qt.Key_Left)
    assert w.night and w.theme.value()==1
    assert not w.appearance_timer.isActive()
    w.prefs=None
w.tab(0)
app.processEvents()
screenshot('dark')
for j,c in enumerate([w.kind,w.combo]):
    w.tab(j)
    app.processEvents()
    c.showPopup()
    app.processEvents()
    c.view().setCurrentIndex(c.model().index(1,0))
    app.processEvents()
    popup=c.view().window()
    image=popup.grab().toImage()
    assert image.pixelColor(8,15).lightness()<110
    if os.getenv('SHOW_CASES'):
        image.save(os.environ['SHOW_CASES']+'/night'+str(j)+'.png')
        pix=w.grab()
        painter=m.QPainter(pix)
        painter.drawPixmap(w.mapFromGlobal(popup.mapToGlobal(QPoint(0,0))),popup.grab())
        painter.end()
        pix.save(os.environ['SHOW_CASES']+'/darkPopup'+str(j)+'.png')
    c.hidePopup()
w.tab(0)
for k,menu in enumerate([w.menu,w.area.widget().findChild(m.QMenu),w.search.createStandardContextMenu()]):
    menu.popup(w.pos())
    menu.setActiveAction(menu.actions()[0])
    app.processEvents()
    assert menu.grab().toImage().pixelColor(3,3).lightness()<110
    if os.getenv('SHOW_CASES'):menu.grab().save(os.environ['SHOW_CASES']+'/menuDark'+str(k)+'.png')
    menu.hide()
dialog.show()
app.processEvents()
if os.getenv('SHOW_CASES'):dialog.grab().save(os.environ['SHOW_CASES']+'/dialogDark.png')
print('OK light, dark, system switching and controls')
