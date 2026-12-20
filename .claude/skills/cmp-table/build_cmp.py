# -*- coding: utf-8 -*-
"""
공원녹지 「계획별 조성현황 비교」 엑셀 만들기 (비교현황 대시보드 형식)

  python build_cmp.py --template 입력양식.xlsx      # 빈 입력 양식 만들기
  python build_cmp.py 입력.xlsx 결과.xlsx            # 입력 → 비교현황 엑셀
                                                     #   + 결과_매칭확인.csv (같은 공원 판단 내역)

입력 파일 구성 (양식에 설명이 들어 있음)
  · 설정       : 시군명, 기준일, 현황 자료 이름 …
  · 자료목록   : 자료(계획)마다 한 줄 — 입력 시트 이름, 블록 제목, 자료 기준 문구, 파일 경로
  · 자료 시트  : 자료목록의 「입력시트」 이름마다 한 장. 공원 1개 = 1행
  · 폐지실효해제 : (선택) 폐지·실효·해제 공원 목록
대상지 자료는 이 스크립트·저장소에 넣지 않습니다 (입력 파일은 각자 컴퓨터에만).
"""
import sys, re, csv, datetime, os
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.cell.rich_text import CellRichText, TextBlock
from openpyxl.cell.text import InlineFont
from openpyxl.utils import get_column_letter as CL

# ---------------------------------------------------------------- 형식 (양주 비교현황과 같음)
FONT = '맑은 고딕'
C_BASE, C_SUM, C_SEC, C_SRC = 'FFD9E1F2', 'FFFFF2CC', 'FFE2EFDA', 'FFF2F2F2'
BLOCK_FILLS = ['FFFCE4D6', 'FFDDEBF7', 'FFEDEDED', 'FFE2EFDA', 'FFFFF2CC', 'FFE4DFEC', 'FFDDEBF7']
ROW_FILL = {'폐지': 'FFD5C6EC', '실효': 'FFBFEDEE', '해제': 'FFDCCBB0'}
RED, BLUE, LINK = 'FFFF0000', 'FF0070C0', 'FF0563C1'
SUB = ['최초\n결정일', '최종\n결정일', '현황면적', '미조성', '조성중', '조성', '비고(변경사항)', '계획면적']
SUB_W = [11.1, 11.0, 10.9, 11.0, 10.6, 11.0, 40.0, 9.2]
FIELDS = ['first', 'last', 'area', 'unbuilt', 'building', 'built', 'note', 'plan']
NUMF = {'area', 'unbuilt', 'building', 'built', 'plan'}
thin = Side(style='thin'); BORDER = Border(left=thin, right=thin, top=thin, bottom=thin)

# 시트 = 공원·녹지 유형 (순서대로). 유형 글자에 맞는 첫 시트로 들어감
SHEETS = [
    ('소공원', '소공원', r'소공원'),
    ('어린이', '어린이공원', r'어린이'),
    ('근린', '근린공원', r'근린'),
    ('역사', '역사공원', r'역사'),
    ('문화', '문화공원', r'문화'),
    ('수변', '수변공원', r'수변'),
    ('묘지', '묘지공원', r'묘지'),
    ('체육', '체육공원', r'체육'),
    ('도시농업', '도시농업공원', r'농업'),
    ('방재', '방재공원', r'방재공원'),
    ('공원구역', '도시자연공원구역', r'공원구역|도시자연'),
    ('완충', '완충녹지', r'완충'),
    ('경관', '경관녹지', r'경관'),
    ('연결', '연결녹지', r'연결'),
    ('기타', '기타 공원·녹지', r'.'),
]
GREEN = {'완충', '경관', '연결'}

# 입력 시트 열 이름 (앞쪽 것이 정식, 뒤는 같은 뜻으로 받아 주는 이름)
COLS = {
    'kind': ['유형', '구분', '종류', '소분류', '시설'], 'name': ['공원명', '공원·녹지명', '녹지명', '명칭', '시설명'],
    'loc': ['위치', '소재지', '주소'], 'first': ['최초결정일', '결정일', '결정일자'], 'last': ['최종결정일', '변경결정일', '고시번호'],
    'area': ['현황면적', '결정면적', '면적', '지정면적', '기정면적'], 'unbuilt': ['미조성', '미집행'], 'building': ['조성중', '공사중'],
    'built': ['조성', '집행', '조성완료'], 'status': ['조성여부', '집행구분', '집행여부'], 'plan': ['계획면적', '변경후면적', '변경면적'],
    'note': ['비고'], 'red': ['빨간비고', '변경사항'], 'blue': ['파란비고', '정비계획'], 'link': ['근거링크', '링크'],
    'key': ['매칭키', '같은공원'], 'state': ['상태'],
}

