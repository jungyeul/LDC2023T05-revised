#!/usr/bin/env python3
"""Export compact, selected evidence; keep the full Penn/dictionary audit private."""
import argparse,collections,json
from pathlib import Path
import build_site as ui
ROOT=Path(__file__).resolve().parents[1]
NAMES={'nominal_structure_review':'명사 결합·인명·직함','scope_review':'연결 범위·문법 기능','control_review':'선택절·통제','aux_intra_eojeol':'한 어절 내부 보조 구성','ellipsis_review':'생략·단편·삽입','fixed_expression_review':'의존명사·고정 표현','nominal_predicative_complement':'명사 보어','aux_selected_control_review':'결정·통제 보조 구성','function_word_review':'분리된 문법·파생 성분','aux_construction_review':'추측·대조 보조 구성'}
def compact(p):
 return {**{k:p[k] for k in ['source_sent_id','sent_id','split','token_id','form','head','head_form','text','status','proposed_deprel','group','reason','original_span','original_category','original_parent','dictionary_frame_status']},'dictionary':p['governing_dictionary'],'construction_dictionary':p['construction_dictionary'],'dictionary_references':[{'query':t['query'],'status':t['status'],'references':[{'headword':e['headword'],'url':e['url'],'word_no':e['word_no'],'pos':e['pos']} for e in t['references'][:2]]} for t in p['stdict_evidence']],'existing_PropBank':p['existing_PropBank'][:2]}
