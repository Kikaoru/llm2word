import os, sys, re, json, time, ctypes as ct
from ctypes.wintypes import MSG
from pathlib import Path
ROOT=Path(__file__).resolve().parent
WIN=sys.platform=='win32'
if WIN:
    os.chdir(ROOT)
    dlls=[os.add_dll_directory(str(p)) for p in [ROOT/'runtime/PySide6',ROOT/'runtime/pywin32_system32'] if p.exists()]
    if (ROOT/'runtime/pypandoc/files/pandoc.exe').exists():
        os.environ['PYPANDOC_PANDOC']=str(ROOT/'runtime/pypandoc/files/pandoc.exe')
    def error(t,v,tb):
        msg=message(v) if 'message' in globals() else type(v).__name__
        ct.windll.user32.MessageBoxW(None,msg,'llm2word',16)
    sys.excepthook=error
    import native as n
from PySide6.QtWidgets import *
from PySide6.QtCore import QTranslator,QObject,QEvent,Qt,QTimer,QSize,QPoint,QPointF,QRect,QSettings
from PySide6.QtGui import QIcon,QFont,QColor,QPalette,QPainter,QPen,QPainterPath
from PySide6.QtNetwork import QLocalServer,QLocalSocket

# UI strings only. Never translate clipboard entries, search terms or window titles.
EN={
    '界面语言':'Language','外观主题':'Theme','浅色':'Light','深色':'Dark','跟随系统':'System',
    '浅色、深色、跟随系统。可用左右方向键切换。':'Light, Dark, or System. Use the arrow keys to switch.',
    '剪贴板历史':'Clipboard history','偏好设置':'Preferences','打开历史':'Open history',
    '公式直贴':'Paste equations','开启记录':'Enable history','暂停记录':'Pause history',
    '全部类型':'All types','仅公式':'Equations','仅文本':'Text only',
    '搜索文本或公式…':'Search text or equations…','清空历史':'Clear history',
    '粘贴目标':'Paste to','单击记录即可粘贴':'Click an item to paste',
    '记录已暂停 · 仍可使用公式直贴':'History paused · Equation shortcut still works',
    'ƒx   公式':'ƒx   Equation','T   文本':'T   Text','插入 Word':'Insert in Word','粘贴':'Paste',
    '复制为纯文本':'Copy as plain text','粘贴为纯文本':'Paste as plain text','删除记录':'Delete item',
    '已复制纯文本':'Copied as plain text','历史记录上限':'History limit','自动记录剪贴板':'Clipboard history',
    '本机存储':'Local storage','窗口与托盘':'Window and tray','使用方式':'How to paste',
    '开启后会保存复制的文字，包括可能的密码及验证码。使用 Windows 当前用户加密，最多 12 MB。暂停不会删除旧记录。':
        'Saved text may include passwords or codes. Windows encrypts up to 12 MB for your account. Pausing keeps existing items.',
    '关闭窗口后继续驻留。单击托盘图标打开窗口，右键可暂停或退出。':
        'Closing hides the window. Click the tray icon to reopen it, or right-click to pause or quit.',
    '先单击目标输入框，按 Ctrl + Alt + H，再单击记录。公式仅插入桌面版 Word 正文，文本会替换系统剪贴板。':
        'Click a text field, press Ctrl + Alt + H, then click an item. Equations require desktop Word. Plain text replaces the clipboard.',
    '退出程序':'Quit llm2word','退出':'Quit','打开 llm2word':'Open llm2word',
    '记录中':'History enabled','未记录':'History paused',
    '请先单击输入框，再按 Ctrl + Alt + H':'Click a text field, then press Ctrl + Alt + H',
    '没有匹配的记录':'No matching items','还没有剪贴记录':'No clipboard history yet',
    '换个关键词或类型试试':'Try a different keyword or filter.',
    '复制文字或带公式的回答后，它们将显示在这里。':'Copied text and equations will appear here.',
    '点击「开启记录」，在本机保存之后复制的内容。':'Click Enable history to save new copies on this PC.',
    '历史读取失败':'Could not load history',
    '无法解密，记录功能已禁用。请备份并移走 history.bin 后重新启动。':
        'History was disabled because decryption failed. Back up history.bin, move it out of the data folder and restart.',
    '快捷键冲突':'Shortcut unavailable','注册失败，请关闭占用该快捷键的程序。':'Close the app using this shortcut and restart llm2word.',
    '无法写入':'Could not save history','保存失败，磁盘上的旧记录可能仍然存在。已暂停。':
        'History has been paused. Previously saved items may still be on disk.',
    '减少上限':'Reduce history limit','将删除最早的 {n} 条，继续吗？':'Remove the oldest entries ({n}) and continue?',
    '开启本机历史':'Enable local history',
    '将自动保存新复制的文字和公式，可能包含密码、验证码等敏感内容。重启后继续记录，可随时暂停或清空。是否开启？':
        'Newly copied text and equations will be saved automatically, including any passwords or verification codes. Recording continues after restart. You can pause or clear history at any time. Enable history?',
    '删除本软件内的全部记录？系统剪贴板不变。':'Delete all items in llm2word? The Windows clipboard will stay unchanged.',
    '请先复制一段带公式的回答。':'Copy an answer containing equations first.',
    '公式直贴失败':'Could not paste equations','未能粘贴':'Paste failed',
    '窗口已改变，请重新选择粘贴目标。':'The window changed. Select the paste target again.',
    '无法切换到目标':'Could not activate the target',
    '目标窗口未激活。请先点目标输入框，再用快捷键打开历史。':'Click the target field, then reopen history with Ctrl + Alt + H.',
    '请先单击 Word 正文，再按 Ctrl + Alt + H 打开历史。':'Click in the body of a Word document, then press Ctrl + Alt + H.',
    '请仅保留一个 Word 实例。':'Keep only one instance of Word open.',
    '请在 Word 正文中单击，不要选中文字。':'Click in the document body without selecting any text.',
    '窗口或光标发生变化，已取消。':'The window or cursor moved. Insertion cancelled.',
    '请松开修饰键后再粘贴。':'Release the modifier keys before pasting.',
    '目标已改变，已取消粘贴。':'The target changed. Paste cancelled.',
    '转换失败':'Conversion failed','缺少公式源码，请用 ChatGPT 回答下方的复制按钮。':'Missing equation source. Use the copy button below the ChatGPT answer.',
    '请分段复制。':'Copy a smaller section and try again.',
    '包含不支持的嵌入内容，请改用复制回答按钮。':'Unsupported embedded content. Use the copy button below the answer.',
    r'未找到公式。请使用 ChatGPT 回答下方的复制按钮，或复制带有 \( ... \) 或 $$ ... $$ 的内容。':
        r'No equations found. Use the copy button below the answer, or copy text with \( ... \) or $$ ... $$ delimiters.',
    '公式数量校验失败，未插入。请拆分内容重试。':'The equation count changed. Nothing was inserted. Try smaller sections.',
    '无法启动本地单实例服务。':'Unable to start the local single-instance service.',
    '操作失败，请重试。':'Operation failed. Please try again.',
    '请检查目标窗口和剪贴板后重试。':'Check the target window and clipboard, then try again.',
    '更多操作':'More actions','清除搜索内容':'Clear search','是':'Yes','否':'No','确定':'OK',
}
LANG='zh'
def tr(s):
    return EN.get(s,s) if LANG=='en' else s