# ---------------------------------------------------------------- 도우미
def norm_hdr(s): return re.sub(r'[\s·ㆍ()（）_\-]', '', str(s or ''))

def text(v):
    if v is None: return ''
    if isinstance(v, float) and v.is_integer(): v = int(v)
    return str(v).strip()

def num(v, unit=1.0):
    if v is None or v == '': return None
    if isinstance(v, (int, float)): x = float(v)
    else:
        s = re.sub(r'[,\s㎡m²]', '', str(v))
        if not re.fullmatch(r'-?\d+(\.\d+)?', s): return None
        x = float(s)
    x *= unit
    return int(x) if float(x).is_integer() else round(x, 1)

def date(v):
    if v is None or v == '': return None
    if isinstance(v, (datetime.datetime, datetime.date)): return v.strftime('%Y-%m-%d')
    if isinstance(v, (int, float)) and 20000 < v < 80000:
        return (datetime.date(1899, 12, 30) + datetime.timedelta(days=int(v))).strftime('%Y-%m-%d')
    s = str(v).strip()
    m = re.match(r'^(\d{4})\s*[.\-/년]\s*(\d{1,2})\s*[.\-/월]\s*(\d{1,2})', s)
    if m: return f'{m[1]}-{int(m[2]):02d}-{int(m[3]):02d}'
    return s  # 고시번호 등은 글자 그대로

def nm(n): return re.sub(r'\s', '', str(n or '')).replace('（', '(').replace('）', ')')
def loose(n): return re.sub(r'[()\[\]_\-·]', '', nm(n))   # 괄호·기호 무시
def base(n): return re.sub(r'\([^)]*\)', '', nm(n))
def lot(loc):
    m = re.search(r'([가-힣]+(?:동|리|가))(산?\d+(?:-\d+)?)', re.sub(r'\s', '', str(loc or '')))
    return m[1] + m[2] if m else ''

def sheet_of(kind, name):
    hay = f'{kind} {name}'
    for key, _, rx in SHEETS[:-1]:
        if re.search(rx, hay): return key
    return '기타'

# ---------------------------------------------------------------- 입력 읽기
def read_kv(ws):
    out = {}
    for r in ws.iter_rows(min_row=1, values_only=True):
        if r and r[0] and len(r) > 1: out[norm_hdr(r[0])] = text(r[1])
    return out

def read_table(ws):
    rows = list(ws.iter_rows(values_only=True))
    hi = next((i for i, r in enumerate(rows[:15]) if r and sum(1 for v in r if norm_hdr(v) in {norm_hdr(x) for x in COLS['name']}) ), None)
    if hi is None: raise SystemExit(f'「{ws.title}」 시트에서 공원명 열을 못 찾았습니다 (머리글: 공원명)')
    hdr = [norm_hdr(v) for v in rows[hi]]
    col = {}
    for f, names in COLS.items():
        for n in names:
            if norm_hdr(n) in hdr: col[f] = hdr.index(norm_hdr(n)); break
    out = []
    for r in rows[hi + 1:]:
        if not r: continue
        g = {f: (r[i] if i < len(r) else None) for f, i in col.items()}
        n = text(g.get('name'))
        if not n or re.fullmatch(r'(합\s*계|총\s*계|소\s*계|계|예시.*)', n): continue
        out.append(g)
    return out

