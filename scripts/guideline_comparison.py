"""Render the read-only, evidence-linked comparison with the public UD guide."""
import json

GUIDE = 'https://jungyeul.github.io/k-ud-deprel/'

# These are explanations of the adopted conventions, not new corpus rules.
SECTIONS = [
    ('auxiliary', '보조용언 복합체의 대표 핵', '기본 정의와 방향이 다름', ['aux'], [
        '공개 지침의 aux는 문법 정보를 보태는 보조용언을 본용언에 종속시킵니다. 현재 자료는 원본 구구조에서 확인한 본용언–보조용언 복합체의 마지막 보조용언을 외부 대표 핵으로 삼습니다. 따라서 본용언이 마지막 보조용언에 종속되고, 복합체 바깥과의 연결도 그 대표 핵을 거칩니다.',
        '이 선택은 어휘적 선택의 핵과 복합체의 문법적 대표를 구별합니다. 본용언은 어떤 논항을 선택하는지 결정하고, 마지막 보조용언은 상·양태·시제 및 종결 형식을 포함하는 복합체를 외부에 대표합니다. 사전 문형과 원본의 논항 범위가 지지하는 본용언의 논항은 본용언에 둡니다. 모든 의존소를 보조용언으로 옮기는 규칙이 아닙니다.',
        '이는 어휘적 핵을 우선하는 공개 지침과 다른 주석 선택입니다. 한국어의 핵 후행 성질만으로 이 방향이 유일하게 옳다고 주장하지 않습니다. 보조용언 여부도 어순이나 어미만으로 판정하지 않고 기존 사전 조회와 원본 구구조의 복합체 판정을 따릅니다.'
    ], ['auxiliary']),
    ('coordination', '대등접속의 대표 핵', '기본 정의와 다르며 일부 수록 분석과 일치', ['conj', 'cc'], [
        '공개 지침의 conj 기본 정의는 첫 접속항을 대표 핵으로 삼습니다. 현재 자료는 명사·동사·형용사 등의 실제 대등접속에서 마지막 접속항을 대표 핵으로 삼습니다. 명사 접속에서는 전체 성분의 격·담화 표지가 마지막 접속항에 나타날 수 있고, 용언 접속에서는 앞 접속항의 연결형과 마지막 접속항의 종결형이 비대칭을 이룹니다. 마지막 접속항은 이 전체 구성을 외부에 연결하는 대표로 선택됩니다.',
        '대표 핵의 선택과 접속 내부의 모든 연결을 평탄화하는 것은 다릅니다. 현재 자료는 앞 접속항에서 마지막 접속항에 이르는 원본의 내부 경로를 보존합니다. 아래 명사 예문은 공보장관은 → 재무 → 법무장관의 경로를 가지며, 모든 접속항을 마지막 핵의 직속 의존소로 바꾸지 않습니다. 공유 논항과 각 접속항에만 속하는 논항도 원본·사전이 지지하는 범위로 구별합니다. 단일 HEAD 표현에서 공유 논항을 여러 접속항에 중복 연결하지 않으며, 기존 PropBank의 복수 역할 대응은 별도 근거로 남습니다.',
        '공개 지침에는 한지윤 외(2018)와 Han 외(2020)의 정직하다 → 다정하고라는 핵 후행 예문도 함께 수록되어 있습니다. 따라서 차이는 지침의 첫 접속항 기본 정의와의 차이이며, 그 페이지의 모든 한국어 분석에 대한 반대가 아닙니다. cc의 부착을 일괄 변경한 것으로도 해석하지 않습니다.'
    ], ['nominal-coordination', 'verbal-coordination']),
    ('quotation', '분리된 인용 표지의 연결 방향', '기능어 부착 원칙과 방향이 다름', ['mark'], [
        '공개 지침의 mark 정의에서는 종속절 술어가 기능 표지를 지배합니다. 현재 자료는 표면 토큰으로 분리된 인용 표지가 외부 지배소와 인용 내부 핵을 중개하도록 외부 핵 → 인용 표지 → 내부 핵으로 연결합니다. 표지가 인용 내용의 범위와 외부 선택 관계가 만나는 지점을 드러내도록 한 주석 선택입니다.',
        '북한당국은 예문에서는 설명했다 (14) → 고 (12) → 있다 (10)입니다. 인식하고 (9)는 보조용언 있다 (10)에 종속되고, 양쪽 인용부호 (5, 11)는 내부 핵 있다 (10)에 붙습니다. 표지의 외부 연결과 인용부호의 내부 범위를 구별합니다. 북한당국은과 같은 내부 논항을 보고 술어 설명했다로 이동시키지 않습니다.',
        'mark 페이지의 실제 예문은 분리된 어말어미를 보여 주며, 아래 Penn 인용문에 대한 정답 주석을 제공하지는 않습니다. 왼쪽 그림은 그 기능어 부착 원칙만 적용한 비교안입니다. 이 방향 차이를 드러내기 위해 보조용언 핵은 현재의 있다 (10)로 고정했습니다. aux 원칙까지 함께 바꾼 완전한 지침 변환 결과가 아닙니다.'
    ], ['clausal-quotation']),
    ('nominal-quotation', '명사적 내용·보어·이름으로의 적용', '명시 예문이 아닌 일반 원칙과의 비교', ['mark', 'case', 'cop', 'flat'], [
        '같은 중개 원칙을 명사 술어의 내용 인용, 명명·평가 보어, 이름·제목 수식에도 적용합니다. 밝혔다 → 이라고 → 계획, 규정하고 → 라고 → 음모, 이름을 → 라는 → 쿨리오가 그 예입니다. 이들은 외부에서 선택되는 내용 또는 이름의 표시라는 연결 기능을 공유하지만 내부 구성의 범주는 서로 다릅니다.',
        '원본의 명사 보어와 이름을 절로 바꾸거나 빈 계사를 넣지 않습니다. 원래 명사구의 내부 핵과 수식 범위도 유지합니다. 이라고·라는처럼 계사·어미·인용 기능이 한 표면 토큰에 결합된 경우에는 이를 다시 분절하지 않고 현재 토큰 단위에서 연결합니다. 반면 단순 화제 조사 9건은 인용 표지 사슬로 바꾸지 않고 보존했습니다.',
        '공개 지침의 mark·case·cop는 기능 요소를 내용 핵에 붙이는 원칙을 설명하지만, 이 복합 표지들 전체에 대한 관계표지를 확정하지는 않습니다. 따라서 여기의 왼쪽 그림은 그 일반 방향을 적용한 비교안이며, 지침이 해당 Penn 구문을 직접 분석한 결과가 아닙니다. 이름이라는 이유만으로 flat의 첫 요소 핵 원칙을 강제하지도 않습니다. flat은 내부 핵을 판별하기 어려운 표현에 대한 원칙이고, 현재 예문의 원본에는 명사 핵과 수식 관계가 있습니다.'
    ], ['nominal-content', 'nominal-complement', 'name-modifier']),
    ('comma', '열거 내부 쉼표의 범위', 'UD 구분 문장부호 원칙과 일치', ['punct'], [
        '열거 구분 쉼표는 뒤 접속항의 핵에 붙입니다. 법무장관 및 재무, 공보장관은 예문에서도 이제 공보장관은 (5) → 쉼표 (4)입니다. 원래 HEAD 재무 (3)는 7열에 보존합니다.',
        '마지막 접속항을 대표 핵으로 삼는 원칙은 별개로 유지합니다. 명사 접속항의 공보장관은 → 재무 → 법무장관 경로는 그대로이며 쉼표의 국소 연결만 수정했습니다.',
        'Penn의 쉼표 2,242건을 대조해 열거 1,889건을 확인했습니다. 1,886건을 수정하고 이미 맞는 3건과 비열거 353건은 보존했습니다. 부가절·동격·상술·인용의 쉼표를 다음 단어에 일괄 연결하지 않습니다.'
    ], ['enumeration-comma']),
]

