#!/usr/bin/env python3
"""Publish the Penn-only DEPREL assessment, not the full licensed corpus."""
import argparse,collections,json
from pathlib import Path
import build_site as ui
ROOT=Path(__file__).resolve().parents[1]
GUIDE='https://jungyeul.github.io/k-ud-deprel/'
STATUS={'supported':'근거 일치로 부착 가능한 제안','context_review':'문맥·구조 검토 필요','policy_review':'현재 핵 방향에 맞는 표기 원칙 필요'}
REFS={'auxiliary_functional_head':['aux','xcomp','ccomp'],'quotation_functional_head':['mark','ccomp'],
 'nominal_subject':['nsubj'],'clausal_subject':['csubj'],'nominal_object':['obj'],'oblique':['obl','obl:arg'],
 'recipient':['iobj'],'recipient_review':['obj','iobj','obl'],
 'recipient_rechecked':['iobj'],'recipient_selected_oblique':['obl:arg'],'recipient_passive_agent':['obl:agent'],
 'aux_rechecked_ccomp':['ccomp'],'aux_intra_eojeol':[],'aux_confirmed_policy':['aux','xcomp','ccomp'],'aux_nominal_modal_policy':['acl','ccomp'],'aux_selected_control_review':['ccomp','xcomp','csubj'],'aux_construction_review':['aux','ccomp'],
 'recipient_base_oblique':['obl'],'recipient_ellipsis':['orphan'],'recipient_coordinated_arguments':['conj'],'recipient_remaining':['nsubj','obl:arg','obl:agent','conj','orphan'],'clausal_complement':['ccomp'],
 'control_review':['ccomp','xcomp'],'nominal_predicative_complement':['xcomp','obl'],
 'light_verb_review':['compound:lvc','obj','obl'],
 'nominal_structure_review':['compound','nmod','flat','appos'],'flat_head_policy':['flat'],
 'fixed_expression_review':['fixed','nmod','compound'],'function_word_review':['case','cop','mark','goeswith'],
 'ellipsis_review':['orphan','parataxis','appos'],'scope_review':['dep']}

def portable_dictionary_evidence(value):
 if isinstance(value,dict):
  excluded={'matched_grammar'}
  if 'word_no' in value and 'sense_index_in_snapshot' in value:excluded|={'definition','common_frame','grammar'}
  return {k:portable_dictionary_evidence(v) for k,v in value.items() if k not in excluded}
 if isinstance(value,list):return [portable_dictionary_evidence(v) for v in value]
 return value

