#!/usr/bin/env python3
"""Document only final HEAD differences, read directly from the 11-column corpus."""
import argparse
import collections
import html
import json
import re
import sqlite3
import sys
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit
from corpus_io import blocks
from revise_penn_dependency_heads import QUOTATION_PAIRS, nonquoting_apostrophes

ROOT = Path(__file__).resolve().parents[1]

PAGES_BASE = 'https://jungyeul.github.io/LDC2023T05-revised/'
REPOSITORY_BASE = 'https://github.com/jungyeul/LDC2023T05-revised/blob/main/'


def document_url(value):
    """Use Pages for HTML and repository rendering for Markdown documents."""
    url = urlsplit(value)
    if url.scheme or url.netloc:
        relative = None
        for base in (PAGES_BASE, REPOSITORY_BASE):
            parts = urlsplit(base)
            if url.scheme == parts.scheme and url.netloc == parts.netloc and url.path.startswith(parts.path):
                relative = url.path[len(parts.path):]
                break
        if relative is None:
            return value
    else:
        relative = url.path
    suffix = Path(relative).suffix.lower()
    if suffix == '.html':
        target = urlsplit(PAGES_BASE + ('' if relative == 'index.html' else relative))
    elif suffix == '.md':
        target = urlsplit(REPOSITORY_BASE + relative)
    else:
        return value
    return urlunsplit((target.scheme, target.netloc, target.path, url.query, url.fragment))


def html_document_links(text):
    return re.sub(r'(\bhref=")([^"]*)(")',
                  lambda m: m[1] + html.escape(document_url(html.unescape(m[2])), quote=True) + m[3], text)


def markdown_document_links(text):
    return re.sub(r'(?<!!)(\[[^\]\n]*\]\()([^\s)]+)(\))',
                  lambda m: m[1] + document_url(m[2]) + m[3], text)

GROUPS = [
    ('auxiliary', '보조용언 복합체', '본용언과 보조용언의 내부 연결 및 복합체의 외부 핵을 조정합니다. 본용언 자체의 논항은 해당 어휘적 지배 범위에 둡니다.'),
    ('quotative', '인용 표지와 내부 핵', '분리된 인용 표지가 외부 핵과 인용 내부 핵을 연결합니다. 절 인용, 명사 보어, 이름 수식의 범주는 각각 유지합니다.'),
    ('paired', '인용부호와 괄호', '짝 부호가 둘러싼 표현의 내부 핵과 부호의 지배 범위를 일치시킵니다.'),
    ('terminal', '종결 문장부호', '해당 문장 또는 인용 내부 문장의 끝을 표시하는 부호를 그 범위의 핵에 연결합니다.'),
    ('comma', '쉼표의 구문 범위', '열거 구분 쉼표는 뒤 접속항의 핵에 연결하고 부가절·동격·상술의 쉼표는 해당 범위를 보존합니다.'),
    ('year', '연도 생략 부호', '연도를 줄여 쓴 작은따옴표를 인용부호와 구별합니다.'),
    ('punctuation-head', '문장부호를 거친 연결', '어휘·기능 토큰이 문장부호를 HEAD로 삼은 경우, 원본 구구조가 지지하는 표현의 핵에 직접 연결합니다.'),
    ('argument', '논항의 지배소', '세종사전 문형 후보, Penn 원본·통합 구구조와 기존 PropBank를 대조해 논항의 지배 범위를 판정합니다.'),
    ('graph', '원본 의존그래프의 오류', '원래 HEAD의 자기 지배와 순환을 원본 구구조에 근거해 해소합니다.'),
]
# Each changed token receives exactly one subtype from its final recorded reason.
TYPES = [
    ('aux-internal', 'auxiliary', '본용언·보조용언의 내부 연결', '본용언이 마지막 보조용언의 지배를 받도록 복합체 내부 간선을 정합니다.', '303002.fid.utf8-s00031'),
    ('aux-external', 'auxiliary', '복합체의 외부 연결', '마지막 보조용언이 복합체 바깥의 지배소에 연결됩니다. 내부 연결 변경과 구별해 셉니다.', '302000.fid.utf8-s00003'),
    ('quote-finite', 'quotative', '종결형 용언의 절 인용', '외부 핵 → 인용 표지 → 인용 내부 술어로 연결합니다. 내부 술어가 보조용언이면 해당 보조용언이 내부 핵입니다.', '302002.fid.utf8-s00014'),
    ('quote-nominal-predicate', 'quotative', '명사 술어를 포함한 내용 인용', '것·계획·예정 등의 명사적 핵을 가진 내용 인용에도 같은 표지 연결을 적용합니다. 원본의 NP-COMP·NP 범주와 내부 논항은 보존합니다.', '317006.fid.utf8-s00029'),
    ('quote-source-clause', 'quotative', '원본 절 구조로 확인되는 인용', 'native 태그의 종결형 표지만으로 확인되지 않는 경우에도 원본 절 구조와 표지의 실제 기능을 대조합니다. POS를 바꾸지 않고 외부 핵 → 표지 → 내부 핵을 적용합니다.', '309009.fid.utf8-s00047'),
    ('quote-complement', 'quotative', '명명·평가의 명사 보어', '외부 술어 → 표지 → 명사 보어 핵으로 연결합니다. 명사 보어를 절로 바꾸거나 빈 계사를 추가하지 않습니다.', '307000.fid.utf8-s00013'),
    ('quote-name', 'quotative', '이름·제목·인용 표현의 명사 수식', '후행 명사구 핵 → 표지 → 인용 표현의 원래 내부 핵으로 연결합니다. 괄호 설명이 뒤따르더라도 마지막 단어를 새 핵으로 삼지 않습니다.', '303006.fid.utf8-s00030'),
    ('paired-clause', 'paired', '술어 인용의 인용부호', '두 인용부호를 같은 인용 내부 핵에 연결합니다. 인용 표지의 HEAD와 인용부호의 HEAD를 구별합니다.', '302002.fid.utf8-s00014'),
    ('paired-scope', 'paired', '명사 인용·부분 인용·괄호의 범위', '부호가 둘러싼 표현과 원본·통합 구구조의 범위를 대조해 그 내부 핵을 선택합니다.', '302001.fid.utf8-s00023'),
    ('terminal-auxiliary', 'terminal', '마지막 유한 보조용언과 종결부호', '보조용언 사슬로 끝나는 절의 종결부호를 마지막 유한 보조용언에 연결합니다.', '303002.fid.utf8-s00031'),
    ('terminal-scope', 'terminal', '문장 전체와 인용 내부의 문장 경계', '내부 수식절, 문장 전체, 인용 안 독립 문장의 범위를 구별해 종결부호의 지배소를 정합니다.', '316004.fid.utf8-s00022'),
    ('comma-enumeration', 'comma', '열거를 구분하는 쉼표', 'UD 구분 문장부호 원칙에 따라 뒤 접속항의 현재 핵에 연결합니다. 마지막 접속항 대표 핵과 모든 내용어 간선은 유지합니다.', '302005.fid.utf8-s00004'),
    ('comma-constituent', 'comma', '닫히는 명사적 성분의 쉼표', '열거가 아닌 명사구·상술 표현의 국소 범위를 유지하며 해당 성분의 핵에 연결합니다.', None),
    ('comma-clause', 'comma', '절 경계의 쉼표', '쉼표가 앞절을 닫는 경우 그 절의 핵에 연결합니다. 상위 보고 술어와 앞절 술어를 구별합니다.', '307007.fid.utf8-s00028'),
    ('year-apostrophe', 'year', '연도 앞 작은따옴표', '연도 생략을 나타내는 두 작은따옴표를 인용 쌍으로 묶지 않고 각 연도에 연결합니다.', '307004.fid.utf8-s00039'),
    ('punctuation-bypass', 'punctuation-head', '부호 대신 표현의 핵에 연결', '닫는 부호나 구분 기호를 지배소로 삼은 토큰을 그 부호가 속한 표현의 실제 핵에 연결합니다.', '302001.fid.utf8-s00025'),
    ('argument-governor', 'argument', '선택된 논항의 지배 범위', '의미역 범위뿐 아니라 원본의 절·논항 계층과 가능한 사전 문형을 확인하여 기본 HEAD를 정합니다.', None),
    ('graph-self', 'graph', '자기 지배 해소', '토큰이 자기 자신을 HEAD로 삼은 연결을 원본 구구조가 지지하는 외부 핵으로 바꿉니다.', None),
    ('graph-cycle', 'graph', '순환 해소', '원래 연결의 순환을 끊되, 원본의 명사화절·수식절·명사구 내부 구조가 지지하는 범위를 유지합니다.', None),
]
REVIEWED_TYPE_NAMES = {'adverbial_clause': '부가절의 지배 범위', 'oblique_scope': '명사형 부가어의 지배 범위', 'coordination': '대등·상관접속', 'gapping': '원본의 술어 생략', 'nominal_predication': '실제 명사 술어', 'relative_nominal': '관형절과 명사 핵', 'range_expression': '범위 표현', 'name_scope': '인명·직함·약칭', 'gapping_preserved_source': '원본 보존 생략절', 'reported_coordination': '인용 내용의 병렬'}
GROUPS.append(('source-review', '사전·원본에 따른 연결 재판정', '직전 미부착 사례의 HEAD와 필요한 동반 연결을 사전·Penn 원본·기존 의미역으로 판정합니다.'))
TYPES += [('reviewed-'+kind, 'source-review', name, '사전과 원본의 실제 범위에 따른 HEAD 판정입니다. 전체 기준과 근거는 마지막 113건의 재판정 문서에 기록합니다.', None) for kind,name in REVIEWED_TYPE_NAMES.items()]
GROUPS.append(('detached-marker','분리 표지의 중개 구조','서술 보어·명칭 표지를 거치는 연결과 일반 격조사를 사전·원본에 따라 구별합니다.'))
MARKER_TYPES={'nominal_predication':'명사 이차 서술의 로·으로','name_or_nominal_modifier':'명칭·자격 수식의 분리 표지','quoted_content':'분리 표지의 인용 내용','category_result':'범주명 결과의 분리 표지','source_preserved_gapping':'원본 보존 생략절의 분리 표지'}
TYPES += [('marker-'+k,'detached-marker',v,'외부 핵 → 표지 → 내용 핵으로 연결하며 일반 격조사와 원본의 내부 관계는 구별합니다.','302002.fid.utf8-s00029' if k=='nominal_predication' else None) for k,v in MARKER_TYPES.items()]
GROUPS.append(('klue-transfer','공통 구성 기준의 Penn 적용','앞 제목·분리 계사·실제 공유 술어·첫의 의미적 수식 범위를 사전·Penn 원본에서 개별 확인합니다.'))
TRANSFER_TYPES={'title_subtitle':'앞 제목과 부제','title_delimiters':'전체 제목의 짝 부호','title_external_dependents':'제목 전체의 수식과 격','split_copula_head':'분리 계사 기능핵','copular_complement':'계사 내부 명사 서술','shared_overt_predicate':'실제 공유 술어의 논항','first_scope':'첫의 의미적 수식 범위','quotation_scope':'병렬 인용의 외부 연결'}
TYPES += [('transfer-'+k,'klue-transfer',v,'KLUE에서 확정한 구성 기준을 실제 Penn 원본·사전·기존 의미역과 대조한 판정입니다. 적용과 보존 근거는 공통 기준 적용 문서에 기록합니다.',None) for k,v in TRANSFER_TYPES.items()]
GROUPS.append(('detached-function','분리 형식형태소와 대응 논항','문장부호 뒤의 일반 조사·격기능 지표를 대표 핵으로 두고 체언과의 case 및 외부 문법 기능을 구별합니다.'))
DETACHED_TYPES={'case_marker_head':'분리 조사의 외부 관계','case_content':'조사가 지배하는 체언','existing_case_content':'기존 기능핵 내부 case','shared_counterpart':'뒤 대응 항과 공유 술어'}
TYPES += [('detached-'+k,'detached-function',v,'사전·Penn 원본·기존 의미역과 대조한 분리 지표 및 대응 항 판정입니다.',None) for k,v in DETACHED_TYPES.items()]
GROUPS.append(('coordination-star','마지막 접속항 직접 연결','앞선 접속항을 마지막 접속항의 현재 핵에 직접 연결하며 쉼표는 바로 뒤 접속항을 따른다.'))
TYPES.append(('coordination-star','coordination-star','접속항의 직접 conj 연결','중간 접속항을 우회하여 마지막 핵에 직접 연결한다. 논항·수식과 문장부호는 보존한다.','302005.fid.utf8-s00004'))
GROUPS.append(('name-parenthetical','개체명과 괄호 설명','개체명 첫 성분과 선행 표현의 핵을 구별하여 이름·직함·약칭을 연결한다.'))
NAME_PAREN_TYPES={'entity_representative':'개체명의 첫 성분 대표','entity_internal':'개체명 내부 flat','entity_dependent':'개체명 전체의 의존소','parenthetical_content':'선행 표현의 괄호 설명','parenthetical_antecedent':'선행 표현의 외부 기능','parenthetical_punctuation':'괄호 부호','parenthetical_external':'설명 구성의 외부 연결'}
TYPES += [('nameparen-'+k,'name-parenthetical',v,'실제 이름·설명 범위와 원본 문맥을 대조한 판정이다.','310011.fid.utf8-s00002' if k in {'entity_internal','parenthetical_content'} else None) for k,v in NAME_PAREN_TYPES.items()]
TYPE_BY_ID = {t[0]: t for t in TYPES}


