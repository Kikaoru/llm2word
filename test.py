from convert import convert
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
with TemporaryDirectory() as folder:
    path=Path(folder)/'example.docx'
    assert convert(Path('example.txt').read_text('utf8'),'',path)==5
    raw=ZipFile(path).read('word/document.xml').decode()
    assert all(s in raw for s in ['<m:f>', '<m:rad>', '<m:m>', '最小二乘法'])
    html=r'<p>公式<span class="katex"><annotation encoding="application/x-tex">\frac{1}{2}</annotation><span>duplicate</span></span></p>'
    assert convert('公式',html,path)==1
    assert b'duplicate' not in ZipFile(path).read('word/document.xml')
    assert convert('Inline $a^2$ and $b_1$','',path)==2
    try: convert('no math','',path)
    except ValueError: pass
    else: raise AssertionError()
print('OK')