CASE_NOTES = {
    'auxiliary': '복합체 내부와 외부 대표만 비교합니다. ‘유럽인사가’ 등 본용언의 논항은 원래 지배 범위에 남습니다. 현재 온점 (7)의 HEAD는 왔다 (6)입니다.',
    'nominal-coordination': '명사 대등접속입니다. 비교안은 첫 접속항을 대표로 삼고, 현재 자료는 마지막 접속항으로 이어지는 원본 경로를 보존합니다. 이 예문은 7열과 11열이 같아도 두 주석 원칙의 차이를 보여 줍니다.',
    'verbal-coordination': '용언 대등접속입니다. ‘극복하고’의 목적어 ‘약세를’은 해당 용언의 범위에 유지합니다. 그림은 접속항과 외부 루트만 발췌합니다.',
    'clausal-quotation': '일반 기능어 부착 방향을 비교합니다. 인용 내부의 있다를 핵으로 유지한 상태에서 표지 고의 연결만 달리합니다. 양쪽 인용부호의 실제 HEAD는 모두 있다 (10)입니다.',
    'nominal-content': '계획이라는 명사적 핵을 가진 내용 인용입니다. 현재 원본의 명사적 구성과 그 내부 수식은 유지하며 표지를 외부 연결점으로 삼습니다.',
    'nominal-complement': '명명·평가의 명사 보어입니다. 음모를 새 절이나 빈 계사를 가진 표현으로 바꾸지 않고 표지 라고를 통해 규정하고에 연결합니다.',
    'name-modifier': '이름 수식 구성입니다. ‘쿨리오’가 ‘라는’을 통해 명사 ‘이름을’을 수식합니다. 새 관계표지나 절 구조를 부여한 것이 아닙니다.',
    'enumeration-comma': '열거 쉼표의 현재 HEAD는 공보장관은 (5)이며 지침의 뒤 접속항 부착과 일치합니다. 원래 재무 (3)는 7열에 보존합니다. 접속항 사이의 기존 연결은 변경하지 않았습니다.',
}


