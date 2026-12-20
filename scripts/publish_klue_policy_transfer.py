#!/usr/bin/env python3
"""Publish current Penn application evidence without distributing the corpus."""
import argparse,collections,json
from pathlib import Path
import build_site as ui
ROOT=Path(__file__).resolve().parents[1]
NAMES={'title_subtitle':'앞 제목과 뒤 부제','title_delimiters':'전체 제목의 짝 부호','title_external_dependents':'전체 제목의 수식·격','split_copula_head':'분리 계사 기능핵','copular_complement':'계사 내부 명사 서술','shared_overt_predicate':'실제 공유 술어의 논항','first_scope':'첫의 의미적 수식 범위','quotation_scope':'병렬 인용의 외부 연결'}
EXAMPLES=[('303000.fid.utf8-s00051',[3,5,7,9]),('303003.fid.utf8-s00003',[14,16]),('308004.fid.utf8-s00015',[11,12,15,16]),('303001.fid.utf8-s00022',[14]),('310002.fid.utf8-s00062',[2,19,24,29,35]),('320003.fid.utf8-s00008',[9])]
def render(report,site):
 c=report['counts'];title='공통 구성 기준의 Penn 적용';lines=['# '+title,'','KLUE에서 확정한 구성 기준을 실제 Penn 원본·세종사전·표준국어대사전·수정 PropBank와 대조해 적용했습니다. KLUE의 개별 문장을 Penn의 정답으로 복사하지 않고 해당 구성과 범위를 확인했습니다.','',f"{c['affected_sentences']}문장·{c['changed_rows']}행에서 HEAD {c['HEAD_cells_changed']}셀, DEPREL {c['DEPREL_cells_changed']}셀을 수정했습니다. 원래 HEAD 대비 현재 차이는 {c['current_original_to_revised_HEAD_differences']:,}행이며 이번 단계의 수정 셀 수와 다릅니다.",'','## 구성별 적용','', '| 유형 | 수정 행 |','| --- | ---: |']
 body='<p>KLUE에서 확정한 구성 기준을 Penn의 사전·원본·기존 의미역과 대조해 적용했습니다. 개별 문장을 복사하지 않고 구성과 범위를 확인합니다.</p><p>'+ui.esc(lines[4])+'</p><table><thead><tr><th>유형</th><th>수정 행</th></tr></thead><tbody>'
 for k,n in c['by_type'].items():lines.append('| '+NAMES[k]+' | '+str(n)+' |');body+='<tr><th>'+NAMES[k]+'</th><td>'+str(n)+'</td></tr>'
 body+='</tbody></table>'
 rules=[('실제 공유 술어','같은 실제 술어의 대응 주어·목적어·사격 논항은 각각 그 술어에 직접 연결합니다. 진짜 명사구 접속·명사 술어·다른 내포 술어의 생략을 구별합니다. 앞 논항을 임의의 절 핵으로 승격하거나 빈 술어를 추가하지 않습니다.'),('분리 계사','독립 이다 변이형이 기능핵이며 그 내부 명사 서술 성분에 cop를 부착합니다. 계사 → 명사 서술 성분의 방향은 보편 UD cop 방향과 다른 채택입니다. 계사의 주어·사격 논항과 인용·명명 표지의 내용을 전부 cop로 바꾸지 않습니다. 한 어절의 계사는 나누지 않습니다.'),('앞 제목과 뒤 부제','콜론·대시 뒤 부분이 부제이면 앞 주제목이 전체 핵이고 부제는 appos입니다. 전체 제목의 부호·수식·분리 격은 앞 제목에 연결하며 부제 내부 구조는 보존합니다. 숫자 범위·모델명·고유명 내부 하이픈은 제외합니다.'),('첫의 의미 범위','첫은 실제 순서가 매겨지는 명사구의 핵을 수식합니다. Penn의 첫 포함 50토큰에서 첫 방문국인 이탈리아의 첫 1행만 수정했습니다. 가장 가까운/오른쪽 명사에 일괄 연결하거나 결합형을 나누지 않습니다.')]
 for name,text in rules:lines+=['','## '+name,'',text];body+='<h2>'+name+'</h2><p>'+ui.esc(text)+'</p>'
 lines+=['','## 실제 Penn 예문',''];body+='<h2>실제 Penn 예문</h2>'
 for e in report['examples']:
  lines+=['','### '+e['source_sent_id'],'',e['text'],'', 'split: '+e['split'],'','| 의존소 | 직전 HEAD·표지 | 현재 HEAD·표지 |','| --- | --- | --- |'];body+='<article><h3><code>'+e['source_sent_id']+'</code></h3><p>'+ui.esc(e['text'])+'</p><p>split: '+e['split']+'</p><table><tr><th>의존소</th><th>직전 HEAD·표지</th><th>현재 HEAD·표지</th></tr>'
  for r in e['rows']:
   vals=[r['form']+'_'+str(r['token_id']),r['previous_head_form']+'_'+str(r['previous_head'])+' · '+r['previous_deprel'],r['head_form']+'_'+str(r['head'])+' · '+r['label']];lines.append('| '+' | '.join(vals)+' |');body+='<tr>'+''.join('<td>'+ui.esc(v)+'</td>' for v in vals)+'</tr>'
  body+='</table><p>직전 열은 이번 기준 적용 직전의 판정입니다. 최초 원래 HEAD·DEPREL은 자료의 7·8열에 계속 보존합니다.</p>'
  for f in e['frames'][:3]:v=f['frame_id']+' · '+f['pattern'];lines.append('- 사전 후보 '+v);body+='<p>사전 후보 <code>'+ui.esc(v)+'</code></p>'
  refs=e['stdict_references']
  if refs:
   lines.append('- 표준국어대사전 실제 확인: '+', '.join('['+r['headword']+']('+r['url']+')' for r in refs));body+='<p>실제 확인 항목: '+', '.join('<a href="'+ui.esc(r['url'])+'">'+ui.esc(r['headword'])+'</a>' for r in refs)+'</p>'
  body+='</article>'
 lines+=['','## 원본 보존과 검증','','공유 술어 후보 60문장 중 52문장을 수정했습니다. 나머지에서는 진정한 명사구 접속, 다른 술어의 생략, 비대칭 명사 서술 또는 이미 적절한 연결을 보존했습니다.']
 body+='<h2>원본 보존과 검증</h2><p>'+lines[-1]+'</p><ul>'
 for e in report['preserved']:
  text=e['source_sent_id']+' · '+e['reason'];lines.append('- '+text);body+='<li>'+ui.esc(text)+'</li>'
 body+='</ul>'
 proof='전체 112파일·5,010문장·132,041행에서 단일 루트·순환 부재·두 층의 HEAD 일치·미부착 0건을 확인했습니다. 원래 10열·토큰·ID·split·구구조·기존 PropBank를 보존했고 모든 수정186행을 사전 사본의 예문에 연결했습니다. 역변환으로 직전 자료와 근거 기록의 정확 복원을 확인했습니다. 사용자 확정 Penn 원본 보존 3건도 그대로입니다. 사전 어의는 가능한 문형 후보로 기록하며 유일 어의 확정이나 독립적인 주석 정확도 평가로 제시하지 않습니다.'
 lines+=['',proof,'','[새로운 UD 가이드라인](NEW_UD_GUIDELINES.md) · [적용 집계와 검증](reports/klue-policy-transfer.json) · [지침 사이트](https://jungyeul.github.io/k-deprel/)'];body+='<p>'+ui.esc(proof)+'</p><p><a href="NEW_UD_GUIDELINES.md">새로운 UD 가이드라인</a> · <a href="reports/klue-policy-transfer.json">적용 집계와 검증</a> · <a href="https://jungyeul.github.io/k-deprel/">지침 사이트</a></p>'
 (site/'KLUE_POLICY_TRANSFER.md').write_text(ui.markdown_document_links('\n'.join(lines)+'\n'));ui.page(site,'klue-policy-transfer.html',title,body)
