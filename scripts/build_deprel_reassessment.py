#!/usr/bin/env python3
"""Publish the completed unresolved-relation audit and its actual residual types."""
import argparse,collections,json,sqlite3
from pathlib import Path
import build_site as ui
ROOT=Path(__file__).resolve().parents[1]
TYPES={
 'nominal_structure_review':'명사 결합·이름·동격','auxiliary_functional_head':'보조용언 기능핵 내부','flat_head_policy':'이름의 기술적 HEAD','control_review':'선택절과 필수 통제','fixed_expression_review':'의존명사·고정 표현','scope_review':'연결 범위·기능','nominal_predicative_complement':'명사 서술 보충어','quotation_functional_head':'인용 기능핵 내부','ellipsis_review':'생략·단편·삽입','function_word_review':'분리 기능어·접사','light_verb_review':'경동사와 술어명사'}
ISSUES={
 'aux_overt_subject':'본용언 쪽에 주어가 유지된 기능핵 연결','aux_selection_unsettled':'보조 문형·연결형 또는 주어 공유 미확정','nominal_name_apposition_scope':'명사 수식·이름·병렬·동격의 범위','title_name_or_affiliation':'직함 앞 인명과 소속 한정의 구별','remaining_attachment_scope':'명사형 술어·후치 표현·절 연결의 범위','clausal_subject_control':'필수 통제와 담화적 주어 생략의 구별','quote_verbal_finite':'유한 인용절과 인용 기능핵','quote_copular_nominal':'계사적 명사 인용과 기능핵','quote_nominal_name':'이름·제목 인용과 기능핵','quote_nominal_complement':'명명·평가 보어와 기능핵','quote_source_supported_predication':'원본 서술 인용과 기능핵','parenthetical_fragment':'괄호 삽입·생략 잔여 성분','dependent_noun_or_fixed':'의존명사 핵과 문법화 단위','bare_or_scope_nominal_complement':'무표지 명사·이차 서술·후치 표현','bound_suffix_or_quote_marker':'분리 파생 접사와 인용·계사 표지'}

