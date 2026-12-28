# -*- coding: utf-8 -*-
"""Build questionbank-final Markdown and quiz-site data from questbank + _src TSV.

Run from anywhere:
  python questionbank-final/tools/build.py
"""
import json
import os
import random
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))          # Area-studies-Intercultural-communication
QB = os.path.join(ROOT, 'questbank')
SRC = os.path.join(ROOT, 'questionbank-final', '_src')
OUT = os.path.join(ROOT, 'questionbank-final')
SITE_WEB = os.path.join(ROOT, '..', '..', 'jnu-cs2026-reviewhub', '区域国别与跨文化沟通', '1267816', '区域国别与跨文化沟通习题网站', 'web')
SITE_WEB = os.path.normpath(os.path.join(ROOT, '..', '..', 'jnu-cs2026-reviewhub', '区域国别与跨文化沟通', '1267816', '区域国别与跨文化沟通习题网站', 'web'))
TEXTBOOK = os.path.join(ROOT, '区域国别与跨文化交流.md')
TEXTB_DIR = os.path.join(ROOT, 'book', 'cultural-reading-textb')

UNIT_TITLES = {
    1: 'Western Europe and Southern Europe: Tradition, Innovation, and Sustainability',
    2: 'Northern Europe and Eastern Europe: Resilience, Identity, and Transformation',
    3: 'Northern America: The Spirit of Innovation',
    4: 'Latin America: Social Warmth and Rhythm',
    5: 'Russia and Central Asia: Hospitality Across the Steppe',
    6: 'Northeast Asia and Southeast Asia: Tradition in Motion Through Silence and Fusion',
    7: 'South Asia and West Asia: Tradition Meets Transformation',
    8: 'Africa: Storytelling and Dynamism',
    9: 'Oceania: Nature, Equality, and the Blue Pacific',
}
EXAM_UNITS = [1, 2, 3, 5, 6, 9]