def load(path):
    wb = openpyxl.load_workbook(path, data_only=True)
    cfg = read_kv(wb['설정']) if '설정' in wb.sheetnames else {}
    srcs = []
    ws = wb['자료목록']
    rows = list(ws.iter_rows(values_only=True))
    hdr = [norm_hdr(v) for v in rows[0]]
    gi = lambda r, k: text(r[hdr.index(norm_hdr(k))]) if norm_hdr(k) in hdr and hdr.index(norm_hdr(k)) < len(r) else ''
    for r in rows[1:]:
        if not r or not gi(r, '입력시트') or gi(r, '입력시트').startswith('※'): continue
        s = {'sheet': gi(r, '입력시트'), 'title': gi(r, '블록제목') or gi(r, '입력시트'),
             'role': gi(r, '역할'), 'green': gi(r, '녹지시트포함').upper() not in ('N', '아니오', 'X'),
             'unit': 1e6 if '㎢' in gi(r, '면적단위') or 'km' in gi(r, '면적단위').lower() else 1.0,
             'path': gi(r, '파일경로'), 'srcs': [gi(r, '자료기준_' + k) for k in ['최초결정일', '최종결정일', '현황면적', '미조성', '조성중', '조성', '비고', '계획면적']]}
        if s['sheet'] not in wb.sheetnames: raise SystemExit(f'자료목록의 입력시트 「{s["sheet"]}」가 없습니다')
        s['rows'] = []
        for g in read_table(wb[s['sheet']]):
            rec = {'name': text(g.get('name')), 'loc': text(g.get('loc')), 'kind': text(g.get('kind')),
                   'first': date(g.get('first')), 'last': date(g.get('last')),
                   'area': num(g.get('area'), s['unit']), 'plan': num(g.get('plan'), s['unit']),
                   'unbuilt': num(g.get('unbuilt'), s['unit']), 'building': num(g.get('building'), s['unit']), 'built': num(g.get('built'), s['unit']),
                   'note': text(g.get('note')), 'red': text(g.get('red')), 'blue': text(g.get('blue')), 'link': text(g.get('link')),
                   'key': text(g.get('key')), 'state': text(g.get('state'))}
            st = re.sub(r'\s', '', text(g.get('status')))
            if st and rec['area'] is not None:   # 조성여부 / 집행구분 글자 → 면적 칸
                if re.search(r'부분|일부', st): rec['note'] = (rec['note'] + ' / ' if rec['note'] else '') + '부분집행'
                elif re.search(r'미조성|미집행|미추진', st) and rec['unbuilt'] is None: rec['unbuilt'] = rec['area']
                elif re.search(r'조성중|공사', st) and rec['building'] is None: rec['building'] = rec['area']
                elif re.search(r'조성|집행|완료', st) and rec['built'] is None: rec['built'] = rec['area']
            if s['unit'] != 1.0: rec['note'] = (rec['note'] + ' / ' if rec['note'] else '') + '㎢→㎡ 환산(±500㎡)'
            rec['sheet'] = sheet_of(rec['kind'], rec['name'])
            s['rows'].append(rec)
        srcs.append(s)
    cur = [s for s in srcs if '현황' in s['role'] and '수정' not in s['role']]
    if len(cur) != 1: raise SystemExit('자료목록 「역할」 칸에 「현황」(발주처 통계 등 현재 현황) 자료를 정확히 하나 적어 주세요')
    states = []
    if '폐지실효해제' in wb.sheetnames:
        for g in read_table(wb['폐지실효해제']):
            states.append({'name': text(g.get('name')), 'loc': text(g.get('loc')), 'state': text(g.get('state')) or text(g.get('kind')),
                           'why': text(g.get('note')), 'level': text(g.get('red')) if g.get('red') else ''})
        ws2 = wb['폐지실효해제']; rows2 = list(ws2.iter_rows(values_only=True))
        h2 = [norm_hdr(v) for v in rows2[0]] if rows2 else []
        if '근거' in h2 or '확인수준' in h2:   # 근거 / 확인수준 열 이름으로 다시 읽기
            states = []
            for r in rows2[1:]:
                if not r or not text(r[h2.index('공원명')] if '공원명' in h2 else ''): continue
                get = lambda k: text(r[h2.index(k)]) if k in h2 and h2.index(k) < len(r) else ''
                states.append({'name': get('공원명'), 'loc': get('위치'), 'state': get('구분') or get('상태'), 'why': get('근거'), 'level': get('확인수준')})
    return cfg, srcs, states