def classify(edit):
    b = edit['basis']; rule = b['rule']
    if rule == 'source_reviewed_name_parenthetical': return 'nameparen-'+b['kind']
    if rule == 'source_reviewed_coordination_star': return 'coordination-star'
    if rule == 'source_reviewed_detached_function': return 'detached-'+b['kind']
    if rule == 'source_reviewed_klue_policy_transfer': return 'transfer-'+b['kind']
    if rule == 'source_reviewed_separated_marker': return 'marker-'+b['kind']
    if rule == 'source_reviewed_head_and_deprel_repair': return 'reviewed-'+b['kind']
    if rule == 'enumeration_comma_following_conjunct': return 'comma-enumeration'
    if rule == 'auxiliary_internal_edge': return 'aux-internal'
    if rule == 'auxiliary_external_edge': return 'aux-external'
    if rule in {'quotation_predicate_under_marker', 'quotation_marker_to_external_governor'}:
        return {'verbal_finite':'quote-finite', 'copular_nominal':'quote-nominal-predicate', 'source_supported_predication':'quote-source-clause', 'nominal_complement':'quote-complement', 'nominal_name':'quote-name'}[b['predicate_kind']]
    if rule == 'quotation_marks_to_final_predicate': return 'paired-clause'
    if rule == 'terminal_punctuation_to_final_auxiliary': return 'terminal-auxiliary'
    if rule == 'punctuation_scope_source_review':
        return {'paired_internal_scope':'paired-scope', 'comma_closed_constituent':'comma-constituent', 'comma_clause_boundary':'comma-clause', 'internal_sentence_boundary':'terminal-scope', 'sentence_final_scope':'terminal-scope', 'year_abbreviation':'year-apostrophe'}[b['kind']]
    if rule == 'mismatched_pair_original_content_scope_repair': return 'paired-scope'
    if rule == 'content_head_bypasses_punctuation': return 'punctuation-bypass'
    if rule == 'joint_source_constituency_PB_dictionary_repair': return 'argument-governor'
    if rule == 'source_graph_error_constituency_repair':
        return 'graph-self' if edit['original_head'] == edit['token_id'] else 'graph-cycle'
    raise ValueError(('unclassified_final_HEAD_difference', rule))


def esc(value): return html.escape(str(value), quote=True)
def md(value): return str(value).replace('|', '\\|').replace('\n', ' ')
def ident(value): return re.sub(r'[^A-Za-z0-9_-]', '-', value)
def head_label(rows, i): return 'ROOT₀' if i == 0 else rows[i-1][1] + ' (' + str(i) + ')'


