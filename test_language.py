import os, tempfile, re, ast
from pathlib import Path
os.environ['QT_QPA_PLATFORM']='offscreen'
import main as m
m.WIN=False
app=m.QApplication([])
app.setFont(m.QFont('Noto Sans CJK SC' if os.name!='nt' else 'Microsoft YaHei UI',10))
def shot(widget,name):
    app.processEvents()
    if os.getenv('SHOW_CASES'):widget.grab().save(os.environ['SHOW_CASES']+'/'+name+'.png')
def labels(menu):
    return [x.text().split('\t')[0].replace('&','') for x in menu.actions() if x.text()]
with tempfile.TemporaryDirectory() as tmp:
    path=str(Path(tmp)/'appearance.ini')
    prefs=m.QSettings(path,m.QSettings.IniFormat)
    w=m.Window(prefs)
    w.resize(900,630)
    w.on=True
    w.dest=(1,'Project notes - Word')
    for t in ['Proof: $Ax=b$','Chapter 3 · Orthogonal projections','Least squares  $A^T A x = A^T b$']:
        m.push(w.items,t,'',50)
    w.refresh();w.destination();w.show()
    w.search.setText('A')
    w.kind.setCurrentIndex(1)
    w.tab(1)
    shot(w,'languageZH')
    w.language.setCurrentIndex(1)
    assert w.theme.labels==('Light','Dark','System')
    assert labels(w.menu)==['Open llm2word','Pause history','Quit']
    assert 'Paste' in labels(w.search.createStandardContextMenu())
    assert w.combo.itemText(4)=='200 items'
    assert w.search.text()=='A' and w.kind.currentIndex()==1 and w.kind.currentText()=='Equations'
    assert labels(w.area.widget().findChild(m.QMenu))==['Copy as plain text','Paste as plain text','Delete item']
    assert all(not re.search('[一-龥]',l.text()) for l in w.findChildren(m.QLabel) if l.isVisible())
    w.theme.setValue(1)
    shot(w,'languageEN')
    w.tab(0)
    w.search.clear()
    w.kind.setCurrentIndex(0)
    shot(w,'historyEN')
    dialog=m.make_box(w,'清空历史','删除本软件内的全部记录？系统剪贴板不变。',True)
    dialog.show()
    assert dialog.button(m.QMessageBox.Yes).text()=='Yes'
    shot(dialog,'dialogEN')
    dialog.close()
    w.language.setCurrentIndex(0)
    assert labels(w.menu)==['打开 llm2word','暂停记录','退出']
    assert '粘贴' in labels(w.search.createStandardContextMenu())
    assert w.kind.itemText(1)=='仅公式'
    assert w.combo.itemText(4)=='200 条'
    assert labels(w.area.widget().findChild(m.QMenu))[0]=='复制为纯文本'
    assert m.make_box(w,'清空历史','',True).button(m.QMessageBox.No).text()=='否'
    w.language.setCurrentIndex(1)
    w2=m.Window(m.QSettings(path,m.QSettings.IniFormat))
    assert w2.language.currentIndex()==1 and w2.night and w2.tabs[1].text()=='Preferences'
    for module in ('native.py','convert.py'):
        for node in ast.walk(ast.parse(Path(module).read_text('utf8'))):
            if isinstance(node,ast.Constant) and isinstance(node.value,str) and re.search('[一-龥]',node.value):
                assert node.value in m.EN,node.value
    print('OK language, menus, dialogs, persistence, error coverage')
