#!/usr/bin/env python3
"""Pair published solution snippets into exercises without rebuilding original HTML."""
from pathlib import Path
import re
import json
from collections import Counter

ROOT = Path(__file__).resolve().parents[1]
ARTICLE = re.compile(r'<article class="prose">(.*?)</article>', re.S)
HEADING = re.compile(r'(?:<span id="[^"]+"></span>)*<h([234])(?: [^>]+)?>(.*?)</h\1>', re.S)
PAIRED = re.compile(r'\n<details class="inline-answer">.*?</details>\n', re.S)

def read(path):
    html = path.read_text()
    return ARTICLE.search(html)[1]

def headings(body):
    result = []
    for m in HEADING.finditer(body):
        h = m.group(0)
        tag_id = re.search(r'<h[234][^>]*\bid="([^"]+)"', h)
        result.append((m, re.sub(r'<[^>]*>', '', m[2]).rstrip('#'), tag_id[1] if tag_id else ''))
    return result

def exercise_key(t):
    for pattern in [
        r'^((?:[AESQ]\d+(?:-\d+)?))\s*(?:[｜.·]|$)',
        r'^(旧08-\d+)[.．]',
        r'^MIT\s+(?:Problem\s+)?(8\.[123])\b',
        r'^(\d+)[.．]',
    ]:
        m = re.match(pattern,t)
        if m:
            return m[1].lower()
    return None

def key_solutions(path, n):
    body = read(path)
    hs = headings(body)
    def start(id): return next(m.start() for m, _, tag in hs if tag.startswith(id))
    if n == 7:
        cuts = [0, start('第-20-题'), start('第-21-题'), len(body)]
        keys = ['8','20','21']
    elif n == 8:
        cuts = [0, start('第-6-题'), len(body)]
        keys = ['4','6']
    elif n == 10:
        return {'2':body[hs[0][0].end():]}
    else:
        assert n == 11
        cuts = []
        keys = []
        for m,title,tag in hs:
            key = exercise_key(title) if title.startswith(('A','旧08-','MIT 8.')) else None
            main = re.match(r'^第\s*(\d+)\s*题[：:]', title)
            if main:
                key = main[1]
            if key or title.startswith(('主练习 ', '旧08自编题 ', 'MIT 原题解析', '讲解内起步', '坐标纸练习')):
                cuts.append(m.start())
                keys.append(key)
        cuts.append(len(body))
    return {k:body[a:b] for k,a,b in zip(keys,cuts,cuts[1:]) if k}

def standard_solutions(path, accepted):
    body = read(path)
    boundaries = headings(body)
    result = {}
    for i,(m,title,tag) in enumerate(boundaries):
        key = exercise_key(title)
        if key and accepted(key):
            assert key not in result, (path, key)
            end = boundaries[i+1][0].start() if i+1<len(boundaries) else len(body)
            result[key] = re.sub(r'^<p class="pair-link">.*?</p>', '', body[m.end():end])
    return result

def embed(text, original):
    # Standalone solution anchors remain valid there. Remove copied IDs to keep
    # exercise anchors unique and send any answer-internal jumps to the originals.
    text = re.sub(r'\s+id="[^"]+"', '', text)
    text = re.sub(r'<a class="anchor-link" .*?</a>', '', text)
    text = re.sub(r'href="#([^"]+)"', lambda m: f'href="{original}#{m[1]}"',text)
    return text.strip()

def control(key, fragment):
    return (f'\n<details class="inline-answer"><summary>查看解析'
            f'<span class="answer-number"> · {key.upper()}</span></summary>'
            f'<div class="inline-answer-body">{fragment}</div></details>\n')

def save(path, body):
    html = path.read_text()
    out = ARTICLE.sub(lambda m:'<article class="prose">'+body+'</article>',html, count=1)
    style = '<link rel="stylesheet" href="/linear-algebra/inline-answers.css">'
    if 'class="inline-answer"' in body and style not in out:
        out = out.replace('</head>',style+'</head>',1)
    if out != html:
        path.write_text(out)