def build(result, out, sentences, ui):
    path = out / 'reports/guideline-comparison.json'
    if not path.exists():
        raise FileNotFoundError('Run scripts/audit_guideline_heads.py with the published guide HTML before building the site.')
    report = json.loads(path.read_text())
    assert report['status'] == 'documented_head_convention_differences'
    c = report['counts']
    assert c['sentences'] == len(sentences)
    assert c['tokens'] == sum(len(rows) for _, rows in sentences.values())
    assert c['changed_heads'] == sum(r[6] != r[10] for _, rows in sentences.values() for r in rows)
    examples = {x['id']: x for x in report['examples']}
    assets = out / 'assets/comparison'
    assets.mkdir(parents=True, exist_ok=True)
    for p in assets.glob('*.svg'):
        p.unlink()
    title = '공개 UD 지침과 현재 HEAD 기준의 차이'
    intro = '같은 표면 토큰에서 공개 지침의 핵 선정 원칙과 현재 11열 자료의 HEAD를 비교합니다. 핵 방향의 차이, 특정 수록 예문과의 차이, 일치하는 범위를 구분합니다.'
    reading = '화살표는 핵 → 의존소입니다. 왼쪽 그림은 지침의 해당 원칙만 현재 Penn 예문에 적용한 비교이며, 공개 지침이 제공한 정답 자료나 원래 HEAD가 아닙니다. 열거 쉼표는 이 기준을 이미 채택하여 현재 자료와 일치합니다. 오른쪽은 실제 11열 HEAD입니다. 비교하지 않는 연결은 현재대로 두고 그림에는 필요한 간선만 발췌합니다. 새 HEAD·DEPREL은 이 작업에서 코퍼스에 쓰지 않습니다.'
    body = '<div class="hero"><p class="eyebrow">KOREAN UD GUIDE · HEAD CONVENTIONS</p><h1>'+title+'</h1><p>'+intro+'</p></div><p>비교 기준은 <a href="'+GUIDE+'">다시 쓰는 한국어 UD 주석 지침</a>의 공개 정의와 수록 예문입니다. 그 사이트에는 서로 다른 한국어 연구의 분석도 함께 실려 있으므로, 기본 정의와 개별 예문의 분석을 구별합니다.</p><p class="reading">'+reading+'</p>'
    lines = ['# '+title, '', intro, '', '[공개 지침]('+GUIDE+')의 기본 정의와 연구별 수록 예문을 구별합니다.', '', reading, '', '## 차이의 범위', '', '| 구성 | 비교 결과 |', '| --- | --- |']
    table = '<div class="table-scroll"><table><thead><tr><th>구성</th><th>비교 결과</th></tr></thead><tbody>'
    for sid, label, status, sources, paragraphs, case_ids in SECTIONS:
        table += '<tr><th><a href="#'+sid+'">'+label+'</a></th><td>'+status+'</td></tr>'
        lines.append('| ['+label+'](#'+sid+') | '+status+' |')
    body += table+'</tbody></table></div>'
    for sid, label, status, sources, paragraphs, case_ids in SECTIONS:
        urls = [(name, GUIDE+name+'.html') for name in sources]
        links = ' · '.join('<a href="'+url+'">'+name+' 지침</a>' for name, url in urls)
        body += '<section class="change-group" id="'+sid+'"><p class="eyebrow">'+status+'</p><h2>'+label+'</h2><p>'+links+'</p>'
        lines += ['', '<a id="'+sid+'"></a>', '', '## '+label, '', '**'+status+'**', '', ' · '.join('['+name+' 지침]('+url+')' for name, url in urls)]
        for paragraph in paragraphs:
            body += '<p>'+paragraph+'</p>'
            lines += ['', paragraph]
        for case_id in case_ids:
            case = examples[case_id]
            h, rows = sentences[case['source_sent_id']]
            assert case['text'] == h['text'] and case['sent_id'] == h['sent_id']
            display_rows = [r[:] for r in rows]
            for token in case['tokens']:
                i = token['id']
                assert (rows[i-1][1], int(rows[i-1][6]), int(rows[i-1][10])) == (token['form'], token['original_head'], token['revised_head'])
                display_rows[i-1][6] = str(token['guide_projection_head'])
            focus = [{'token_id': x['id']} for x in case['tokens']]
            prefix = 'assets/comparison/'+case_id
            guide_heading = 'UD 기준 HEAD · 현재 자료에 적용' if case_id == 'enumeration-comma' else '지침 비교안 · 자료에 없음'
            guide_caption = 'UD punct 원칙 · 현재 자료와 일치' if case_id == 'enumeration-comma' else '지침 원칙의 국소 적용 · 설명용 비교안'
            captions = [('guide', 6, guide_caption), ('current', 10, '현재 HEAD · 실제 11열')]
            for name, column, caption in captions:
                (out/(prefix+'-'+name+'.svg')).write_text(ui.graph_svg(display_rows, focus, column, caption+' · '+case['source_sent_id'], 'comparison-'+case_id+'-'+name))
            body += '<article class="example" id="example-'+case_id+'"><p class="sentence">'+ui.esc(case['text'])+'</p><p class="meta"><code>'+case['source_sent_id']+'</code> · '+case['sent_id']+' · '+case['split']+'</p><p>'+CASE_NOTES[case_id]+'</p>'
            body += '<div class="table-scroll"><table><thead><tr><th>토큰</th><th>원래 HEAD · 7열</th><th>'+guide_heading+'</th><th>현재 HEAD · 11열</th></tr></thead><tbody>'
            lines += ['', '### 예문', '', case['text'], '', '`'+case['source_sent_id']+'` · '+case['sent_id']+' · '+case['split'], '', CASE_NOTES[case_id], '', '| 토큰 | 원래 HEAD · 7열 | '+guide_heading+' | 현재 HEAD · 11열 |', '| --- | --- | --- | --- |']
            for token in case['tokens']:
                values = [token['form']+' ('+str(token['id'])+')'] + [ui.head_label(rows, token[k]) for k in ('original_head', 'guide_projection_head', 'revised_head')]
                body += '<tr>'+''.join('<td>'+ui.esc(v)+'</td>' for v in values)+'</tr>'
                lines += ['| '+' | '.join(ui.md(v) for v in values)+' |']
            body += '</tbody></table></div><div class="diagram-pair">'
            for name, _, caption in captions:
                body += '<figure><figcaption>'+caption+'</figcaption><div class="diagram"><img src="'+prefix+'-'+name+'.svg" alt="'+caption+' · '+case['source_sent_id']+'" loading="lazy"></div></figure>'
                lines += ['', '**'+caption+'**', '', '!['+caption+']('+prefix+'-'+name+'.svg)']
            body += '</div><details><summary>사전 조회·원본 구구조 근거</summary>'
            lines += ['', '<details>', '<summary>사전 조회·원본 구구조 근거</summary>', '']
            notes = []
            for witness in case['evidence']['constituency']:
                notes.append(('Penn 원본' if witness['source']=='original_penn' else '통합 구구조')+' · '+witness['domain']+' · 토큰 '+str(witness['span']))
            for witness in case['original_argument_scopes']:
                notes.append('Penn 원본 논항 · '+witness['domain']+' · 토큰 '+str(witness['span'])+' · 가능한 지배 술어 '+str(witness['licensed_predicates']))
            for d in case['evidence']['dictionary']:
                notes.append(d['lemma']+' · '+ui.dictionary_status(d['statuses'])+' · 가능한 문형 '+str(d['candidate_count'])+'개')
                for frame in d['example_frame_candidates']:
                    notes.append(frame['frame_id']+' · '+frame['pattern'])
            notes.append('사전 문형은 기존 조회의 후보이며, 여기서 특정 어의를 새로 확정하지 않습니다. 원본 구조·문맥에 대한 기존 판정은 유형별 실제 변경 문서에서 함께 확인할 수 있습니다.')
            for note in notes:
                body += '<p>'+ui.esc(note)+'</p>'
                lines += ['- '+ui.md(note)]
            body += '<p><a href="changes.html">실제 원래·수정 HEAD와 판정 근거</a></p></details></article>'
            lines += ['', '[실제 변경과 판정 근거](changes.html)', '', '</details>']
        body += '</section>'
    agreement = [
        '짝 인용부호를 내부 핵에 연결하는 원칙은 공개 punct 지침의 인용 예문과 일치합니다. 현재 기록된 절 인용 쌍 1,377개에서 양쪽 부호가 같은 내부 핵에 연결되는지 확인했습니다. 표지는 외부 연결을, 인용부호는 내부 범위를 나타내므로 두 부류의 HEAD가 같을 필요는 없습니다.',
        '종결부호를 마지막 보조용언에 붙이는 것 자체를 별도 충돌로 세지 않습니다. 공개 punct 페이지에도 Noh 외(2018)의 말을 하지 않았다에서 않았다 → 온점이라는 예가 있습니다. 현재 자료에서는 해당 보조용언 종결 범위 745개를 확인했습니다. 본용언–보조용언의 방향과 문장부호의 범위는 별개의 판단입니다.',
        '자기 지배·순환 해소와 하나의 문장 루트 유지도 지침과 반대되는 선택이 아닙니다. 현재 5,010문장 전체의 단일 루트와 순환 부재를 검사했습니다. 선택된 논항의 지배소는 사전 문형과 원본 절·명사구의 범위로 판정하며, PropBank 역할만으로 다른 절의 술어에 옮기지 않습니다.'
    ]
    body += '<section class="change-group" id="agreements"><h2>일치하는 기준과 차이의 한계</h2><p><a href="'+GUIDE+'punct.html">punct 지침</a> · <a href="'+GUIDE+'root.html">root 지침</a></p>'
    lines += ['', '## 일치하는 기준과 차이의 한계', '', '[punct 지침]('+GUIDE+'punct.html) · [root 지침]('+GUIDE+'root.html)']
    for text in agreement:
        body += '<p>'+text+'</p>'
        lines += ['', text]
    scopes = [
        ('본용언–보조용언 쌍', c['auxiliary_pairs_with_final_component_head'], '마지막 보조용언 핵'),
        ('대등접속 범위', c['conjunction_groups_with_final_conjunct_head'], '마지막 접속항으로 이어지는 내부 경로'),
        ('분리된 인용 표지 사슬', c['quotative_marker_head_chains'], '외부 핵 → 표지 → 내부 핵'),
        ('절 인용의 짝 부호', c['quotation_pairs_same_internal_predicate'], '양쪽 부호의 동일 내부 핵'),
        ('보조용언 종결부호 범위', c['terminal_punctuation_final_auxiliary_verified'], '마지막 유한 보조용언에 부착'),
    ]
    body += '<h3>확인한 범위</h3><div class="table-scroll"><table><thead><tr><th>검사 단위</th><th>수</th><th>현재 기준</th></tr></thead><tbody>'
    lines += ['', '### 확인한 범위', '', '| 검사 단위 | 수 | 현재 기준 |', '| --- | ---: | --- |']
    for label, count, meaning in scopes:
        body += '<tr><th>'+label+'</th><td>'+format(count, ',')+'</td><td>'+meaning+'</td></tr>'
        lines.append('| '+label+' | '+format(count, ',')+' | '+meaning+' |')
    count_note = '이 표는 기존에 판정·기록된 구성의 검사 수입니다. 구성은 서로 겹치며 변경 토큰 수도 아닙니다. 원래 자료가 이미 현재 기준을 따르는 예문도 포함합니다. 전체 HEAD 변경 '+format(c['changed_heads'], ',')+'토큰을 이 구성 수로 대체하거나 지침과의 일치율로 해석하지 않습니다.'
    body += '</tbody></table></div><p>'+count_note+'</p></section>'
    lines += ['', count_note]
    body += '<section class="change-group" id="interpretation"><h2>차이의 해석</h2>'
    lines += ['', '## 차이의 해석']
    for text in [
        '이 비교는 HEAD의 방향과 구문 범위에 한정합니다. aux·conj·mark·punct는 참조한 공개 지침의 항목명이며, 현재 자료에 새 DEPREL을 부여하거나 기존 DEPREL의 적합성을 판정하지 않습니다.',
        '보조용언과 인용 표지의 핵 선택은 공개 지침의 기본 방향을 의도적으로 바꾼 것입니다. 대등접속은 기본 정의와 다르지만 그 페이지에 수록된 핵 후행 분석과는 일치합니다. 열거 쉼표는 뒤 접속항 부착 원칙을 채택하여 공개 지침과 일치합니다. 이를 하나의 지침 일치 점수로 합치거나 모든 선택이 보편 UD와 같다고 기술하지 않습니다.'
    ]:
        body += '<p>'+text+'</p>'
        lines += ['', text]
    body += '</section><section><h2>자료와 재현</h2><p><a href="reports/guideline-comparison.json">비교·예문 검증 JSON</a> · <a href="GUIDELINE_COMPARISON.md">GitHub Markdown 문서</a> · <a href="INPUTS.md">입력 자료와 재현 절차</a> · <a href="index.html">개요</a></p></section>'
    lines += ['', '## 자료와 재현', '', '- [비교·예문 검증 JSON](reports/guideline-comparison.json)', '- [웹 문서](guideline-comparison.html)', '- [입력 자료와 재현 절차](INPUTS.md)', '- [개요](index.html)', '']
    ui.page(out, 'guideline-comparison.html', title, body)
    (out/'GUIDELINE_COMPARISON.md').write_text(ui.markdown_document_links('\n'.join(lines)))
    return {'examples': len(examples), 'diagrams': len(examples)*2, 'corpus_modified': False}