def build(result,out):
 report=json.loads((result/'residual-rejudgment-summary.json').read_text());plan=list(map(json.loads,(result/'residual-rejudgment.jsonl').open()));v=json.loads((result/'residual-rejudgment-validation.json').read_text());assert v['passed']
 preferred={('302000.fid.utf8-s00006',11),('302001.fid.utf8-s00022',11),('302003.fid.utf8-s00025',23),('306002.fid.utf8-s00055',9),('308011.fid.utf8-s00006',7),('303001.fid.utf8-s00026',12)}
 examples=[compact(p) for p in plan if (p['source_sent_id'],p['token_id']) in preferred]
 remaining=[]
 for name in report['remaining_groups']:
  xs=[p for p in plan if p['status']!='supported' and p['group']==name]
  # One original clause and one lexical-unit mismatch, where present.
  remaining.extend(compact(p) for p in sorted(xs,key=lambda p:(len(p['text']),p['source_sent_id'],p['token_id']))[:2])
 public={k:report[k] for k in ['targets','supported','remaining','by_relation','by_initial_rule','remaining_groups','raw_Penn_constituency_verification','stdict_queries','all_dictionary_queries_retrieved','all_HEADs_preserved','new_empty_nodes','new_PropBank_roles','existing_public_k_ud_guideline_modified']}
 public.update(type_names=NAMES,examples=examples,remaining_examples=remaining,validation=v)
 (out/'reports/residual-rejudgment.json').write_text(json.dumps(public,ensure_ascii=False,indent=2)+'\n')
 lines=['# 남은 DEPREL 3,773건의 사전·원본 재판정','',f"{report['supported']:,}건에 표지를 부착했고 {report['remaining']:,}건은 현재 HEAD에서 원본 관계를 확정하기 어려워 `_`로 보존했습니다. 대상 밖 표지와 모든 HEAD·원래 11열·문장 헤더는 그대로입니다. 이 수는 판정·보존 검사의 결과이며 독립적인 주석 정확도가 아닙니다.",'','| 최초 검토 유형 | 대상 | 부착 | 남음 |','| --- | ---: | ---: | ---: |']
 for typ,c in report['by_initial_rule'].items():lines.append(f"| {NAMES[typ]} | {c['targets']:,} | {c['supported']:,} | {c['remaining']:,} |")
 lines+=['','## 판정 기준','','술어의 원형과 본용언·보조용언 여부를 확인한 뒤 세종사전의 가능한 항목·문형을 먼저 조회합니다. 표준국어대사전의 실제 품사·문법·용례, Penn 원본의 범주·논항·계층, 수정 PropBank의 기존 주석을 대조합니다. 사전 어의의 유일 확정과 구문 관계의 판정을 구별하며 의미역 번호를 관계표지로 자동 치환하지 않습니다.','',
 '선택절과 부가절, 병렬 서술, 실제 의존명사 내부 관형절을 구별합니다. 필수 통제가 확인된 경우만 xcomp를 사용하고 주어가 생략되었다는 사실만으로 통제를 추정하지 않습니다. 원본 NP-COMP 전체를 xcomp로 바꾸지 않으며 수량·증감 정도는 obl로 구별합니다.','',
 '인명·직함의 비구조적 연쇄는 flat, 국가·기관 소속은 nmod로 구별합니다. 현재 직함 쪽 HEAD를 보존한 flat은 보편 UD의 첫 성분 핵 기본값과 다릅니다. 원본 CV·VV 안의 복합 술어, 사전이 확인하는 파생, 일반 명사 수식·수량·병렬·동격을 구별합니다. compound는 단순한 의미적 관련성이나 붙여쓰기만으로 부착하지 않습니다.','',
 '한 표면 어절 내부 보조 구성 171건은 현재 두 행을 유지한 내부 ccomp입니다. 어절을 합치거나 XPOS를 바꾸지 않았으며, 한 어절로 표시하면 이 내부 간선은 없어집니다. 추가 보조 구성 14건도 사전과 원본의 보충부를 확인해 판정했습니다. 이전 인용 내부 1,374건과 보조용언 2,774건의 판정은 보존했습니다.','',
 '생략은 원본에 있는 공백과 잔여 성분의 실제 관계로 판정합니다. 배경절·괄호절이라는 이유로 orphan을 쓰지 않으며 생략된 술어를 출력에 추가하지 않습니다.','',
 '현재 HEAD가 원본의 다른 절 내부 논항이나 부사·관형사·분리 조사·멀리 떨어진 명사를 가리키는 경우, nmod·advcl·conj·dep로 불일치를 숨기지 않습니다. 원본의 범위와 가능한 사전 문형을 남기고 HEAD 유지 조건에서 표지를 보류합니다.','',
 '## 대표 판정','','화살표는 HEAD → 의존소입니다.']
 for p in examples+remaining:
  lines += ['',f"### {p['head_form']}_{p['head']} → {p['form']}_{p['token_id']} · `{p['proposed_deprel']}`",'',p['text'],'',f"`{p['source_sent_id']}` · {p['split']}",'',p['reason'],'']
  for d in p['dictionary'][:1]:
   lines.append('- 세종사전 '+d['lemma']+' · '+d['status'])
   for f in d.get('example_frames',[])[:1]:lines.append('- 후보 문형 `'+f['frame_id']+'` · '+f['pattern'])
 lines+=['','## 사전 연결과 검증','','전체 판정 원장 residual-rejudgment.jsonl과 decisions.csv에는 출처·split·논항 범위·가능 문형·두 사전 근거·기존 의미역·판정 사유를 보존했습니다. 현재 `_`는 review.jsonl/csv와 새로운 UD 가이드라인의 unassigned.csv에 일대일 대응합니다. 사전 사본의 residual_relation_examples에 3,773건 모두를 연결하고 dependency_deprel_examples에도 최신 표지를 반영했습니다. 원래 사전 항목·예문과 기존 PropBank 주석은 보존했습니다.','',
 '112파일·5,010문장·132,041행을 다시 읽었습니다. 원래 11열과 HEAD·헤더 보존, 대상 밖 표지 불변, 수정 전 자료와 판정 기록의 정확 복원, 단일 루트·순환 부재, 실제 12열과 원장 및 검토 목록의 대응을 확인했습니다. 원본 Penn .fid와 수정 PropBank에 보존된 PARSE도 5,010문장 전체에서 일치합니다. 공개 k-ud-deprel 사이트는 변경하지 않았습니다.','',
 '[현재 지침](new-ud-guidelines.html) · [집계와 대표 근거](reports/residual-rejudgment.json) · [자료와 재현](INPUTS.md)','']
 if (result/'open-head-rejudgment-summary.json').exists():
  public['stage']='historical_frozen_HEAD_stage_before_authorized_repairs'
  public['current_unassigned_after_subsequent_HEAD_repairs']=0
  (out/'reports/residual-rejudgment.json').write_text(json.dumps(public,ensure_ascii=False,indent=2)+'\n')
  lines[2:2]=['**앞선 HEAD 유지 단계의 기록입니다. 이후 마지막 113건도 HEAD·DEPREL을 재판정하여 현재 미부착은 0건입니다.** [후속 판정과 변경 근거](OPEN_HEAD_DEPREL_REJUDGMENT.md)','']
  lines=[x.replace('## 대표 판정','## 그 단계의 대표 판정·보류 사례').replace('현재 `_`는 review.jsonl/csv와 새로운 UD 가이드라인의 unassigned.csv에 일대일 대응합니다.','그 단계의 `_` 113건은 후속 HEAD 재판정에서 모두 처리했으며 현재 검토 목록은 비어 있습니다.') for x in lines]
 (out/'RESIDUAL_DEPREL_REJUDGMENT.md').write_text(ui.markdown_document_links('\n'.join(lines)))
 print(json.dumps({k:report[k] for k in ['targets','supported','remaining','remaining_groups']},ensure_ascii=False))
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--result',type=Path,required=True);p.add_argument('--out',type=Path,default=ROOT);a=p.parse_args();build(a.result,a.out)