# ---------------------------------------------------------------- 같은 공원 묶기
def group(srcs):
    order = sorted(range(len(srcs)), key=lambda i: (0 if '수정' in srcs[i]['role'] else 1 if '현황' in srcs[i]['role'] else 2, i))
    groups, log = [], []
    def find(rec, same_sheet=True):
        pool = [g for g in groups if (g['sheet'] == rec['sheet']) == same_sheet or not same_sheet]
        if rec['key']:
            for g in groups:
                if g['key'] == rec['key']: return g, '매칭키'
        for how, f in (('이름 일치', nm), ('이름 일치(괄호 무시)', loose)):
            hit = [g for g in pool if any(f(x['name']) == f(rec['name']) for x in g['recs'].values())]
            if hit: return (next((g for g in hit if g['lot'] and g['lot'] == lot(rec['loc'])), hit[0]), how)
        if re.search(r'\d', base(rec['name'])):
            for g in pool:
                if any(base(x['name']) == base(rec['name']) for x in g['recs'].values()): return g, '이름(번호) 일치'
        L = lot(rec['loc'])
        if L:
            for g in pool:
                if g['lot'] == L:
                    a, b = rec['area'], g['area']
                    if a is None or b is None or abs(a - b) <= max(50, 0.05 * max(a, b)): return g, '위치 일치'
        return None, ''
    for i in order:
        s = srcs[i]
        for rec in s['rows']:
            g, how = find(rec, True)
            if not g and srcs[i]['role'] not in ('현황',): g, how = find(rec, False)
            if g and i in g['recs']: g, how = None, ''   # 한 자료 안 두 행은 따로
            if not g:
                g = {'sheet': rec['sheet'], 'recs': {}, 'lot': lot(rec['loc']), 'area': rec['area'], 'key': rec['key'], 'how': {}}
                groups.append(g); how = '새 행'
            g['recs'][i] = rec; g['how'][i] = how
            if not g['lot']: g['lot'] = lot(rec['loc'])
            if g['area'] is None: g['area'] = rec['area']
            if rec['key'] and not g['key']: g['key'] = rec['key']
            log.append([s['title'], rec['sheet'], rec['name'], rec['loc'], how])
    return groups, log

# ---------------------------------------------------------------- 엑셀 쓰기
def cell(ws, r, c, v=None, bold=False, fill=None, sz=11, color=None, al=None, wrap=False, numfmt=None, border=True):
    x = ws.cell(r, c)
    if v is not None: x.value = v
    x.font = Font(name=FONT, size=sz, bold=bold, color=color)
    if fill: x.fill = PatternFill('solid', fgColor=fill)
    x.alignment = Alignment(horizontal=al, vertical='center', wrap_text=wrap)
    if numfmt: x.number_format = numfmt
    if border: x.border = BORDER
    return x

def rich(parts):
    runs = [TextBlock(InlineFont(rFont=FONT, sz=11 if c != LINK else 9, b=b, color=c), t) for t, c, b in parts if t]
    if not runs: return None
    if all(p[1] is None and not p[2] for p in parts if p[0]): return ''.join(p[0] for p in parts if p[0])
    return CellRichText(*runs)