def evidence_for(edits, db):
    lexical = {}; witnesses = set(); reasons = set()
    def add_lemma(x):
        lemma=x.get('lemma')
        if lemma:
            z=lexical.setdefault(lemma,{'ids':set(),'statuses':set()})
            z['ids'].update(x.get('candidate_frame_ids',[]))
            if x.get('status'):z['statuses'].add(x['status'])
    def walk(v):
        if isinstance(v, dict):
            if isinstance(v.get('reason'),str):reasons.add(v['reason'])
            for k, z in v.items():
                if k in {'original_penn', 'harmonised'} and isinstance(z, dict):
                    label = z.get('domain', z.get('enclosing_domain', z.get('governing_domain', z.get('selecting_domain', z.get('argument_category', '')))))
                    span = z.get('span', z.get('enclosing_span', z.get('governing_span', z.get('selecting_span', z.get('argument_span', [])))))
                    if label: witnesses.add((k, label, tuple(span), z.get('quotation_branch', '')))
                walk(z)
        elif isinstance(v, list):
            for z in v: walk(z)
    for edit in edits:
        walk(edit['basis'])
        b = edit['basis']
        if b.get('reason'): reasons.add(b['reason'])
        if b.get('source_review', {}).get('reason') if isinstance(b.get('source_review'), dict) else False:
            reasons.add(b['source_review']['reason'])
        for item in edit.get('governor_dictionary_evidence', []):
            for x in item.get('lookups', []):
                add_lemma(x)
        for x in b.get('dictionary', []):
            add_lemma(x)
        for x in b.get('source_review', {}).get('dictionary_context', []) if isinstance(b.get('source_review'), dict) else []:
            add_lemma(x)
    result = []
    for lemma, value in sorted(lexical.items()):
        ids=value['ids'];frames = []
        for frame_id in sorted(ids)[:2]:
            row = db.execute('SELECT frame_id,pattern FROM frames WHERE frame_id=?', (frame_id,)).fetchone()
            if row: frames.append({'frame_id':row[0], 'pattern':row[1]})
        result.append({'lemma':lemma, 'statuses':sorted(value['statuses']), 'candidate_count':len(ids), 'example_frame_candidates':frames})
    return {'constituency':[{'source':a, 'domain':b, 'span':list(c), 'quotation_branch':d} for a,b,c,d in sorted(witnesses)], 'dictionary':result, 'recorded_reasons':sorted(reasons)}


def graph_svg(rows, edits, column, title, diagram_id):
    focus = sorted({e['token_id'] for e in edits})
    endpoints = set(focus) | {int(rows[i-1][k]) for i in focus for k in (6,10)}
    low, high = min(endpoints), max(endpoints)
    ids = sorted(endpoints)
    width = max(420, 130 + max(0,len(ids)-1)*120)
    margin = (width-max(0,len(ids)-1)*120)/2
    xs = {i:margin+j*120 for j,i in enumerate(ids)}
    arcs = []; labels = []; baseline = 128 + len(focus)*22; height = baseline+95
    color = '#59677b' if column == 6 else '#08756e'
    marker = 'arrow-' + diagram_id
    for rank,i in enumerate(focus):
        g = int(rows[i-1][column]); x = xs[i]; gx = xs[g]; rise = 42 + rank*21
        if g == i:
            d = f'M {x-9} {baseline} C {x-83} {baseline-125} {x+83} {baseline-125} {x+9} {baseline-3}'
            tx, ty = x, baseline-98
        else:
            start = gx + (8 if x>gx else -8)
            d = f'M {start} {baseline} Q {(gx+x)/2} {baseline-2*rise} {x} {baseline-4}'
            tx, ty = (gx+x)/2, baseline-rise-6
        arcs.append(f'<path class="edge" data-head="{g}" data-dependent="{i}" d="{d}" stroke="{color}" marker-end="url(#{marker})"/><text class="edge-label" x="{tx}" y="{ty}" fill="{color}">{g} → {i}</text>')
    for pos,i in enumerate(ids):
        word = 'ROOT' if i == 0 else rows[i-1][1]
        pieces = [word[k:k+8] for k in range(0,len(word),8)] or ['']
        tspans = ''.join(f'<tspan x="{xs[i]}" dy="{0 if n==0 else 18}">{esc(z)}</tspan>' for n,z in enumerate(pieces))
        labels.append(f'<text class="token" x="{xs[i]}" y="{baseline+26}">{tspans}</text><text class="token-id" x="{xs[i]}" y="{baseline+30+18*len(pieces)}">{i}</text>')
        if pos and ids[pos-1]+1 != i:
            labels.append(f'<text class="gap" x="{(xs[ids[pos-1]]+xs[i])/2}" y="{baseline+25}">⋯</text>')
    return f'<svg xmlns="http://www.w3.org/2000/svg" role="img" aria-labelledby="title-{diagram_id}" viewBox="0 0 {width} {height}" width="{width}" height="{height}"><title id="title-{diagram_id}">{esc(title)}</title><style>.edge{{fill:none;stroke-width:2.4}}.edge-label{{font:600 14px sans-serif;text-anchor:middle;paint-order:stroke;stroke:#fff;stroke-width:4px}}.token{{font:600 17px sans-serif;text-anchor:middle;fill:#1e293b}}.token-id,.gap{{font:13px sans-serif;text-anchor:middle;fill:#64748b}}</style><defs><marker id="{marker}" markerWidth="7" markerHeight="7" refX="6.5" refY="3.5" orient="auto"><path d="M0 0 L7 3.5 L0 7Z" fill="{color}"/></marker></defs>'+''.join(arcs+labels)+'</svg>'


def paired_marks(rows):
    pairs={**QUOTATION_PAIRS,'(':')','[':']','{':'}','-LRB-':'-RRB-'}
    ignored=nonquoting_apostrophes(rows);stack=[];result=[]
    for r in rows:
        i=int(r[0]);f=r[1]
        if i in ignored:continue
        if stack and f==stack[-1][1]:
            left,_=stack.pop();result.append([left,i])
        elif f in pairs:stack.append((i,pairs[f]))
    return result


def dictionary_status(values):
    labels={'entry_with_frames':'항목·문형 있음','entry_without_frames':'항목 있음·문형 없음','predicate_absent':'술어 항목 없음','grammatical_predicate_or_unrecovered_stem':'기능형태 또는 원형 미복원'}
    return ', '.join(labels.get(x,x) for x in values)


def case_for(seed, subtype, sentences, by_sentence, db, suffix=''):
    sid = seed['sent_id']; h, rows = sentences[sid]; b = seed['basis']; group = TYPE_BY_ID[subtype][1]
    edits = by_sentence[sid]
    if group == 'auxiliary':
        target = tuple(b['members'])
        chosen = [e for e in edits if e['basis']['rule'].startswith('auxiliary_') and tuple(e['basis']['members']) == target]
    elif group == 'quotative':
        chosen = [e for e in edits if e['basis'].get('pair') == b.get('pair') and classify(e) == subtype]
    elif group == 'paired':
        pair = b.get('pair') or next((p for p in paired_marks(rows) if seed['token_id'] in p),None)
        if pair: chosen = [e for e in edits if e['token_id'] in pair and classify(e) == subtype]
        else: chosen = [seed]
    elif group == 'detached-marker': chosen = [e for e in edits if classify(e)==subtype]
    elif subtype == 'year-apostrophe': chosen = [e for e in edits if classify(e) == subtype]
    else: chosen = [seed]
    chosen = sorted(chosen, key=lambda e:e['token_id'])
    assert chosen and all(int(rows[e['token_id']-1][6]) != int(rows[e['token_id']-1][10]) for e in chosen)
    original_cycle=[]
    if group=='graph':
        trail=[];positions={};j=seed['token_id']
        while j and j not in positions:
            positions[j]=len(trail);trail.append(j);j=int(rows[j-1][6])
        if j: original_cycle=list(reversed(trail[positions[j]:]+[j]))
    case_id = ident(subtype+'-'+sid+suffix)
    return {'id':case_id, 'subtype':subtype, 'source_sent_id':sid, 'sent_id':h['sent_id'], 'source_file':h['source_file'], 'split':h['split'], 'text':h['text'],
            'changes':[{'token_id':e['token_id'], 'form':e['form'], 'original_head':e['original_head'], 'original_governor':head_label(rows,e['original_head']), 'revised_head':e['revised_head'], 'revised_governor':head_label(rows,e['revised_head']), 'subtype':classify(e)} for e in chosen],
            'evidence':evidence_for(chosen, db), 'original_cycle':[{'id':i,'form':rows[i-1][1]} for i in original_cycle], '_rows':rows, '_edits':chosen}