POINT_RULES = {
    1: [
        ('英国政治与欧盟关系', r'united kingdom|uk parliament|house of lords|house of commons|monarch|brexit|withdrew from the european union|joined the european economic community|european economic community'),
        ('德国政治与经济', r'germany|german|mittelstand|chancellor|vocational|reunif|berlin|bonn|rhine|bundesrat|federal president'),
        ('法国政治与历史', r'france|french|semi-presidential|seine|napoleon|french revolution'),
        ('伊比利亚与低地国家', r'spain|spanish|portugal|portuguese|iberian|vasco|rotterdam|netherlands|amsterdam|seaport'),
        ('欧盟与欧洲一体化', r'european union|eu single market|single market|the euro|euro |schengen|switzerland|eu member|european economic'),
        ('欧洲思想文化与历史', r'renaissance|ancient greece|athens|socrates|plato|aristotle|petrarch|leonardo|michelangelo|raphael|reformation|protestant|theology|philosopher|democracy|greece'),
        ('英国名校与文化地标', r'oxford|cambridge|bodleian|oldest continuously|university'),
        ('欧洲地理与河流', r'river|alps|pyrenees|mediterranean|atlantic|arctic|europe is bordered|landscape|peninsula'),
    ],
    2: [
        ('北欧区域概况', r'not a nordic|nordic countries|nordic country|nordic region|five nordic|which of the following are nordic'),
        ('北欧语言与民族', r'language|viking|sami|danish|norwegian|swedish|finnish|icelandic|north germanic|runic'),
        ('瑞典社会与文化', r'sweden|swedish|lagom|fika|ikea|volvo|ericsson|h&m|spotify|astrid|lindgren|nobel'),
        ('波兰历史与文化', r'poland|polish|warsaw|chopin|krakow'),
        ('捷克与斯洛伐克', r'czech|slovak|prague|velvet|bratislava|1993'),
        ('波罗的海与芬兰', r'estonia|latvia|lithuania|baltic|finland|helsinki|uses the euro|republic with an elected president|joined nato'),
        ('北欧模式与政治安全', r'nordic model|welfare|taxes|high levels of english|nato|finland joined'),
        ('北欧地理与自然', r'fjord|norway|iceland|volcano|geothermal|oslo|northern europe|north sea|norwegian sea'),
        ('东欧与北欧文学', r'writer|literature|milosz|kundera|kertesz|ibsen|dostoevsky|lindgren|world literature'),
        ('东欧历史与宗教', r'christianity|orthodox|catholic|medieval|empire|habsburg|communist|eastern bloc|velvet revolution'),
        ('北欧东欧地理', r'danube|volga|dnieper|river|baltic sea|oresund|denmark|copenhagen|nordic'),
    ],
    3: [
        ('北美贸易与国际组织', r'usmca|nafta|asean|g7|g20|nato|oecd|organization|trade agreement|trade pact|free trade'),
        ('北美殖民史与早期发展', r'french and indian war|seven years|british dominance|colonial|thirteen colonies|1775|1776'),
        ('北美区域概况', r'northern america'),
        ('北美地理与自然资源', r'great lakes|mississippi|river|border|california|alaska|land area|population|mineral|coal|iron|copper|gold|silver|natural resource|non-hispanic|five great'),
        ('北美社会与多元文化', r'popular culture|hollywood|jazz|hip-hop|immigrant|diversity|multicultural|melting pot|indigenous|first nations|inuit|métis|about 5%|social'),
        ('北美经济与科技创新', r'gdp|service sector|economy|innovation|silicon valley|university|universities|research|manufactur|agriculture|technology|high-tech|world-leading'),
        ('美加政治制度比较', r'whereas canada|united states is a federal|canada is a federal|both.*parliamentary|parliamentary system|head of state'),
        ('北美城市与行政区划', r'canadian city|canadian provinces|cities are located in canada|us states|us state|which.*state|which.*province'),
        ('美国政治与历史', r'united states|american revolution|constitution|president|congress|senate|house of representatives|republican|democratic party|washington, d.c.|american dream|violent revolution'),
        ('加拿大政治与历史', r'canada|canadian|ottawa|confederation|dominion|british north america|parliamentary democracy|governor-general|quebec|ontario|alberta|vancouver|toronto|montreal|official languages'),
        ('北美城市与教育', r'harvard|mit|stanford|yale|princeton|columbia|college|new york|chicago|los angeles|boston'),
    ],
    5: [
        ('中国与中亚合作', r'china.*(kazakhstan|central asia)|largest trading partner|belt and road|bilateral trade'),
        ('哈萨克斯坦', r"central asia's largest economy|largest economy in central asia|kazakhstan|astana|almaty|kazakh|dombra|konakasy|tengri"),
        ('乌兹别克斯坦与土库曼斯坦', r'uzbekistan|turkmenistan|tashkent|ashgabat|cotton|natural gas|permanent neutrality|neutrality'),
        ('吉尔吉斯斯坦与塔吉克斯坦', r'kyrgyzstan|tajikistan|bishkek|dushanbe'),
        ('俄罗斯地理与城市', r'russia.*(largest|land|border|east|west|geograph)|ural|baikal|volga|the ob|yenisei|siberia|arctic|pacific|moscow|saint petersburg|land borders|coastlines|capital of russia|currency of russia|lake in russia|russian rivers|major russian rivers'),
        ('俄罗斯政治与外交', r'federation|president of russia|head of state|permanent seat|security council|brics|cis|sco|nato|geopolitical|state duma|sovereign|multilateral|russia participates|organizations such as|dual identity'),
        ('俄罗斯经济与能源', r'economy|energy|oil|gas sector|natural resources|industry|industrial|ruble|economic sectors|fossil'),
        ('俄罗斯社会文化与沟通礼仪', r'smile|handshake|patronymic|gift|punctual|lateness|etiquette|hierarchy|trust|orthodox|christianity|christmas|maslenitsa|victory day|new year|privately|sincere|modest|communication|russian culture|in private|russians are|russians value|traditional russian celebrations'),
        ('中亚地理历史与传统社会', r'central asia|landlocked|silk road|corridor|khanate|soviet|independence|aral sea|silk|pastoral|hospitality|traditional values|religion|islam|five central|central asian countries'),
        ('俄罗斯与中亚综合', r'russia|russian|central asian|\bca\b'),
    ],
    6: [
        ('东亚汉字文化圈与儒家文化', r'hanzi|hanja|kanji|confucian|chinese characters|writing system|hangul|neo-confucianism|hanzi'),
        ('日本经济与企业', r'japan.*(economy|world)|1968|toyota|sony|honda|nissan|panasonic|mitsubishi|keiretsu|japanese compan|corporate'),
        ('日本地理与城市', r'capital of japan|tokyo|mount fuji|honshu|kyoto|osaka'),
        ('日本政治与宪法', r'constitution|1947|the diet|prime minister|emperor|self-defense|japan.*become|japanese politics'),
        ('韩国经济与财阀', r'republic of korea.*(economy|growth)|rapid economic growth|miracle|chaebol|family-controlled|hyundai|samsung|lg group|korea.*economy'),
        ('韩国地理与城市', r'capital of the republic of korea|seoul|busan|incheon|daegu'),
        ('韩国社会与文化', r'korea|korean|banmal|jondaemal|honorific|age|speech style|divided in 1948|korean peninsula'),
        ('新加坡语言与社会', r'singapore|singlish|malay.*national|working language|strait|lee kuan yew|city-state|ethnic'),
        ('越南与中南半岛', r'vietnam|hanoi|ho chi minh|doi moi|indochina|laos|cambodia|vietnamese'),
        ('东南亚区域与东盟', r'southeast asia|asean|indonesia|philippines|myanmar|thailand|malaysia|archipelago|jakarta|southeast asian|eleven states'),
        ('东南亚殖民史与民族独立', r'colonial|netherlands|spain.*philippines|britain.*malaya|france.*indochina|japanese colonial|liberation|colony|colonized'),
        ('高低语境沟通', r'high-context|low-context|communication|indirect refusal|explicit statement|nonverbal'),
        ('东北亚区域概况', r'northeast asia|china, japan|mongolia|asian paradox|region-wide|traditional order'),
    ],
    9: [
        ('毛利文化', r'maori|haka|iwi|hapu|whakapapa|whenua|tangata|whale rider|kahu|paikea|waka'),
        ('澳大利亚原住民', r'aboriginal|torres strait|oldest continuous|indigenous australians|mabo|native title'),
        ('新西兰地理与政治', r'new zealand|wellington|auckland|waitangi|south island|north island|kiwi|governor-general'),
        ('澳大利亚地理与政治', r'australia|canberra|sydney|melbourne|great barrier reef|outback|governor-general|westminster|bicameral|senate|prime minister|coast|red interior|drought|bushfire'),
        ('太平洋岛国与气候变化', r'sea-level|climate|coral bleaching|cyclone|bleaching|warming|tuvalu|kiribati|atoll|environment|ocean'),
        ('大洋洲地理与次区域', r'oceania|australasia|melanesia|micronesia|polynesia|pacific ocean|island|papua new guinea|fiji|new caledonia|solomon|vanuatu|nauru|samoa|tonga'),
        ('大洋洲殖民史与国家形成', r'colonial|penal colony|1788|cook|missionar|independence|self-government|federation|britain.*settle|european contact'),
        ('大洋洲经济与对外关系', r'economy|gdp|tourism|mining|agriculture|export|commonwealth|united states|china|foreign policy|defense|security|aid|trade|high-income'),
    ],
}