def message(s):
    # External diagnostics can contain clipboard excerpts and use a different locale.
    if isinstance(s,Exception):
        key=str(s)
        if key in EN:return tr(key)
        return tr('请检查目标窗口和剪贴板后重试。')+' ('+type(s).__name__+')'
    return tr(s)

class ControlTranslator(QTranslator):
    names={'Undo':'撤销','Redo':'重做','Cut':'剪切','Copy':'复制','Paste':'粘贴',
           'Delete':'删除','Select All':'全选','Clear':'清空','Clear text':'清除搜索内容',
           'Yes':'是','No':'否','OK':'确定','Cancel':'取消','Close':'关闭',
           'Show Details...':'显示详情','Hide Details...':'隐藏详情',
           'Open':'打开','Help':'帮助','Restore Defaults':'恢复默认设置',
           'Copy Link Location':'复制链接地址','Copy Link':'复制链接','Select all':'全选'}
    def isEmpty(self):
        return False
    def translate(self,context,sourceText,disambiguation=None,n=-1):
        if LANG=='zh' and context in ('QLineEdit','QWidgetTextControl','QMessageBox',
              'QPlatformTheme','QDialogButtonBox','QTextControl','QAbstractSpinBox','QMenu'):
            return self.names.get(sourceText.replace('&',''),sourceText)
        return sourceText

def make_box(parent,title,body,ask=False):
    box=QMessageBox(parent)
    box.setWindowTitle(tr(title))
    box.setTextFormat(Qt.PlainText)
    box.setText(message(body))
    box.setIcon(QMessageBox.Question if ask else QMessageBox.Warning)
    box.setStandardButtons(QMessageBox.Yes|QMessageBox.No if ask else QMessageBox.Ok)
    for code,key in ((QMessageBox.Yes,'是'),(QMessageBox.No,'否'),(QMessageBox.Ok,'确定')):
        b=box.button(code)
        if b is not None:b.setText(tr(key))
    box.setDefaultButton(QMessageBox.No if ask else QMessageBox.Ok)
    return box

def ask(parent,title,body):
    return make_box(parent,title,body,True).exec()

def warn(parent,title,body):
    return make_box(parent,title,body).exec()

LIMITS=(10,25,50,100,200,500)
def limit_label(value):
    return str(value)+(' items' if LANG=='en' else ' 条')


