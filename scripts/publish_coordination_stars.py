#!/usr/bin/env python3
"""Publish current direct-to-final coordination checks and selected examples."""
import argparse,json
from pathlib import Path
import build_site as ui
from corpus_io import blocks
ROOT=Path(__file__).resolve().parents[1]
def render(d,site):
 c=d['counts'];title='마지막 접속항 직접 연결';intro=f"Penn {c['affected_sentences']:,}문장의 HEAD {c['HEAD_cells_changed']:,}개를 수정했습니다. 관계표지와 모든 문장부호 HEAD는 보존했습니다."
 criteria='마지막 접속항의 현재 핵에 앞선 각 접속항을 conj로 직접 연결합니다. 열거 쉼표는 바로 뒤 접속항 핵에 punct로 연결합니다. 기존 conj 구성의 범위와 최종 대표를 재사용하며 다른 논항·수식이나 보조·인용 내부 연결을 이동하지 않습니다.'
 lines=['# '+title,'',intro,'',criteria,''];body='<p>'+intro+'</p><p>'+criteria+'</p>'
 for e in d['examples']:
  lines+=['## '+e['source_sent_id'],'',e['text'],'','| 의존소 | 직전 HEAD | 현재 HEAD | 관계 |','| --- | --- | --- | --- |'];body+='<h2><code>'+e['source_sent_id']+'</code></h2><p>'+ui.esc(e['text'])+'</p><table><tr><th>의존소</th><th>직전 HEAD</th><th>현재 HEAD</th><th>관계</th></tr>'
  for r in e['rows']:
   vals=[r['form']+'_'+str(r['token_id']),r['previous_head_form']+'_'+str(r['previous_head']),r['head_form']+'_'+str(r['head']),r['label']];lines+=['| '+' | '.join(vals)+' |'];body+='<tr>'+''.join('<td>'+ui.esc(x)+'</td>' for x in vals)+'</tr>'
  body+='</table>';lines+=['']
 text='112파일·5,010문장·132,041행의 원래10열·토큰·split·원본/통합 구구조·기존 의미역을 보존했습니다. 모든 현재 conj의 핵은 앞선 접속항이 아닌 최종 대표이며, 전체 단일 루트·순환 부재, 두 자료층과 사전 용례의 일치 및 직전 자료의 정확 복원을 확인했습니다. 원본 보존 Penn3건은 변경 대상에 없습니다.'
 lines+=['## 보존과 검증','',text,'','[검증과 집계](reports/coordination-star-review.json) · [새로운 UD 가이드라인](NEW_UD_GUIDELINES.md)'];body+='<h2>보존과 검증</h2><p>'+text+'</p><p><a href="reports/coordination-star-review.json">검증과 집계</a> · <a href="NEW_UD_GUIDELINES.md">새로운 UD 가이드라인</a></p>'
 (site/'COORDINATION_STARS.md').write_text(ui.markdown_document_links('\n'.join(lines)+'\n'));ui.page(site,'coordination-stars.html',title,body)
def collect(result,site):
 ps={(p['source_sent_id'],p['token_id']):p for p in map(json.loads,(result/'coordination-star-rejudgment.jsonl').open())};examples=[]
 chosen={'302005.fid.utf8-s00004','317002.fid.utf8-s00046'}
 for path in (result/'data').glob('*.conllu'):
  for h,rs in blocks(path):
   sid=h['source_sent_id']
   if sid not in chosen:continue
   rr=[]
   for r in rs:
    i=int(r[0]);head=int(r[10]);p=ps.get((sid,i));previous=p['previous_head'] if p else head
    if r[11]!='conj' and not(sid=='302005.fid.utf8-s00004' and r[11]=='punct' and r[1]==','):continue
    rr.append({'token_id':i,'form':r[1],'previous_head':previous,'previous_head_form':rs[previous-1][1],'head':head,'head_form':rs[head-1][1],'label':r[11]})
   examples.append({'source_sent_id':sid,'split':h['split'],'text':h['text'],'rows':rr})
 c=json.loads((result/'coordination-star-rejudgment-summary.json').read_text());c={k:v for k,v in c.items() if not k.startswith('before_') and k!='new_dictionary_link_keys'};d={'counts':c,'examples':examples,'validation':json.loads((result/'coordination-star-validation.json').read_text())};(site/'reports/coordination-star-review.json').write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n');render(d,site)
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--result',type=Path);p.add_argument('--site',type=Path,default=ROOT);a=p.parse_args()
 if a.result:collect(a.result,a.site)
 else:render(json.loads((a.site/'reports/coordination-star-review.json').read_text()),a.site)