def render_case(case, out):
    base = 'assets/changes/'+case['id']
    for col,name in [(6,'original'),(10,'revised')]:
        svg = graph_svg(case['_rows'],case['_edits'],col,('원래 HEAD' if col==6 else '수정 HEAD')+' · '+case['source_sent_id'],case['id']+'-'+name)
        (out/(base+'-'+name+'.svg')).write_text(svg)
    case['original_diagram'] = base+'-original.svg'; case['revised_diagram'] = base+'-revised.svg'
    header = f'<p class="sentence">{esc(case["text"])}</p><p class="meta"><code>{case["source_sent_id"]}</code> · {esc(case["sent_id"])} · {esc(case["split"])}</p>'
    if case['original_cycle']:
        header+='<p class="note">원래 순환 · 핵 → 의존소: <strong>'+' → '.join(esc(x['form'])+'₍'+str(x['id'])+'₎' for x in case['original_cycle'])+'</strong></p>'
    table_rows = ''.join('<tr><th>'+esc(x['form'])+f' <small>({x["token_id"]})</small></th><td>'+esc(x['original_governor'])+'</td><td>'+esc(x['revised_governor'])+'</td></tr>' for x in case['changes'])
    body = f'<article class="example" id="{case["id"]}">{header}<div class="table-scroll"><table><thead><tr><th>HEAD가 바뀐 토큰</th><th>원래 HEAD · 7열</th><th>수정 HEAD · 11열</th></tr></thead><tbody>{table_rows}</tbody></table></div>'
    body += '<div class="diagram-pair">'+''.join(f'<figure><figcaption>{label}</figcaption><div class="diagram"><img src="{base}-{name}.svg" alt="{esc(label+" · "+case["source_sent_id"])}" loading="lazy"/></div></figure>' for name,label in [('original','원래 HEAD'),('revised','수정 HEAD')])+'</div>'
    e = case['evidence']; body += '<details><summary>원본 구구조·사전 근거</summary>'
    for w in e['constituency']:
        label = 'Penn 원본' if w['source']=='original_penn' else '통합 구구조'
        body += '<p>'+label+' · <code>'+esc(w['domain'])+'</code> · 토큰 '+esc(w['span'])+(' · 인용 분지 <code>'+esc(w['quotation_branch'])+'</code>' if w['quotation_branch'] else '')+'</p>'
    for d in e['dictionary']:
        body += '<p><strong>'+esc(d['lemma'])+'</strong> · '+esc(dictionary_status(d['statuses']))+' · 가능한 문형 '+str(d['candidate_count'])+'개</p>'
        for f in d['example_frame_candidates']:
            body += '<p class="meta"><code>'+esc(f['frame_id'])+'</code> · '+esc(f['pattern'])+'</p>'
    for reason in e['recorded_reasons']: body += '<p>'+esc(reason)+'</p>'
    body += '</details></article>'
    lines = ['**원문** '+md(case['text']), '', '`'+case['source_sent_id']+'` · '+case['sent_id']+' · '+case['split'], '', '| HEAD가 바뀐 토큰 | 원래 HEAD · 7열 | 수정 HEAD · 11열 |', '| --- | --- | --- |']
    for x in case['changes']: lines.append('| '+md(x['form'])+f' ({x["token_id"]}) | '+md(x['original_governor'])+' | '+md(x['revised_governor'])+' |')
    if case['original_cycle']:
        lines += ['', '원래 순환 · 핵 → 의존소 **'+' → '.join(x['form']+' ('+str(x['id'])+')' for x in case['original_cycle'])+'**']
    lines += ['', '**원래 HEAD**', '', f'![원래 HEAD · {case["source_sent_id"]}]({base}-original.svg)', '', '**수정 HEAD**', '', f'![수정 HEAD · {case["source_sent_id"]}]({base}-revised.svg)', '', '<details>', '<summary>원본 구구조·사전 근거</summary>', '']
    for w in e['constituency']: lines.append('- '+('Penn 원본' if w['source']=='original_penn' else '통합 구구조')+' `'+w['domain']+'` · 토큰 '+str(w['span'])+(' · 인용 분지 `'+w['quotation_branch']+'`' if w['quotation_branch'] else ''))
    for d in e['dictionary']:
        lines += ['', '**'+d['lemma']+'** · '+dictionary_status(d['statuses'])+' · 가능한 문형 '+str(d['candidate_count'])+'개']
        for f in d['example_frame_candidates']: lines.append('- `'+f['frame_id']+'` · '+md(f['pattern']))
    for reason in e['recorded_reasons']: lines += ['', md(reason)]
    lines += ['', '</details>', '']
    return body, '\n'.join(lines)


def page(out, name, title, content):
    (out/name).write_text(html_document_links('''<!doctype html>
<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>'''+esc(title)+'''</title><link rel="stylesheet" href="style.css"></head><body><header><nav class="shell"><a class="brand" href="index.html">Penn Korean HEAD 변경</a><div><a href="index.html">개요</a><a href="changes.html">유형별 설명과 예문</a><a href="guideline-comparison.html">UD 지침과의 비교</a><a href="deprel-assessment.html">관계표지 검토</a><a href="deprel-reassessment.html">재판정과 남은 항목</a><a href="auxiliary-rejudgment.html">보조용언 재판정</a><a href="auxiliary-policy-proposals.html">보조용언 표기 제안</a><a href="new-ud-guidelines.html">새로운 UD 가이드라인</a><a href="HEAD_CHANGES.md">GitHub 문서</a><a href="INPUTS.md">자료와 재현</a></div></nav></header><main class="shell">'''+content+'''</main><footer class="shell">화살표는 핵 → 의존소입니다. 정수는 원래 토큰 번호이며 ROOT₀는 문장 루트입니다.</footer></body></html>'''))