CASE_POINTS = {
    '1A': '时间观：单时制与多时制', '1B': '会议节奏与预期澄清', '1C': '守时与职业信誉',
    '2A': '文化身份与关系边界', '2B': '直接反馈与面子', '2C': '证据说服与克制沟通',
    '3A': '个人主义与集体主义：荣誉归属', '3B': '课堂参与与自我表达', '3C': '自主决策与上级尊重',
    '4A': '空间关系与非语言沟通', '4B': '关系投入与时间节奏', '4C': '情绪表达与非语言解码',
    '5A': '权力距离与关系信任', '5B': '高语境与面子：学术质疑', '5C': '制度尊重与公共表达边界',
    '6A': '高语境：点头与委婉同意', '6B': '和谐与面子：试点建议', '6C': '送礼礼仪与关系维护',
    '7A': '语境中的非语言意义', '7B': '公开纠错与面子', '7C': '待客礼俗与拒绝边界',
    '8A': 'Ubuntu与共同体伦理', '8B': '事件时间与单时制', '8C': '沉默文化与面子',
    '9A': '文化适应：整合与分离', '9B': '关系建立与土地观', '9C': '能力展示与平等谦逊',
}


def assign_point(q):
    """Assign one knowledge point (考点) to a choice/tf question."""
    u = q['unit']
    stem = q.get('q', '').lower()
    rest = (' '.join(q.get('opts', [])) + ' ' + q.get('exp', '')).lower()
    for text in (stem, rest):
        for name, pat in POINT_RULES.get(u, []):
            if re.search(pat, text):
                return name
    return f'Unit {u} 综合知识'


def reading_point(q):
    stem = q['q'].lower()
    if re.search(r'most nearly mean|what does .*mean|the word|phrase .*refer|"|stand for|symbolize', stem):
        return '阅读理解：词义与指代'
    if re.search(r'main purpose|main idea|main argument|main concern|main point|central|attitude|best summary|mainly (argue|about|concern)|what is the main', stem):
        return '阅读理解：主旨与态度'
    if re.search(r'infer|imply|suggest|why|what can we learn|we can learn|likely|lead to|best explains', stem):
        return '阅读理解：推理判断'
    return '阅读理解：细节理解'

QUEST_UNITS = [1, 2, 3, 5, 6]  # 学习通题库当前有题的单元


def read(p):
    with open(p, encoding='utf-8-sig') as f:
        return f.read()


def tsv(name):
    rows = []
    for ln, line in enumerate(read(os.path.join(SRC, name)).split('\n'), 1):
        if not line.strip():
            continue
        parts = [x.strip() for x in line.split('|||')]
        rows.append((ln, parts))
    return rows