def recipient_section(report):
 title='수신자·사격 후보 216건의 재판정'
 intro=(f"기존 iobj/obl 검토 216건 모두에 가장 타당한 표지를 부착했습니다. 이 후보 집합의 남은 미결은 {report['remaining']}건입니다." if report['remaining']==0 else f"기존 iobj/obl 검토 216건 중 {report['supported']}건에 표지를 제안하고 {report['remaining']}건을 미확정으로 남겼습니다.")+' 이 수는 코퍼스 전체의 검토 수가 아니라 해당 후보 집합의 판정 결과입니다. 모든 현재 HEAD와 기존 11열·PropBank 주석을 보존했습니다.'
 body='<section id="recipient-rejudgment"><h2>'+title+'</h2><p>'+intro+'</p>'
 lines=['## '+title,'',intro,'','| 제안 표지 | 건수 |','| --- | ---: |']
 body+='<div class="table-scroll"><table><thead><tr><th>제안 표지</th><th>건수</th></tr></thead><tbody>'
 for label in ['iobj','obl:arg','obl:agent','obl','orphan','conj','_']:
  n=report['labels'].get(label,0);body+='<tr><th><code>'+label+'</code></th><td>'+str(n)+'</td></tr>';lines.append('| `'+label+'` | '+str(n)+' |')
 body+='</tbody></table></div>'
 policy='사전의 논항이라는 사실만으로 iobj가 되지 않습니다. 현재 한국어 지침의 수신자와 별도 목적어·내용절 조건을 따르며, 출처·목표·경험자·경쟁 상대 등은 obl:arg로 구별했습니다. 관계절 선행사와 원본에서 확인한 공유 대상은 표면의 내용 논항으로 인정했습니다. 피동의 주어가 된 대상을 능동 목적어로 세지 않았으며, 별도 내용 목적어가 없는 청자는 선택된 사격 논항으로 기록했습니다. 이 정책은 의미역의 존재와 핵심 목적어 지위를 구별합니다.'
 body+='<p>'+policy+'</p>';lines+=['',policy,'']
 body+='<h3>해결된 대표 사례</h3>';lines+=['### 해결된 대표 사례','']
 for x in report['representatives']:
  if x['recipient_rejudgment']['case_index'] not in {2,39,45,18,179}:continue
  arrow=f"{x['head_form']} ({x['head']}) → {x['form']} ({x['token_id']})"
  body+='<article class="example"><p><strong>'+ui.esc(arrow)+'</strong> · <code>'+x['proposed_deprel']+'</code></p><p>'+ui.esc(x['reason'])+'</p><p class="meta">'+x['source_sent_id']+'</p></article>'
  lines += ['**'+arrow+'** · `'+x['proposed_deprel']+'`','',x['reason'],'','`'+x['source_sent_id']+'`','']
 finalized=report.get('finalized_cases',[])
 heading='마지막 세 사례의 최종 판정' if finalized else '실제로 남은 사례'
 body+='<h3>'+heading+'</h3>';lines+=['### '+heading,'']
 for x in finalized or report['remaining_cases']:
  arrow=f"{x['head_form']} ({x['head']}) → {x['form']} ({x['token_id']})"
  label_text=('판정 <code>'+x['proposed_deprel']+'</code>') if x['status']=='supported' else ('후보 '+', '.join('<code>'+v+'</code>' for v in x['candidates']))
  body+='<article class="example"><p class="sentence">'+ui.esc(x['text'])+'</p><p class="meta">'+x['source_sent_id']+'</p><p><strong>'+ui.esc(arrow)+'</strong> · '+label_text+'</p><p>'+ui.esc(x['reason'])+'</p>'
  lines += [x['text'],'','`'+x['source_sent_id']+'`','','**'+arrow+'** · '+('판정 `'+x['proposed_deprel']+'`' if x['status']=='supported' else '후보 '+', '.join('`'+v+'`' for v in x['candidates'])),'',x['reason'],'']
  for f in x['recipient_rejudgment']['construction_frames']:
   text=f['frame_id']+' · '+f['pattern'];body+='<p>'+ui.esc(text)+'</p>';lines += ['- '+text]
  for p in x['recipient_rejudgment']['existing_propbank_role_definitions']:
   text='기존 PropBank '+p['roleset']+' '+p['role']+' · '+(', '.join(p['published_role_descriptions']) or '역할 정의 미기재');body+='<p>'+ui.esc(text)+'</p>';lines += ['- '+text]
  if x['recipient_rejudgment'].get('final_adjudication'):
   fact='실제 Penn .fid 원본과 보존 PARSE의 일치를 확인했습니다. 현재 HEAD를 유지한 최선의 판정이며 사전 문형의 정확한 일치나 PropBank 역할 전부의 정합성을 뜻하지 않습니다.'
   body+='<p>'+fact+'</p>';lines += ['',fact,'']
   for label,why in x['recipient_rejudgment']['final_adjudication']['rejected_alternatives'].items():
    fact='배제한 '+label+' · '+why;body+='<p>'+ui.esc(fact)+'</p>';lines+=['- '+fact]
   for r in x['recipient_rejudgment'].get('related_predicate_role_evidence',[]):
    fact='관련 술어 '+str(r['lexical_predicate'])+' · '+r['roleset']+' '+r['label']+' · '+(', '.join(r['published_role_descriptions']) or '개별 역할 정의 미기재')+' · '+r['surface'];body+='<p>'+ui.esc(fact)+'</p>';lines+=['- '+fact]
  body+='</article>';lines+=['']
 note='사전과 역할명의 불일치는 원문을 고쳐 숨기지 않았습니다. 지불하다·발송되다의 논항 변수 불일치, 안기다·보이다·알리다의 기저 동사 역할명과 파생 술어의 차이를 개별 근거에 남겼습니다. 공수하다 및 회람시키다/회람하다는 사전 부재를 확인한 후 원본·문맥으로 예측했다고 표시했습니다. 추가 PropBank 주석은 0건입니다.'
 body+='<p>'+note+'</p><p><a href="reports/recipient-rejudgment.json">재판정 집계와 예문 근거</a></p></section>'
 lines += [note,'','[재판정 집계와 예문 근거](reports/recipient-rejudgment.json)','']
 return body,lines