# Paired tokens keep the widget palette and popup surfaces in sync.
COLORS = {
    'canvas':   ('#f4f6fa','#141a25'),
    'surface':  ('#ffffff','#202a39'),
    'hover':    ('#eef4ff','#2a394f'),
    'sidebar':  ('#e9eff9','#101620'),
    'line':     ('#d7e0f0','#39495e'),
    'edge':     ('#bac9df','#52657e'),
    'ink':      ('#192c4c','#f0f5ff'),
    'soft':     ('#516480','#b7c6dd'),
    'inactive': ('#60718b','#9bacc5'),
    'blue':     ('#2458cf','#3964cc'),
    'over':     ('#1744ad','#3159bd'),
    'ring':     ('#5286e3','#85b7ff'),
    'selected': ('#dceaff','#304e79'),
    'seltext':  ('#103b84','#f1f7ff'),
    'link':     ('#1744ad','#a5ccff'),
    'visited':  ('#55398a','#d2b9ff'),
    'error':    ('#ab3041','#ff9da9'),
    'greenbg':  ('#def4ef','#163f3c'),
    'green':    ('#116855','#8aebd1'),
    'track':    ('#e2eaf6','#0f1622'),
}
def colors(dark):
    return {k:v[int(dark)] for k,v in COLORS.items()}

def style(c):
    return """
QWidget {color:%(ink)s;font-size:14px}
QMainWindow,QWidget#root,QDialog,QMessageBox {background:%(canvas)s}
QFrame#nav {background:%(sidebar)s;border:none;border-right:1px solid %(line)s}
QLabel#brand {font-size:23px;font-weight:bold}
QLabel#caption {color:%(soft)s;font-size:12px}
QLabel#head {font-size:24px;font-weight:bold}
QLabel#soft {color:%(soft)s;font-size:13px}
QLabel#strong {font-weight:bold;font-size:15px}
QLabel#tag {background:%(selected)s;color:%(seltext)s;border-radius:6px;padding:6px;font-size:13px;font-weight:bold}
QLabel#tag[math="true"] {background:%(greenbg)s;color:%(green)s}
QPushButton,QComboBox,QLineEdit {background:%(surface)s;border:1px solid %(line)s;border-radius:7px;padding:8px 12px}
QPushButton:hover,QComboBox:hover,QLineEdit:focus {border-color:%(ring)s;background:%(hover)s}
QPushButton#menu {background:transparent;color:%(ink)s;text-align:left;border:none;padding:13px}
QPushButton#menu:hover {background:%(hover)s}
QPushButton#menu:checked {background:%(selected)s;color:%(seltext)s;font-weight:bold}
QPushButton#primary,QMessageBox QPushButton:default {background:%(blue)s;color:white;border:none;padding:10px 16px}
QPushButton#primary:hover,QMessageBox QPushButton:default:hover {background:%(over)s}
QPushButton#danger {color:%(error)s}
QFrame#card {background:%(surface)s;border:1px solid %(line)s;border-radius:10px}
QFrame#card:hover {border-color:%(ring)s}
QScrollArea,QWidget#rows {background:transparent;border:none}
QScrollBar:vertical {width:9px;background:transparent}
QScrollBar::handle:vertical {background:%(edge)s;border-radius:4px;min-height:25px}
QScrollBar::add-line:vertical,QScrollBar::sub-line:vertical {height:0}
QScrollBar::add-page:vertical,QScrollBar::sub-page:vertical {background:transparent}
QMenu,QToolTip,QAbstractItemView,QComboBox QAbstractItemView {
    background:%(surface)s;color:%(ink)s;border:1px solid %(edge)s;
    selection-background-color:%(selected)s;selection-color:%(seltext)s;padding:4px;outline:none
}
QMenu::item {padding:8px 20px;color:%(ink)s;border-radius:6px}
QMenu::separator {height:1px;background:%(line)s;margin:4px}
QMenu::item:selected {background:%(selected)s;color:%(seltext)s}
QMenu::item:disabled,QPushButton:disabled {color:%(inactive)s}
QComboBox {combobox-popup:0;padding-right:30px}
QComboBox::down-arrow {image:none}
QComboBox::drop-down {width:24px;border:0px}
QComboBox:focus,QPushButton:focus {border-color:%(ring)s}
QLineEdit {placeholder-text-color:%(soft)s;selection-color:%(seltext)s;selection-background-color:%(selected)s}
QDialog QLabel,QMessageBox QLabel {background:transparent;color:%(ink)s}
QDialog QPushButton,QMessageBox QPushButton {min-width:62px}
QToolTip {padding:6px}
""" % c
STYLE=style(colors(False))

def system_dark():
    if WIN:
        try:
            import winreg
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER,
                    r'Software\Microsoft\Windows\CurrentVersion\Themes\Personalize') as key:
                return winreg.QueryValueEx(key,'AppsUseLightTheme')[0]==0
        except OSError:
            pass
    return QApplication.styleHints().colorScheme()==Qt.ColorScheme.Dark

def tint_titlebar(window,dark):
    if WIN and isinstance(window,(QMainWindow,QDialog)) and window.isWindow():
        try:
            value=ct.c_int(int(dark))
            ct.windll.dwmapi.DwmSetWindowAttribute(ct.c_void_p(int(window.winId())),20,
                                                  ct.byref(value),ct.sizeof(value))
        except (AttributeError,OSError):
            pass

