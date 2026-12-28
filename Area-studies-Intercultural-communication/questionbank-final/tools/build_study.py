# -*- coding: utf-8 -*-
"""Build study.js (学习必背) for the quiz site.

Sources:
  - 学习必背/Unit1..9.md            单元框架、学习通必背、课文精要、案例理论、自测卡片、专有名词附表
  - 学习必背/课文译文/Unit1..9.md   课文原文逐段中文译文（英文原文由教材全文与线上 Text B 提取）
  - ../../../book/...               教材全文 Markdown 与 Text B 抓取稿

Run from anywhere:
  python questionbank-final/tools/build_study.py
"""
import glob
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
QB = os.path.dirname(HERE)
ROOT = os.path.dirname(QB)
STUDY_DIR = os.path.join(QB, '学习必背')
ZH_DIR = os.path.join(STUDY_DIR, '课文译文')
BOOK_MD = os.path.join(ROOT, '区域国别与跨文化交流.md')
TEXTB_DIR = os.path.join(ROOT, 'book', 'cultural-reading-textb')
SITE_WEB = os.path.normpath(os.path.join(
    ROOT, '..', '..', 'jnu-cs2026-reviewhub', '区域国别与跨文化沟通', '1267816',
    '区域国别与跨文化沟通习题网站', 'web'))
DATA_JS = os.path.join(SITE_WEB, 'assets', 'js', 'data.js')
OUT_JS = os.path.join(SITE_WEB, 'assets', 'js', 'study.js')

CIRCLES = '\u2460-\u24ff\u3251-\u325f\u32b1-\u32bf'
HEADINGS_B = {
    (3, 'The Pioneering Spirit'),
    (3, '“A Pretty Powerful Combination”'),
}
KEEP_DUP = {('林', 'Lin')}  # 不同单元案例中的不同人物，保留在各自单元


def parse_table(lines):
    rows = []
    for l in lines:
        s = l.strip()
        if not (s.startswith('|') and s.endswith('|')):
            raise ValueError('bad table row: ' + l)
        cells = [c.strip() for c in s[1:-1].split('|')]
        if all(re.fullmatch(r':?-+:?', c) for c in cells):
            continue
        rows.append(cells)
    if len(rows) < 2:
        raise ValueError('table has no data')
    head, body = rows[0], rows[1:]
    for r in body:
        if len(r) != len(head):
            raise ValueError('table column mismatch: ' + repr(r))
    return {'t': 'table', 'head': head, 'rows': body}


def parse_blocks(lines):
    blocks = []
    i = 0
    n = len(lines)
    while i < n:
        s = lines[i].strip()
        if not s:
            i += 1
            continue
        if s.startswith('### '):
            blocks.append({'t': 'h', 'lv': 3, 's': s[4:].strip()})
            i += 1
            continue
        if s.startswith('|'):
            j = i
            while j < n and lines[j].strip().startswith('|'):
                j += 1
            blocks.append(parse_table(lines[i:j]))
            i = j
            continue
        if s.startswith('- '):
            items = []
            j = i
            while j < n and lines[j].strip().startswith('- '):
                items.append(lines[j].strip()[2:].strip())
                j += 1
            blocks.append({'t': 'ul', 'items': items})
            i = j
            continue
        if re.match(r'^\d+\. ', s):
            items = []
            j = i
            while j < n and re.match(r'^\d+\. ', lines[j].strip()):
                items.append(re.sub(r'^\d+\. ', '', lines[j].strip()))
                j += 1
            blocks.append({'t': 'ol', 'items': items})
            i = j
            continue
        para = [s]
        j = i + 1
        while j < n:
            t = lines[j].strip()
            if not t or t.startswith('#') or t.startswith('|') or t.startswith('- ') or re.match(r'^\d+\. ', t):
                break
            para.append(t)
            j += 1
        text = ' '.join(para)
        if re.fullmatch(r'[^：。；]{1,16}：', text):
            blocks.append({'t': 'label', 's': text[:-1]})
        else:
            blocks.append({'t': 'p', 's': text})
        i = j
    return blocks