def build(result,out):
 reports=out/'reports';reports.mkdir(exist_ok=True)
 if result is None:
  summary=json.loads((reports/'deprel-assessment.json').read_text())
  validation=json.loads((reports/'deprel-assessment-validation.json').read_text())
  saved=json.loads((reports/'deprel-assessment-examples.json').read_text())
  examples=saved['examples'];highlights=saved['quotation_highlights']
 else:
  summary=json.loads((result/'summary.json').read_text())
  validation=json.loads((result/'validation.json').read_text())
  source_examples=json.loads((result/'examples.json').read_text())
  examples={k:v[:1] for k,v in source_examples.items() if v}
  highlights=[]
  for l in (result/'token-decisions.jsonl').open():
   e=json.loads(l)
   if e['source_sent_id']=='302002.fid.utf8-s00014' and e['token_id'] in [1,9,10,12,13,14,15]:
    highlights.append({k:e[k] for k in ['source_sent_id','sent_id','token_id','form','head','head_form','original_deprel','proposed_deprel','status','rule']})
 rejudgment_path=(result/'recipient-rejudgment-summary.json') if result is not None else (reports/'recipient-rejudgment.json')
 rejudgment=json.loads(rejudgment_path.read_text()) if rejudgment_path.exists() else None
 if rejudgment is not None:write_rejudgment=reports/'recipient-rejudgment.json';write_rejudgment.write_text(json.dumps(rejudgment,ensure_ascii=False,indent=2)+'\n')
 assert validation['passed']
 fields={'source_sent_id','sent_id','split','token_id','form','head','head_form','original_deprel','proposed_deprel','status','rule','group','reason','text','constituency','dictionary','dictionary_case_bindings','propbank','candidates'}
 examples={name:[{k:v for k,v in e.items() if k in fields} for e in cases] for name,cases in examples.items()}
 counts=summary['counts'];rules=[r for r in summary['rules'] if r['tokens']]
 relations={r['label']:r for r in summary['guide_inventory']}
 write=lambda p,x:p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
 write(reports/'deprel-assessment.json',summary);write(reports/'deprel-assessment-validation.json',validation)
 write(reports/'deprel-assessment-examples.json',portable_dictionary_evidence({'examples':examples,'quotation_highlights':highlights}))
 title='펜 한국어 관계표지 부착 가능성과 검토 대상'
 intro='현재 확정한 HEAD를 우선하고, 공개 한국어 UD 지침의 관계표지를 사전·수정 PropBank·원본 및 통합 구구조와 대조한 결과입니다.'
 body='<div class="hero"><p class="eyebrow">PENN KOREAN · DEPREL ASSESSMENT</p><h1>'+title+'</h1><p>'+intro+'</p></div>'
 lines=['# '+title,'',intro,'']
 lead=[
  '대상은 펜 한국어 112파일·5,010문장·132,041토큰입니다. 통합 Penn에 대응하는 4,990문장과 추가 보존 20문장을 포함하며 원래 파일명·분할·토큰 순서를 유지합니다. 다른 트리뱅크의 관계표지는 이번 작업에 포함하지 않습니다.',
  '현재 HEAD가 공개 지침과 다르면 이미 확정한 핵 방향·구문 범위를 우선합니다. 공개 한국어 UD 지침 사이트는 변경하지 않았습니다. 여기서 지침의 기본 정의와 연구별 수록 예문을 구별합니다.',
  '근거 일치는 정해진 판정 조건에서 하나의 표지를 제안할 수 있다는 뜻입니다. 독립 수작업 정답률이나 완성된 gold 주석을 뜻하지 않습니다. 원래 표지를 그대로 복사하지 않고 구조·형태·사전·기존 의미역의 적용 범위를 확인했습니다.'
 ]
 for p in lead:body+='<p>'+p+'</p>';lines +=[p,'']
 body+='<p><a href="'+GUIDE+'">관계표지의 공개 정의</a> · <a href="guideline-comparison.html">현재 HEAD와 공개 지침의 차이</a></p>'
 lines += ['[공개 관계표지 정의]('+GUIDE+') · [현재 HEAD와 지침의 차이](guideline-comparison.html)','']
 if summary.get('auxiliary_rejudgment'):
  note='보조용언 후보 2,968건은 앞선 단계의 9건과 추가 채택 2,774건, 후속 185건을 거쳐 모두 부착됐습니다. 현재 집계와 마지막 미부착 판정은 새로운 UD 가이드라인에서 확인할 수 있습니다.'
  body+='<p>'+note+' <a href="auxiliary-rejudgment.html">보조용언 재판정 결과</a></p>';lines +=[note,'','[보조용언 재판정 결과](AUXILIARY_REJUDGMENT.md)','']
 body+='<p><a href="new-ud-guidelines.html">현재 기준과 미부착 집계</a> · <a href="OPEN_HEAD_DEPREL_REJUDGMENT.md">마지막 113건의 HEAD·DEPREL 판정</a>. 앞선 단계의 HEAD 유지 검사는 해당 시점의 기록입니다.</p>'
 lines+=['[현재 기준과 미부착 집계](new-ud-guidelines.html) · [마지막 113건의 판정](OPEN_HEAD_DEPREL_REJUDGMENT.md). 앞선 HEAD 유지 검사는 해당 시점의 기록입니다.','']
 body+='<section><h2>전체 분류</h2><div class="table-scroll"><table><thead><tr><th>상태</th><th>토큰 수</th><th>비율</th></tr></thead><tbody>'
 lines += ['## 전체 분류','','| 상태 | 토큰 수 | 비율 |','| --- | ---: | ---: |']
 for status in STATUS:
  n=counts[status];pct=100*n/counts['tokens']
  body+='<tr><th>'+STATUS[status]+'</th><td>'+f'{n:,}'+'</td><td>'+f'{pct:.2f}%'+'</td></tr>'
  lines.append('| '+STATUS[status]+f' | {n:,} | {pct:.2f}% |')
 body+='</tbody></table></div>'
 text=f'근거 일치 제안 중 {summary["supported_vs_original"]["label_retained"]:,}개는 기존 표지를 유지하고, {summary["supported_vs_original"]["label_changed"]:,}개는 다른 표지를 제안합니다. 모든 토큰은 위 세 상태 중 하나에만 속합니다. 문장 전체의 모든 토큰이 근거 일치인 경우는 {summary["sentence_status"]["fully_supported"]:,}문장입니다.'
 body+='<p>'+text+'</p></section>';lines+=['',text,'']
 principles=[
  '사전에서 술어 원형·가능한 항목·문형·논항을 먼저 조회합니다. 어의 후보가 여러 개여도 구문 기능이 같으면 기본 관계표지를 제안할 수 있습니다. 어의의 유일한 확정과 관계표지의 부착 가능성을 구별합니다.',
  '현행 NP-SBJ와 S-SBJ를 구별하여 nsubj와 csubj를 제안합니다. 명사화된 어절의 NOUN 표시만으로 주어절을 명사구 주어로 바꾸지 않습니다. 은/는이나 PropBank A0만으로 주어를 정하지 않습니다.',
  'NP-OBJ는 명사구 목적어로, S-OBJ·S-COMP는 절의 내부 구조와 통제 조건을 따져 판정합니다. 독립 서술이나 자체 주어가 확인되는 선택된 절에는 ccomp를 제안하고, 내포 주어의 필수 통제가 불명확하면 ccomp/xcomp 검토 대상으로 남깁니다.',
  '명사구의 선택된 사격 논항과 부가어에는 기본 obl을 사용할 수 있습니다. 수신자는 격조사만으로 iobj로 정하지 않습니다. 수여·소통 문형과 원본의 수신자 및 별도 대상·내용 논항을 대조하여 iobj를 제안합니다. 사전 미기재 문형 확장이나 기존 역할명의 파생 술어 불일치는 개별 판정에 명시합니다. 의미역 번호를 직접 변환하지 않습니다.',
  '원본·현행 구조가 일치하는 일반명사 결합과 고유명사·동격·격 명사구를 구별합니다. 이름이라는 사실만으로 flat, 나란히 놓였다는 이유만으로 compound를 확정하지 않습니다. 기본 표지를 제안한 경우에도 모든 세부 하위 표지가 확정되었다는 뜻은 아닙니다.',
  '현재 HEAD는 보조용언·인용 기능핵을 대표로 삼습니다. 기능핵이 본용언·인용 내용을 지배하는 내부 간선에 aux·mark를 방향만 뒤집어 붙이지 않습니다. 사전의 선택 문형·원본 범위·현재 주어 조건이 함께 확인되는 보충부에는 xcomp 또는 ccomp를 제안하며, 기존 정의로 정할 수 없는 나머지 내부 간선은 별도 원칙 결정으로 분리합니다. 외부 기능이 명확한 인용절의 표지 어절에는 그 절을 대표하는 ccomp를 제안할 수 있습니다.',
  '마지막 접속항을 대표로 삼는 기존 접속 사슬에는 conj를 제안하되 공개 지침의 첫 접속항 기본 정의와 다른 방향임을 명시합니다. 명사 수식·계사·조사·인용 표지가 한 표면 토큰에 결합되어도 토큰을 나누거나 새 빈 노드를 만들지 않습니다.'
 ]
 body+='<section><h2>판정 기준</h2>';lines+=['## 판정 기준','']
 for p in principles:body+='<p>'+p+'</p>';lines += [p,'']
 body+='</section>'
 if rejudgment:
  rb,rl=recipient_section(rejudgment);body+=rb;lines+=rl
 for status in STATUS:
  body+='<section class="change-group" id="'+status+'"><h2>'+STATUS[status]+'</h2>'
  lines += ['## '+STATUS[status],'','| 유형 | 토큰 수 | 제안 표지 |','| --- | ---: | --- |']
  body+='<div class="table-scroll"><table><thead><tr><th>유형</th><th>토큰 수</th><th>제안 표지</th></tr></thead><tbody>'
  for r in rules:
   if r['status']!=status:continue
   lab=r['label'] or '미확정'
   body+='<tr><th><a href="#'+r['id']+'">'+r['group']+'</a></th><td>'+f'{r["tokens"]:,}'+'</td><td><code>'+lab+'</code></td></tr>'
   lines.append('| '+r['group']+f' | {r["tokens"]:,} | '+lab+' |')
  body+='</tbody></table></div>'
  for r in rules:
   if r['status']!=status:continue
   body+='<article class="example" id="'+r['id']+'"><h3>'+r['group']+'</h3><p>'+r['reason']+'</p>'
   refs=REFS.get(r['id'],[r['label']] if r['label'] else [])
   links=[(t,relations[t]['url']) for t in refs]
   body+='<p>'+' · '.join('<a href="'+url+'">'+t+'</a>' for t,url in links)+'</p>'
   lines += ['', '### '+r['group'],'',r['reason'],'',' · '.join('['+t+']('+url+')' for t,url in links),'']
   x=examples[r['id']][0]
   body+='<p class="sentence">'+ui.esc(x['text'])+'</p><p class="meta"><code>'+x['source_sent_id']+'</code> · '+x['sent_id']+'</p>'
   relation=x['proposed_deprel'] if status=='supported' else '미확정'
   body+='<p><strong>'+ui.esc(x['head_form'])+' ('+str(x['head'])+') → '+ui.esc(x['form'])+' ('+str(x['token_id'])+')</strong> · '+relation+' · 기존 표지 <code>'+x['original_deprel']+'</code></p>'
   if x['candidates'] and status!='supported':body+='<p>검토 후보: '+', '.join('<code>'+t+'</code>' for t in x['candidates'])+'</p>'
   if status=='policy_review' and not x['candidates']:body+='<p>현재 공개 표지 정의에서 자동으로 선택할 수 있는 후보를 확정하지 않았습니다. 현재 HEAD는 유지합니다.</p>'
   lines += [x['text'],'','`'+x['source_sent_id']+'` · '+x['sent_id'],'',f'**{x["head_form"]} ({x["head"]}) → {x["form"]} ({x["token_id"]})** · {relation} · 기존 `{x["original_deprel"]}`','']
   if x['candidates'] and status!='supported':lines += ['검토 후보: '+', '.join('`'+t+'`' for t in x['candidates']),'']
   if status=='policy_review' and not x['candidates']:lines+=['기존 정의에서 자동 선택할 후보를 확정하지 않았습니다. 현재 HEAD는 유지합니다.','']
   ev=[]
   for source,c in x['constituency'].items():
    if c:ev.append(('현행 구구조' if source=='harmonised' else 'Penn 원본')+' · '+('어절' if (c['function_category'] or c['branch']).startswith('@') else str(c['function_category'] or c['branch']))+' · 범위 '+str(c['function_span'] or c['span']))
   for d in x['dictionary']:
    ev.append(str(d['lemma'])+' · '+ui.dictionary_status([d['status']])+' · 후보 문형 '+str(len(d['candidate_frame_ids']))+'개')
    ev.extend(f['frame_id']+' · '+f['pattern'] for f in d.get('example_frames',[]))
   for d in x['dictionary_case_bindings'][:2]:ev.append(d['frame_id']+' · '+d['pattern']+' · '+d['role']+' · '+str(d['selection']))
   for p in x['propbank'][:2]:ev.append('PropBank '+p['roleset']+' · '+p['role']+' · 범위 '+str(p['span'])+' · '+p['annotation_id'])
   body+=('<details><summary>구구조·사전·기존 의미역 근거</summary>'+''.join('<p>'+ui.esc(p)+'</p>' for p in ev)+'</details>' if ev else '<p>HEAD=0을 직접 확인했습니다.</p>')+'</article>'
   lines += ['<details>','<summary>구구조·사전·기존 의미역 근거</summary>','',*['- '+ui.md(p) for p in ev],'','</details>','']
  body+='</section>'
 body+='<section class="change-group"><h2>확정 HEAD와 표지 미결의 구별</h2><p>다음 문장은 HEAD가 이미 확정되어 있습니다. 아래 미확정은 연결 방향의 미결이 아니라 그 간선에 쓸 관계표지의 미결입니다.</p><div class="table-scroll"><table><thead><tr><th>의존소</th><th>현재 HEAD</th><th>제안 표지</th><th>상태</th></tr></thead><tbody>'
 lines += ['## 확정 HEAD와 표지 미결의 구별','','아래 HEAD는 모두 확정되어 있습니다. 미확정은 관계표지에 한정합니다.','','| 의존소 | 현재 HEAD | 제안 표지 | 상태 |','| --- | --- | --- | --- |']
 for x in highlights:
  vals=[x['form']+' ('+str(x['token_id'])+')',x['head_form']+' ('+str(x['head'])+')',x['proposed_deprel'],STATUS[x['status']]]
  body+='<tr>'+''.join('<td>'+ui.esc(v)+'</td>' for v in vals)+'</tr>'
  lines.append('| '+' | '.join(vals)+' |')
 body+='</tbody></table></div></section>'
 output=[
  '기존 11열 값을 그대로 보존하고 12열 DEPREL_PROPOSED를 덧붙였습니다. columns 헤더에도 새 열 이름을 명시합니다. 근거 일치 토큰에는 제안 표지를, 검토 토큰에는 _를 씁니다. 원래 8열 DEPREL과 9열 DEPS도 보존합니다. 따라서 원본과 새 제안을 언제든 대조할 수 있습니다.',
  '파일별 제안 자료, 토큰별 판정, 전체 검토 목록, 사전 용례 연결은 별도 출력 디렉터리에 보관합니다. 사전 사본의 dependency_deprel_examples 표에 출처·split·문장 ID·논항 범위와 후보 문형을 연결했으며 원래 사전 항목과 기존 용례는 보존했습니다.',
  '모든 토큰을 다시 읽어 원래 10열·토큰·분할 보존, 허가된 HEAD 수정 범위, 두 자료층과 판정 원장·사전 예문 및 검토 목록의 대응을 검사했습니다. 이전 HEAD 유지 검사는 해당 시점의 기록입니다. 이러한 검증은 보존·내적 대응 검사이며 언어학적 정답률을 대신하지 않습니다.'
 ]
 candidate_counts=collections.Counter()
 for rule in rules:
  if rule['status']=='supported':continue
  # Counts refer to potential relation families, not disjoint token totals.
  for label in REFS.get(rule['id'],[]):candidate_counts[label]+=rule['tokens']
 body+='<section class="change-group"><h2>공개 관계표지 66개의 검토 범위</h2><p>부착 가능한 제안 수와 검토 유형에서 참조한 표지를 구별합니다. 제안 수 0은 해당 구문이 코퍼스에 없다는 뜻이 아니라, 이번 판정에서 그 표지를 확정하지 않았다는 뜻입니다. 하위 표지는 근거가 있을 때만 제안하며 기본 표지 제안이 모든 세부 차이의 확정을 뜻하지 않습니다.</p><div class="table-scroll"><table><thead><tr><th>표지</th><th>제안 수</th><th>검토 유형에서 참조</th></tr></thead><tbody>'
 lines+=['','## 공개 관계표지 66개의 검토 범위','','0은 코퍼스 부재가 아니라 이번 판정에서 해당 표지를 확정하지 않았음을 뜻합니다. 검토 유형의 참조는 최종 후보 확정과 구별합니다.','','| 표지 | 제안 수 | 검토 유형에서 참조 |','| --- | ---: | --- |']
 for name,relation in sorted(relations.items()):
  n=summary['supported_labels'].get(name,0);status='예' if candidate_counts[name] else '별도 확정 없음'
  body+='<tr><th><a href="'+relation['url']+'">'+name+'</a></th><td>'+f'{n:,}'+'</td><td>'+status+'</td></tr>'
  lines.append('| ['+name+']('+relation['url']+')'+f' | {n:,} | '+status+' |')
 body+='</tbody></table></div></section>'
 body+='<section><h2>출력과 검증</h2>';lines+=['','## 출력과 검증','']
 for p in output:body+='<p>'+p+'</p>';lines +=[p,'']
 body+='<p><a href="DEPREL_ASSESSMENT.md">GitHub 문서</a> · <a href="reports/deprel-assessment.json">유형별 집계</a> · <a href="reports/deprel-assessment-examples.json">예문 근거</a> · <a href="reports/deprel-assessment-validation.json">검증 결과</a> · <a href="INPUTS.md">자료와 재현</a></p></section>'
 lines += ['[웹 문서](deprel-assessment.html) · [집계](reports/deprel-assessment.json) · [예문 근거](reports/deprel-assessment-examples.json) · [검증](reports/deprel-assessment-validation.json) · [자료와 재현](INPUTS.md)','']
 ui.page(out,'deprel-assessment.html',title,body)
 (out/'DEPREL_ASSESSMENT.md').write_text(ui.markdown_document_links('\n'.join(lines)))
 if result is not None:
  local=['# Penn Korean 관계표지 제안과 검토 목록','',
   '현재 HEAD와 판정 표지를 담은 파일별 12열 자료입니다. 원래 DEPREL은 8열, 현재 HEAD는 11열, 판정 DEPREL은 12열입니다. 원래 10열은 보존하고 허가된 HEAD 수정과 파생 head_changes 헤더만 두 자료층에 반영했습니다.','',
   '| 상태 | 토큰 수 |','| --- | ---: |']
  for status in STATUS:local.append('| '+STATUS[status]+f' | {counts[status]:,} |')
  local+=['','12열이 _인 토큰은 review.jsonl에 후보와 이유를 기록했습니다. 원래 8열은 그대로 두고 proposals.jsonl에는 근거 일치 제안만 모았습니다. token-decisions.jsonl은 모든 토큰의 근거를 보존합니다.','',
   f'현재 미확정은 문맥·구조 검토 {counts["context_review"]:,}개와 표기 원칙 결정 {counts["policy_review"]:,}개입니다. 남은 항목의 유형별 수·실제 예문·사전 및 원본 근거는 저장소의 DEPREL_REASSESSMENT.md와 reassessment-summary.json에 정리했습니다. 후속 HEAD 재판정에서는 허가된 범위의 핵을 수정하고 실제 관계표지를 부착했습니다. 현재 결과는 새로운 UD 가이드라인과 OPEN_HEAD_DEPREL_REJUDGMENT.md를 따릅니다.','',
   '이후 남은 3,773건의 재판정과 최신 근거는 저장소의 RESIDUAL_DEPREL_REJUDGMENT.md 및 residual-rejudgment-summary.json에 기록했습니다. 원본·통합 구구조와 세종사전을 먼저 대조하고 수정 PropBank의 기존 역할을 참고했습니다. A0/A1을 주어/목적어에 직접 대응시키거나 조사 하나로 표지를 확정하지 않았습니다. 사전 어의 후보와 구문 관계표지의 확정도도 구별합니다.','',
   '사전 사본 sejong-valency-with-penn-deprel-examples.sqlite의 dependency_deprel_examples에 출처·split·논항 범위·후보 문형·판정 상태를 연결했습니다. 원래 사전 표와 이전 용례는 유지하며 dictionary-validation.json에서 확인할 수 있습니다.','',
   'validation.json은 전체 보존·단일 루트·순환 부재·표지 목록·미결 목록 대응을 검사합니다. 이 검사는 독립 수작업 정답률을 뜻하지 않습니다. 원래 파일 이름과 순서를 그대로 유지하며 train/dev/test로 합치지 않습니다. 공개 한국어 UD 지침과 다른 트리뱅크는 변경하지 않았습니다.','']
  (result/'README.md').write_text('\n'.join(local))
 print('Built the Penn-only DEPREL assessment and explicit review documentation.')
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--result',type=Path);p.add_argument('--out',type=Path,default=ROOT);a=p.parse_args();build(a.result,a.out)