class TitleBars(QObject):
    def eventFilter(self,obj,event):
        if event.type()==QEvent.Show:
            tint_titlebar(obj,bool(QApplication.instance().property('night')))
        return False

def apply_theme(app,dark=False):
    if not app.property('styled'):
        app.setStyle('Fusion')
        app.setProperty('styled',True)
    c=colors(dark)
    app.setProperty('night',dark)
    p=QPalette()
    for role,key in {
        'Window':'canvas','WindowText':'ink','Text':'ink','Base':'surface',
        'AlternateBase':'hover','Button':'surface','ButtonText':'ink',
        'ToolTipBase':'surface','ToolTipText':'ink','Light':'surface','Midlight':'hover',
        'Mid':'edge','Dark':'soft','Shadow':'line','Link':'link','LinkVisited':'visited',
        'Highlight':'selected','HighlightedText':'seltext','Accent':'blue','PlaceholderText':'inactive'
    }.items():
        p.setColor(getattr(QPalette.ColorRole,role),QColor(c[key]))
    for role in ('Text','WindowText','ButtonText','HighlightedText'):
        p.setColor(QPalette.Disabled,getattr(QPalette.ColorRole,role),QColor(c['inactive']))
    app.setPalette(p)
    app.setStyleSheet(style(c))
    if WIN:
        for window in app.topLevelWidgets():
            if window.isVisible():tint_titlebar(window,dark)

def current_colors():
    return colors(bool(QApplication.instance().property('night')))

class ChoiceDelegate(QStyledItemDelegate):
    # Draw the row once. Fusion otherwise overlays its focus frame on the selection.
    def sizeHint(self,opt,index):
        return QSize(112,max(36,opt.fontMetrics.height()+14))
    def paint(self,p,opt,index):
        c=current_colors()
        chosen=bool(opt.state & (QStyle.State_Selected|QStyle.State_HasFocus|QStyle.State_MouseOver))
        p.save()
        p.setRenderHint(QPainter.Antialiasing)
        if chosen:
            p.setPen(Qt.NoPen)
            p.setBrush(QColor(c['selected']))
            p.drawRoundedRect(opt.rect.adjusted(0,1,0,-1),6,6)
        p.setPen(QColor(c['seltext' if chosen else 'ink']))
        p.setFont(opt.font)
        p.drawText(opt.rect.adjusted(10,0,-6,0),Qt.AlignLeft|Qt.AlignVCenter,str(index.data()))
        p.restore()

class ThemeSlider(QSlider):
    labels=('浅色','深色','跟随系统')
    def __init__(self,value):
        super().__init__(Qt.Horizontal)
        self.setRange(0,2)
        self.setSingleStep(1)
        self.setPageStep(1)
        self.setValue(value)
        self.setFixedSize(312,44)
        self.setFocusPolicy(Qt.StrongFocus)
        self.setCursor(Qt.PointingHandCursor)
        self.setAccessibleName('外观主题')
        self.setAccessibleDescription('浅色、深色、跟随系统。可用左右方向键切换。')
        self.hover=-1
        self.setMouseTracking(True)
    def slot(self,e):
        return min(2,max(0,int(e.position().x()*3/self.width())))
    def mousePressEvent(self,e):
        if e.button()==Qt.LeftButton:
            self.setSliderDown(True)
            self.setSliderPosition(self.slot(e))
    def mouseMoveEvent(self,e):
        self.hover=self.slot(e)
        if self.isSliderDown():self.setSliderPosition(self.hover)
        self.update()
    def mouseReleaseEvent(self,e):
        if e.button()==Qt.LeftButton:
            self.setSliderPosition(self.slot(e))
            self.setSliderDown(False)
    def leaveEvent(self,e):
        self.hover=-1
        self.update()
    def wheelEvent(self,e):
        e.ignore()
    def paintEvent(self,e):
        c=current_colors()
        p=QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setPen(QPen(QColor(c['ring' if self.hasFocus() and self.testAttribute(Qt.WA_KeyboardFocusChange) else 'line']),1))
        p.setBrush(QColor(c['track']))
        p.drawRoundedRect(self.rect().adjusted(1,1,-1,-1),10,10)
        for i,title in enumerate(self.labels):
            active=i==self.value()
            area=QRect(4+i*101,4,101,36)
            if active or i==self.hover:
                p.setPen(Qt.NoPen)
                p.setBrush(QColor(c['blue' if active else 'hover']))
                p.drawRoundedRect(area,7,7)
            ink=QColor('#ffffff' if active else c['ink'])
            p.setPen(QPen(ink,1.45,Qt.SolidLine,Qt.RoundCap,Qt.RoundJoin))
            p.setBrush(Qt.NoBrush)
            font=self.font()
            font.setBold(active)
            p.setFont(font)
            tw=p.fontMetrics().horizontalAdvance(title)
            x=area.center().x()-(tw+22)//2+7
            y=area.center().y()+1
            p.save()
            p.translate(x,y)
            if i==0:
                p.drawEllipse(QPoint(0,0),4,4)
                for _ in range(8):
                    p.drawLine(0,-7,0,-8)
                    p.rotate(45)
            elif i==1:
                moon=QPainterPath()
                moon.addEllipse(QPointF(0,0),7,7)
                cut=QPainterPath()
                cut.addEllipse(QPointF(4,-3),6.5,6.5)
                p.drawPath(moon.subtracted(cut))
            else:
                p.drawRoundedRect(-7,-6,14,10,2,2)
                p.drawLine(0,4,0,7)
                p.drawLine(-4,7,4,7)
            p.restore()
            p.drawText(QRect(x+15,4,tw+3,36),Qt.AlignLeft|Qt.AlignVCenter,title)
        p.end()

