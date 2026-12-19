#!/usr/bin/env python3
"""Publish the auxiliary reassessment without the full licensed evidence data."""
import argparse,collections,json
from pathlib import Path
import build_site as ui
ROOT=Path(__file__).resolve().parents[1]

def compact(x):
 result={k:x[k] for k in ['source_sent_id','sent_id','split','token_id','form','head','head_form','unit','semantic_type','semantic_name','status','proposed_deprel','candidates','reason','stdict_references','selected_sejong_frames','sejong_frame_correspondence','original_lookup_lemma','normalized_lemma','normalization_reason','whole_word_lookup','text','constituency']}
 result['stdict_references']=[{k:v for k,v in r.items() if k!='matched_grammar'} for r in x['stdict_references']]
 return result

def build(result,out):
 reports=out/'reports';reports.mkdir(exist_ok=True)
 if result:
  source=json.loads((result/'auxiliary-rejudgment-summary.json').read_text());v=json.loads((result/'auxiliary-validation.json').read_text());assert v['passed']
  xs=list(map(json.loads,(result/'auxiliary-rejudgment.jsonl').open()))
  r={k:v for k,v in source.items() if k not in ['representatives','supported_cases']}
  r['dictionary_validation']=json.loads((result/'dictionary-validation.json').read_text())
  r['independent_validation']=v;r['rules']=[dict(x) for x in json.loads((result/'summary.json').read_text())['rules'] if x['id'].startswith('aux_')]
  r['supported_cases']=[compact(x) for x in xs if x['status']=='supported']
  r['context_cases']=[compact(x) for x in xs if x['status']=='context_review' and x['unit']=='inter_eojeol']
  r['representatives']={k:[compact(z) for z in v[:1]] for k,v in source['representatives'].items()}
  r['by_semantic_unit']={k:dict(collections.Counter(x['unit'] for x in xs if x['semantic_type']==k)) for k in source['semantic_types']}
  w=[x for x in xs if x['whole_word_lookup'] and x['whole_word_lookup']['status']=='entry_found']
  r['whole_word_context_comparison']={'entry_found_cases':len(w),'compatible_lexical_entry':sum(x['whole_word_lookup']['context_match']=='compatible_lexical_entry' for x in w),'entry_not_adopted_in_context':sum(x['whole_word_lookup']['context_match']=='not_adopted' for x in w),'not_adopted_examples':[compact(x) for x in w if x['whole_word_lookup']['context_match']=='not_adopted']}
  if (result/'auxiliary-policy-adoption-summary.json').exists():
   a=json.loads((result/'auxiliary-policy-adoption-summary.json').read_text());r['subsequent_adoption']={k:v for k,v in a.items() if k not in ['before_data_fingerprints','non_target_decision_digest']}
  (reports/'auxiliary-rejudgment.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n')
 else:r=json.loads((reports/'auxiliary-rejudgment.json').read_text())
 title='보조용언 후보 2,968건의 재판정'
 intro='한 어절 내부 171건과 어절 사이 2,797건을 구별해 세종사전·표준국어대사전·Penn 원본·기존 PropBank를 대조했습니다. 현재 HEAD와 원래 11열은 그대로입니다.'
 if r.get('subsequent_adoption'):intro='이 문서는 2,968건의 앞선 재판정 단계 기록입니다. 이후 사용자가 ccomp 확장안을 채택하여 추가 2,774건에 적용했고, 현재 이 집합에서 부착은 2,783건, 미부착은 185건(어절 내부 171·추가 검토 14)입니다. 아래 9건/2,774건 표는 당시 단계의 분류입니다. '+intro
 if (out/'reports/residual-rejudgment.json').exists():
  intro='이 문서는 보조용언 2,968건의 앞선 분류 기록입니다. 아래 표는 당시 상태이며 후속 재판정에서 내부 171건과 추가 14건도 부착하여 현재 미부착은 0건입니다. 최신 기준은 새로운 UD 가이드라인과 OPEN_HEAD_DEPREL_REJUDGMENT.md를 따릅니다. 모든 HEAD와 원래 11열은 그대로입니다.'
 lines=['# '+title,'',intro,''];body='<div class="hero"><p class="eyebrow">PENN KOREAN · AUXILIARY REASSESSMENT</p><h1>'+title+'</h1><p>'+intro+'</p></div>'
 p='새로 ccomp를 부착한 것은 9건입니다. 나머지 2,959건의 12열은 _로 유지하되, 한 어절 내부 분석 171건, 현재 핵 방향에 맞는 표기 원칙이 필요한 2,774건, 절 기능·통제·구성 범위 확인이 필요한 14건으로 구별했습니다. 구성을 재확인한 것과 모든 관계표지를 확정한 것은 다릅니다.'
 if r.get('subsequent_adoption'):p='해당 재판정 단계 당시: '+p
 body+='<p>'+p+'</p>';lines +=[p,'']
 rows=[('한 어절 내부',171,'내부 분석으로 구별; 행·HEAD·_ 보존'),('어절 사이: 표지 부착',9,'ccomp'),('어절 사이: 표기 원칙',2774,'구성 대조 완료; 현재 HEAD에 대응할 표지 미정'),('어절 사이: 추가 범위·통제 판정',14,'후보·사유 기록; _ 유지')]
 body+='<section><h2>처리 결과</h2><table><thead><tr><th>구분</th><th>건수</th><th>처리</th></tr></thead><tbody>';lines+=['## 처리 결과','','| 구분 | 건수 | 처리 |','| --- | ---: | --- |']
 for name,n,t in rows:body+='<tr><th>'+name+'</th><td>'+f'{n:,}'+'</td><td>'+t+'</td></tr>';lines.append('| '+name+f' | {n:,} | '+t+' |')
 body+='</tbody></table></section>'
 facts=[
 '원래 후행 술어 표기 24종을 조회했습니다. 한 어절 표현의 전체 용언 후보 124개를 더해 148개 검색형·59개 표제 항목의 실제 내용을 확인했습니다. 각 대상에 표준국어대사전 항목 번호·품사·문법 정보의 대응, 세종사전의 실제 문형 또는 문형 미대응, 원본 범위와 기존 의미역을 기록했습니다.',
 '표준국어대사전의 검색 결과에서 정확한 표제어를 찾지 못한 경우와 항목 본문을 확인한 경우를 구별했습니다. 전체 용언 후보는 표면형과 canonical stem으로 생성한 조회 후보이며, 검색 부재를 모든 사전에서의 어휘 부재로 단정하지 않습니다.',
 '한 어절 내부의 171건은 토큰 병합을 실행한 결과가 아닙니다. 현재 행과 HEAD를 보존하면서 어절 간 DEPREL 판정과 구별했습니다. 추가 보존 문장에 있는 대상 26건도 text의 실제 공백으로 확인했으며 모두 어절 사이에 해당합니다.',
 '이 재판정은 사전·원본과 명시한 판정 조건에 근거한 주석입니다. 독립 수작업 정답률을 계산한 결과는 아닙니다. 공개 한국어 UD 지침과 원래 8열 DEPREL은 변경하지 않았습니다.'
 ]
 body+='<section><h2>판정 근거</h2>';lines+=['','## 판정 근거','']
 for p in facts:body+='<p>'+p+'</p>';lines +=[p,'']
 body+='</section>'
 notes=[
 '있다의 진행·결과 상태는 표준국어대사전에서 보조동사, 입력 세종사전에서 Aaux로 기술됩니다. 수 있다/수 없다는 표준국어대사전에서 형용사 어의로 확인했습니다. 출처별 분류를 보존하며 native VX를 일괄 수정하지 않았습니다.',
 '하다의 -기로 결정 어의는 표준국어대사전의 본동사 용법과 세종사전 vv:하다:4.1.1.1에 대응합니다. 현재 하위 주어 연결이 있는 8건에는 ccomp를 부착했고, 나머지 5건은 선택절을 확인했으나 필수 통제·외적 기능 판정을 남겼습니다.',
 '하는가 하는의 내용 수식 1건은 본동사 하다와 세종사전 vv:하다:4.4.2.1의 Q1 문형으로 판정하여 ccomp를 부착했습니다. 같은 표면 어미인 -는가 하면의 대립 2건과 구별합니다.',
 '싶다는 희망 3건과 생각·추정 1건으로 구별했습니다. 추정 1건은 세종사전의 S0/Q0와 원본의 주어·내용 기능 대응이 추가로 필요하므로 욕구형과 함께 xcomp로 처리하지 않았습니다.',
 '들어주다의 손을 들어주다, 끌어오다의 관심을 끌어오다, 가져오다의 회의를 가져오다는 표제어 일치만으로 전체 합성용언을 채택하지 않았습니다. 마지막 두 사례는 끌다/가지다의 지속 문맥이며, 실제 문맥과 사전 어의를 대조했습니다.',
 '달라다 1건은 해당 표제어의 달라고 하다 준말과 현재 -어 달라 요청 용법을 구별하여 달다 항목을 참조했습니다. 듯+하다로 분리된 3건도 듯하다 항목과 대조했습니다. 원래 형태소·XPOS·토큰·HEAD는 수정하지 않았습니다.'
 ]
 body+='<section><h2>사전 대조에서 구별한 용법</h2>';lines+=['## 사전 대조에서 구별한 용법','']
 for p in notes:body+='<p>'+p+'</p>';lines +=[p,'']
 body+='</section>'
 body+='<section><h2>의미·구성별 집계</h2><div class="table-scroll"><table><thead><tr><th>구성</th><th>어절 내부</th><th>어절 사이</th><th>전체</th></tr></thead><tbody>';lines+=['## 의미·구성별 집계','','| 구성 | 어절 내부 | 어절 사이 | 전체 |','| --- | ---: | ---: | ---: | ---: |']
 for k,n in sorted(r['semantic_types'].items(),key=lambda z:-z[1]):
  name=r['representatives'][k][0]['semantic_name'];c=r['by_semantic_unit'][k];vals=[name,str(c.get('intra_eojeol',0)),str(c.get('inter_eojeol',0)),str(n)]
  body+='<tr>'+''.join('<td>'+v+'</td>' for v in vals)+'</tr>';lines.append('| '+' | '.join(vals)+' |')
 body+='</tbody></table></div></section>'
 def example(x):
  arrow=f"{x['head_form']} ({x['head']}) → {x['form']} ({x['token_id']})";label=x['proposed_deprel'] if x['status']=='supported' else '_ 유지'
  b='<article class="example"><p class="sentence">'+ui.esc(x['text'])+'</p><p><strong>'+ui.esc(arrow)+'</strong> · '+label+'</p><p class="meta">'+x['source_sent_id']+' · '+x['semantic_name']+'</p><p>'+ui.esc(x['reason'])+'</p>'
  ls=[x['text'],'','**'+arrow+'** · '+label,'','`'+x['source_sent_id']+'` · '+x['semantic_name'],'',x['reason'],'']
  for f in x['selected_sejong_frames']:
   t=f['frame_id']+' · '+f['pattern'];b+='<p>'+ui.esc(t)+'</p>';ls+=['- '+t]
  for ref in x['stdict_references']:
   t=ref['headword']+' · '+str(ref['word_no'])+' · '+ref['pos'];b+='<p><a href="'+ref['url']+'">'+ui.esc(t)+'</a></p>';ls+=['- ['+t+']('+ref['url']+')']
  return b+'</article>',ls+['']
 for heading,cases in [('새로 표지를 부착한 9건',r['supported_cases']),('어절 사이의 추가 범위·통제 판정 14건',r['context_cases'])]:
  body+='<section><h2>'+heading+'</h2>';lines+=['## '+heading,'']
  for x in cases:b,ls=example(x);body+=b;lines+=ls
  body+='</section>'
 body+='<section><h2>보존 검증과 결과 파일</h2>';lines+=['## 보존 검증과 결과 파일','']
 v=r['independent_validation'];p=f"전체 HEAD와 원래 11열을 보존했습니다. 대상 밖 {v['non_target_records_byte_identical']:,}건의 판정 기록도 바이트 단위로 동일합니다. 원래 의미역과 native 분석을 보존했고 새 빈 노드나 PropBank 역할은 추가하지 않았습니다. 모든 대상의 표준국어대사전 참조와 세종 문형을 실제 원문·사전에서 다시 확인했습니다."
 body+='<p>'+p+'</p>';lines +=[p,'']
 p='파일별 12열 자료에 9개의 새 표지를 반영했습니다. auxiliary-rejudgment.jsonl/csv에는 전체 2,968건의 단위·의미·현재 HEAD·표지·두 사전 근거·원본과 기존 의미역을 기록했습니다. 사전 사본의 dependency_deprel_examples에도 같은 근거를 연결했습니다. 원래 사전 항목과 기존 용례는 보존했습니다.'
 body+='<p>'+p+'</p><p><a href="AUXILIARY_REJUDGMENT.md">GitHub 문서</a> · <a href="AUXILIARY_GUIDELINES.md">판정 기준</a> · <a href="reports/auxiliary-rejudgment.json">집계와 예문 근거</a> · <a href="deprel-assessment.html">현재 전체 집계</a> · <a href="INPUTS.md">자료와 재현</a></p></section>'
 lines +=[p,'','[웹 문서](auxiliary-rejudgment.html) · [판정 기준](AUXILIARY_GUIDELINES.md) · [집계와 예문 근거](reports/auxiliary-rejudgment.json) · [현재 전체 집계](deprel-assessment.html) · [자료와 재현](INPUTS.md)','']
 ui.page(out,'auxiliary-rejudgment.html',title,body);(out/'AUXILIARY_REJUDGMENT.md').write_text(ui.markdown_document_links('\n'.join(lines)))
 print('Built the auxiliary-rejudgment results and dictionary comparison document.')
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--result',type=Path);p.add_argument('--out',type=Path,default=ROOT);a=p.parse_args();build(a.result,a.out)