def build(result,out):
 reports=out/'reports';reports.mkdir(exist_ok=True)
 if result:
  r=json.loads((result/'reassessment-summary.json').read_text());v=json.loads((result/'validation.json').read_text());assert v['passed'] and v.get('unresolved_reassessment')
  r['independent_validation']=v['unresolved_reassessment']
  r['dictionary_validation']=json.loads((result/'dictionary-validation.json').read_text())
  db=sqlite3.connect('file:'+str((result/'sejong-valency-with-penn-deprel-examples.sqlite').resolve())+'?mode=ro',uri=True)
  for g in r['remaining_by_initial_type'].values():
   for x in g['examples']:
    ids=x['facts'].get('auxiliary_frame_ids',[]) or x['facts'].get('matched_frame_ids',[])
    x['review_frame_evidence']=[dict(zip(('frame_id','pattern'),db.execute('SELECT frame_id,pattern FROM frames WHERE frame_id=?',(fid,)).fetchone())) for fid in ids[:3]]
  db.close()
  (reports/'deprel-reassessment.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n')
 else:r=json.loads((reports/'deprel-reassessment.json').read_text())
 assert r['resolved']+r['remaining']==r['initial_unresolved']
 title='관계표지 재판정과 남은 항목';intro=f"기존 미확정 {r['initial_unresolved']:,}건을 세종사전·Penn 원본·수정 PropBank와 대조해 {r['resolved']:,}건에 표지를 부착했고 {r['remaining']:,}건을 남겼습니다."
 if (out/'reports/residual-rejudgment.json').exists():intro='이 문서는 초기 재판정 단계의 기록입니다. 최신 상태는 새로운 UD 가이드라인과 OPEN_HEAD_DEPREL_REJUDGMENT.md를 따릅니다. 마지막 113건도 판정하여 현재 전체 미부착은 0건입니다. '+intro
 body='<div class="hero"><p class="eyebrow">PENN KOREAN · DEPREL REASSESSMENT</p><h1>'+title+'</h1><p>'+intro+'</p></div>'
 lines=['# '+title,'',intro,'']
 if (reports/'auxiliary-rejudgment.json').exists():
  note='이 문서는 보조용언 추가 재판정 이전 단계의 23,765건 처리 기록입니다. 이후 보조용언과 인용 내부 관계를 추가 판정했습니다. 아래 잔여 유형·예문은 초기 단계의 기록이며 현재 미부착 수와 목록은 새로운 UD 가이드라인을 참조하세요.'
  body+='<p>'+note+' <a href="auxiliary-rejudgment.html">최신 보조용언 결과</a></p>';lines +=[note,'','[최신 보조용언 결과](AUXILIARY_REJUDGMENT.md)','']
 texts=[
 f"현재 HEAD와 기존 11열을 모두 보존했습니다. 이전에 확정한 {r['validation']['unchanged_confirmed_records']:,}건의 판정 기록도 바이트 단위로 동일합니다. 원래 DEPREL은 8열, 제안은 12열 DEPREL_PROPOSED에 두며 원본 파일명·분할·토큰·PropBank·빈 범주는 변경하지 않았습니다.",
 '술어 원형과 본용언·보조용언을 복원한 뒤 사전의 가능한 항목·어의·문형을 먼저 조회했습니다. 계사 이다와 어휘 동음이의어를 구별하고, 명사+경동사의 어휘 술어도 조회했습니다. 판정 근거가 특정 사전 어의의 유일한 확정을 뜻하지는 않습니다.',
 '원본 PARSE는 실제 Penn .fid 112파일·5,010문장과 일치합니다. 원본의 범주·논항 범위, 현재 HEAD에 남은 주어와 목적어, 수정 PropBank의 기존 역할을 함께 사용했습니다. A0/A1을 주어/목적어에 직접 변환하지 않았고, 이 작업에서 새로운 의미역은 추가하지 않았습니다.',
 '남은 항목은 이번 판정 조건에서의 잔여 목록이며 모두가 해결 불가능하다는 뜻은 아닙니다. 이 결과는 명시한 자료 근거와 판정 조건에 따른 주석입니다. 전수 수작업 독립 정답률을 계산한 결과는 아닙니다. 구조·보존 검증과 언어학적 정답률은 구별합니다.'
 ]
 for t in texts:body+='<p>'+t+'</p>';lines +=[t,'']
 body+='<section><h2>기존 유형별 처리 결과</h2><div class="table-scroll"><table><thead><tr><th>기존 유형</th><th>검토</th><th>부착</th><th>남음</th></tr></thead><tbody>'
 lines +=['## 기존 유형별 처리 결과','','| 기존 유형 | 검토 | 부착 | 남음 |','| --- | ---: | ---: | ---: |']
 for k,x in r['by_initial_type'].items():
  vals=[TYPES[k],f"{x['initial']:,}",f"{x.get('resolved',0):,}",f"{x.get('remaining',0):,}"];body+='<tr>'+''.join('<td>'+z+'</td>' for z in vals)+'</tr>';lines.append('| '+' | '.join(vals)+' |')
 body+='</tbody></table></div></section>'
 body+='<section><h2>새로 부착한 표지</h2><div class="table-scroll"><table><thead><tr><th>표지</th><th>건수</th></tr></thead><tbody>'
 lines+=['','## 새로 부착한 표지','','| 표지 | 건수 |','| --- | ---: |'];labels=collections.Counter()
 for k,n in r['resolved_types'].items():labels[r['rules'][k]['label']]+=n
 for label,n in labels.most_common():body+='<tr><th><code>'+label+'</code></th><td>'+f'{n:,}'+'</td></tr>';lines.append('| `'+label+f'` | {n:,} |')
 body+='</tbody></table></div></section>'
 body+='<section><h2>대표 판정과 적용 조건</h2>';lines+=['','## 대표 판정과 적용 조건','']
 for k,xs in r['resolved_examples'].items():
  x=xs[0];rule=r['rules'][k];arrow=f"{x['head_form']} ({x['head']}) → {x['form']} ({x['token_id']})"
  body+='<article class="example"><h3>'+rule['group']+' · <code>'+rule['label']+'</code></h3><p class="sentence">'+ui.esc(x['text'])+'</p><p><strong>'+ui.esc(arrow)+'</strong></p><p>'+ui.esc(x['reason'])+'</p><p class="meta">'+x['source_sent_id']+'</p>'
  lines+=['### '+rule['group']+' · `'+rule['label']+'`','',x['text'],'','**'+arrow+'**','',x['reason'],'','`'+x['source_sent_id']+'`','']
  for f in x['selected_frame_evidence'][:3]:
   t=f['frame_id']+' · '+f['pattern'];body+='<p>'+ui.esc(t)+'</p>';lines+=['- '+t]
  body+='</article>'
 body+='</section>'
 note='flat과 fixed의 첫 요소를 기술적 HEAD로 삼는 공개 기본값은 현재 확정 HEAD보다 우선하지 않습니다. 원본의 이름·호칭 또는 VX의 문법화 단위를 확인한 경우에 한해 현재 HEAD로 그 관계를 기록했습니다. 생산적 명사 수식과 자유로운 의존명사는 제외했습니다. aux·mark를 내용어에 역방향으로 붙이지 않았고, 주어가 남은 본용언을 무조건 xcomp로 바꾸지도 않았습니다.'
 body+='<p>'+note+'</p>';lines += [note,'']
 body+='<section id="remaining"><h2>초기 재판정 직후의 잔여 유형과 예문</h2>'
 lines +=['## 초기 재판정 직후의 잔여 유형과 예문','','| 유형 | 건수 | 대표 연결 — 핵 → 의존소 |','| --- | ---: | --- |']
 body+='<div class="table-scroll"><table><thead><tr><th>유형</th><th>건수</th><th>대표 연결 — 핵 → 의존소</th></tr></thead><tbody>'
 groups=sorted(r['remaining_by_initial_type'].items(),key=lambda z:-z[1]['tokens'])
 for k,g in groups:
  x=g['examples'][0];arrow=f"{x['head_form']} → {x['form']}";body+='<tr><th><a href="#'+k+'">'+TYPES[k]+'</a></th><td>'+f"{g['tokens']:,}"+'</td><td>'+ui.esc(arrow)+'</td></tr>';lines.append('| '+TYPES[k]+f" | {g['tokens']:,} | "+arrow+' |')
 body+='</tbody></table></div>'
 for k,g in groups:
  body+='<article class="example" id="'+k+'"><h3>'+TYPES[k]+' · '+f"{g['tokens']:,}"+'건</h3>';lines+=['','### '+TYPES[k]+' · '+f"{g['tokens']:,}"+'건','']
  for x in g['examples']:
   arrow=f"{x['head_form']} ({x['head']}) → {x['form']} ({x['token_id']})"
   body+='<p class="sentence">'+ui.esc(x['text'])+'</p><p><strong>'+ui.esc(arrow)+'</strong></p><p>'+ui.esc(x['reason'])+'</p><p class="meta">'+x['source_sent_id']+' · '+x['split']+'</p>'
   lines += [x['text'],'','**'+arrow+'**','',x['reason'],'','`'+x['source_sent_id']+'` · '+x['split'],'']
   c=x['constituency'].get('original_penn') or {};t='Penn 원본 · '+str(c.get('function') or c.get('branch'))+' · 토큰 범위 '+str(c.get('function_span') or c.get('span'))
   body+='<p>'+ui.esc(t)+'</p>';lines +=[t,'']
   ds=x['direct_dictionary'] or x['governing_dictionary']
   for d in ds[:2]:
    t=('현재 핵' if x['direct_dictionary'] else '문장 내 지배 술어')+' 사전 조회 · '+str(d['lemma'])+' · '+d['status']+' · 후보 문형 '+str(len(d['candidate_frame_ids']))+'개';body+='<p>'+ui.esc(t)+'</p>';lines +=['- '+t]
   fs=x.get('review_frame_evidence') or [f for d in ds[:1] for f in d.get('example_frames',[])][:2]
   for f in fs:
    t='조회 후보(어의 미확정) · '+f['frame_id']+' · '+f['pattern'];body+='<p>'+ui.esc(t)+'</p>';lines+=['- '+t]
   for p in x['propbank'][:3]:
    t='기존 PropBank '+p['roleset']+' '+p['role']+' · '+p['annotation_id'];body+='<p>'+ui.esc(t)+'</p>';lines+=['- '+t]
  body+='</article>'
 body+='</section><section><h2>잔여 항목의 세부 이유</h2><div class="table-scroll"><table><thead><tr><th>세부 이유</th><th>건수</th></tr></thead><tbody>'
 lines+=['','## 잔여 항목의 세부 이유','','| 세부 이유 | 건수 |','| --- | ---: |']
 for k,n in sorted(r['remaining_types'].items(),key=lambda z:-z[1]):body+='<tr><th>'+ISSUES[k]+'</th><td>'+f'{n:,}'+'</td></tr>';lines.append('| '+ISSUES[k]+f' | {n:,} |')
 body+='</tbody></table></div></section>'
 tail='전체 토큰 판정, 남은 review.csv, 재판정 reassessment.csv, 사전 용례 연결은 별도 출력에 보존했습니다. 사전 사본의 dependency_deprel_examples에는 사전 문형 후보·출처·split·논항/구문 범위와 판정 이유를 갱신했습니다. 원래 사전 항목과 기존 용례는 보존했습니다. 공개 한국어 UD 지침 사이트는 변경하지 않았습니다.'
 if r.get('dictionary_validation'):
  d=r['dictionary_validation'];tail+=f' 사전 사본에는 총 {d["examples_added"]:,}개의 관계표지 용례가 있으며, 이번 재판정 대상 중 {d["reassessed_examples_with_source_scope"]:,}건이 술어 문맥·원본 범위와 연결되어 있습니다. 술어 연결이 없는 명사 단편 등은 토큰 판정 기록에 보존했습니다.'
 body+='<p>'+tail+'</p><p><a href="DEPREL_REASSESSMENT.md">GitHub 문서</a> · <a href="reports/deprel-reassessment.json">유형별 집계와 예문 근거</a> · <a href="deprel-assessment.html">전체 관계표지 분류</a> · <a href="INPUTS.md">자료와 재현</a></p>'
 lines +=['',tail,'','[웹 문서](deprel-reassessment.html) · [집계와 예문](reports/deprel-reassessment.json) · [전체 관계표지 분류](DEPREL_ASSESSMENT.md) · [자료와 재현](INPUTS.md)','']
 ui.page(out,'deprel-reassessment.html',title,body);(out/'DEPREL_REASSESSMENT.md').write_text(ui.markdown_document_links('\n'.join(lines)))
 print('Built the unresolved-DEPREL reassessment and remaining-example documentation.')

if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--result',type=Path);p.add_argument('--out',type=Path,default=ROOT);a=p.parse_args();build(a.result,a.out)