def split_h3(blocks):
    lead = []
    groups = []
    cur = None
    for b in blocks:
        if b['t'] == 'h' and b.get('lv') == 3:
            cur = {'title': b['s'], 'blocks': []}
            groups.append(cur)
        elif cur is None:
            lead.append(b)
        else:
            cur['blocks'].append(b)
    return lead, groups


def section_lines(lines, prefix):
    cur = None
    out = {}
    for l in lines[1:]:
        if l.startswith('## '):
            cur = l[3:].strip()
            out[cur] = []
        elif cur is not None:
            out[cur].append(l)
    for k in out:
        if k.startswith(prefix):
            return out[k]
    raise ValueError('missing section ' + prefix)


def count_items(blocks):
    total = 0
    for b in blocks:
        if b['t'] in ('ul', 'ol'):
            total += len(b['items'])
    return total


def parse_unit(path):
    raw = open(path, encoding='utf-8').read().replace('\r\n', '\n')
    lines = raw.split('\n')
    m = re.match(r'^# Unit\s+(\d+)\s+(.*?)学习必背\s*$', lines[0].strip())
    if not m:
        raise ValueError('bad title: ' + lines[0])
    uid = int(m.group(1))
    title = m.group(2).strip()
    source = ''
    for l in lines[1:4]:
        if l.strip().startswith('>'):
            source = l.strip()[1:].strip()
            break
    if not source:
        raise ValueError('missing source')

    framework = parse_blocks(section_lines(lines, '一、'))
    qb_blocks = parse_blocks(section_lines(lines, '二、'))
    q_lead, q_groups = split_h3(qb_blocks)
    texts_blocks = parse_blocks(section_lines(lines, '三、'))
    t_lead, t_groups = split_h3(texts_blocks)
    cases_blocks = parse_blocks(section_lines(lines, '四、'))
    c_lead, c_groups = split_h3(cases_blocks)
    card_q = parse_blocks(section_lines(lines, '五、'))
    card_a = parse_blocks(section_lines(lines, '六、'))
    gl_blocks = parse_blocks(section_lines(lines, '七、'))
    g_lead, g_groups = split_h3(gl_blocks)

    q_ol = [b for b in card_q if b['t'] == 'ol']
    a_ol = [b for b in card_a if b['t'] == 'ol']
    if len(q_ol) != 1 or len(a_ol) != 1 or len(card_q) != 1 or len(card_a) != 1:
        raise ValueError('bad card blocks')
    qs, ans = q_ol[0]['items'], a_ol[0]['items']
    if len(qs) != len(ans) or not qs:
        raise ValueError(f'card mismatch {len(qs)} vs {len(ans)}')
    cards = [{'q': q, 'a': a} for q, a in zip(qs, ans)]

    if len(t_groups) != 2:
        raise ValueError('expected 2 texts, got %d' % len(t_groups))
    if not c_groups:
        raise ValueError('no case groups')
    if len(g_groups) != 2:
        raise ValueError('expected 2 glossary tables, got %d' % len(g_groups))
    glossary = []
    for g in g_groups:
        tables = [b for b in g['blocks'] if b['t'] == 'table']
        if len(tables) != 1 or len(tables) != len(g['blocks']):
            raise ValueError('glossary group should be one table')
        glossary.append({'title': g['title'], 'head': tables[0]['head'], 'rows': tables[0]['rows']})

    qsec_text = '\n'.join(section_lines(lines, '二、'))
    if '待补' in qsec_text:
        status = 'pending'
    elif '暂无题库' in qsec_text:
        status = 'none'
    else:
        status = 'ok'
    if status == 'ok' and not any(b['t'] == 'ul' for b in qb_blocks):
        raise ValueError('ok unit has no questbank items')

    return {
        'id': uid,
        'title': title,
        'source': source,
        'questStatus': status,
        'questCount': count_items(qb_blocks),
        'framework': framework,
        'questbank': {'lead': q_lead, 'groups': q_groups},
        'texts': {'lead': t_lead, 'groups': t_groups},
        'cases': {'lead': c_lead, 'groups': c_groups},
        'cards': cards,
        'glossary': glossary,
    }


# ---------------- 课文原文与译文 ----------------

def clean_inline(s):
    s = s.replace('**', '')
    s = re.sub(r'(?<![A-Za-z])\*([^*]+)\*(?![A-Za-z])', r'\1', s)
    s = s.replace('*', '')
    return re.sub(r'\s+', ' ', s).strip()


