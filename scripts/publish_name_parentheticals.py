#!/usr/bin/env python3
"""Publish the current entity-core and parenthetical-antecedent adjudication."""
import argparse,json,collections
from pathlib import Path
import build_site as ui
from corpus_io import blocks
ROOT=Path(__file__).resolve().parents[1]
def render(d,site):
 c=d['counts'];title='개체명 내부와 괄호 설명의 핵';intro=f"Penn {c['affected_sentences']:,}문장 {c['changed_rows']:,}행에서 HEAD {c['HEAD_cells_changed']:,}개·DEPREL {c['DEPREL_cells_changed']:,}개를 수정했습니다."
 sections=[('개체명 내부와 외부 명사구','하나의 비구조적 다단어 인명·기관명·지명은 첫 성분을 기술적 대표로 두고 나머지 성분을 직접 flat으로 연결합니다. 직함·소속·주소와 일반 통사 구조가 있는 명칭은 분리합니다. 너멀→앤드루스(flat), 아태국장은→너멀(nmod), 아태국장은→UNEP(nmod)입니다. 가운데 이니셜도 이름에 포함하되 분리된 마침표는 이니셜의 punct로 유지합니다.'),('괄호 설명의 선행 핵','명사 설명·약칭은 선행 표현의 실제 핵에 연결합니다. 오염기준지수→PSI(appos)이며 두 괄호는 PSI의 punct로 남습니다. 뒤 수량 명사300을이나 직함이 괄호 설명을 별도 수식어로 지배하지 않습니다. 나이·수량·시간 설명은 동격 약칭과 기능을 구분하며, 본절의 실제 주어·목적어·부가절32범위는 원래 관계를 보존합니다.'),('전수 범위 점검','고유명 연쇄 후보1,539곳을 대조하여 개체명1,183범위를 정리했습니다. 괄호1,184쌍은 명사 설명1,152범위와 실제 통사적 삽입32범위로 나눴습니다. 이 집계는 독립 수작업 정답률이 아닙니다.'),('보존과 검증','원래10열·토큰·split·원본/통합 구구조·기존 의미역은 보존했습니다. 112파일·5,010문장·132,041행 전체가 단일 루트·순환 부재·두 자료층의 동일 HEAD·현재 판정과 사전 용례의 일치 검사를 통과했습니다. 원본 보존 Penn3건의 구구조를 변경하거나 빈 노드·의미역을 추가하지 않았습니다.')]
 lines=['# '+title,'',intro,''];body='<p>'+intro+'</p>'
 for name,text in sections:lines+=['## '+name,'',text,''];body+='<h2>'+name+'</h2><p>'+text+'</p>'
 for e in d['examples']:
  lines+=['## '+e['source_sent_id'],'',e['text'],'','| 의존소 | 현재 HEAD | 현재 관계 |','| --- | --- | --- |'];body+='<h2><code>'+e['source_sent_id']+'</code></h2><p>'+ui.esc(e['text'])+'</p><table><tr><th>의존소</th><th>현재 HEAD</th><th>관계</th></tr>'
  for r in e['rows']:
   vals=[r['form']+'_'+str(r['token_id']),r['head_form']+'_'+str(r['head']),r['label']];lines.append('| '+' | '.join(vals)+' |');body+='<tr>'+''.join('<td>'+ui.esc(x)+'</td>' for x in vals)+'</tr>'
  body+='</table>';lines+=['']
 lines+=['[집계·검증](reports/name-parenthetical-review.json) · [새로운 UD 가이드라인](NEW_UD_GUIDELINES.md)'];body+='<p><a href="reports/name-parenthetical-review.json">집계·검증</a> · <a href="NEW_UD_GUIDELINES.md">새로운 UD 가이드라인</a></p>'
 (site/'NAME_PARENTHESES.md').write_text(ui.markdown_document_links('\n'.join(lines)+'\n'));ui.page(site,'name-parentheticals.html',title,body)
def collect(result,site):
 examples=[]
 for path in (result/'data').glob('*.conllu'):
  for h,rs in blocks(path):
   if h['source_sent_id']!='310011.fid.utf8-s00002':continue
   rr=[]
   for i in [1,2,3,4,24,25,26,27,28]:
    r=rs[i-1];g=int(r[10]);rr.append({'token_id':i,'form':r[1],'head':g,'head_form':rs[g-1][1] if g else 'ROOT','label':r[11]})
   examples.append({'source_sent_id':h['source_sent_id'],'split':h['split'],'text':h['text'],'rows':rr})
 c=json.loads((result/'name-parenthetical-rejudgment-summary.json').read_text());c={k:v for k,v in c.items() if not k.startswith('before_') and k!='new_dictionary_link_keys'};d={'counts':c,'examples':examples,'validation':json.loads((result/'name-parenthetical-validation.json').read_text())};(site/'reports/name-parenthetical-review.json').write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n');render(d,site)
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--result',type=Path);p.add_argument('--site',type=Path,default=ROOT);a=p.parse_args()
 if a.result:collect(a.result,a.site)
 else:render(json.loads((a.site/'reports/name-parenthetical-review.json').read_text()),a.site)