def linear_special_cases():
    lecture=ROOT/'linear-algebra/ch11/lecture.html'
    solution=lecture.with_name('solutions.html')
    body=PAIRED.sub('',read(lecture))
    answer=read(solution)
    check=answer.split('id="讲解内起步练习核对"',1)[1].split('id="坐标纸练习核对"',1)[0]
    basics=re.findall(r'<li>(.*?)</li>',check,re.S)
    assert len(basics)==3
    checks=answer.split('id="坐标纸练习核对"',1)[1].split('</h2>',1)[1].strip()
    planar,three=re.split(r'(?=<p><strong>三维练习。)',checks,maxsplit=1)
    matches=[
        ('练习一两个输入一个输出','11.1 练习一','<p>'+basics[0]+'</p>'),
        ('练习二一个输入两个输出','11.1 练习二','<p>'+basics[1]+'</p>'),
        ('练习三输出仍有两个坐标秩可以变吗','11.1 练习三','<p>'+basics[2]+'</p>'),
        ('1111-坐标纸练习画出矩阵对平面的作用','11.1.1',planar),
        ('1112-三维练习一张平面变成一条斜线','11.1.2',three),
    ]
    hs=headings(body)
    for tag,key,fragment in reversed(matches):
        idx=next(i for i,(_,_,current) in enumerate(hs) if current==tag)
        end=hs[idx+1][0].start()
        body=body[:end]+control(key,embed(fragment,solution.name))+body[end:]
    save(lecture,body)
    extra=ROOT/'linear-algebra/extra'
    page=extra/'9b61a4b72240418a.html'
    solution=extra/'dd62746b3c14a92d.html'
    body=PAIRED.sub('',read(page))
    marker=r'(<li>第7题的A按前一列/后两列切成.*?)(</li>)'
    fragment=embed(read(solution).split('<h4',1)[1].split('</h4>',1)[1],solution.name)
    body,count=re.subn(marker,lambda m:m[1]+control('第 9 题',fragment)+m[2],body,flags=re.S)
    assert count==1
    save(page,body)
    return len(matches),1

def write(path, solutions, original, eligible=lambda k:True):
    body = PAIRED.sub('', read(path))
    hs = headings(body)
    insertions = []
    all_prompts = set()
    for i,(m,title,tag) in enumerate(hs):
        key = exercise_key(title)
        if not key or not eligible(key):
            continue
        assert key not in all_prompts, (path,key)
        all_prompts.add(key)
        if key not in solutions:
            continue
        end = hs[i+1][0].start() if i+1<len(hs) else len(body)
        fragment = embed(solutions[key], original)
        assert len(fragment)>30 and '</article>' not in fragment, (path,key)
        insertions.append((end, control(key, fragment)))
    assert set(solutions) <= all_prompts, (path,sorted(set(solutions)-all_prompts))
    for end,fragment in reversed(insertions):
        body=body[:end]+fragment+body[end:]
    if path.parts[-3]=='engram':
        body=body.replace('本卷无答案。先写原答再查独立解析；','先写原答，再展开对应题目下方的解析；')
        body=body.replace('本卷无答案。先写原答，再查独立解析；','先写原答，再展开对应题目下方的解析；')
        body=body.replace('本卷无答案。先写原答再查独立解析。','先写原答，再展开对应题目下方的解析。')
        body=re.sub(r'<p class="pair-link"><a href="answers.html#[^"]+">查看独立解析</a></p>','',body)
    if path.parts[-2]=='ch43' and path.parts[-3]=='linear-algebra':
        body=body.replace('共 60 道自编题，不含答案。','共 60 道自编题。第 1–18、25 题附可展开的参考解析，其余暂保留独立练习。')
    if path.parts[-2]=='ch11' and path.parts[-3]=='linear-algebra':
        body=body.replace('以下保留MIT 18.06SC Session 1.8的三道原题译文、编号、来源及许可，不含答案。','以下保留MIT 18.06SC Session 1.8的三道原题译文、编号、来源及许可，题后可展开独立解析。')
    save(path, body)
    return len(insertions),len(all_prompts)

if __name__=='__main__':
    tally=Counter()
    for ch in range(1,7):
        directory = ROOT/f'engram/ch{ch:02}'
        answer = directory/'answers.html'
        counts=write(directory/'exercises.html',standard_solutions(answer,lambda k:k.startswith('e')),answer.name, lambda k:k.startswith('e'))
        assert counts[0]==counts[1], (directory,counts)
        tally['Engram paired']+=counts[0]
    for ch in range(1,44):
        directory = ROOT/f'linear-algebra/ch{ch:02}'
        answer = directory/'solutions.html'
        old = key_solutions(answer,ch) if answer.exists() else {}
        if ch == 43:
            old = json.loads((ROOT/'scripts/linear-ch43-reference-solutions.json').read_text())
        counts=write(directory/'exercises.html',old,answer.name)
        if ch == 43:
            assert counts==(19,60),counts
        print('Linear algebra',ch,counts)
        tally['Linear algebra main paired']+=counts[0]
        tally['Linear algebra main counted']+=counts[1]
    extra = ROOT/'linear-algebra/extra'
    for q,a in [('be048ad2190ab2d3','7a64363eae734683'),('23a7338122646052','4c38e34614566033'),('101dc9f6c286c84a','22136f6c8139035b'),('7e7dfc8a7fcb5ed8','b50a6affa4974502'),('647ff3c8f767efb3','30bf683c8500b680')]:
        answer = extra/f'{a}.html'
        accept=lambda k:k.startswith(('q','s'))
        counts=write(extra/f'{q}.html',standard_solutions(answer,accept),answer.name,accept)
        assert counts[0]==counts[1], (q,counts)
        tally['Linear algebra extra paired']+=counts[0]
    lecture, extra = linear_special_cases()
    tally['Linear algebra lecture paired'] += lecture
    tally['Linear algebra extra paired'] += extra
    print(dict(tally))