def collect(result,site):
 from corpus_io import blocks
 ps=list(map(json.loads,(result/'klue-policy-transfer-rejudgment.jsonl').open()));spec=json.loads((ROOT/'resources/klue-policy-penn-adjudications.json').read_text());proof=json.loads((result/'klue-policy-transfer-validation.json').read_text());counts=json.loads((result/'klue-policy-transfer-rejudgment-summary.json').read_text());counts={k:v for k,v in counts.items() if not k.startswith('before_') and k!='new_dictionary_link_keys'};index={h['source_sent_id']:(h,r) for p in (result/'data').glob('*.conllu') for h,r in blocks(p)};examples=[]
 for sid,ids in EXAMPLES:
  h,rs=index[sid];selected=[p for p in ps if p['source_sent_id']==sid and p['token_id'] in ids];assert selected
  rows=[];frames=[];refs=[]
  for p in selected:
   rows.append({**{k:p[k] for k in ['token_id','form','previous_head','previous_deprel','head','head_form','label','kind','reason']},'previous_head_form':rs[p['previous_head']-1][1] if p['previous_head'] else 'ROOT'})
   for d in p['all_dictionary_candidates']:
    for f in d.get('example_frames',[]):
     if p['kind'] in {'split_copula_head','copular_complement'} and not f['frame_id'].startswith('va:이다:'):continue
     if f not in frames:frames.append(f)
   for q in p['stdict_evidence']:
    for r in q.get('references',[]):
     r={k:r[k] for k in ['word_no','headword','url'] if k in r}
     if r not in refs:refs.append(r)
  examples.append({'source_sent_id':sid,'split':h['split'],'text':h['text'],'rows':rows,'frames':frames,'stdict_references':refs})
 report={'counts':counts,'validation':proof,'examples':examples,'preserved':[r for r in spec['reviews'] if r['group']=='source_predicate_sharing' and r['status']=='preserve'],'scope':'Reviewed Penn transfer only; no KLUE or old public k-ud-deprel edits; no full corpus distributed.'}
 (site/'reports/klue-policy-transfer.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n');render(report,site)
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--result',type=Path);p.add_argument('--site',type=Path,default=ROOT);a=p.parse_args()
 if a.result:collect(a.result,a.site)
 else:render(json.loads((a.site/'reports/klue-policy-transfer.json').read_text()),a.site)
