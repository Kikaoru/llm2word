import os
import json, re, subprocess, zipfile
from xml.etree import ElementTree as ET
from bs4 import BeautifulSoup
import pypandoc

def run(data, *args):
    p = subprocess.run([os.getenv('PYPANDOC_PANDOC') or pypandoc.get_pandoc_path(), *args], input=data,
                       creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0), capture_output=True, timeout=25)
    if p.returncode or p.stderr:
        raise ValueError(p.stderr.decode('utf8','replace')[:450] or '转换失败')
    return p.stdout

def source(text, html):
    md = 'markdown+tex_math_single_backslash-raw_tex-raw_html-latex_macros'
    if re.search(r'\\[(\[]|\$\$|(?<!\$)\$[^$\n]+\$',text):
        return text, md
    if html:
        soup = BeautifulSoup(html, 'html.parser')
        for tag in soup.select('script,style,button,svg,img'):
            tag.decompose()
        for tag in soup.select('.katex'):
            ann = tag.find('annotation',encoding='application/x-tex')
            if ann:
                math = soup.new_tag('span')
                math['class']=['math','display' if tag.find_parent(class_='katex-display') else 'inline']
                delim='$$' if 'display' in math['class'] else '$'
                math.string=delim+ann.get_text().strip()+delim
                tag.replace_with(math)
            elif tag.find('math'):
                tag.replace_with(tag.find('math').extract())
            else:
                raise ValueError('缺少公式源码，请用 ChatGPT 回答下方的复制按钮。')
        if soup.select_one('math,span.math'):
            return str(soup), 'html+tex_math_dollars'
    if re.match(r'^\\(?:frac|sqrt|begin|sum|int|lim|boxed|dfrac)\b', text.strip()):
        text='$$'+text.strip()+'$$'
    return text, md

def convert(text, html, path):
    data, fmt = source(text,html)
    if len(data)>2000000:
        raise ValueError('请分段复制。')
    doc=json.loads(run(data.encode(), '--sandbox','-f',fmt,'-t','json'))
    doc['meta']={}
    count=0
    def clean(x):
        nonlocal count
        if isinstance(x,list):
            for v in x: clean(v)
        elif isinstance(x,dict):
            if x.get('t')=='Math':
                count+=1
            if x.get('t') in ('Image','Link'):
                x.update(t='Span',c=[['',[],[]],x['c'][1]])
            if x.get('t') in ('RawInline','RawBlock'):
                raise ValueError('包含不支持的嵌入内容，请改用复制回答按钮。')
            for v in x.values(): clean(v)
    clean(doc['blocks'])
    if not count:
        raise ValueError('未找到公式。请使用 ChatGPT 回答下方的复制按钮，或复制带有 \\( ... \\) 或 $$ ... $$ 的内容。')
    run(json.dumps(doc).encode(),'-f','json','-o',str(path))
    with zipfile.ZipFile(path) as z:
        root=ET.fromstring(z.read('word/document.xml'))
    if len(root.findall('.//{*}oMath'))!=count:
        raise ValueError('公式数量校验失败，未插入。请拆分内容重试。')
    return count