def clean_inline(s):
    s = s.replace('**', '').replace('*', '')
    s = re.sub(r'\s+', ' ', s)
    return s.strip()


def parse_questbank():
    """Return (choice_records, tf_records) preserving original wording."""
    choice, tf = [], []
    for u in QUEST_UNITS:
        txt = read(os.path.join(QB, f'Unit{u}.md'))
        sec_c = txt.split('## 一、选择题', 1)[1].split('## 二、判断题', 1)[0]
        sec_t = txt.split('## 二、判断题', 1)[1]
        for blk in re.split(r'(?m)^### ', sec_c)[1:]:
            head, body = blk.split('\n', 1)
            m = re.match(r'(\d+)\.（([单多]选题)）\s*(.+)', head.strip())
            if not m:
                raise ValueError(f'U{u} choice heading parse: {head}')
            no, kind, q = int(m.group(1)), m.group(2), m.group(3).strip()
            opts = []
            for om in re.finditer(r'(?m)^-\s*([A-E])\.\s*(.+)$', body):
                opts.append(clean_inline(om.group(2)))
            am = re.search(r'\*\*正确答案：\*\*\s*([A-E、]+)', body)
            em = re.search(r'\*\*答案解析：\*\*\s*(.+)$', body, re.M)
            if not opts or not am or not em:
                raise ValueError(f'U{u} choice fields missing: {q[:40]}')
            ans = am.group(1).replace('、', '')
            choice.append({
                'id': f'lt-choice-u{u}-{no:02d}', 'unit': u,
                'type': 'choice' if '单选' in kind else 'multi',
                'origin': '学习通题库', 'priority': '必背',
                'q': clean_inline(q), 'opts': opts, 'ans': ans,
                'exp': clean_inline(em.group(1)),
                'source': f'学习通Unit {u}选择题第{no}题',
            })
        for blk in re.split(r'(?m)^### ', sec_t)[1:]:
            head, body = blk.split('\n', 1)
            m = re.match(r'(\d+)\.\s*(.+)', head.strip())
            if not m:
                raise ValueError(f'U{u} tf heading parse: {head}')
            no, q = int(m.group(1)), m.group(2).strip()
            am = re.search(r'\*\*正确答案：\*\*\s*(对|错)', body)
            em = re.search(r'\*\*答案解析：\*\*\s*(.+)$', body, re.M)
            if not am or not em:
                raise ValueError(f'U{u} tf fields missing: {q[:40]}')
            tf.append({
                'id': f'lt-tf-u{u}-{no:02d}', 'unit': u,
                'type': 'tf', 'origin': '学习通题库', 'priority': '必背',
                'q': clean_inline(q), 'ans': am.group(1),
                'exp': clean_inline(em.group(1)),
                'source': f'学习通Unit {u}判断题第{no}题',
            })
    return choice, tf


def parse_mock_choice():
    out = []
    cnt = {}
    for ln, p in tsv('choice_mock.tsv'):
        if len(p) != 6:
            raise ValueError(f'choice_mock line {ln} fields={len(p)}')
        u = int(p[0]); kind = p[1]
        opts = [clean_inline(x) for x in p[3].split('|')]
        if len(opts) not in (4, 5) or any(not x for x in opts):
            raise ValueError(f'choice_mock line {ln} opts bad: {opts}')
        ans = p[4].replace('、', '').upper()
        if kind == '单选' and len(ans) != 1:
            raise ValueError(f'choice_mock line {ln} single ans {ans}')
        if kind == '多选' and len(ans) < 2:
            raise ValueError(f'choice_mock line {ln} multi ans {ans}')
        for ch in ans:
            if ord(ch) - 65 >= len(opts):
                raise ValueError(f'choice_mock line {ln} ans out of range')
        # Deterministic option shuffle to avoid answer-position bias.
        rnd = random.Random(sum(ord(c) for c in p[2]) + u * 97)
        order = list(range(len(opts)))
        rnd.shuffle(order)
        new_opts = [opts[i] for i in order]
        ans = ''.join(chr(65 + order.index(ord(c) - 65)) for c in sorted(ans))
        opts = new_opts
        cnt[(u, kind)] = cnt.get((u, kind), 0) + 1
        out.append({
            'id': f'mock-choice-u{u}-{sum(v for (uu, _), v in cnt.items() if uu == u):02d}',
            'unit': u, 'type': 'choice' if kind == '单选' else 'multi',
            'origin': '模拟题', 'priority': '冲高分',
            'q': clean_inline(p[2]), 'opts': opts, 'ans': ans,
            'exp': clean_inline(p[5]), 'source': f'原创模拟题Unit {u}选择题第{sum(v for (uu, _), v in cnt.items() if uu == u)}题',
        })
    return out