def write(cfg, srcs, states, groups, out):
    city = cfg.get('시군명', '')
    day = cfg.get('기준일', '')
    cur_i = next(i for i, s in enumerate(srcs) if '현황' in s['role'] and '수정' not in s['role'])
    fix_i = next((i for i, s in enumerate(srcs) if '수정' in s['role']), None)
    ref_i = [fix_i, cur_i] if fix_i is not None else [cur_i]
    cur_name = cfg.get('현황자료이름') or srcs[cur_i]['title']
    wb = openpyxl.Workbook(); wb.remove(wb.active)
    stat = []
    note2 = cfg.get('머리말') or ('※ 면적 ㎡. 미조성=미추진+행정절차 이행중, 조성중=시설공사중, 조성=전체·일부 조성완료(' + cur_name + ' 기준). '
             '조성여부만 있는 자료는 조성/미조성만, 도시관리계획 조서는 집행(→조성)/미집행(→미조성)만 있어 조성중 칸은 비어 있음(부분집행은 비고). '
             '비고: 빨간 글씨 = 현재 현황' + ('(수정본 우선)' if fix_i is not None else '') + '과 명칭(번호)·위치(지번)·유형이 다른 것, 파란 글씨 = 공원녹지기본계획 정비·확충계획. '
             '각 면적의 출처는 5행 「자료 기준」 참고. 최종결정일은 자료에 있는 경우만 기재(고시번호만 있으면 고시번호).')
    gone = {}
    for st in states:
        for g in groups:
            if any(nm(x['name']) == nm(st['name']) and (not lot(st['loc']) or lot(x['loc']) == lot(st['loc'])) for x in g['recs'].values()):
                g['state'] = st['state'][:2]; gone[id(g)] = st; break
    for g in groups:
        for rec in g['recs'].values():
            if rec['state'] and not g.get('state'): g['state'] = rec['state'][:2]

    for key, full, _ in SHEETS:
        gs = [g for g in groups if g['sheet'] == key]
        if not gs: continue
        blocks = [i for i, s in enumerate(srcs) if (s['green'] or key not in GREEN)]
        ws = wb.create_sheet(key)
        last_c = 4 + 8 * len(blocks) + 1
        # 1·2행
        cell(ws, 1, 1, f'{full} 계획별 조성현황 비교', bold=True, sz=14, border=False)
        ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=12)
        c2 = cell(ws, 2, 1, note2, border=False); c2.alignment = Alignment(vertical='top', wrap_text=True)
        ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=last_c)
        ws.row_dimensions[1].height = 20.25; ws.row_dimensions[2].height = 48; ws.row_dimensions[4].height = 32.1; ws.row_dimensions[5].height = 60
        # 3·4행 머리글
        for c, t in enumerate(['연번', '구분', '공원·녹지명', '위치'], 1):
            cell(ws, 3, c, t, bold=True, fill=C_BASE, al='center', wrap=True); cell(ws, 4, c, fill=C_BASE)
            ws.merge_cells(start_row=3, start_column=c, end_row=4, end_column=c)
        for bi, si in enumerate(blocks):
            c0 = 5 + 8 * bi; fl = BLOCK_FILLS[si % len(BLOCK_FILLS)]
            for k in range(8):
                cell(ws, 3, c0 + k, srcs[si]['title'] if k == 0 else None, bold=True, fill=fl, al='center', wrap=True)
                cell(ws, 4, c0 + k, SUB[k], bold=True, fill=fl, al='center', wrap=True)
                x = cell(ws, 5, c0 + k, srcs[si]['srcs'][k] or None, sz=8, fill=C_SRC, al='center', wrap=True, color=LINK if srcs[si]['srcs'][k] else None)
                if srcs[si]['path'] and srcs[si]['srcs'][k]: x.hyperlink = srcs[si]['path']
            ws.merge_cells(start_row=3, start_column=c0, end_row=3, end_column=c0 + 7)
        cell(ws, 3, last_c, '대조 결과', bold=True, fill=C_BASE, al='center', wrap=True); cell(ws, 4, last_c, fill=C_BASE)
        ws.merge_cells(start_row=3, start_column=last_c, end_row=4, end_column=last_c)
        for c in range(1, 5): cell(ws, 5, c, '자료 기준' if c == 1 else None, sz=8, fill=C_SRC, al='center', wrap=True)
        ws.merge_cells('A5:D5')
        cell(ws, 5, last_c, '자료 수 / 면적 차이 (같은 공원 판단: 이름·번호·지번)', sz=8, fill=C_SRC, al='center', wrap=True)
        # 행 나누기: 현황(통계 수록) → 통계 미수록 → 계획
        def has_now(g): return any(g['recs'].get(i) and (g['recs'][i]['area'] is not None or g['recs'][i]['first']) for i in blocks if i != cur_i)
        sec = [('현황 (' + cur_name + (' ' + day if day and day not in cur_name else '') + '에 수록된 공원·녹지)', [g for g in gs if cur_i in g['recs']], '현황'),
               ('현황 (통계 미수록 — 다른 자료에만 있음·폐지 등)', [g for g in gs if cur_i not in g['recs'] and has_now(g)], '현황(미수록)'),
               ('계획 (통계에 없고 계획에서 신규·신설)', [g for g in gs if cur_i not in g['recs'] and not has_now(g)], '계획')]
        r = 7; n = 0; first_data = 7; reds = 0; cnt = []
        for title, lst, kind in sec:
            if not lst: cnt.append(0); continue
            cnt.append(len(lst))
            cell(ws, r, 1, title, bold=True, fill=C_SEC, border=False)
            for c in range(2, last_c + 1): cell(ws, r, c, fill=C_SEC, border=False)
            ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=last_c); r += 1
            for g in lst:
                n += 1
                ref = next((g['recs'][i] for i in ref_i if i in g['recs']), None) or next(iter(g['recs'].values()))
                fill = ROW_FILL.get(g.get('state', ''))
                cell(ws, r, 1, n, fill=fill); cell(ws, r, 2, kind, fill=fill)
                cell(ws, r, 3, ref['name'], fill=fill, wrap=True); cell(ws, r, 4, ref['loc'], fill=fill, wrap=True)
                areas = []
                for bi, si in enumerate(blocks):
                    rec = g['recs'].get(si); c0 = 5 + 8 * bi
                    for k, f in enumerate(FIELDS):
                        v = None
                        if rec:
                            if f == 'note':
                                diff = []
                                if si not in ref_i and rec is not ref:
                                    if loose(rec['name']) != loose(ref['name']): diff.append('명칭: ' + rec['name'])
                                    if lot(rec['loc']) and lot(ref['loc']) and lot(rec['loc']) != lot(ref['loc']): diff.append('위치: ' + rec['loc'])
                                    if rec['sheet'] != key: diff.append('유형: ' + (rec['kind'] or rec['sheet']))
                                red = ' / '.join([x for x in [rec['red']] if x] + diff)
                                if red: reds += 1
                                parts = [(rec['blue'], BLUE, True), (('\n' if rec['blue'] else '') + red if red else '', RED, True),
                                         (('\n' if rec['blue'] or red else '') + rec['note'] if rec['note'] else '', None, False)]
                                if rec['link']: parts.append(('\n▶ 근거 (클릭)', LINK, False))
                                v = rich(parts)
                            else: v = rec[f]
                        x = cell(ws, r, c0 + k, v, fill=fill, wrap=(f == 'note'), numfmt='#,##0.0' if f in NUMF else None)
                        if rec and f == 'note' and rec['link']: x.hyperlink = rec['link']
                    if rec and rec['area'] is not None: areas.append((srcs[si]['title'], rec['area']))
                nsrc = len([i for i in blocks if i in g['recs']])
                if cur_i not in g['recs']:
                    only = [srcs[i]['title'] for i in blocks if i in g['recs']]
                    res = '통계 미수록 — ' + ('·'.join(only) + '에만 있음' if only else '')
                    if fix_i is not None and fix_i in g['recs'] and len(only) == 1: res = '통계 미수록 — 고시에만 있음'
                    if len(only) == 1 and '공원녹지' in only[0]: res = '통계 미수록 — 공녹기에만 있음'
                else:
                    res = f'{nsrc}자료 일치' if nsrc > 1 else '현황 자료에만 있음'
                vals = [a for _, a in areas]
                if len(vals) > 1 and max(vals) - min(vals) > max(1, 0.001 * max(vals)):
                    res += f' (면적 차이 {max(vals) - min(vals):,.1f}㎡)'
                if g.get('state'): res += f' · {g["state"]}'
                cell(ws, r, last_c, res, fill=fill, wrap=True)
                r += 1
        last = r - 1
        # 6행 합계
        for c in range(1, last_c + 1): cell(ws, 6, c, fill=C_SUM, bold=True)
        ws.cell(6, 1).value = '합계'; ws.merge_cells('A6:C6'); ws.cell(6, 4).value = '면적 합계 / 개소 →'
        for bi in range(len(blocks)):
            c0 = 5 + 8 * bi
            for k, f in enumerate(FIELDS):
                L = CL(c0 + k)
                if f in NUMF: x = ws.cell(6, c0 + k, f'=SUM({L}7:{L}{last})'); x.number_format = '#,##0.0'
                elif f == 'note': ws.cell(6, c0 + k, f'=COUNT({CL(c0 + 2)}7:{CL(c0 + 2)}{last})&"개소(현황면적 기준)"')
        # 열 너비·틀 고정
        for c, w in zip('ABCD', [5.5, 12.4, 24.0, 25.6]): ws.column_dimensions[c].width = w
        for bi in range(len(blocks)):
            for k in range(8): ws.column_dimensions[CL(5 + 8 * bi + k)].width = SUB_W[k]
        ws.column_dimensions[CL(last_c)].width = 31.6
        ws.freeze_panes = 'E7'
        stat.append((key, n, *cnt, reds))

    # 폐지·실효·해제 목록
    if gone or states:
        ws = wb.create_sheet('폐지·실효·해제')
        cell(ws, 1, 1, '폐지·실효·해제 공원·녹지 목록', bold=True, sz=14, border=False)
        x = cell(ws, 2, 1, '폐지(연보라): 도시관리계획 변경 고시로 결정을 없앤 것 / 실효(연청록): 고시 없이 법에 따라 효력이 없어진 것(일몰 20년, 조성계획 미수립 10년) / '
                 '해제(연갈색): 자료에 「해제」로 적힌 것', border=False)
        x.alignment = Alignment(vertical='top', wrap_text=True); ws.merge_cells('A2:G2'); ws.row_dimensions[2].height = 45
        for c, t in enumerate(['No', '시트', '공원·녹지명', '위치', '구분', '근거', '확인 수준'], 1): cell(ws, 4, c, t, bold=True, fill=C_BASE, al='center')
        sheet_of_g = {id(g): g['sheet'] for g in groups}
        for k, st in enumerate(states, 1):
            g = next((g for g in groups if gone.get(id(g)) is st), None)
            fl = ROW_FILL.get(st['state'][:2])
            for c, v in enumerate([k, g['sheet'] if g else '', st['name'], st['loc'], st['state'], st['why'], st['level']], 1):
                cell(ws, 4 + k, c, v, fill=fl, wrap=c in (6, 7))
        for c, w in zip('ABCDEFG', [5, 8, 26, 28, 7, 70, 22]): ws.column_dimensions[c].width = w

    # 작성기준
    ws = wb.create_sheet('작성기준'); ws.column_dimensions['A'].width = 150
    lines = [(f'작성 기준 ({datetime.date.today():%Y.%m.%d}. 자동 작성)', True)]
    lines += [('시트: ' + '·'.join(s[0] for s in stat), False),
              ('열 구성(계획별): 최초결정일 / 최종결정일 / 현황면적 / 미조성 / 조성중 / 조성 / 비고 / 계획면적. 각 면적의 출처는 시트 5행 「자료 기준」에 기재.', False),
              ('비고: 현재 현황' + ('(수정본 우선)' if fix_i is not None else '') + ' 기준으로 바뀐 것만 빨간 글씨 — 명칭은 번호가 다를 때, 위치는 동·리+지번이 다를 때, 유형은 시트 유형과 다를 때. 파란 글씨 = 공원녹지기본계획 정비·확충계획.', False),
              ('행 구성: 현황(' + cur_name + ' 수록) → 현황(통계 미수록: 다른 자료에만 있거나 폐지) → 계획(통계에 없고 계획에서 신규·신설)', False),
              ('같은 공원 판단: 매칭키 → 이름 일치 → 이름(번호) 일치 → 위치(동·리+지번) 일치·면적 5% 이내. 판단 내역은 함께 만든 _매칭확인.csv 참고.', False),
              ('', False), ('칸별 출처', True)]
    for s in srcs: lines.append((f'· {s["title"]}: ' + (s['path'] or '') + (' (㎢→㎡ 환산)' if s['unit'] != 1.0 else '') + ('' if s['green'] else ' — 녹지 시트에는 뺌'), False))
    lines += [('', False), ('시트별 행 수 (전체 / 현황 / 통계 미수록 / 계획 / 빨간 표시 개수)', True)]
    for st in stat: lines.append((f'· {st[0]}: ' + ' / '.join(str(x) for x in st[1:]), False))
    lines += [('', False), ('■ 행 색 표시 (A열~맨 끝 대조결과 열): 연보라(D5C6EC) = 폐지 / 연청록(BFEDEE) = 실효 / 연갈색(DCCBB0) = 해제.', False)]
    for i, (t, b) in enumerate(lines, 1):
        x = ws.cell(i, 1, t or None); x.font = Font(name=FONT, size=13 if i == 1 else 11, bold=b); x.alignment = Alignment(wrap_text=True)
    wb.save(out)
    return stat