class Dropdown(QComboBox):
    def paintEvent(self,event):
        super().paintEvent(event)
        painter=QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.setPen(QPen(QColor(current_colors()['soft']),1.8,Qt.SolidLine,Qt.RoundCap,Qt.RoundJoin))
        x,y=self.width()-17,self.height()//2
        painter.drawPolyline([QPoint(x-4,y-2),QPoint(x,y+2),QPoint(x+4,y-2)])
        painter.end()

def dropdown():
    combo=Dropdown()
    view=QListView()
    view.setMouseTracking(True)
    view.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
    view.setMinimumWidth(126)
    combo.setView(view)
    combo.setItemDelegate(ChoiceDelegate(combo))
    combo.setMinimumWidth(126)
    return combo

def lab(s,key='soft'):
    w=QLabel(tr(s));w.setProperty('key',s if s in EN else '');w.setTextFormat(Qt.PlainText);w.setObjectName(key);return w
def button(s,f,key=''):
    w=QPushButton(tr(s));w.setProperty('key',s if s in EN else '');w.setObjectName(key);w.clicked.connect(lambda checked=False:f());w.setCursor(Qt.PointingHandCursor);return w
def line(box,*items):
    row=QHBoxLayout();row.setSpacing(10);box.addLayout(row)
    for i in items:
        if i is None: row.addStretch()
        else: row.addWidget(i)
    return row
def mathlike(t,h):
    return bool(h or re.search(r'\\(?:\(|\[|frac|sqrt|begin|sum|int|lim|boxed|dfrac)|\$[^$]+\$',t))
def push(items,t,h,limit):
    entry=dict(t=t,h=h,m=mathlike(t,h),date=time.strftime('%m-%d  %H:%M'))
    items[:]=[entry]+[i for i in items if i['t']!=t][:limit-1]
    total=0
    for j,i in enumerate(items):
        total+=len(i['t'].encode())+len(i['h'].encode())
        if total>12*1024*1024:
            del items[j:];break

class Clip(QFrame):
    def __init__(self,win,i):
        super().__init__();self.setObjectName('card');self.setCursor(Qt.PointingHandCursor)
        self.win=win;self.data=i;self.setFixedHeight(106)
        box=QVBoxLayout(self);box.setContentsMargins(16,10,14,10)
        m=i['m'];tag=lab('ƒx   公式' if m else 'T   文本','tag');tag.setProperty('math',m)
        menu=QMenu(self)
        menu.addAction(tr('复制为纯文本'),lambda:win.copy(i))
        menu.addAction(tr('粘贴为纯文本'),lambda:win.send(i,False))
        menu.addAction(tr('删除记录'),lambda:win.remove(i))
        more=button('···',lambda:None);more.setMenu(menu);more.setAccessibleName(tr('更多操作'))
        self.setContextMenuPolicy(Qt.CustomContextMenu)
        self.customContextMenuRequested.connect(lambda point:menu.popup(self.mapToGlobal(point)))
        line(box,tag,lab(i['date']),None,lab('插入 Word' if m else '粘贴'),more)
        self.preview=lab('','strong');self.preview.setMinimumWidth(0)
        self.preview.setSizePolicy(QSizePolicy.Ignored,QSizePolicy.Preferred)
        box.addWidget(self.preview)
    def resizeEvent(self,e):
        self.preview.setText(self.preview.fontMetrics().elidedText(' '.join(self.data['t'].split())[:500],Qt.ElideRight,self.width()-40))
    def mouseReleaseEvent(self,e):
        if e.button()==Qt.LeftButton and self.rect().contains(e.position().toPoint()):self.win.send(self.data,self.data['m'])

