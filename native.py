import ctypes as ct, os, tempfile
from pathlib import Path
import win32crypt, win32gui as gui, win32api, win32clipboard as cb
from win32com.client import GetActiveObject
from convert import convert

user=ct.windll.user32
seq=user.GetClipboardSequenceNumber
fg=gui.GetForegroundWindow
avoid={'Shell_TrayWnd','Shell_SecondaryTrayWnd','Progman','WorkerW','NotifyIconOverflowWindow','#32768','TopLevelWindowForOverflowXamlIsland'}
def candidate():
    h=fg()
    if not h: return
    pid=ct.c_ulong()
    user.GetWindowThreadProcessId(ct.c_void_p(h),ct.byref(pid))
    if pid.value==os.getpid() or gui.GetClassName(h) in avoid: return
    name=gui.GetWindowText(h)
    if name: return (h,name)

def protect(data):
    return win32crypt.CryptProtectData(data,'llm2word',None,None,None,1)
def unlock(data):
    return win32crypt.CryptUnprotectData(data,None,None,None,1)[1]

def read(auto=False):
    cb.OpenClipboard()
    try:
        if auto:
            for name in ('ExcludeClipboardContentFromMonitorProcessing','CanIncludeInClipboardHistory','Clipboard Viewer Ignore'):
                if cb.IsClipboardFormatAvailable(cb.RegisterClipboardFormat(name)): return
        text=cb.GetClipboardData(13) if cb.IsClipboardFormatAvailable(13) else ''
        if not text.strip() or len(text)>120000: return
        html=''
        fmt=cb.RegisterClipboardFormat('HTML Format')
        if cb.IsClipboardFormatAvailable(fmt):
            raw=cb.GetClipboardData(fmt)
            if len(raw)<1500000 and any(k in raw for k in (b'katex',b'<math',b'application/x-tex')):
                html=raw.decode('utf8','replace').rstrip('\0').split('<!--StartFragment-->')[-1].split('<!--EndFragment-->')[0]
        return text,html
    finally: cb.CloseClipboard()

def focus(h):
    if gui.IsIconic(h): gui.ShowWindow(h,9)
    if fg()!=h: gui.SetForegroundWindow(h)

def paste(h,text,html,math,owner=0):
    if fg()!=h: raise ValueError('目标窗口未激活。请先点目标输入框，再用快捷键打开历史。')
    if math:
        if gui.GetClassName(h)!='OpusApp':
            raise ValueError('请先单击 Word 正文，再按 Ctrl + Alt + H 打开历史。')
        word=GetActiveObject('Word.Application')
        if word.ActiveWindow.Hwnd!=h: raise ValueError('请仅保留一个 Word 实例。')
        target=word.Selection.Range.Duplicate
        if target.Start!=target.End or target.StoryType!=1: raise ValueError('请在 Word 正文中单击，不要选中文字。')
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
            path=Path(tmp)/'paste.docx'
            convert(text,html,path)
            if fg()!=h or word.ActiveWindow.Hwnd!=h or not target.IsEqual(word.Selection.Range):
                raise ValueError('窗口或光标发生变化，已取消。')
            target.InsertFile(str(path),'',False,False,False)
    else:
        if any(win32api.GetAsyncKeyState(k)&0x8000 for k in (16,17,18,91,92)):
            raise ValueError('请松开修饰键后再粘贴。')
        cb.OpenClipboard(owner)
        try:
            cb.EmptyClipboard()
            cb.SetClipboardText(text,13)
        finally: cb.CloseClipboard()
        if fg()!=h: raise ValueError('目标已改变，已取消粘贴。')
        for k,flag in [(17,0),(86,0),(86,2),(17,2)]: win32api.keybd_event(k,0,flag,0)