def parse_mock_tf():
    out = []
    cnt = {}
    for ln, p in tsv('tf_mock.tsv'):
        if len(p) != 4:
            raise ValueError(f'tf_mock line {ln} fields={len(p)}')
        u = int(p[0])
        if p[2] not in ('对', '错'):
            raise ValueError(f'tf_mock line {ln} ans={p[2]}')
        cnt[u] = cnt.get(u, 0) + 1
        out.append({
            'id': f'mock-tf-u{u}-{cnt[u]:02d}', 'unit': u, 'type': 'tf',
            'origin': '模拟题', 'priority': '冲高分',
            'q': clean_inline(p[1]), 'ans': p[2], 'exp': clean_inline(p[3]),
            'source': f'原创模拟题Unit {u}判断题第{cnt[u]}题',
        })
    return out


UNIT_BLOCKS = None


def unit_blocks():
    global UNIT_BLOCKS
    if UNIT_BLOCKS is None:
        txt = read(TEXTBOOK)
        UNIT_BLOCKS = {}
        marks = list(re.finditer(r'(?m)^# UNIT (\d+)\s*$', txt))
        for i, m in enumerate(marks):
            u = int(m.group(1))
            end = marks[i + 1].start() if i + 1 < len(marks) else len(txt)
            UNIT_BLOCKS[u] = txt[m.end():end]
    return UNIT_BLOCKS


def passage_paragraphs(body):
    body = re.sub(r'<!--.*?-->', '', body, flags=re.S)
    lines = []
    for l in body.split('\n'):
        s = l.strip()
        if not s or s.startswith('>') or s == '---' or s.startswith('#'):
            continue
        lines.append(s)
    text = '\n\n'.join(lines)
    paras = [re.sub(r'\s+', ' ', p.replace('**', '').replace('*', '')).strip() for p in re.split(r'\n\s*\n', text)]
    paras = [p for p in paras if p]
    merged = []
    for p in paras:
        if merged and (not re.search(r'[.!?:"”’)\]]$', merged[-1]) or re.match(r'^[a-z]', p)):
            merged[-1] = merged[-1] + ' ' + p
        else:
            merged.append(p)
    return merged


def parse_a_questions(block, is_textb=False):
    """Parse the 5 textbook Reading Comprehension single-choice questions."""
    if is_textb:
        m = re.search(r'#### A Reading Comprehension(.*?)(?=\n#### B )', block, re.S)
    else:
        m = re.search(r'### A \*\*Reading Comprehension\*\*(.*?)(?=\n### B |\n## \*\*|\Z)', block, re.S)
    if not m:
        raise ValueError('A section not found')
    raw = re.sub(r'<!--.*?-->', '', m.group(1), flags=re.S)
    raw = re.sub(r'(?m)^\s*(Read the text|Read the passage|For each question|\*).*$', '', raw)
    raw = raw.strip()
    chunks = re.split(r'(?m)^\s*(\d+)\.\s*(?:【单选】)?\s*', raw)
    # chunks: ['', '1', body1, '2', body2, ...]
    items = []
    for i in range(1, len(chunks), 2):
        no = int(chunks[i]); body = chunks[i + 1].strip()
        om = re.search(r'(?m)^\s*A[\.\s]', body)
        if not om:
            raise ValueError(f'Q{no} options not found: {body[:60]}')
        stem = clean_inline(body[:om.start()])
        opt_raw = body[om.start():]
        parts = re.split(r'(?m)^\s*([A-D])[\.\s]\s*', opt_raw)
        opts = []
        for j in range(1, len(parts), 2):
            if parts[j] in 'ABCD':
                opts.append(clean_inline(parts[j + 1]))
        if len(opts) != 4:
            raise ValueError(f'Q{no} opts={opts}')
        items.append((no, stem, opts))
    return items