def is_terminal(p):
    return bool(re.search(r'[.!?:;"”’)\]]$', p.strip()))


def starts_lower(p):
    return bool(re.match(r'^[a-z(“"\']', p))


def merge_cont(blocks):
    out = []
    for b in blocks:
        if b['k'] != 'p':
            out.append(b)
            continue
        if out and out[-1]['k'] == 'p':
            prev, cur = out[-1]['s'], b['s']
            if (not is_terminal(prev) and starts_lower(cur)) or re.search(r'[,;—]$', prev) or (
                    not is_terminal(prev) and len(prev) < 60 and not re.match(r'^(By|—)', prev) and len(cur) > 40):
                sep = '' if re.search(r'[—,-]$', prev) else ' '
                out[-1]['s'] = (prev.rstrip() + sep + cur.lstrip()).replace('— ', '—')
                continue
        out.append(b)
    return out


def extract_text_a(uid, book):
    parts = re.split(r'\n# UNIT (\d+)\n', book)
    body = None
    for k in range(1, len(parts), 2):
        if int(parts[k]) == uid:
            body = parts[k + 1]
            break
    if body is None:
        raise ValueError('no unit ' + str(uid))
    m = re.search(r'## \*\*Cultural Reading\*\*\n(.*?)\n\*\*Text\*\*\n(.*?)\n## \*\*Words and Expressions\*\*', body, re.S)
    if not m:
        raise ValueError('no cultural reading U%d' % uid)
    raw = re.sub(r'<!-- PDF第\d+页 -->', '\n\n', m.group(2))
    chunks = [p.strip() for p in re.split(r'\n\s*\n', raw) if p.strip()]
    title = ''
    if chunks and chunks[0].startswith('### '):
        title = re.sub(r'[①-⑳]', '', clean_inline(chunks[0][4:].strip())).strip()
        chunks = chunks[1:]
    blocks, notes = [], []
    for p in chunks:
        if re.match(r'^>\s*\[图', p):
            continue
        if re.match(r'^[①-⑳]', p):
            notes.append(clean_inline(re.sub(r'<!-- PDF第\d+页 -->', '\n\n', p).replace('\n\n', ' ')))
            continue
        p = re.sub(r'<!-- PDF第\d+页 -->', '\n\n', p)
        sub = [x.strip() for x in re.split(r'\n\s*\n', p) if x.strip()]
        for x in sub:
            rawline = re.sub(r'\n', ' ', x).strip()
            if re.fullmatch(r'\*\*[^*]+\*\*', rawline):
                blocks.append({'k': 'h', 's': clean_inline(rawline)})
            elif re.match(r'^\((Excerpt|Abridged)\)$', rawline):
                blocks.append({'k': 'sub', 's': clean_inline(rawline)})
            elif re.match(r'^By\s+[A-Z]', rawline) and len(rawline) < 60:
                blocks.append({'k': 'by', 's': clean_inline(rawline)})
            else:
                blocks.append({'k': 'p', 's': clean_inline(rawline)})
    blocks = merge_cont(blocks)
    for n in notes:
        blocks.append({'k': 'note', 's': n})
    return {'title': title, 'blocks': blocks}


def strip_num(p):
    return re.sub(r'^[' + CIRCLES + r'\s]+', '', p).strip()


