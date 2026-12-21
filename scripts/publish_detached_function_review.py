#!/usr/bin/env python3
"""Publish the checked Penn detached-case and orphan review, not the corpus."""
import argparse,json,collections
from pathlib import Path
import build_site as ui
from corpus_io import blocks
ROOT=Path(__file__).resolve().parents[1]
TEXT=[('분리 조사와 외부 기능','문장부호 때문에 체언과 분리된 일반 조사·격기능 지표는 외부 지배소 → 조사 → 체언으로 연결한다. 체언의 기존 외부 관계를 조사 토큰이 이어받고 체언에는 case를 부착한다. 격조사 토큰의 native 품사를 바꾸지 않으며 한 어절에 붙은 형태소를 새로 나누지 않는다.'),('내부 관계와 외부 문법 기능','조사 → 체언은 case이고, 상위 술어 → 조사에는 전체 표현의 nsubj·obj·iobj·obl·obl:arg 등을 기록한다. 의의 명사 수식은 외부 nmod, 접속 표현의 외부 기능은 기존 원본 범위를 따른다. 현재 지배소를 이웃 단어로 추정하지 않고 원본 계층과 괄호·인용 범위에서 확인한다.'),('인용·계사·접사의 구별','인용 내용의 ccomp, 명명·평가의 xcomp와 이름 수식의 nmod, 계사 내부 cop는 각 형태의 실제 기능으로 구별한다. 모든 형식형태소에 case를 일괄 적용하지 않는다. ‘직접 관련’됐다고의 됐다고는 단순 조사가 아니라 파생 술어 성분이므로 원본의 어휘적 관련 서술과 compound:lvc 분석을 보존한다. 이 토큰을 별도 인용 조사 고로 잘못 분류하지 않는다. native NOUN인 론·성·식·제 등 어휘 파생 요소는 실제 명사 결합을 보존한다. 당은 표준국어대사전의 접미사 기술을 보존하면서 현재 native PAU와 격기능 표현의 대표 선택을 구별해 기록한다.'),('뒤 대응 항과 orphan','orphan을 유지하기 전에 뒤에 같은 역할의 구와 실제 공유 술어가 있는지 확인한다. 원본 주어·목적어·선택 논항은 해당 술어에 연결하고 명사 내부의 수량·수식은 보존한다. 뒤 수량구가 다른 명사구를 수식하면 앞 수량구도 그 실제 명사 내부 범위와 비교한다. 뒤 술어라는 이유만으로 서로 다른 생략을 하나로 합치지 않는다.')]
def render(d,site):
 c=d['counts'];title='분리 형식형태소와 orphan 재점검';lines=['# '+title,'',f"분리 형식형태소 후보 {c['punctuation_boundary_functions_audited']:,}개와 기존 orphan 3개를 사전·Penn 원본·수정 PropBank로 점검했습니다. {c['affected_sentences']:,}문장 {c['changed_rows']:,}행에서 HEAD {c['HEAD_cells_changed']:,}셀·DEPREL {c['DEPREL_cells_changed']:,}셀을 수정했습니다.",''];body='<p>'+ui.esc(lines[2])+'</p>'
 for name,text in TEXT:lines+=['## '+name,'',text,''];body+='<h2>'+name+'</h2><p>'+ui.esc(text)+'</p>'
 lines+=['## 적용 집계','','| 항목 | 건수 |','| --- | ---: |','| 일반 분리 조사·격기능 지표의 방향 수정 | 761 |','| 이미 기능핵인 로·으로의 내부 case | 34 |','| 뒤 대응 항에 따른 논항·정도 성분 수정 | 4행 |','| 기존 orphan을 해소한 행 | 2 |','| 원본 보존 orphan | 1 |',''];body+='<h2>적용 집계</h2><ul><li>일반 분리 지표761건의 두 간선을 수정했습니다.</li><li>이미 기능핵인 로·으로34건은 내부 표지만 case로 맞췄습니다.</li><li>비타민 예문3행을 판정해 기존 orphan2행을 해소했습니다. 원본 orphan9행도 재검토해 총재직은의 명사 경유 연결1행을 추가 수정했습니다. 원본 보존 orphan1행은 유지합니다.</li></ul>'
 for e in d['examples']:
  lines+=['## '+e['source_sent_id'],'',e['text'],'', 'split: '+e['split'],'','| 의존소 | 현재 HEAD | 현재 관계 |','| --- | --- | --- |'];body+='<h2><code>'+e['source_sent_id']+'</code></h2><p>'+ui.esc(e['text'])+'</p><p>split: '+e['split']+'</p><table><tr><th>의존소</th><th>현재 HEAD</th><th>관계</th></tr>'
  for r in e['rows']:
   vals=[r['form']+'_'+str(r['token_id']),r['head_form']+'_'+str(r['head']),r['label']];lines.append('| '+' | '.join(vals)+' |');body+='<tr>'+''.join('<td>'+ui.esc(x)+'</td>' for x in vals)+'</tr>'
  body+='</table><p>'+ui.esc(e['reason'])+'</p>';lines+=['',e['reason'],'']
 text='원래10열·토큰·ID·split·구구조·기존 의미역과 사전의 원래 항목·예문을 보존했습니다. 원본 보존 Penn3건의 구구조를 변경하지 않았습니다. 보호된 예문의 로가 지배하는 체언 내부 표지만 case로 맞추고 생략의 외부 orphan·HEAD는 유지했습니다. 모든 변경 행과 현재 사전 예문이 일치하며 직전 자료의 정확 복원·전체 단일 루트·순환 부재를 확인했습니다. 그래프·보존 검증은 독립 수작업 주석 정확도와 다릅니다.'
 lines+=['## 보존과 검증','',text,'','[새로운 UD 가이드라인](NEW_UD_GUIDELINES.md) · [집계·검증](reports/detached-function-review.json)'];body+='<h2>보존과 검증</h2><p>'+ui.esc(text)+'</p><p><a href="NEW_UD_GUIDELINES.md">새로운 UD 가이드라인</a> · <a href="reports/detached-function-review.json">집계·검증</a></p>'
 (site/'DETACHED_FUNCTION_REVIEW.md').write_text(ui.markdown_document_links('\n'.join(lines)+'\n'));ui.page(site,'detached-function-review.html',title,body)