class Window(QMainWindow):
    def __init__(self,prefs=None):
        super().__init__()
        global LANG
        self.setWindowTitle('llm2word');self.resize(930,640);self.setMinimumSize(730,485)
        self.dest=None;self.items=[];self.limit=50;self.on=False;self.seq=0;self.busy=False
        self.first=True; self.load_error=False
        if WIN:
            folder=Path(os.environ['LOCALAPPDATA'])/'llm2word';folder.mkdir(exist_ok=True)
            self.store=folder/'history.bin';self.first=not self.store.exists()
            if not self.first:
                try:
                    data=json.loads(n.unlock(self.store.read_bytes()))
                    self.items,self.on,self.limit=data['items'],data['on'],data['limit']
                except Exception:self.load_error=True
            self.seq=n.seq()
        self.prefs=QSettings(str(folder/'appearance.ini'),QSettings.IniFormat) if WIN else prefs
        LANG='en' if self.prefs and self.prefs.value('language','zh')=='en' else 'zh'
        app=QApplication.instance()
        if not hasattr(app,'ui_translator'):
            app.ui_translator=ControlTranslator(app)
            app.installTranslator(app.ui_translator)
        mode=self.prefs.value('mode','light') if self.prefs else 'light'
        self.theme=ThemeSlider({'light':0,'dark':1,'system':2}.get(mode,0))
        self.theme.valueChanged.connect(self.choose_theme)
        self.night=None
        self.sync_theme()
        QApplication.styleHints().colorSchemeChanged.connect(self.theme_changed)
        self.appearance_timer=QTimer(self)
        self.appearance_timer.timeout.connect(self.sync_theme)
        if self.theme.value()==2:self.appearance_timer.start(1800)
        root=QWidget();root.setObjectName('root');self.setCentralWidget(root)
        outer=QHBoxLayout(root);outer.setContentsMargins(0,0,0,0);outer.setSpacing(0)
        nav=QFrame();nav.setObjectName('nav');nav.setFixedWidth(191);outer.addWidget(nav)
        side=QVBoxLayout(nav);side.setContentsMargins(16,28,16,22);side.setSpacing(8)
        mark=QLabel();mark.setPixmap(QIcon(str(ROOT/'app.ico')).pixmap(35,35))
        line(side,mark,lab('llm2word','brand'),None);side.addSpacing(26)
        self.tabs=[]
        for j,title in enumerate(['剪贴板历史','偏好设置']):
            b=button(title,lambda j=j:self.tab(j),'menu');b.setCheckable(True);side.addWidget(b);self.tabs.append(b)
        side.addStretch()
        for s in ['打开历史','Ctrl + Alt + H','','公式直贴','Ctrl + Alt + Shift + V','','v0.2.3   /   Windows']:
            side.addWidget(lab(s,'caption'))
        self.stack=QStackedWidget();outer.addWidget(self.stack)
        pages=[]
        for j in range(2):
            p=QWidget()
            if j==1:
                scroll=QScrollArea();scroll.setWidgetResizable(True);scroll.setWidget(p)
                scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
                self.stack.addWidget(scroll)
            else:self.stack.addWidget(p)
            box=QVBoxLayout(p);box.setContentsMargins(25,23,25,18);box.setSpacing(13);pages.append(box)
        box,settings=pages
        settings.setSpacing(10)
        self.toggle=button('',self.switch,'primary')
        self.count=lab('');line(box,lab('剪贴板历史','head'),self.count,None,self.toggle)
        self.search=QLineEdit();self.search.setPlaceholderText('搜索文本或公式…');self.search.setClearButtonEnabled(True)
        self.kind=dropdown();self.kind.addItems(['全部类型','仅公式','仅文本'])
        row=line(box,self.search,self.kind);row.setStretch(0,1)
        self.target=lab('');box.addWidget(self.target)
        self.area=QScrollArea();self.area.setWidgetResizable(True);box.addWidget(self.area,1)
        self.search.textChanged.connect(self.refresh);self.kind.currentIndexChanged.connect(self.refresh)
        self.status=lab('');line(box,self.status,None,button('清空历史',self.clear,'danger'))
        settings.addWidget(lab('偏好设置','head'))
        line(settings,lab('外观主题','strong'),None,self.theme)
        self.language=dropdown();self.language.addItems(['简体中文','English'])
        self.language.setCurrentIndex(int(LANG=='en'))
        self.language.currentIndexChanged.connect(self.choose_language)
        line(settings,lab('界面语言','strong'),None,self.language)
        self.combo=dropdown();self.combo.addItems([limit_label(i) for i in LIMITS])
        self.combo.setCurrentIndex(LIMITS.index(self.limit));self.combo.activated.connect(self.change)
        line(settings,lab('历史记录上限','strong'),None,self.combo)
        self.toggle2=button('',self.switch);line(settings,lab('自动记录剪贴板','strong'),None,self.toggle2)
        for title,s in [('本机存储','开启后会保存复制的文字，包括可能的密码及验证码。使用 Windows 当前用户加密，最多 12 MB。暂停不会删除旧记录。'),('窗口与托盘','关闭窗口后继续驻留。单击托盘图标打开窗口，右键可暂停或退出。'),('使用方式','先单击目标输入框，按 Ctrl + Alt + H，再单击记录。公式仅插入桌面版 Word 正文，文本会替换系统剪贴板。')]:
            settings.addWidget(lab(title,'strong'));w=lab(s);w.setWordWrap(True);settings.addWidget(w)
        settings.addStretch();line(settings,button('清空历史',self.clear,'danger'),None,button('退出程序',QApplication.quit))
        self.tray=QSystemTrayIcon(QApplication.windowIcon(),self);self.menu=QMenu()
        self.open_action=self.menu.addAction('打开 llm2word',self.open);self.action=self.menu.addAction('',self.switch)
        self.menu.addSeparator();self.quit_action=self.menu.addAction('退出',QApplication.quit)
        self.tray.setContextMenu(self.menu);self.tray.activated.connect(lambda r:self.open() if r==QSystemTrayIcon.Trigger else None)
        self.tab(0);self.retranslate()
        if WIN:
            self.tray.show()
            self.timer=QTimer(self);self.timer.timeout.connect(self.poll);self.timer.start(160)
            self.dest=n.candidate()
            if self.first or self.load_error or not QSystemTrayIcon.isSystemTrayAvailable():self.show()
            if self.load_error: warn(self,'历史读取失败','无法解密，记录功能已禁用。请备份并移走 history.bin 后重新启动。')
            for key,mod,v in [(1,7,86),(2,3,72)]:
                if not n.user.RegisterHotKey(ct.c_void_p(int(self.winId())),key,0x4000|mod,v):
                    self.tray.showMessage(tr('快捷键冲突'),tr('注册失败，请关闭占用该快捷键的程序。'))
            if self.first:self.save()
    def choose_language(self,index):
        global LANG
        LANG=('zh','en')[index]
        if self.prefs is not None:
            self.prefs.setValue('language',LANG)
            self.prefs.sync()
        self.retranslate()

    def retranslate(self):
        for cls in (QLabel,QPushButton):
            for w in self.findChildren(cls):
                key=w.property('key')
                if key:w.setText(tr(key))
        self.theme.labels=tuple(tr(x) for x in ThemeSlider.labels)
        self.theme.setAccessibleName(tr('外观主题'))
        self.theme.setAccessibleDescription(tr('浅色、深色、跟随系统。可用左右方向键切换。'))
        self.theme.update()
        self.search.setPlaceholderText(tr('搜索文本或公式…'))
        for b in self.search.findChildren(QToolButton):
            b.setToolTip(tr('清除搜索内容'))
        self.language.setAccessibleName(tr('界面语言'))
        self.combo.setAccessibleName(tr('历史记录上限'))
        for j,key in enumerate(('全部类型','仅公式','仅文本')):
            self.kind.setItemText(j,tr(key))
        for j,v in enumerate(LIMITS):
            self.combo.setItemText(j,limit_label(v))
        self.open_action.setText(tr('打开 llm2word'))
        self.quit_action.setText(tr('退出'))
        self.destination()
        self.refresh()

    def theme_changed(self,scheme):
        # Qt delivers the signal immediately before updating its application palette.
        QTimer.singleShot(0, self.reapply_theme)
    def reapply_theme(self):
        self.night=None
        self.sync_theme()
    def sync_theme(self):
        mode=self.theme.value()
        dark=system_dark() if mode==2 else mode==1
        if self.night==dark:return
        self.night=dark
        apply_theme(QApplication.instance(),dark)
    def choose_theme(self,mode):
        if mode==2:self.appearance_timer.start(1800)
        else:self.appearance_timer.stop()
        self.sync_theme()
        if self.prefs is not None:
            self.prefs.setValue('mode',('light','dark','system')[mode])
            self.prefs.sync()
    def tab(self,j):
        self.stack.setCurrentIndex(j)
        for k,b in enumerate(self.tabs):b.setChecked(j==k)
    def destination(self):
        t=self.dest[1] if self.dest else tr('请先单击输入框，再按 Ctrl + Alt + H')
        self.target.setText(tr('粘贴目标')+'    '+self.target.fontMetrics().elidedText(t,Qt.ElideMiddle,max(240,self.width()-360)))
    def open(self):
        if WIN:self.dest=n.candidate() or self.dest
        self.destination();self.tab(0)
        if self.isMinimized():self.showNormal()
        else:self.show()
        self.raise_();self.activateWindow();self.search.setFocus()
    def closeEvent(self,e):
        if QSystemTrayIcon.isSystemTrayAvailable():e.ignore();self.hide()
        else:QApplication.quit()
    def save(self):
        if not WIN or self.load_error:return
        try:
            tmp=self.store.with_suffix('.tmp')
            tmp.write_bytes(n.protect(json.dumps(dict(items=self.items,on=self.on,limit=self.limit),ensure_ascii=False).encode()))
            tmp.replace(self.store)
        except Exception:
            self.on=False;warn(self,'无法写入','保存失败，磁盘上的旧记录可能仍然存在。已暂停。')
    def refresh(self):
        self.count.setText(f'{len(self.items)} / {self.limit}')
        for b in (self.toggle,self.toggle2,self.action):b.setText(tr('暂停记录' if self.on else '开启记录'))
        self.tray.setToolTip('llm2word · '+tr('记录中' if self.on else '未记录'))
        self.status.setText(tr('单击记录即可粘贴' if self.on else '记录已暂停 · 仍可使用公式直贴'))
        host=QWidget();host.setObjectName('rows');box=QVBoxLayout(host);box.setContentsMargins(0,0,5,0);box.setSpacing(9)
        query=self.search.text().casefold();k=self.kind.currentIndex()
        for i in self.items:
            if query in i['t'].casefold() and (k==0 or i['m']==(k==1)):box.addWidget(Clip(self,i))
        if not box.count():
            box.addStretch()
            for s,key in [('没有匹配的记录' if self.items else '还没有剪贴记录','strong'),('换个关键词或类型试试' if self.items else ('复制文字或带公式的回答后，它们将显示在这里。' if self.on else '点击「开启记录」，在本机保存之后复制的内容。'),'soft')]:
                w=lab(s,key);w.setWordWrap(True);w.setAlignment(Qt.AlignCenter);box.addWidget(w)
        box.addStretch();self.area.setWidget(host)
    def change(self):
        v=LIMITS[self.combo.currentIndex()]
        if v<len(self.items) and ask(self,'减少上限',tr('将删除最早的 {n} 条，继续吗？').format(n=len(self.items)-v))!=QMessageBox.Yes:
            self.combo.setCurrentIndex(LIMITS.index(self.limit));return
        self.limit=v;del self.items[v:];self.save();self.refresh()
    def switch(self):
        if self.load_error:return
        if not self.on and ask(self,'开启本机历史','将自动保存新复制的文字和公式，可能包含密码、验证码等敏感内容。重启后继续记录，可随时暂停或清空。是否开启？')!=QMessageBox.Yes:return
        self.on=not self.on;self.seq=n.seq();self.save();self.refresh()
    def clear(self):
        if self.items and ask(self,'清空历史','删除本软件内的全部记录？系统剪贴板不变。')==QMessageBox.Yes:
            self.items.clear();self.save();self.refresh()
    def remove(self,i):
        if i in self.items:self.items.remove(i);self.save();self.refresh()
    def copy(self,i):
        QApplication.clipboard().setText(i['t']);self.seq=n.seq();self.status.setText(tr('已复制纯文本'))
    def poll(self):
        if self.busy:return
        try:
            h=n.candidate()
            if h and h!=self.dest:self.dest=h;self.destination()
            now=n.seq()
            if self.on and self.seq!=now:
                entry=n.read(True);self.seq=now
                if entry:
                    push(self.items,*entry,self.limit);self.save();self.refresh()
        except Exception:pass
    def nativeEvent(self,kind,message):
        if WIN:
            msg=MSG.from_address(int(message))
            if msg.message==0x312:
                QTimer.singleShot(0,self.open if msg.wParam==2 else self.direct)
                return True,0
        return super().nativeEvent(kind,message)
    def direct(self):
        try:
            entry=n.read()
            if not entry:raise ValueError('请先复制一段带公式的回答。')
            n.paste(n.fg(),*entry,True)
        except Exception as e:warn(self,'公式直贴失败',e)
    def send(self,i,math):
        if not self.dest or self.busy:
            self.status.setText(tr('请先单击输入框，再按 Ctrl + Alt + H'));return
        h,title=self.dest
        try:
            if not n.gui.IsWindow(h) or n.gui.GetWindowText(h)!=title:raise ValueError('窗口已改变，请重新选择粘贴目标。')
            self.busy=True;n.focus(h);self.hide()
        except Exception as e:
            self.busy=False;warn(self,'无法切换到目标',e);return
        def finish():
            try:
                n.paste(h,i['t'],i['h'],math,int(self.winId()))
                if not math:self.seq=n.seq()
            except Exception as e:
                self.open();warn(self,'未能粘贴',e)
            finally:self.busy=False
        QTimer.singleShot(180,finish)

def start():
    QApplication.setAttribute(Qt.AA_DontUseNativeDialogs)
    global LANG
    if WIN:
        settings_file=Path(os.environ['LOCALAPPDATA'])/'llm2word'/'appearance.ini'
        LANG='en' if QSettings(str(settings_file),QSettings.IniFormat).value('language','zh')=='en' else 'zh'
    app=QApplication(sys.argv);app.setQuitOnLastWindowClosed(False)
    app.setWindowIcon(QIcon(str(ROOT/'app.ico')));app.setFont(QFont('Microsoft YaHei UI',10))
    titlebars=TitleBars(app)
    app.installEventFilter(titlebars)
    server=QLocalServer();sock=QLocalSocket();name='llm2word_020_'+os.environ.get('USERNAME','user')
    sock.connectToServer(name)
    if sock.waitForConnected(350):return
    if not server.listen(name):raise RuntimeError('无法启动本地单实例服务。')
    window=Window()
    def wake():
        client=server.nextPendingConnection();client.close();window.open()
    server.newConnection.connect(wake)
    sys.exit(app.exec())
if __name__=='__main__':start()