def build_readings():
    ub = unit_blocks()
    answers = {}
    for ln, p in tsv('reading_answers.tsv'):
        if len(p) != 3:
            raise ValueError(f'reading_answers line {ln}')
        answers[p[0]] = (p[1], clean_inline(p[2]))
    mocks = {}
    for ln, p in tsv('reading_mock.tsv'):
        if len(p) != 4:
            raise ValueError(f'reading_mock line {ln} fields={len(p)}')
        opts = [clean_inline(x) for x in p[2].split('|')]
        if len(opts) != 4 or any(not x for x in opts):
            raise ValueError(f'reading_mock line {ln} opts bad: {opts}')
        mocks[p[0]] = (clean_inline(p[1]), opts, clean_inline(p[3]))
    readings, rqs = [], []
    for u in range(1, 10):
        block = ub[u]
        # --- Text A ---
        ta = re.search(r'\*\*Text\*\*\s*\n+### ([^\n]+)\n(.*?)\n## \*\*Words and Expressions\*\*', block, re.S)
        if not ta:
            raise ValueError(f'U{u} Text A not found')
        title_a = clean_inline(ta.group(1)).replace('①', '')
        rid_a = f'u{u}a'
        readings.append({
            'id': rid_a, 'unit': u, 'label': f'Unit {u} Text A', 'kind': 'A',
            'title': title_a, 'source': f'教材Unit {u} Cultural Reading Text A',
            'text': passage_paragraphs(ta.group(2)),
        })
        # --- Text B ---
        tb_txt = read(os.path.join(TEXTB_DIR, f'Unit{u}.md'))
        tb_title = re.search(r'### Text B\n+([^\n]+)', tb_txt).group(1).strip()
        tb_body = re.search(r'### Text B\n+.*?\n(.*?)\n#### Words and Expressions', tb_txt, re.S).group(1)
        rid_b = f'u{u}b'
        note = ''
        title_b = clean_inline(tb_title)
        if u == 9:
            title_b = 'The Naked Walls'
            note = '平台标题栏误显示为Celebrating America’s Spirit of Innovation，正文标题为The Naked Walls。'
        readings.append({
            'id': rid_b, 'unit': u, 'label': f'Unit {u} Text B', 'kind': 'B',
            'title': title_b, 'source': f'教材Unit {u} Cultural Reading Text B',
            'note': note, 'text': passage_paragraphs(tb_body),
        })
        # --- questions: 5 textbook + 3 mock ---
        for rid, kind, ex_block, is_b in [(rid_a, 'A', block, False), (rid_b, 'B', tb_txt, True)]:
            items = parse_a_questions(ex_block, is_textb=is_b)
            if len(items) != 5:
                raise ValueError(f'{rid} textbook questions={len(items)}')
            for no, stem, opts in items:
                key = f'{u}{kind}-{no}'
                if key not in answers:
                    raise KeyError(f'missing answer {key}')
                ans, exp = answers[key]
                rqs.append({
                    'id': f'read-{rid}-{no:02d}', 'unit': u, 'type': 'read',
                    'origin': '课文题', 'priority': '了解', 'reading': rid,
                    'q': stem, 'opts': opts, 'ans': ans, 'exp': exp,
                    'paragraph': '教材A部分Reading Comprehension原题',
                    'source': f'教材Unit {u} Text {kind} Reading Comprehension第{no}题',
                })
            for k in range(6, 9):
                key = f'{u}{kind}-{k}'
                if key not in answers:
                    raise KeyError(f'missing answer {key}')
                if key not in mocks:
                    raise KeyError(f'missing mock {key}')
                q, opts, para = mocks[key]
                ans, exp = answers[key]
                seq = k - 5
                rqs.append({
                    'id': f'read-{rid}-{k:02d}', 'unit': u, 'type': 'read',
                    'origin': '模拟题', 'priority': '重点', 'reading': rid,
                    'q': q, 'opts': opts, 'ans': ans, 'exp': exp,
                    'paragraph': para,
                    'source': f'原创模拟题Unit {u} Text {kind}第{seq}题',
                })
    return readings, rqs


def parse_cases():
    cases = []
    for ln, p in tsv('cases.tsv'):
        if len(p) != 6:
            raise ValueError(f'cases line {ln} fields={len(p)}')
        u, box, title, bg, theory, req = p
        u = int(u)
        cases.append({
            'id': f'case-u{u}-{box.lower()}', 'unit': u, 'type': 'case', 'box': box,
            'origin': '教材Blind Box', 'priority': '重点',
            'title': f'Blind Box {box}: {title}',
            'background': clean_inline(bg),
            'theory': clean_inline(theory),
            'requirements': clean_inline(req),
            'source': f'教材Unit {u} Blind Box Case Analysis {box}',
            'point': CASE_POINTS.get(f'{u}{box}', f'Unit {u} 跨文化案例分析'),
            'score': 20,
            'rubric': [
                {'name': '理论识别与概念准确', 'max': 6, 'desc': '准确识别本单元Intercultural Lens/Toolkit相关概念，术语使用正确。'},
                {'name': '结合案例展开分析', 'max': 7, 'desc': '紧扣背景材料，指出双方行为、预期与文化逻辑，不空谈理论。'},
                {'name': '沟通策略与建议', 'max': 5, 'desc': '提出具体、可行、尊重文化差异的解决方案或表达方式。'},
                {'name': '结构与语言表达', 'max': 2, 'desc': '条理清晰，语言准确，理论与案例衔接自然。'},
            ],
        })
    return cases


