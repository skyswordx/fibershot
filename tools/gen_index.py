"""由 docs/labels-*.md 生成题型索引（tex/ch00-typeindex.tex）和术语表正文（tex/ch98-terms.tex）。
只保留 tex 里真实存在的标签；术语按拼音排序，同名术语和 SAME 里列的同义写法合并页码；
英文开头的术语和中文一起排，中文术语里带的英文缩写另起一行指回中文词条（不再单列缩写反查表）。
用法：python3 tools/gen_index.py   （需要 pypinyin）"""
import os, re, sys, glob
from pypinyin import lazy_pinyin

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEX, DOCS = os.path.join(ROOT, 'tex'), os.path.join(ROOT, 'docs')
ORDER = ['ry', 'wv', 'pr', 'cn', 'sp', 'dv', 'ss', 'fg', 'if', 'ds', 'nw', 'ex']
CHNAME = {'ry': '第 1 章 光线理论', 'wv': '第 2 章 波动理论与模式', 'pr': '第 3 章 光纤特性',
          'cn': '第 4 章 弯曲损耗、连接与工艺', 'sp': '第 5 章 特种光纤与参数测量', 'dv': '第 6 章 器件与传输系统',
          'ss': '第 7 章 光纤传感基础', 'fg': '第 8 章 光纤光栅', 'if': '第 9 章 相位调制与干涉仪',
          'ds': '第 10 章 分布式光纤传感', 'nw': '第 11 章 新材料、微纳光纤与组网', 'ex': '第 12 章 综合例题'}

labels = set()
for f in glob.glob(os.path.join(TEX, '*.tex')):
    labels |= set(re.findall(r'\\label\{([^}]+)\}', open(f, encoding='utf-8').read()))
# 标签在全书里的先后（按 main.tex 的 include 顺序），题型索引的页码按它排，印出来就是从小到大
POS = {}
for n in re.findall(r'\\include\{([^}]+)\}', open(os.path.join(TEX, 'main.tex'), encoding='utf-8').read()):
    fn = os.path.join(TEX, n + '.tex')
    if os.path.exists(fn):
        for m in re.finditer(r'\\label\{([^}]+)\}', open(fn, encoding='utf-8').read()):
            POS.setdefault(m.group(1), (len(POS), m.start()))

GREEK = {'α': r'\alpha', 'β': r'\beta', 'γ': r'\gamma', 'δ': r'\delta', 'Δ': r'\Delta', 'ε': r'\varepsilon', 'η': r'\eta',
         'θ': r'\theta', 'κ': r'\kappa', 'λ': r'\lambda', 'Λ': r'\Lambda', 'μ': r'\mu', 'µ': r'\mu', 'ν': r'\nu', 'ξ': r'\xi',
         'π': r'\pi', 'ρ': r'\rho', 'σ': r'\sigma', 'τ': r'\tau', 'φ': r'\phi', 'ϕ': r'\phi', 'Φ': r'\Phi', 'ψ': r'\psi',
         'ω': r'\omega', 'Ω': r'\Omega', '≈': r'\approx', '≪': r'\ll', '≫': r'\gg', '≤': r'\le', '≥': r'\ge', '−': '-',
         '√': r'\surd', '∇': r'\nabla', '·': r'\cdot', '×': r'\times', '→': r'\to', '∝': r'\propto', '∞': r'\infty',
         '²': '^2', '³': '^3', '⁻': '^-', '¹': '^1', '⁴': '^4', '₂': '_2', '₁': '_1'}


def tex(s):
    """把清单里的纯文本变成安全的 LaTeX：已有 $...$ 原样保留，其余的希腊字母、上下标进数学模式。"""
    out = []
    for i, part in enumerate(re.split(r'(\$[^$]*\$)', s)):
        if i % 2:
            out.append(part); continue
        part = part.replace('\\', '').replace('%', r'\%').replace('&', r'\&').replace('#', r'\#')
        # 带 ^ _ 的记号整体进数学
        part = re.sub(r'[A-Za-z0-9()+\-/.]*[A-Za-z0-9)][\^_](\{[^}]*\}|[A-Za-z0-9+\-]+)', lambda m: '\x00' + m.group(0) + '\x01', part)
        buf, inm = '', False
        for ch in part:
            if ch == '\x00':
                buf += '$'; inm = True; continue
            if ch == '\x01':
                buf += '$'; inm = False; continue
            if ch in GREEK:
                buf += (GREEK[ch] + ' ') if inm else ('$' + GREEK[ch] + '$')
            else:
                buf += ch
        out.append(buf)
    s = ''.join(out)
    return re.sub(r'\$\s*\$', ' ', s)  # 相邻两段数学合并成一段


def rows(path, section):
    txt = open(path, encoding='utf-8').read()
    parts = re.split(r'^##\s*', txt, flags=re.M)
    for p in parts:
        if not p.startswith(section):
            continue
        for line in p.splitlines()[1:]:
            if '|' not in line or re.match(r'^\|?\s*-{2,}', line):
                continue
            cells = [c.strip() for c in line.strip().strip('|').split('|')]
            if cells[0] in ('标签', '术语'):
                continue
            yield cells


def refs(cell, limit=3):
    got = []
    for lab in re.findall(r'[a-z]{2}:[A-Za-z0-9-]+', cell):
        if lab in labels and lab not in got:
            got.append(lab)
    return got[:limit]