def collect(result,site):
 ids={'310004.fid.utf8-s00001':[4,8],'302002.fid.utf8-s00029':[8,10],'320001.fid.utf8-s00018':[10,13,17,21,23,25],'320005.fid.utf8-s00040':[11,13,27],'302001.fid.utf8-s00027':[3,4,7,8,9,10]};examples=[];ps=list(map(json.loads,(result/'detached-function-rejudgment.jsonl').open()))
 for path in (result/'data').glob('*.conllu'):
  for h,rs in blocks(path):
   sid=h['source_sent_id']
   if sid not in ids:continue
   rows=[]
   for i in ids[sid]:
    r=rs[i-1];g=int(r[10]);rows.append({'token_id':i,'form':r[1],'head':g,'head_form':rs[g-1][1] if g else 'ROOT','label':r[11]})
   reason='외부 기능을 분리 지표가 이어받고 실제 체언 핵을 case로 지배한다.'
   if sid=='320001.fid.utf8-s00018':reason='원본은 두께가를 NP-SBJ, 배를 NP-ADV로 기록한다. 두껍다의 문형과 뒤 사람들은·2.1 배가 및 두꺼워졌다를 확인해 주어·정도 성분을 실제 술어에 직접 연결했다. native 배가의 주격 형태를 이유로 원본 NP-ADV를 주어로 재해석하지 않았다.'
   if sid=='302001.fid.utf8-s00027':reason='원본 orphan을 해소한 기존 obj 표지만으로 완료라 보지 않고 실제 지배소까지 점검했다. IMF 총재직은과 뒤 세계은행 총재직은은 모두 실제 맡아의 obj이며 유럽인이·미국인이는 같은 본용언의 nsubj이다. 앞 목적어가 주어 유럽인이에 매달린 연결을 직접 맡아로 고쳤다.'
   if sid=='320005.fid.utf8-s00040':reason='사용자가 원본 보존을 확정한 첫 NP-COMP와 빈 VV는 뒤 볼 수 있다의 modal/인용 영역과 구별한다. 외부 로→정부를의 orphan을 보존하며 빈 술어를 추가하거나 고정 유형을 강제하지 않았다.'
   examples.append({'source_sent_id':sid,'split':h['split'],'text':h['text'],'rows':rows,'reason':reason})
 c=json.loads((result/'detached-function-rejudgment-summary.json').read_text());c={k:v for k,v in c.items() if not k.startswith('before_') and k!='new_dictionary_link_keys'};d={'counts':c,'validation':json.loads((result/'detached-function-validation.json').read_text()),'examples':examples,'scope':'Penn only; unchanged raw constituency and existing semantic roles. KLUE implementation is a separate task.'};(site/'reports/detached-function-review.json').write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n');render(d,site)
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--result',type=Path);p.add_argument('--site',type=Path,default=ROOT);a=p.parse_args()
 if a.result:collect(a.result,a.site)
 else:render(json.loads((a.site/'reports/detached-function-review.json').read_text()),a.site)