def extract_text_b(uid):
    raw = open(os.path.join(TEXTB_DIR, 'Unit%d.md' % uid), encoding='utf-8').read().replace('\r\n', '\n')
    m = re.search(r'^### Text B\s*\n(.*?)\n#{3,4}\s*Words and Expressions', raw, re.S | re.M)
    if not m:
        raise ValueError('no text B U%d' % uid)
    body = re.sub(r'<!--.*?-->', '', m.group(1), flags=re.S)
    chunks = [re.sub(r'\s+', ' ', p).strip() for p in re.split(r'\n\s*\n', body) if p.strip()]
    blocks, meta, title = [], [], ''
    for p in chunks:
        if p.startswith('## ') or p == '### Text B':
            continue
        if p.startswith('>'):
            continue
        if not title:
            if uid == 9:
                title = 'The Naked Walls'
                if clean_inline(p) == 'Celebrating America’s Spirit of Innovation':
                    continue
            else:
                title = clean_inline(p)
                continue
        cleaned = clean_inline(strip_num(p))
        if cleaned == title or cleaned == title + ' (828 words)':
            continue
        if re.match(r'^[(（]Published on', p) or re.search(r'（By [^）]+）$', p):
            meta.append(cleaned)
            continue
        mm = re.search(r'\(\d+\s*words\)\s*$', cleaned)
        if mm:
            prefix = cleaned[:mm.start()].strip()
            if prefix and prefix != title:
                blocks.append({'k': 'p', 's': prefix})
            else:
                meta.append(cleaned)
            continue
        if re.match(r'^(Author:|Adapted from:)', cleaned) and len(cleaned) < 420:
            meta.append(cleaned)
            continue
        if len(cleaned) > 120 and re.search(r'is an? (Associate )?Professor|is a Singaporean linguist', cleaned):
            meta.append(cleaned)
            continue
        if (uid, cleaned) in HEADINGS_B or (len(p) < 26 and re.match(r"^[A-Z][A-Z '’!?.,-]+$", p)):
            blocks.append({'k': 'h', 's': cleaned})
            continue
        blocks.append({'k': 'p', 's': cleaned})
    if uid == 9:
        title = 'The Naked Walls'
    return {'title': title, 'blocks': blocks}


def load_translations(uid):
    path = os.path.join(ZH_DIR, 'Unit%d.md' % uid)
    if not os.path.exists(path):
        raise ValueError('missing translation ' + path)
    lines = open(path, encoding='utf-8').read().replace('\r\n', '\n').split('\n')
    cur = None
    out = {}
    for l in lines:
        s = l.strip()
        if s.startswith('## '):
            key = s[3:].strip().split()[-1]
            cur = {'title': '', 'items': {}}
            out[key] = cur
            continue
        if cur is None or not s:
            continue
        m = re.match(r'^标题[：:]\s*(.+)$', s)
        if m:
            cur['title'] = m.group(1).strip()
            continue
        m = re.match(r'^(\d+)\.\s*(.+)$', s)
        if m:
            cur['items'][int(m.group(1))] = m.group(2).strip()
    return out


def build_reading(uid, book):
    zh = load_translations(uid)
    out = []
    for key, src in (('A', extract_text_a(uid, book)), ('B', extract_text_b(uid))):
        tr = zh.get(key)
        if not tr:
            raise ValueError(f'Unit{uid} Text {key}: translation section missing')
        if not tr['title']:
            raise ValueError(f'Unit{uid} Text {key}: missing 标题：')
        items = tr['items']
        if len(items) != len(src['blocks']):
            raise ValueError(f'Unit{uid} Text {key}: translation count {len(items)} != blocks {len(src["blocks"])}')
        blocks = []
        for i, b in enumerate(src['blocks']):
            if i not in items:
                raise ValueError(f'Unit{uid} Text {key}: missing translation #{i}')
            blocks.append({'k': b['k'], 'en': b['s'], 'zh': items[i]})
        out.append({'key': key, 'title': src['title'], 'titleZh': tr['title'], 'blocks': blocks})
    return out


# ---------------- 附表去重 ----------------

def dedupe_glossary(units):
    """Move terms repeated across units into a shared table; collapse in-unit duplicates."""
    occ = {}
    for u in units:
        for gi, g in enumerate(u['glossary']):
            for ri, r in enumerate(g['rows']):
                occ.setdefault((r[0].strip(), r[1].strip()), []).append((u['id'], gi, ri, r))
    move = set()
    for key, lst in occ.items():
        if key in KEEP_DUP:
            continue
        units_set = {x[0] for x in lst}
        if len(lst) > 1 and len(units_set) > 1:
            move.add(key)
    common = []
    for key in sorted(move, key=lambda k: min(x[0] for x in occ[k])):
        lst = occ[key]
        desc = lst[0][3][2] if len(lst[0][3]) > 2 else ''
        for x in lst:
            d = x[3][2] if len(x[3]) > 2 else ''
            if len(d) >= 8 and len(d) > len(desc):
                desc = d
        common.append([key[0], key[1], desc])
    removed = 0
    for u in units:
        newg = []
        seen_unit = set()
        for g in u['glossary']:
            rows = []
            for r in g['rows']:
                key = (r[0].strip(), r[1].strip())
                if key in move or key in seen_unit:
                    removed += 1
                    continue
                seen_unit.add(key)
                rows.append(r)
            if rows:
                newg.append({'title': g['title'], 'head': g['head'], 'rows': rows})
        u['glossary'] = newg
    return {'title': '全书通用概念附表', 'head': ['中文', '英文', '类别或说明'], 'rows': common}, removed