# ---------------------------------------------------------------- 입력 양식
def template(out):
    wb = openpyxl.Workbook(); ws = wb.active; ws.title = '설정'
    rows = [('항목', '값', '설명'), ('시군명', '', '예: ○○시'), ('기준일', '', '현재 현황 자료 기준일, 예: 2026.6.30.'),
            ('현황자료이름', '', '머리글에 쓸 현재 현황 자료 이름, 예: 발주처 통계 2026.6.30.'), ('머리말', '', '(선택) 2행 설명을 바꾸려면 적기. 비우면 기본 문구')]
    for r in rows: ws.append(r)
    for c, w in zip('ABC', [16, 40, 60]): ws.column_dimensions[c].width = w
    ws = wb.create_sheet('자료목록')
    hdr = ['입력시트', '블록제목', '역할', '녹지시트포함', '면적단위', '파일경로'] + ['자료기준_' + k for k in ['최초결정일', '최종결정일', '현황면적', '미조성', '조성중', '조성', '비고', '계획면적']]
    ws.append(hdr)
    ex = [('도시기본계획', '2035 ○○ 도시기본계획', '계획', 'N', '㎢', '', '', '변경 근거 고시일', '「기정」 면적', '', '', '', '', '「변경후」 면적'),
          ('공원녹지기본계획', '2035 ○○시 공원녹지기본계획', '계획', 'Y', '㎡', '', '현황표 결정일', '', '지정면적', '조성여부', '', '조성여부', '파란 글씨 = 정비계획', '계획면적'),
          ('도시관리계획', '2040 ○○시 도시관리계획', '계획', 'Y', '㎡', '', '최초결정일', '', '면적', '미집행', '', '집행', '', ''),
          ('현재현황', '현재 현황 (발주처 자료)', '현황', 'Y', '㎡', '', '결정일자', '고시번호', '결정면적', '미추진+행정절차', '시설공사중', '조성완료', '', ''),
          ('수정본', '현재 현황 수정본 (고시 기준)', '수정본', 'N', '㎡', '', '결정일', '', '결정면적', '', '', '', '빨간 글씨 = 고시 정정', '')]
    for r in ex: ws.append(r)
    ws.append([]); ws.append(['※ 역할: 「현황」(현재 현황, 꼭 1개) / 「수정본」(고시로 고친 현재 현황, 선택) / 「계획」(그 밖). 쓰지 않을 자료 줄은 지우세요. 블록은 이 순서대로 왼쪽부터.'])
    ws.append(['※ 면적단위: 도시기본계획처럼 ㎢로 된 자료는 「㎢」 → ㎡로 바꿈. 녹지시트포함 N = 완충·경관·연결 시트에서 그 블록을 뺌.'])
    for i, w in enumerate([16, 30, 8, 10, 8, 40] + [14] * 8, 1): ws.column_dimensions[CL(i)].width = w
    cols = ['유형', '공원명', '위치', '최초결정일', '최종결정일', '현황면적', '미조성', '조성중', '조성', '조성여부', '계획면적', '비고', '빨간비고', '파란비고', '근거링크', '매칭키', '상태']
    for s in ['도시기본계획', '공원녹지기본계획', '도시관리계획', '현재현황', '수정본']:
        w = wb.create_sheet(s); w.append(cols)
        w.append(['예시) 어린이공원', '예시) ○○어린이공원1', '○○동 123-4 일원', '2001-05-12', '', 1500, '', '', 1500, '', '', '', '', '', '', '', ''])
        for i, wd in enumerate([14, 24, 24, 12, 12, 10, 10, 10, 10, 10, 10, 30, 30, 30, 30, 10, 8], 1): w.column_dimensions[CL(i)].width = wd
    w = wb.create_sheet('폐지실효해제'); w.append(['공원명', '위치', '구분', '근거', '확인수준'])
    w.append(['예시) ○○소공원2', '○○리 45', '폐지', '○○시 고시 제2022-1호', '고시 확인'])
    w = wb.create_sheet('설명')
    for t in ['자료 시트 한 장 = 자료 하나. 공원 1개 = 1행. 「예시)」로 시작하는 행은 읽지 않습니다.',
              '유형: 소공원·어린이·근린·역사·문화·수변·묘지·체육·도시농업·방재·도시자연공원구역·완충·경관·연결 (글자에 들어 있으면 됨). 시트는 유형으로 나눔.',
              '면적: ㎡ 숫자. 미조성·조성중·조성 칸 대신 「조성여부」(조성/미조성/집행/미집행/부분집행)만 있으면 그 글자로 현황면적을 해당 칸에 넣음.',
              '날짜: 1995-05-12 / 1995.5.12 / 엑셀 날짜 모두 됨. 최종결정일 자리에 고시번호만 있으면 고시번호 글자 그대로.',
              '비고: 검정 글씨. 빨간비고: 빨간 굵은 글씨(정정 내용 등). 파란비고: 파란 굵은 글씨(정비·확충계획). 근거링크: 비고 칸에 거는 링크(파일 경로·주소).',
              '빨간 글씨 「명칭:·위치:·유형:」은 현재 현황(수정본 우선)과 비교해 자동으로 붙음.',
              '매칭키: 자동 판단이 틀렸을 때만. 같은 공원끼리 같은 글자(예: P001)를 적으면 무조건 한 행으로 묶음.',
              '상태: 폐지/실효/해제 — 그 행 전체에 색. 「폐지실효해제」 시트에 따로 적어도 됨(목록 시트도 만들어짐).']:
        w.append([t])
    w.column_dimensions['A'].width = 140
    wb.save(out)

if __name__ == '__main__':
    a = sys.argv[1:]
    if len(a) == 2 and a[0] == '--template':
        template(a[1]); print('입력 양식:', a[1]); sys.exit()
    if len(a) != 2: print(__doc__); sys.exit(1)
    cfg, srcs, states = load(a[0])
    groups, log = group(srcs)
    stat = write(cfg, srcs, states, groups, a[1])
    rep = os.path.splitext(a[1])[0] + '_매칭확인.csv'
    with open(rep, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f); w.writerow(['자료', '시트', '공원명', '위치', '판단']); w.writerows(log)
    print('만듦:', a[1]); print('매칭 내역:', rep)
    for st in stat: print(f'  {st[0]}: 전체 {st[1]} / 현황 {st[2]} / 미수록 {st[3]} / 계획 {st[4]} / 빨간 {st[5]}')