def md_common_fields(q):
    lines = [f"- **id：** {q['id']}", f"- **unit：** Unit {q['unit']}",
             f"- **type：** {q['type_label']}", f"- **origin：** {q['origin']}",
             f"- **priority：** {q['priority']}", f"- **point：** {q['point']}"]
    if q['type_label'] in ('阅读理解',):
        lines.append(f"- **reading：** {q['reading']}")
    lines.append(f"- **q：** {q['q']}")
    if q.get('opts'):
        lines.append('- **options：**')
        for i, o in enumerate(q['opts']):
            lines.append(f'  - {chr(65 + i)}. {o}')
    lines.append(f"- **answer：** {q['ans']}")
    lines.append(f"- **explanation：** {q['exp']}")
    if q.get('paragraph'):
        lines.append(f"- **paragraph：** {q['paragraph']}")
    lines.append(f"- **source：** {q['source']}")
    return lines


def write_md(choice_lt, choice_mock, tf_lt, tf_mock, rqs, readings, cases):
    ai_note = 'AI使用说明：学习通题保留原题干、选项、答案与解析；原创模拟题、阅读理解模拟题与案例分析由AI依据教材内容编写并经人工校对。'
    # 选择题
    out = ['# 选择题', '', '> 来源：学习通题库（Unit1、2、3、5、6）与原创模拟题；AI辅助整理与编写。', '']
    for title, rows, label in [('一、学习通题库（必背）', choice_lt, '学习通题库'), ('二、原创模拟题（冲高分）', choice_mock, '模拟题')]:
        out += [f'## {title}', '']
        for q in rows:
            tl = '单选题' if q['type'] == 'choice' else '多选题'
            qq = dict(q, type_label=tl)
            out.append(f"<a id=\"{q['id']}\"></a>")
            out.append(f"### [{q['id']}]（{tl}，{label}）{q['q']}")
            out.append('')
            out += md_common_fields(qq)
            out.append('')
    open(os.path.join(OUT, '选择题.md'), 'w', encoding='utf-8').write('\n'.join(out).rstrip() + '\n')

    # 判断题
    out = ['# 判断题', '', '> 来源：学习通题库（Unit1、2、3、5、6）与原创模拟题；AI辅助整理与编写。', '']
    for title, rows, label in [('一、学习通题库（必背）', tf_lt, '学习通题库'), ('二、原创模拟题（冲高分）', tf_mock, '模拟题')]:
        out += [f'## {title}', '']
        for q in rows:
            qq = dict(q, type_label='判断题')
            out.append(f"<a id=\"{q['id']}\"></a>")
            out.append(f"### [{q['id']}]（判断题，{label}）{q['q']}")
            out.append('')
            out += md_common_fields(qq)
            out.append('')
    open(os.path.join(OUT, '判断题.md'), 'w', encoding='utf-8').write('\n'.join(out).rstrip() + '\n')

    # 阅读理解
    out = ['# 阅读理解', '', '> 来源：教材Unit1至Unit9 Cultural Reading Text A/B，共18篇；每篇5题课文题、3题模拟题；AI辅助整理与编写。', '']
    rmap = {r['id']: r for r in readings}
    cur = None
    for q in rqs:
        if q['reading'] != cur:
            cur = q['reading']
            r = rmap[cur]
            out += ['', f"## {r['label']}：{r['title']}", '', f"> 篇目出处：{r['source']}" + (f"；{r['note']}" if r.get('note') else ''), '']
        tl = '阅读理解'
        label = q['origin']
        qq = dict(q, type_label=tl)
        out.append(f"<a id=\"{q['id']}\"></a>")
        out.append(f"### [{q['id']}]（阅读理解，{label}）{q['q']}")
        out.append('')
        out += md_common_fields(qq)
        out.append('')
    open(os.path.join(OUT, '阅读理解.md'), 'w', encoding='utf-8').write('\n'.join(out).rstrip() + '\n')

    # 案例分析
    out = ['# 案例分析', '', '> 来源：教材Unit1至Unit9 Blind Box Case Analysis与Intercultural Lens/Toolkit；AI辅助编写。', '']
    for q in cases:
        out += [f"<a id=\"{q['id']}\"></a>", f"### [{q['id']}]（案例分析，教材Blind Box，重点）{q['title']}", '',
                f"- **id：** {q['id']}", f"- **unit：** Unit {q['unit']}", '- **type：** 案例分析',
                f"- **origin：** {q['origin']}", f"- **priority：** {q['priority']}",
                f"- **point：** {q['point']}",
                f"- **title：** {q['title']}", f"- **background：** {q['background']}",
                f"- **theory：** {q['theory']}", f"- **requirements：** {q['requirements']}",
                '- **score：** 20', '- **rubric：**']
        for it in q['rubric']:
            out.append(f"  - {it['name']}（{it['max']}分）：{it['desc']}")
        out += [f"- **source：** {q['source']}", '']
    open(os.path.join(OUT, '案例分析.md'), 'w', encoding='utf-8').write('\n'.join(out).rstrip() + '\n')