# ---------------- 题型索引 ----------------
ti = [r'\par\renewcommand{\arraystretch}{1.2}',
      r'\noindent 左列是题目长什么样，右列是本书页码，按先后排列，通常前面是公式或讲解，后面是套路或例题。按类型集中练习时，再看第 12 章的综合例题（\pageref{ch:ex}）。',
      r'\begin{longtable}{@{}P{14.2cm}>{\raggedleft\arraybackslash}p{2.6cm}@{}}', r'\toprule',
      r'题目长什么样 & 页码\\ \midrule', r'\endhead', r'\bottomrule', r'\endfoot']
missing = []
for ch in ORDER:
    f = os.path.join(DOCS, f'labels-{ch}.md')
    if not os.path.exists(f):
        continue
    body = []
    for cells in rows(f, '题型索引'):
        if len(cells) < 2:
            continue
        rs = sorted(refs(cells[0]), key=lambda l: POS.get(l, (1e9, 0)))
        if not rs:
            missing.append(cells[0]); continue
        body.append('%s & %s\\\\' % (tex(cells[1]), r'\pgs{%s}' % ','.join(rs)))
    if body:
        ti.append(r'\multicolumn{2}{@{}l}{\rule{0pt}{14pt}\sffamily\bfseries【%s】\quad\normalfont\small\pageref{ch:%s}}\\*' % (CHNAME[ch], ch))
        ti += body
ti.append(r'\end{longtable}')
open(os.path.join(TEX, 'ch00-typeindex.tex'), 'w', encoding='utf-8').write('\n'.join(ti) + '\n')

# ---------------- 术语表 ----------------
# 同一个词的不同写法并成一条（左边并进右边，页码合并）
SAME = {'波分复用器WDM': '波分复用WDM', '弹光效应/有效弹光系数pe': '弹光效应', '有效弹光系数pe': '弹光效应',
        '法拉第旋转镜': '法拉第旋转镜FRM', '光敏效应': '光敏性', '模间色散（模式色散）': '模式色散',
        '有效折射率neff': '有效折射率', '自由谱区FSR': '自由光谱范围FSR', '准分布式': '准分布式传感',
        '自聚焦': 'GRIN透镜（自聚焦透镜）'}
terms = {}
for ch in ORDER:
    f = os.path.join(DOCS, f'labels-{ch}.md')
    if not os.path.exists(f):
        continue
    for cells in rows(f, '术语'):
        if len(cells) < 3:
            continue
        name, desc, lab = cells[0], cells[1], cells[2]
        rs = refs(lab, 1) or [r for r in [f'ch:{ch}'] if r in labels]
        key = re.sub(r'\s+', '', name)
        key = SAME.get(key, key)
        if key in terms:
            for r in rs:
                if r not in terms[key][2] and len(terms[key][2]) < 3:
                    terms[key][2].append(r)
            if re.sub(r'\s+', '', terms[key][0]) != key and re.sub(r'\s+', '', name) == key:
                terms[key][0] = name  # 用规范写法当词条名
        else:
            terms[key] = [name, desc, list(rs)]


def pykey(name):
    plain = re.sub(r'[$\\{}^_]', '', name)
    return ''.join(lazy_pinyin(plain)).lower()


# 中文词条和英文开头的词条放进同一张表；中文词条里带的英文缩写另起一行指回去（原来的缩写反查表并进来）
entries = [(pykey(n), tex(n), tex(d), rs) for n, d, rs in terms.values()]
seen = {re.match(r'[A-Za-z]+', n).group(0) for n, d, rs in terms.values() if re.match(r'[A-Za-z]', n)}
for name, desc, rs in terms.values():
    if re.match(r'[A-Za-z0-9]', name):
        continue
    for a in re.findall(r'(?<![A-Za-z])([A-Z][A-Za-z0-9-]*[A-Z0-9][A-Za-z0-9-]*)(?![A-Za-z])', name):
        if len(a) >= 2 and a not in seen:
            seen.add(a)
            entries.append((a.lower(), tex(a), r'见 %s' % tex(name), rs))
entries.sort(key=lambda e: (not e[0][:1].isdigit(), e[0]))
gl = [r'{\footnotesize\setlength{\tabcolsep}{3pt}\renewcommand{\arraystretch}{1.0}',
      r'\begin{longtable}{@{}P{3.6cm}P{11.2cm}>{\raggedleft\arraybackslash}p{1.8cm}@{}}', r'\toprule',
      r'术语 & 说明 & 页码\\ \midrule', r'\endfirsthead', r'\toprule', r'术语 & 说明 & 页码\\ \midrule', r'\endhead',
      r'\bottomrule', r'\endfoot']
cur = None
for k, name, desc, rs in entries:
    first = '数字' if k[:1].isdigit() else k[:1].upper()
    if first != cur:
        cur = first
        gl.append(r'\multicolumn{3}{@{}l}{\rule{0pt}{14pt}\normalsize\sffamily\bfseries %s}\\*' % first)
    gl.append('%s & %s & %s\\\\' % (name, desc, r'\pgs{%s}' % ','.join(rs)))
gl += [r'\end{longtable}}']
open(os.path.join(TEX, 'ch98-terms.tex'), 'w', encoding='utf-8').write('\n'.join(gl) + '\n')
print('labels', len(labels), 'typeindex rows', sum(1 for l in ti if l.endswith('\\\\')), 'missing', missing)
print('entries', len(entries), 'terms', len(terms))