def main(result, out):
    validation = json.loads((result/'validation.json').read_text()); assert validation['passed']
    sentences = {h['source_sent_id']:(h,r) for p in (result/'data').glob('*.conllu') for h,r in blocks(p)}
    edits = list(map(json.loads,(result/'head-changes.jsonl').open()))
    actual = {(sid,int(r[0])):(int(r[6]),int(r[10])) for sid,(h,rows) in sentences.items() for r in rows if r[6] != r[10]}
    recorded = {(e['sent_id'],e['token_id']):(e['original_head'],e['revised_head']) for e in edits}
    assert len(recorded)==len(edits) and actual==recorded, 'final_HEAD_difference_log_mismatch'
    assert len(actual)==validation['counts']['changed_heads']
    changed_sentence_count=len({sid for sid,i in actual})
    by_type = collections.defaultdict(list); by_sentence = collections.defaultdict(list)
    for e in edits:
        by_type[classify(e)].append(e); by_sentence[e['sent_id']].append(e)
    assert set(by_type)<=set(TYPE_BY_ID)
    asset = out/'assets/changes'; asset.mkdir(parents=True,exist_ok=True)
    for p in asset.glob('*.svg'): p.unlink()
    db = sqlite3.connect('file:'+str(result/'sejong-valency-with-penn-dependency-examples.sqlite')+'?mode=ro',uri=True)
    cases = []; subtype_reports = []
    for tid,gid,label,description,preferred in TYPES:
        pool = sorted(by_type[tid],key=lambda e:(len(sentences[e['sent_id']][1]),e['sent_id'],e['token_id']))
        if not pool: continue
        seed = next((e for e in pool if e['sent_id']==preferred),pool[0])
        selected = [case_for(seed,tid,sentences,by_sentence,db)]
        if tid=='quote-name':
            for extra in ['310004.fid.utf8-s00042','309008.fid.utf8-s00053']:
                x = next(e for e in pool if e['sent_id']==extra)
                selected.append(case_for(x,tid,sentences,by_sentence,db))
        if tid=='paired-scope':
            extra=next(e for e in pool if e['sent_id']=='307005.fid.utf8-s00039')
            selected.append(case_for(extra,tid,sentences,by_sentence,db))
        if tid=='argument-governor':
            selected = [case_for(e,tid,sentences,by_sentence,db) for e in pool]
        subtype_reports.append({'id':tid,'group':gid,'label':label,'description':description,'changed_tokens':len(pool),'changed_sentences':len({e['sent_id'] for e in pool}),'example_ids':[x['id'] for x in selected]})
        cases.extend(selected)
    db.close()
    assert len({x['id'] for x in cases})==len(cases)
    reports = out/'reports'; reports.mkdir(exist_ok=True)
    groups = []
    for gid,label,description in GROUPS:
        members = [x for x in subtype_reports if x['group']==gid]
        entries = [e for x in members for e in by_type[x['id']]]
        groups.append({'id':gid,'label':label,'description':description,'changed_tokens':len(entries),'changed_sentences':len({e['sent_id'] for e in entries}),'subtypes':members})
    assert sum(g['changed_tokens'] for g in groups)==len(actual)
    splits = collections.defaultdict(lambda:collections.Counter())
    for sid,(h,rows) in sentences.items():
        k=h['split'] if h['dataset_group']=='harmonised' else 'additional'
        splits[k].update(sentences=1,tokens=len(rows),changed_tokens=len(by_sentence.get(sid,[])))
    report = {'counting_unit':'A token whose original HEAD (column 7) differs from its final revised HEAD (column 11); one final linguistic subtype per changed token.', 'files':validation['counts']['files'],'sentences':len(sentences),'tokens':sum(len(r) for h,r in sentences.values()),'changed_tokens':len(actual),'changed_sentences':changed_sentence_count,'groups':groups,'by_split':dict(splits),'examples':len(cases),'preserved_fields':['original HEAD','UPOS','XPOS','DEPREL','DEPS'],'validation_passed':True}
    (reports/'head-change-summary.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    (reports/'validation.json').write_text(json.dumps(validation,ensure_ascii=False,indent=2)+'\n')
    rows_html=''; rows_md=['| 변경 유형 | 변경 토큰 | 변경 문장 |','| --- | ---: | ---: |']
    for g in groups:
        rows_html+=f'<tr><th><a href="changes.html#{g["id"]}">{esc(g["label"])}</a></th><td>{g["changed_tokens"]:,}</td><td>{g["changed_sentences"]:,}</td></tr>'
        rows_md.append(f'| [{g["label"]}](HEAD_CHANGES.md#{g["id"]}) | {g["changed_tokens"]:,} | {g["changed_sentences"]:,} |')
    rows_html+=f'<tr class="total"><th>고유 변경 토큰 합계</th><td>{len(actual):,}</td><td>{changed_sentence_count:,}</td></tr>'
    rows_md.append(f'| **고유 변경 토큰 합계** | **{len(actual):,}** | **{changed_sentence_count:,}** |')
    overview_table='<div class="table-scroll"><table><thead><tr><th>변경 유형</th><th>변경 토큰</th><th>변경 문장</th></tr></thead><tbody>'+rows_html+'</tbody></table></div>'
    lead=f'<div class="hero"><p class="eyebrow">PENN KOREAN · ORIGINAL AND REVISED HEAD</p><h1>무엇이 달라졌는가</h1><p>최종 11열 자료에서 원래 HEAD와 수정 HEAD가 다른 토큰을 직접 대조한 유형별 설명입니다.</p></div><div class="metrics"><div><strong>{len(sentences):,}</strong><span>전체 문장</span></div><div><strong>{report["tokens"]:,}</strong><span>전체 토큰</span></div><div><strong>{len(actual):,}</strong><span>HEAD가 바뀐 토큰</span></div><div><strong>{changed_sentence_count:,}</strong><span>변경이 있는 문장</span></div></div>'
    counting='<p>원래 HEAD는 7열, 수정 HEAD는 11열입니다. 한 토큰은 최종 변경 근거에 따라 한 유형에만 들어갑니다. 문장 수는 유형 간에 겹칠 수 있습니다. 규칙 적용 횟수나 검사한 구성 수를 변경 토큰 수와 합산하지 않습니다.</p>'
    intro='<p>원본 Penn 구구조·통합 구구조·세종사전 문형과 기존 PropBank를 대조해 HEAD를 정했습니다. 원래 HEAD·DEPREL과 형태·품사·DEPS는 보존하며, 최상위 패치에서 수정 HEAD·DEPREL을 함께 제공합니다.</p>'
    proposal_section = '<section><h2>보조용언 관계표지 논의안</h2><p>표기 원칙으로 남은 2,774건에 대해 현재 HEAD를 유지한 구성별 제안을 정리했습니다. ccomp를 기능핵의 서술 보충부까지 확장하는 방안이며 아직 자료에는 적용하지 않았습니다.</p><p><a href="auxiliary-policy-proposals.html">유형별 제안과 논의 항목</a> · <a href="AUXILIARY_POLICY_PROPOSALS.md">GitHub 문서</a></p></section>' if (out/'reports/auxiliary-policy-proposals.json').exists() else ''
    if (out/'reports/auxiliary-policy-adoption.json').exists():
        proposal_section='<section><h2>보조용언 ccomp 확장과 적용</h2><p>사용자가 채택한 기능핵 서술 보충부 기준을 2,774건에 적용했습니다. 모든 HEAD와 원래 11열을 보존했습니다. 인용 내부 관계는 새로운 UD 가이드라인에서 별도로 확인할 수 있습니다.</p><p><a href="auxiliary-policy-proposals.html">적용 기준과 구성별 근거</a> · <a href="AUXILIARY_POLICY_PROPOSALS.md">GitHub 문서</a></p></section>'
    quote_section = '<section><h2>인용 내부 관계표지의 재판정</h2><p>세종사전·표준국어대사전·Penn 원본을 대조해 1,374건을 ccomp 1,315, xcomp 6, nmod 53으로 판정했습니다. 모든 HEAD를 유지했고 명사 이차 서술·인용 발화 단편·이름 수식을 구별했습니다.</p><p><a href="new-ud-guidelines.html">판정 기준과 실제 예문</a> · <a href="reports/quotation-rejudgment.json">집계와 근거</a></p></section>' if (out/'reports/quotation-rejudgment.json').exists() else ''
    residual_section = ''
    if (out/'reports/residual-rejudgment.json').exists():
        rr=json.loads((out/'reports/residual-rejudgment.json').read_text())
        residual_section='<section><h2>남은 DEPREL 재판정</h2><p>남은 3,773건을 두 사전·Penn 원본·수정 PropBank와 대조해 '+f'{rr["supported"]:,}'+'건에 표지를 부착했습니다. 현재 HEAD는 모두 보존했고 '+str(rr['remaining'])+'건은 원본 범위와 함께 미부착 사유를 기록했습니다.</p><p><a href="RESIDUAL_DEPREL_REJUDGMENT.md">재판정 문서</a> · <a href="new-ud-guidelines.html">판정 기준과 남은 항목</a></p></section>'
    new_guide_section = '<section><h2>새로운 UD 가이드라인</h2><p>앞으로 새로 정의하거나 기존 한국어 UD 지침에서 구분하지 못해 제시하는 내용을 모으는 문서입니다. 채택한 HEAD 기준, 현재 DEPREL 판정, 미적용 제안과 미정 항목을 구별합니다.</p><p><a href="new-ud-guidelines.html">가이드라인과 현재 미부착 항목</a> · <a href="NEW_UD_GUIDELINES.md">GitHub 문서</a></p></section>' if (out/'reports/new-ud-guidelines.json').exists() else ''
    if (out/'reports/open-head-rejudgment.json').exists():
        residual_section='<section><h2>HEAD·DEPREL 최종 판정</h2><p>마지막 113건 모두에 관계표지를 부착하여 현재 미부착은 0건입니다. 대상 HEAD 99건과 필요한 동반 HEAD 30건을 수정했습니다. 원래 10열·형태·품사·기존 의미역은 보존했습니다.</p><p><a href="OPEN_HEAD_DEPREL_REJUDGMENT.md">유형별 판정과 실제 근거</a> · <a href="new-ud-guidelines.html">새로운 UD 가이드라인</a></p></section>'
    transfer_section='<section><h2>공통 구성 기준의 Penn 적용</h2><p>앞 제목·분리 계사·실제 공유 술어·첫의 의미 범위를 대조해 71문장186행을 수정했습니다. 원래 열과 원본 보존 건은 유지합니다.</p><p><a href="klue-policy-transfer.html">기준·실제 예문·보존 이유</a> · <a href="KLUE_POLICY_TRANSFER.md">GitHub 문서</a></p></section>' if (out/'reports/klue-policy-transfer.json').exists() else ''
    detached_section='<section><h2>분리 형식형태소와 orphan 재점검</h2><p>문장부호 뒤 후보2,197개를 확인하고 일반 분리 지표761건과 기존 기능핵 내부34건을 정리했습니다. orphan은3행 중2행을 해소하고 원본 보존1행을 유지합니다.</p><p><a href="detached-function-review.html">기준과 실제 예문</a> · <a href="DETACHED_FUNCTION_REVIEW.md">GitHub 문서</a></p></section>' if (out/'reports/detached-function-review.json').exists() else ''
    from release_patch_docs import html_section, markdown_section
    patch_section = html_section() if (out/'00-penn-korean-dependencies.patch.json.gz').exists() else ''
    page(out,'index.html','Penn Korean HEAD 변경',lead+patch_section+intro+counting+overview_table+('<section><h2>개체명과 괄호 설명</h2><p>개체명 내부의 첫 성분 flat과 선행 명칭에 붙는 괄호 약칭을 정리했습니다. <a href="name-parentheticals.html">기준·실제 예문·검증</a> · <a href="NAME_PARENTHESES.md">GitHub 문서</a></p></section>' if (out/'reports/name-parenthetical-review.json').exists() else '')+('<section><h2>마지막 접속항 직접 연결</h2><p>556문장 HEAD842개를 수정했습니다. 앞선 접속항은 마지막 핵의 직접 conj이며 열거 쉼표는 바로 뒤 접속항을 따릅니다. <a href="coordination-stars.html">기준·실제 예문·검증</a> · <a href="COORDINATION_STARS.md">GitHub 문서</a></p></section>' if (out/'reports/coordination-star-review.json').exists() else '')+detached_section+proposal_section+quote_section+residual_section+new_guide_section+transfer_section+('<section><h2>분리 표지의 중개 구조</h2><p>보고 → 로 → 이단자: 같은 구성 40건을 수정하고 일반 격조사 26건은 보존했습니다. <a href="SEPARATED_MARKER_REVISION.md">기준과 실제 예문</a> · <a href="reports/separated-marker-revision.json">집계와 검증</a></p></section>' if (out/'reports/separated-marker-revision.json').exists() else '')+'<section><h2>공개 UD 지침과 현재 HEAD 기준</h2><p>보조용언·대등접속·인용 표지의 핵 방향 차이와 열거 쉼표의 UD 기준 일치를 실제 Penn 예문과 논거로 설명합니다. 지침의 기본 정의와의 차이, 수록 예문과의 차이, 일치하는 기준을 구별합니다.</p><p><a href="guideline-comparison.html">공개 UD 지침과의 비교 웹 문서</a> · <a href="GUIDELINE_COMPARISON.md">비교 GitHub 문서</a></p></section><section><h2>펜 한국어 관계표지 부착</h2><p>확정 HEAD를 유지하면서 세종사전·수정 PropBank·원본 및 통합 구구조로 관계표지를 검토했습니다. 부착 가능한 제안과 문맥 검토, 표기 원칙이 필요한 간선을 구별합니다.</p><p><a href="deprel-assessment.html">관계표지 분류와 실제 예문</a> · <a href="DEPREL_ASSESSMENT.md">GitHub 문서</a> · <a href="deprel-reassessment.html">초기 재판정 결과</a> · <a href="auxiliary-rejudgment.html">보조용언 최신 재판정</a></p></section><p class="button-row"><a class="button" href="changes.html">유형별 설명과 실제 예문</a><a href="HEAD_CHANGES.md">GitHub Markdown 문서</a></p><section><h2>자료의 범위</h2><p>112개 원래 파일을 유지합니다. 통합 Penn에 대응하는 4,990문장과 추가 보존 20문장을 구분하며, 분할은 문장 헤더에 기록합니다.</p><h2>검증</h2><p>모든 변경 토큰을 실제 7열·11열과 대조하고, 원본 주석 보존·단일 루트·순환 부재·문장부호 범위를 확인했습니다.</p><p><a href="reports/head-change-summary.json">유형별 집계 JSON</a> · <a href="reports/validation.json">전체 검증 JSON</a> · <a href="INPUTS.md">입력·출력 형식과 재현</a></p></section>')
    html_doc='<div class="hero"><h1>HEAD 변경 유형과 실제 예문</h1><p>표와 그림은 최종 자료에서 실제 HEAD가 바뀐 토큰을 보여줍니다.</p></div>'+counting+overview_table
    html_doc+='<p class="reading">화살표는 <strong>핵 → 의존소</strong>입니다. 그림은 변경 간선과 필요한 토큰을 발췌합니다. ⋯은 생략한 토큰 구간이며 정수 번호는 원본 그대로입니다. 사전 문형은 가능한 후보로 제시하며 특정 어의의 확정과 구별합니다.</p>'
    md_doc=['# Penn Korean HEAD 변경 유형과 실제 예문','',f'원래 HEAD와 최종 수정 HEAD가 다른 **{len(actual):,}개 토큰**을 **{len(groups)}개 유형·{len(TYPES)}개 세부 유형**으로 구분합니다.','', '7열과 11열이 다른 토큰만 세고, 각 토큰은 최종 근거에 따라 한 번만 분류합니다. 문장 수는 유형 간에 겹칠 수 있습니다.','',*rows_md,'','화살표는 **핵 → 의존소**입니다. 그림은 변경 간선과 필요한 토큰을 발췌하며, 정수는 원본 토큰 번호입니다. 사전 문형 후보와 특정 어의의 확정은 구별합니다.','']
    case_by_id={x['id']:x for x in cases}
    for n,g in enumerate(groups,1):
        html_doc+=f'<section class="change-group" id="{g["id"]}"><p class="eyebrow">유형 {n:02d} · {g["changed_tokens"]:,}개 변경 토큰</p><h2>{esc(g["label"])}</h2><p>{esc(g["description"])}</p>'
        md_doc += [f'<a id="{g["id"]}"></a>', '',f'## {n}. {g["label"]}', '',g['description'],'',f'**변경 토큰 {g["changed_tokens"]:,}개 · 변경 문장 {g["changed_sentences"]:,}개**','']
        for t in g['subtypes']:
            html_doc+=f'<div class="subtype" id="{t["id"]}"><h3>{esc(t["label"])}</h3><p class="count">변경 토큰 {t["changed_tokens"]:,}개 · 변경 문장 {t["changed_sentences"]:,}개</p><p>{esc(t["description"])}</p>'
            md_doc += [f'### {t["label"]}','',f'변경 토큰 **{t["changed_tokens"]:,}개** · 변경 문장 {t["changed_sentences"]:,}개','',t['description'],'']
            for cid in t['example_ids']:
                hpart,mpart=render_case(case_by_id[cid],out);html_doc+=hpart;md_doc.append(mpart)
            html_doc+='</div>'
        html_doc+='</section>'
    html_doc+='<section><h2>집계와 근거 파일</h2><p><a href="reports/head-change-summary.json">전체 유형별 집계</a> · <a href="reports/head-change-examples.json">표와 그림에 사용한 실제 변경</a> · <a href="reports/validation.json">검증 결과</a></p></section>'
    page(out,'changes.html','HEAD 변경 유형과 실제 예문',html_doc)
    (out/'HEAD_CHANGES.md').write_text(markdown_document_links('\n'.join(md_doc).rstrip()+'\n'))
    clean_cases=[{k:v for k,v in c.items() if not k.startswith('_')} for c in cases]
    (reports/'head-change-examples.json').write_text(json.dumps(clean_cases,ensure_ascii=False,indent=2)+'\n')
    readme=['# Penn Korean HEAD 변경','',f'Penn Korean 의존구조 **{report["files"]}파일·{len(sentences):,}문장·{report["tokens"]:,}토큰**의 원래 HEAD와 최종 수정 HEAD를 비교합니다. 실제 HEAD 차이가 있는 **{len(actual):,}개 토큰**을 유형별로 설명합니다.','', '원본 Penn 구구조·통합 구구조·세종사전 문형 및 기존 PropBank를 판정 근거로 사용합니다. 원래 HEAD는 7열에 보존하고 수정 HEAD를 11열에 기록합니다. UPOS·XPOS·DEPREL·DEPS는 원래 값을 유지합니다.','', '## 변경 유형','',*rows_md,'','한 토큰은 최종 변경 근거에 따라 한 번만 셉니다. 문장은 여러 유형에 나타날 수 있으므로 유형별 문장 수를 합산하지 않습니다.','', '## 설명과 실제 예문','', '- [유형별 GitHub 문서](HEAD_CHANGES.md)', '- [유형별 웹 문서](changes.html)', '- [개요 웹 페이지](index.html)', '- [공개 UD 지침과의 비교 웹 문서](guideline-comparison.html)', '- [지침 비교 GitHub 문서](GUIDELINE_COMPARISON.md)', '- [관계표지 부착 분류 웹 문서](deprel-assessment.html)', '- [관계표지 GitHub 문서](DEPREL_ASSESSMENT.md)', '- [재판정과 남은 유형 웹 문서](deprel-reassessment.html)', '- [재판정 GitHub 문서](DEPREL_REASSESSMENT.md)', '- [보조용언 재판정 웹 문서](auxiliary-rejudgment.html)', '- [보조용언 재판정 GitHub 문서](AUXILIARY_REJUDGMENT.md)', '- [보조용언 판정 기준](AUXILIARY_GUIDELINES.md)', '- [입력·출력 형식과 재현](INPUTS.md)', '- [집계 JSON](reports/head-change-summary.json)', '- [검증 JSON](reports/validation.json)','', '모든 예문의 표는 실제 7열·11열에서 만들며, 그림의 화살표는 **핵 → 의존소**입니다. 원문과 문장 ID, 원래·수정 HEAD, 원본 구구조 범위 및 사전 문형 후보를 함께 제시합니다.','', '## 재현','', 'Python 3.10 이상과 표준 라이브러리를 사용합니다. 필요한 원자료와 환경 변수는 [INPUTS.md](INPUTS.md)를 따릅니다.','', '```sh','python3 scripts/revise_penn_dependency_heads.py \\','  --source "$PENN_UD" --harmonised "$PENN_HARMONISED" \\','  --propbank "$PENN_PROPBANK" --dictionary "$SEJONG_DICTIONARY" \\','  --output output/penn-dependency-heads','python3 scripts/audit_punctuation_heads.py --result output/penn-dependency-heads','python3 scripts/audit_quotative_markers.py --result output/penn-dependency-heads','python3 scripts/validate_penn_dependency_heads.py \\','  --source "$PENN_UD" --harmonised "$PENN_HARMONISED" \\','  --propbank "$PENN_PROPBANK" --dictionary "$SEJONG_DICTIONARY" \\','  --penn-trees "$PENN_ORIGINAL_TREES" --output output/penn-dependency-heads','python3 scripts/audit_guideline_heads.py \\','  --result output/penn-dependency-heads --guide "$K_UD_GUIDE_HTML"', 'python3 scripts/build_site.py --result output/penn-dependency-heads','```','', '## 자료와 공개 범위','', '원래 파일명과 문장 순서를 유지합니다. 통합 Penn의 4,990문장은 기존 train/dev/test에 대응하고, 원본 UD에만 있는 20문장은 additional로 보존합니다. 헤더의 split으로 분할을 확인합니다.','', 'Git에는 변환·검증 코드, 항목별 판정 근거, 집계와 대표 예문을 둡니다. 전체 코퍼스와 사전은 별도 입력 자료입니다. [Penn Korean Universal Dependency Treebank](https://catalog.ldc.upenn.edu/LDC2023T05) 및 다른 원자료의 이용 조건을 따릅니다.','', 'GitHub Pages는 main 브랜치의 /(root)를 게시 위치로 사용할 수 있습니다. 이 문서는 최종 HEAD 차이를 설명하며, 새로운 DEPREL 주석을 제공하는 문서가 아닙니다.','']
    if (out/'reports/deprel-assessment.json').exists():
        assessment=json.loads((out/'reports/deprel-assessment.json').read_text())['counts']
        where=readme.index('## 재현')
        readme[where:where]=['## 펜 한국어 관계표지 분류','',f'확정 HEAD를 유지한 {assessment["tokens"]:,}토큰 가운데 {assessment["supported"]:,}토큰은 근거 일치 제안, {assessment["context_review"]:,}토큰은 문맥·구조 검토, {assessment["policy_review"]:,}토큰은 표기 원칙 결정으로 분류합니다. 원래 11열을 보존하고 12열 DEPREL_PROPOSED에 제안 표지 또는 미확정 표시를 둡니다. [관계표지 분류](DEPREL_ASSESSMENT.md)와 [재현 절차](INPUTS.md#관계표지-분류)를 참고하세요. 공개 한국어 UD 지침은 변경하지 않습니다.','']
    if (out/'reports/deprel-reassessment.json').exists():
        audit=json.loads((out/'reports/deprel-reassessment.json').read_text())
        where=readme.index('## 재현')
        readme[where:where]=[f'초기 재판정 기록에서는 미확정 {audit["initial_unresolved"]:,}건 중 {audit["resolved"]:,}건을 반영하고 {audit["remaining"]:,}건을 남겼습니다. [유형별 건수와 대표 예문](DEPREL_REASSESSMENT.md)을 정리했으며 모든 HEAD와 이전 확정 판정은 보존했습니다.','']
    if (out/'reports/auxiliary-rejudgment.json').exists():
        where=readme.index('## 재현')
        statement='보조용언 후보 2,968건의 앞선 재판정에서 9건에 ccomp를 부착했고, 이후 채택한 확장 기준으로 2,774건에 추가 적용했습니다. 현재 이 집합의 부착은 2,783건이며 한 어절 내부 171건과 추가 판정 14건은 남아 있습니다. [사전 대조와 단계별 기록](AUXILIARY_REJUDGMENT.md)을 확인하세요.' if (out/'reports/auxiliary-policy-adoption.json').exists() else '보조용언 후보 2,968건의 최신 재판정에서 9건에 ccomp를 부착했습니다. 한 어절 내부 171건과 어절 사이 2,797건을 구별했습니다. [사전 대조·처리 결과·대표 예문](AUXILIARY_REJUDGMENT.md)을 확인하세요. 앞 단락의 23,765건 재판정 집계는 이 추가 판정 이전 단계의 기록입니다.'
        readme[where:where]=[statement,'']
    if (out/'reports/auxiliary-policy-proposals.json').exists():
        where=readme.index('## 재현')
        statement='표기 원칙으로 남았던 2,774건에 사용자가 채택한 ccomp 확장 기준을 적용했습니다. 현재 HEAD와 원래 11열은 보존했습니다. [구성별 적용 기준과 근거](AUXILIARY_POLICY_PROPOSALS.md) · [웹 문서](auxiliary-policy-proposals.html)' if (out/'reports/auxiliary-policy-adoption.json').exists() else '표기 원칙으로 남은 2,774건의 [유형별 관계표지 제안과 논의 항목](AUXILIARY_POLICY_PROPOSALS.md)을 정리했습니다. 현재 HEAD를 유지한 ccomp 확장안이며 미적용 상태입니다. [웹 문서](auxiliary-policy-proposals.html)에서도 볼 수 있습니다.'
        readme[where:where]=[statement,'']
    if (out/'reports/new-ud-guidelines.json').exists():
        where=readme.index('## 재현')
        readme[where:where]=['## 새로운 UD 가이드라인','', f'앞으로 새로 정의하거나 기존 「다시 쓰는 한국어 UD 주석 지침」에서 구분하지 못해 새로 제시하는 내용은 [새로운 UD 가이드라인](NEW_UD_GUIDELINES.md)에 누적합니다. [웹 문서](new-ud-guidelines.html)는 채택 기준과 미적용 제안, 현재 12열 미부착 {assessment["context_review"]+assessment["policy_review"]:,}건을 구별해 보여 줍니다.','']
    if (out/'reports/quotation-rejudgment.json').exists():
        where=readme.index('## 재현')
        readme[where:where]=['인용 내부 1,374건을 다시 판정해 ccomp 1,315, xcomp 6, nmod 53을 부착했습니다. 모든 HEAD를 유지하며 내용절·명사 이차 서술·인용 발화 단편·이름 수식을 구별했습니다. [현재 기준과 실제 예문](NEW_UD_GUIDELINES.md) · [판정 근거 집계](reports/quotation-rejudgment.json)','']
    if (out/'reports/enumeration-commas.json').exists():
        where=readme.index('## 재현')
        readme[where:where]=['열거 쉼표 1,889건을 확인해 1,886건을 뒤 접속항 핵으로 수정했고, 이미 맞는 3건과 비열거 353건은 보존했습니다. 마지막 접속항 대표 핵과 모든 내용어 HEAD·DEPREL은 유지합니다. 이번 수정 건수와 원래 HEAD 대비 최종 차이 13,893건은 구별합니다. [집계와 적용 검증](reports/enumeration-commas.json)','']
    if (out/'reports/residual-rejudgment.json').exists():
        rr=json.loads((out/'reports/residual-rejudgment.json').read_text());where=readme.index('## 재현')
        readme[where:where]=['남은 DEPREL 3,773건을 두 사전·Penn 원본·수정 PropBank와 대조해 '+f'{rr["supported"]:,}'+'건에 표지를 부착했습니다. 미부착 '+str(rr['remaining'])+'건은 현재 HEAD와 원본 범위의 대응 사유를 보존했습니다. [유형별 판정과 대표 예문](RESIDUAL_DEPREL_REJUDGMENT.md) · [집계와 검증](reports/residual-rejudgment.json)','']
        readme=[x.replace('현재 이 집합의 부착은 2,783건이며 한 어절 내부 171건과 추가 판정 14건은 남아 있습니다.', '후속 사전·원본 재판정으로 나머지 185건도 부착하여 현재 이 집합 2,968건의 미부착은 0입니다.') for x in readme]
    if (out/'reports/separated-marker-revision.json').exists():
        where=readme.index('## 재현');readme[where:where]=['## 분리 표지의 중개 구조','', '분리된 로·으로와 명칭 표지 66건을 재검토해 40건(80행)을 수정하고 일반 격조사 26건은 보존했습니다. [수정 기준과 실제 예문](SEPARATED_MARKER_REVISION.md) · [집계와 검증](reports/separated-marker-revision.json)','']
    if (out/'reports/open-head-rejudgment.json').exists():
        where=readme.index('## 재현')
        readme[where:where]=['## 마지막 미부착의 HEAD·DEPREL 판정','', '남은 113건 모두에 부착하여 현재 미부착은 **0건**입니다. 대상 HEAD 99건과 동반 HEAD 30건을 수정했고 동반 표지 판정까지 147건을 기록했습니다. 원래 10열·토큰·품사·기존 의미역은 보존했습니다. [전체 판정과 대표 예문](OPEN_HEAD_DEPREL_REJUDGMENT.md) · [집계와 검증](reports/open-head-rejudgment.json) · [새로운 UD 가이드라인](NEW_UD_GUIDELINES.md)','']
        readme=[x.replace('원래 11열을 보존하고 12열 DEPREL_PROPOSED에 제안 표지 또는 미확정 표시를 둡니다.', '원래 10열을 보존하고 현재 HEAD는 11열, 해당 관계표지는 12열 DEPREL_PROPOSED에 기록합니다.').replace('확정 HEAD를 유지한 ', '현재 HEAD에 대한 ').replace('미부착 113건은 현재 HEAD와 원본 범위의 대응 사유를 보존했습니다.', '앞선 단계에서 보류한 113건도 후속 HEAD 재판정으로 모두 처리했습니다.') for x in readme]
    if (out/'reports/klue-policy-transfer.json').exists():
        where=readme.index('## 재현');readme[where:where]=['## 공통 구성 기준의 Penn 적용','','KLUE에서 확정한 구성 기준을 사전·Penn 원본·수정 PropBank와 대조해 71문장186행에 적용했습니다. HEAD172셀·DEPREL72셀을 수정했고 미부착은0입니다. [기준과 실제 예문](KLUE_POLICY_TRANSFER.md) · [웹 문서](klue-policy-transfer.html) · [집계와 검증](reports/klue-policy-transfer.json)','']
    if (out/'reports/detached-function-review.json').exists():
        where=readme.index('## 재현');readme[where:where]=['## 분리 형식형태소와 orphan 재점검','','문장부호 뒤 일반 분리 지표는 외부 핵→조사→체언이며 내부 체언에 case를 부착합니다.761건의 방향과34건의 내부 표지를 수정하고 orphan2행을 해소했습니다. 원본 보존1행은 유지합니다. [기준·실제 예문](DETACHED_FUNCTION_REVIEW.md) · [웹 문서](detached-function-review.html)','']
    if (out/'00-penn-korean-dependencies.patch.json.gz').exists():
        readme[2:2] = [markdown_section()]
        readme = [x.replace('원래 HEAD는 7열에 보존하고 수정 HEAD를 11열에 기록합니다. ', '').replace('UPOS·XPOS·DEPREL·DEPS는 원래 값을 유지합니다.', '원래 HEAD·DEPREL과 형태·품사·DEPS는 보존하며, 수정 HEAD·DEPREL은 11·12열입니다.').replace('새로운 DEPREL 주석을 제공하는 문서가 아닙니다.', 'HEAD 차이의 설명이며, 현재 HEAD·DEPREL 수정본은 최상위 패치로 제공합니다.') for x in readme]
    (out/'README.md').write_text(markdown_document_links('\n'.join(readme)))
    if (out/'INPUTS.md').exists():
        inputs=out/'INPUTS.md'
        inputs.write_text(markdown_document_links(inputs.read_text()))
    from guideline_comparison import build as build_guideline_comparison
    comparison = build_guideline_comparison(result, out, sentences, sys.modules[__name__])
    if (out/'reports/deprel-assessment.json').exists():
        from build_deprel_assessment import build as build_deprel
        build_deprel(None,out)
    if (out/'reports/deprel-reassessment.json').exists():
        from build_deprel_reassessment import build as build_reassessment
        build_reassessment(None,out)
    if (out/'reports/auxiliary-rejudgment.json').exists():
        from build_auxiliary_rejudgment import build as build_auxiliary
        build_auxiliary(None,out)
    if (out/'reports/auxiliary-policy-proposals.json').exists():
        from propose_auxiliary_policy import render as build_auxiliary_proposals
        build_auxiliary_proposals(json.loads((out/'reports/auxiliary-policy-proposals.json').read_text()),out)
    if (out/'reports/new-ud-guidelines.json').exists():
        from build_new_ud_guidelines import render as build_new_guidelines
        build_new_guidelines(json.loads((out/'reports/new-ud-guidelines.json').read_text()),out)
    if (out/'reports/klue-policy-transfer.json').exists():
        from publish_klue_policy_transfer import render as build_transfer
        build_transfer(json.loads((out/'reports/klue-policy-transfer.json').read_text()),out)
    if (out/'reports/detached-function-review.json').exists():
        from publish_detached_function_review import render as build_detached
        build_detached(json.loads((out/'reports/detached-function-review.json').read_text()),out)
    if (out/'reports/coordination-star-review.json').exists():
        from publish_coordination_stars import render as build_stars
        build_stars(json.loads((out/'reports/coordination-star-review.json').read_text()),out)
    if (out/'reports/name-parenthetical-review.json').exists():
        from publish_name_parentheticals import render as build_names
        build_names(json.loads((out/'reports/name-parenthetical-review.json').read_text()),out)
    print(json.dumps({'changed_tokens':len(actual),'changed_sentences':changed_sentence_count,'groups':len(groups),'subtypes':len(TYPES),'example_sentences':len({c['source_sent_id'] for c in cases}),'examples':len(cases),'diagrams':len(cases)*2,'all_final_differences_accounted_for':True,'guideline_comparison':comparison},ensure_ascii=False,indent=2))


if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--result',type=Path,required=True)
    parser.add_argument('--out',type=Path,default=ROOT)
    args=parser.parse_args();main(args.result,args.out)
