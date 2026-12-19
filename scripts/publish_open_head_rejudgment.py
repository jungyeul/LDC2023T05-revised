#!/usr/bin/env python3
"""Publish compact evidence for the 113 final Penn dependency decisions."""
import argparse,csv,json
from pathlib import Path
import build_site as ui
ROOT=Path(__file__).resolve().parents[1]
def compact(p):
 return {**{k:p[k] for k in ['source_sent_id','sent_id','split','token_id','form','previous_head','previous_head_form','previous_deprel','head','head_form','label','kind','target','reason','text','original_span','original_category','dictionary_frame_status']},'dictionary':p['all_dictionary_candidates'],'source_scope':p['original_context'],'stdict_references':[{'query':d['query'],'status':d['status'],'references':[{k:r[k] for k in ['word_no','headword','url','pos','sense_example_id'] if k in r} for r in d['references']]} for d in p['stdict_evidence']],'existing_PropBank':[{k:r[k] for k in ['roleset','label','argument_tokens','lexical_predicate'] if k in r} for r in p['existing_PropBank'][:3]]}
def build(result,out,work=None):
 r=json.loads((result/'open-head-rejudgment-summary.json').read_text());v=json.loads((result/'open-head-validation.json').read_text());assert v['passed'];ps=list(map(json.loads,(result/'open-head-rejudgment.jsonl').open()));examples=[]
 preferred={('303001.fid.utf8-s00002',7),('316009.fid.utf8-s00014',27),('320005.fid.utf8-s00040',11)}
 for name in r['target_by_type']:
  xs=[p for p in ps if p['target'] and p['kind']==name];examples.append(compact(min(xs,key=lambda p:(len(p['text']),p['source_sent_id'],p['token_id']))))
 for p in ps:
  if (p['source_sent_id'],p['token_id']) in preferred and not any((e['source_sent_id'],e['token_id'])==(p['source_sent_id'],p['token_id']) for e in examples):examples.append(compact(p))
 public={k:value for k,value in r.items() if not k.startswith('before_') and k not in {'new_dictionary_link_keys','head_output_relative_to_deprel'}};public.update(examples=examples,validation=v,stage='authorized_HEAD_and_DEPREL_repairs_after_frozen_HEAD_adjudication')
 reports=out/'reports';reports.mkdir(exist_ok=True);(reports/'open-head-rejudgment.json').write_text(json.dumps(public,ensure_ascii=False,indent=2)+'\n')
 lines=['# 마지막 113건의 HEAD·DEPREL 판정','',f'미부착 113건 모두를 판정하여 현재 미부착은 **0건**입니다. 이 중 HEAD 수정은 {r["target_HEAD_changes"]}건이고 나머지 14건은 기존 HEAD를 유지했습니다. 연결의 일관성을 위해 동반 {r["companion_repairs"]}건도 수정했으며, 이 중 HEAD 수정은 {r["companion_HEAD_changes"]}건입니다. 총 147개 토큰의 판정·변경을 각각 기록했습니다.','',
 '먼저 세종사전의 술어와 가능한 문형을 확인하고, 표준국어대사전의 실제 항목·품사·문법 정보, Penn 원본의 범위·문법 기능·공백, 수정 PropBank의 기존 주석을 대조했습니다. 사전 어의의 유일 확정과 구문 관계 판정을 구별했습니다. 문형 후보를 단일 정답 어의로 간주하거나 의미역 번호를 DEPREL로 자동 치환하지 않았습니다.','',
 '원래 10열은 그대로이고 수정 HEAD는 11열, 해당 HEAD의 관계표지는 12열에 기록했습니다. 기존 11열 자료층에도 같은 HEAD를 반영했습니다. 표면 토큰·형태소·품사·ID·split·원본 구구조·기존 의미역은 보존했습니다. 빈 노드나 PropBank 주석을 추가하지 않았습니다. HEAD 수정 전 단계의 보존 검사는 해당 시점의 기록으로 유지합니다.','',
 '## 유형별 판정','','| 유형 | 최초 미부착 |','| --- | ---: |']
 for k,n in r['target_by_type'].items():lines.append(f'| {r["type_names"][k]} | {n} |')
 lines+=['','| 부착 표지 | 최초 미부착 대상 |','| --- | ---: |']
 for k,n in r['target_by_relation'].items():lines.append(f'| `{k}` | {n} |')
 lines+=['','## 적용 기준','',
 '- **부가절·명사형 부가어:** 절이면 advcl, 시간·장소·근거 등의 명사형 범위이면 obl을 사용합니다. 인접한 다른 부가어나 명사를 기계적으로 핵으로 삼지 않고 원본의 선택·부가 범위를 확인합니다. 공통 범위는 마지막 접속항의 현재 핵에 연결하고 국소 범위는 해당 서술에 둡니다.',
 '- **생략절:** 원본에서 술어가 비어 있고 핵심 논항이 남은 경우 명시된 주어, 주어가 없으면 명시된 목적어를 절의 대표로 승격합니다. 병렬 대표는 conj, 그 아래 직접 남은 다른 논항·부가어는 orphan으로 구별하며 내부 명사구 관계는 유지합니다. 실제 명사 술어는 생략절과 구별합니다. 출력에 빈 술어를 만들지 않습니다.',
 '- **대등접속과 인용:** 마지막 접속항의 핵을 유지하고 실제 접속 표지는 cc로 구별합니다. 보고 내용의 병렬 S와 인용 표지가 직접 취하는 내용의 ccomp는 다릅니다. 마지막 인용 구성의 표지가 대등접속의 기술적 핵일 수 있습니다.',
 '- **명사·기능 표현:** 관형절은 실제 명사 핵에 연결하고, 분리된 조사를 명사 핵으로 잘못 취급하지 않습니다. 신-구경제는 신(경제)와 구경제의 접속 생략으로 해석하여 conj로 기록하며 경제라는 토큰은 추가하지 않습니다.',
 '- **인명·직함:** 이름 내부 flat, 소속 기관 nmod, 약칭 appos, 이전 직함의 전 det를 구별합니다. 전의 관형사 어의는 표준국어대사전 실제 항목에서 확인했습니다.',
 '- **사전 기술과 구성 해석:** -뿐만 아니라의 대등 기능은 아니다·뿐의 사전 기술과 실제 병렬 문맥을 결합한 판정입니다. 사전이 해당 전체 구성을 독립 문형으로 제시한다고 주장하지 않습니다. 가능하어지다는 조회용으로 가능해지다를 복원하고 가능하다·지다도 조회하며 원래 형태소열은 보존합니다.','',
 '생략 표현의 orphan은 [UD의 생략 관계 원칙](https://universaldependencies.org/u/dep/orphan.html)을 참고합니다. 접속핵과 기능핵 방향은 현재 한국어 자료의 채택 기준을 따르며 보편 UD의 첫 접속항 핵 기본값과 구별합니다.','',
 '## 대표 예문','','화살표는 **핵 → 의존소**입니다. 원래 HEAD(7열), 직전 수정 HEAD(11열), 현재 HEAD를 구별합니다.']
 for e in examples:
  lines += ['',f'### {e["head_form"]}_{e["head"]} → {e["form"]}_{e["token_id"]} · `{e["label"]}`','',e['text'],'',f'`{e["source_sent_id"]}` · {e["split"]}', '',f'직전 핵: {e["previous_head_form"]}_{e["previous_head"]} · 직전 표지: `{e["previous_deprel"]}`','',e['reason'],'']
  for d in e['dictionary'][:2]:
   lines.append('- 세종사전 '+d['lemma']+' · '+d['status'])
   for f in d.get('example_frames',[])[:1]:lines.append('- 후보 문형 `'+f['frame_id']+'` · '+f['pattern'])
  refs=[x for q in e['stdict_references'] for x in q['references']];seen=set()
  for ref in refs:
   if ref['word_no'] in seen:continue
   if len(seen)>=3:break
   seen.add(ref['word_no']);lines.append('- [표준국어대사전 '+ref['headword']+']('+ref['url']+') · '+ref['pos'])
 lines+=['','## 사전 예문과 검증','',
 '전체 원장 open-head-rejudgment.jsonl에는 147건의 출처·split·원본 논항 범위·사전 항목·가능 문형·기존 의미역·표준국어대사전 식별자와 판정 이유를 남겼습니다. 사전 사본의 head_deprel_repair_examples와 dependency_deprel_examples에 같은 용례를 연결하고, 확인된 어휘 항목의 dependency_examples에도 출처와 범위를 추가했습니다. 원래 사전 항목·예문은 보존했습니다.','',
 f'112파일·5,010문장·132,041행을 검증했습니다. 모든 문장에 단일 루트가 있고 순환은 없습니다. 실제 11·12열, 두 자료층과 판정 원장이 일치하며 미부착은 0입니다. 변경 전 자료와 토큰 판정 기록을 정확히 복원하여 원래 10열과 수정 대상 밖 관계의 보존을 확인했습니다. 현재 원래 HEAD와 다른 것은 {r["current_original_to_revised_HEAD_differences"]:,}행이며 이번 단계의 HEAD 수정 129건과 구별합니다.','',
 '원본 보존이 확정된 Penn 3문장은 구구조·문법 기능·계층을 유지했습니다. 이 중 320005.fid.utf8-s00040의 의존관계는 명시된 목적어를 생략절 대표로 사용하며 빈 노드를 추가하지 않습니다. 남은 미부착 0건은 현재 기준에 따른 판정 완료를 뜻하며 독립적인 주석 정확도 100%를 뜻하지 않습니다. 공개 k-ud-deprel 사이트는 변경하지 않았습니다.','',
 '[새로운 UD 가이드라인](NEW_UD_GUIDELINES.md) · [집계와 검증](reports/open-head-rejudgment.json) · [재현 절차](INPUTS.md)','']
 (out/'OPEN_HEAD_DEPREL_REJUDGMENT.md').write_text(ui.markdown_document_links('\n'.join(lines)))
 if work:
  fields=['source_sent_id','sent_id','split','token_id','form','target','previous_head','previous_head_form','previous_deprel','head','head_form','label','kind','reason','dictionary_frame_status','text']
  with (work/'decisions.csv').open('w',encoding='utf-8-sig',newline='') as f:w=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore');w.writeheader();w.writerows(ps)
 print(json.dumps({k:r[k] for k in ['targets','remaining','target_HEAD_changes','companion_repairs']},ensure_ascii=False))
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--result',type=Path,required=True);p.add_argument('--out',type=Path,default=ROOT);p.add_argument('--work',type=Path);a=p.parse_args();build(a.result,a.out,a.work)