def write_site_data(choice_lt, choice_mock, tf_lt, tf_mock, rqs, readings, cases):
    units = []
    for u in range(1, 10):
        units.append({
            'id': u, 'title': UNIT_TITLES[u],
            'exam': u in EXAM_UNITS,
            'hasQuestbank': u in QUEST_UNITS,
        })
    data = {
        'meta': {
            'siteId': 'quyu',
            'title': '区域国别与跨文化沟通',
            'examMinutes': 110,
            'examUnits': EXAM_UNITS,
            'examStructure': {'choice': 30, 'tf': 10, 'readingTotal': 15, 'casePick': 2, 'caseAnswer': 1},
            'choiceRatio': {'learning': 25, 'mock': 5},
            'tfRatio': {'learning': 8, 'mock': 2},
        },
        'units': units,
        'choices': choice_lt + choice_mock,
        'tfs': tf_lt + tf_mock,
        'readings': readings,
        'readingQuestions': rqs,
        'cases': cases,
    }
    os.makedirs(os.path.join(SITE_WEB, 'assets', 'js'), exist_ok=True)
    js = '/* 自动生成：questionbank-final/tools/build.py；请勿手工修改。 */\nexport const BANK = ' + json.dumps(data, ensure_ascii=False, indent=1) + ';\n'
    open(os.path.join(SITE_WEB, 'assets', 'js', 'data.js'), 'w', encoding='utf-8').write(js)
    # also write a JSON copy beside MD sources? not required


def validate(choice_lt, choice_mock, tf_lt, tf_mock, rqs, readings, cases):
    errs = []
    def chk(cond, msg):
        if not cond:
            errs.append(msg)
    chk(len(choice_lt) == 100, f'learning choice {len(choice_lt)}')
    chk(sum(1 for q in choice_lt if q['type'] == 'choice') == 74, 'learning single')
    chk(sum(1 for q in choice_lt if q['type'] == 'multi') == 26, 'learning multi')
    chk(len(choice_mock) == 100, f'mock choice {len(choice_mock)}')
    chk(sum(1 for q in choice_mock if q['type'] == 'choice') == 74, 'mock single')
    chk(sum(1 for q in choice_mock if q['type'] == 'multi') == 26, 'mock multi')
    chk(len(tf_lt) == 49, f'learning tf {len(tf_lt)}')
    chk(len(tf_mock) == 49, f'mock tf {len(tf_mock)}')
    chk(len(readings) == 18, f'readings {len(readings)}')
    chk(len(rqs) == 144, f'reading qs {len(rqs)}')
    chk(len(cases) == 27, f'cases {len(cases)}')
    all_ids = [q['id'] for q in choice_lt + choice_mock + tf_lt + tf_mock + rqs + cases]
    chk(len(all_ids) == len(set(all_ids)), 'duplicate ids')
    for q in choice_lt + choice_mock + rqs:
        if len(q['opts']) != 4 and not (q['type'] == 'multi' and len(q['opts']) == 5):
            errs.append(f"{q['id']} opts count {len(q['opts'])}")
        if len(set(q['opts'])) != len(q['opts']):
            errs.append(f"{q['id']} duplicate options")
        if any(c not in 'ABCDE' or ord(c) - 65 >= len(q['opts']) for c in q['ans']):
            errs.append(f"{q['id']} answer {q['ans']}")
    for q in cases:
        chk(sum(i['max'] for i in q['rubric']) == 20, f"{q['id']} rubric sum")
    if errs:
        print('\n'.join('ERROR: ' + e for e in errs))
        sys.exit(1)


def main():
    choice_lt, tf_lt = parse_questbank()
    choice_mock = parse_mock_choice()
    tf_mock = parse_mock_tf()
    readings, rqs = build_readings()
    cases = parse_cases()
    for q in choice_lt + choice_mock + tf_lt + tf_mock:
        q['point'] = assign_point(q)
    for q in rqs:
        q['point'] = reading_point(q)
    validate(choice_lt, choice_mock, tf_lt, tf_mock, rqs, readings, cases)
    write_md(choice_lt, choice_mock, tf_lt, tf_mock, rqs, readings, cases)
    write_site_data(choice_lt, choice_mock, tf_lt, tf_mock, rqs, readings, cases)
    print('OK')
    print('learning choice:', len(choice_lt), 'mock choice:', len(choice_mock))
    print('learning tf:', len(tf_lt), 'mock tf:', len(tf_mock))
    print('readings:', len(readings), 'reading questions:', len(rqs))
    print('cases:', len(cases))


if __name__ == '__main__':
    main()