def load_question_ids():
    if not os.path.exists(DATA_JS):
        return None
    src = open(DATA_JS, encoding='utf-8').read()
    obj = json.loads(src[src.index('{'):src.rindex('}') + 1])
    ids = set()
    for k in ('choices', 'tfs', 'readingQuestions', 'cases'):
        ids.update(q['id'] for q in obj[k])
    return ids


def walk_strings(obj):
    if isinstance(obj, str):
        yield obj
    elif isinstance(obj, list):
        for x in obj:
            yield from walk_strings(x)
    elif isinstance(obj, dict):
        for v in obj.values():
            yield from walk_strings(v)


def main():
    files = sorted(glob.glob(os.path.join(STUDY_DIR, 'Unit*.md')),
                   key=lambda p: int(re.search(r'Unit(\d+)\.md$', p).group(1)))
    if len(files) != 9:
        print('ERROR: expected 9 Unit md files, got', len(files))
        sys.exit(1)
    units = [parse_unit(p) for p in files]
    book = open(BOOK_MD, encoding='utf-8').read().replace('\r\n', '\n')
    for u in units:
        u['reading'] = build_reading(u['id'], book)
    common, removed = dedupe_glossary(units)
    ids = load_question_ids()
    errs = []
    if [u['id'] for u in units] != list(range(1, 10)):
        errs.append('unit ids not 1..9')
    for u in units:
        for s in walk_strings(u):
            for m in re.finditer(r'\]\(\.\./(?:选择题|判断题)\.md#([^)]+)\)', s):
                if ids is not None and m.group(1) not in ids:
                    errs.append(f"Unit{u['id']} missing question id {m.group(1)}")
            if '**' in s or chr(96) in s:
                errs.append(f"Unit{u['id']} leftover inline markup")
            if re.search(r'[·•・‧∙⋅]', s):
                errs.append(f"Unit{u['id']} middle dot: {s[:40]}")
    for r in common['rows']:
        for s in r:
            if re.search(r'[·•・‧∙⋅]', s):
                errs.append(f'common glossary middle dot: {s[:40]}')
    seen = {}
    for u in units:
        for g in u['glossary']:
            for r in g['rows']:
                key = (r[0].strip(), r[1].strip())
                if key in seen and key not in KEEP_DUP:
                    errs.append(f'glossary duplicate remains: {key}')
                seen[key] = u['id']
    for r in common['rows']:
        key = (r[0], r[1])
        if key in seen:
            errs.append(f'common duplicate remains: {key}')
    if errs:
        print('\n'.join('ERROR: ' + e for e in errs))
        sys.exit(1)
    data = {'units': units, 'commonGlossary': common}
    js = ('/* 自动生成：questionbank-final/tools/build_study.py；请勿手工修改。 */\n'
          'export const STUDY = ' + json.dumps(data, ensure_ascii=False) + ';\n')
    os.makedirs(os.path.dirname(OUT_JS), exist_ok=True)
    open(OUT_JS, 'w', encoding='utf-8').write(js)
    print('OK')
    print(f'common glossary: {len(common["rows"])} rows, removed unit rows: {removed}')
    for u in units:
        rb = sum(len(t['blocks']) for t in u['reading'])
        print(f"Unit{u['id']}: {u['title']} | {u['questStatus']} | 必背{u['questCount']}条 | "
              f"原文{rb}块 | 课文{len(u['texts']['groups'])} | 案例{len(u['cases']['groups'])} | "
              f"卡片{len(u['cards'])} | 附表{sum(len(g['rows']) for g in u['glossary'])}行")


if __name__ == '__main__':
    main()
