#!/usr/bin/env python3
"""Revise only basic dependency HEAD on fixed harmonised Penn surface tokens.

Keep original CoNLL-U columns (FORM adopts the harmonised spelling where present)
and append HEAD_REVISED. Do not assign new DEPREL, UPOS, XPOS, FEATS, or DEPS.
Read dictionaries first; retain lexical uncertainty and nonlocal SRL references.
"""
from __future__ import annotations
import argparse,collections,difflib,functools,hashlib,json,re,sqlite3,sys,unicodedata
from dataclasses import dataclass,field
from pathlib import Path
from urllib.parse import unquote
from corpus_io import blocks

ROOT=Path(__file__).resolve().parents[1]
PRED={'VERB','ADJ','AUX'}
NOM={'NOUN','PROPN','PRON','NUM'}
PHRASES={'TOP','S','VP','NP','PP','ADVP','ADJP','PRN','X','INTJ'}
PROTECTED={'310002.fid.utf8-s00035','320002.fid.utf8-s00042','320005.fid.utf8-s00040'}


def jd(x):return json.dumps(x,ensure_ascii=False,separators=(',',':'))
def norm(s):return ''.join(unicodedata.normalize('NFC',s).replace('*PLUS*','+').replace('-LRB-','(').replace('-RRB-',')').split())

def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()


@dataclass
class Node:
    label:str
    children:list=field(default_factory=list)
    parent:object=None
    ids:tuple=()
    head:int=0


def tree_from_rows(rows,fields=(7,8)):
    stack=[];roots=[];leaves={};nodes=[]
    for r in rows:
        idx=int(r[0]);left,right=r[fields[0]],r[fields[1]]
        for lab in re.findall(r'\(([^\s()]+)',left):
            v=Node(lab,parent=stack[-1] if stack else None)
            if stack:stack[-1].children.append(v)
            else:roots.append(v)
            stack.append(v);nodes.append(v)
        assert stack,(idx,'missing_preterminal')
        leaf=Node('@'+str(idx),parent=stack[-1],ids=(idx,),head=idx)
        stack[-1].children.append(leaf);leaves[idx]=leaf
        for _ in re.findall(r'\)',right):
            v=stack.pop();v.ids=tuple(i for c in v.children for i in c.ids)
    assert not stack and len(roots)==1
    assert roots[0].ids==tuple(range(1,len(rows)+1))
    return roots[0],nodes,leaves


def category(n):return n.label.split('-')[0]


class Groups:
    def __init__(self):self.parent={}
    def find(self,a):
        self.parent.setdefault(a,a)
        if self.parent[a]!=a:self.parent[a]=self.find(self.parent[a])
        return self.parent[a]
    def union(self,a,b):self.parent[self.find(a)]=self.find(b)
    def components(self):
        z=collections.defaultdict(set)
        for a in list(self.parent):z[self.find(a)].add(a)
        return list(z.values())


def ancestry_cycle(heads,dependent,governor):
    seen={dependent};x=governor
    while x:
        if x in seen:return True
        seen.add(x);x=heads.get(x,0)
    return False


def change(heads,why,d,h,evidence):
    if d==h or ancestry_cycle(heads,d,h):return False
    heads[d]=h;why[d]=evidence;return True


def local_clause(leaf):
    v=leaf.parent
    while v:
        if category(v)=='S':return v
        v=v.parent
    return None


def relative_reference(pred,arg,leaves,adnominal=False):
    if not leaves:return False
    if adnominal and arg>pred:
        v=leaves[pred].parent
        while v:
            if category(v)=='NP' and arg in v.ids:return True
            if category(v)=='S':break
            v=v.parent
    clause=local_clause(leaves[pred])
    if not clause or arg in clause.ids:return False
    p=clause.parent
    while p:
        if category(p)=='NP' and arg in p.ids:return True
        if category(p)=='S':break
        p=p.parent
    return False


def srl_spans(rows,column):
    stack=[];out=[]
    for r in rows:
        i=int(r[0]);cell=r[column]
        if cell in {'_','-'}:continue
        for lab in re.findall(r'\(([^()*]+)',cell):stack.append((lab,i))
        for _ in re.findall(r'\)',cell):
            if not stack:raise ValueError(('unbalanced_srl',i,cell))
            lab,start=stack.pop();out.append((lab,list(range(start,i+1))))
    assert not stack
    return out


def align_pb(pbrows,targetrows):
    nonempty=[r for r in pbrows if r[3]!='-NONE-']
    a=[norm(r[1]) for r in nonempty];b=[norm(r[1]) for r in targetrows]
    mapping={};unmatched=[];discrepancies=[]
    matcher=difflib.SequenceMatcher(None,a,b,autojunk=False)
    for tag,i,j,k,l in matcher.get_opcodes():
        if tag=='equal':
            for ar,br in zip(nonempty[i:j],targetrows[k:l]):mapping[int(ar[0])]=[int(br[0])]
        elif j-i==l-k and tag=='replace':
            # One original FORM is explicitly unavailable; native morphology can
            # still identify the row without moving its neighbours.
            for ar,br in zip(nonempty[i:j],targetrows[k:l]):
                if ar[2]==br[2] and ar[3]==br[4]:mapping[int(ar[0])]=[int(br[0])]
                elif j-i==l-k==1 and i>0 and j<len(a) and k>0 and l<len(b) and ar[3]==br[4]:
                    mapping[int(ar[0])]=[int(br[0])]
                    discrepancies.append({'source':ar[:4],'target':br[:5],'basis':'unique_one_to_one_position_between_exact_left_and_right_anchors','lexical_identity':'not_inferred_from_position'})
                else:unmatched.append({'source':ar[:4],'target':br[:5]})
        elif tag=='replace' and ''.join(a[i:j])==''.join(b[k:l]):
            sa=0;sb=0;aranges=[];branges=[]
            for ar,text in zip(nonempty[i:j],a[i:j]):aranges.append((sa,sa+len(text),int(ar[0])));sa+=len(text)
            for br,text in zip(targetrows[k:l],b[k:l]):branges.append((sb,sb+len(text),int(br[0])));sb+=len(text)
            for lo,hi,ai in aranges:mapping[ai]=[bi for x,y,bi in branges if max(x,lo)<min(y,hi)]
        else:unmatched.append({'operation':tag,'source':a[i:j],'target':b[k:l]})
    return mapping,unmatched,discrepancies


class Dictionary:
    def __init__(self,path):
        self.path=path;self.db=sqlite3.connect('file:'+str(path)+'?mode=ro',uri=True);self.db.row_factory=sqlite3.Row;self.cache={}
    def lookup(self,lemma):
        if lemma not in self.cache:
            e=[dict(r) for r in self.db.execute('select * from entries where lemma=?',(lemma,))]
            ff=[]
            for row in self.db.execute('select * from frames where lemma=?',(lemma,)):
                f=dict(row);f['arguments']=[dict(x) for x in self.db.execute('select * from arguments where frame_id=?',(f['frame_id'],))];ff.append(f)
            self.cache[lemma]={'lemma':lemma,'status':'entry_with_frames' if ff else 'entry_without_frames' if e else 'predicate_absent','entries':e,'frames':ff}
        return self.cache[lemma]


def citations(lemma,xpos):
    forms=[unquote(x) for x in lemma.split('+')];tags=xpos.split('+');out=[]
    for i,t in enumerate(tags):
        if t in {'VV','VJ','XSV','XSJ','VX'}:
            out.append(''.join(forms[:i+1])+'다')
    if 'CO' in tags:out.append('이다')
    return list(dict.fromkeys(out))


def validate(heads,n):
    errors=[]
    roots=[i for i,h in heads.items() if h==0]
    if len(roots)!=1:errors.append({'type':'root_count','roots':roots})
    for i in range(1,n+1):
        h=heads.get(i)
        if not isinstance(h,int) or h<0 or h>n or h==i:errors.append({'type':'head_range_or_self','id':i,'head':h});continue
        seen=set();j=i
        while j:
            if j in seen:errors.append({'type':'cycle','id':i});break
            seen.add(j);j=heads.get(j,0)
    return errors


# No constituent-to-dependency projection is used as the starting analysis.
# Original HEADs remain authoritative unless a local change has explicit support.

def raw_tree(rows,mapping,n):
    stack=[];roots=[];nodes=[];leaves={}
    for r in rows:
        cell=r[6]
        if cell in {'_','-'}:continue
        for label in re.findall(r'\(([^\s()*]+)',cell):
            v=Node(label,parent=stack[-1] if stack else None)
            if stack:stack[-1].children.append(v)
            else:roots.append(v)
            stack.append(v);nodes.append(v)
        if not stack:raise ValueError(('raw_parse_without_parent',r[0]))
        ids=tuple(mapping.get(int(r[0]),[]))
        leaf=Node('@'+r[0],parent=stack[-1],ids=ids)
        stack[-1].children.append(leaf)
        for i in ids:leaves[i]=leaf
        for _ in re.findall(r'\)',cell):
            v=stack.pop();v.ids=tuple(dict.fromkeys(i for c in v.children for i in c.ids))
    assert not stack and len(roots)==1,'raw_bracket_balance'
    assert roots[0].ids==tuple(range(1,n+1)),('raw_yield',roots[0].ids,n)
    return roots[0],nodes,leaves


def depth(v):
    z=0
    while v.parent:z+=1;v=v.parent
    return z


def interval(v):return [min(v.ids),max(v.ids)] if v.ids else []


def function(v):
    for role in ['SBJ','OBJ','COMP','ADV','TPC','PRD']:
        if role in v.label.split('-')[1:]:return role
    return None


def lexical_inventory(analysis,witnesses,dictionary):
    lookups={};lexical=set();auxiliary=set()
    for i,a in analysis.items():
        tags=a['xpos'].split('+');cs=citations(a['lemma'],a['xpos'])
        if 'VX' in tags:auxiliary.add(i)
        if any(t in tags for t in {'VV','VJ','XSV','XSJ','CO'}):lexical.add(i)
        nominal_projection=False
        for _,nodes,leaves in witnesses.values():
            v=leaves.get(i)
            while v and v.parent:
                v=v.parent
                if v.label in {'VV','VJ','LV'}:nominal_projection=True;break
                if category(v) in {'S','VP','ADJP'}:break
        if nominal_projection and a['upos'] in NOM and not cs:
            cs=[a['lemma'].replace('+','')+'하다'];lexical.add(i)
        if cs or a['upos'] in PRED:
            lookups[i]=[dictionary.lookup(x) for x in cs] if cs else [{'lemma':None,'status':'grammatical_predicate_or_unrecovered_stem','entries':[],'frames':[]}]
    return lexical,auxiliary,lookups


def anchors(v,lexical,auxiliary,include_aux=False,top=True):
    if not v.ids:return set()
    if v.label.startswith('@'):return set(v.ids)&(lexical|(auxiliary if include_aux else set()))
    if not top:
        if category(v) in {'NP','PP','ADVP','PRN','INTJ'}:
            # A copular eojeol can head an NP-shaped predicate projection.
            # Do not lose that predicate simply because its phrasal label is NP.
            copulas=set(i for i in v.ids if i in lexical and i not in auxiliary)
            if category(v)=='NP' and len(v.ids)==1:return copulas
            return set()
        if category(v)=='S' and function(v) in {'SBJ','OBJ','COMP','ADV'}:return set()
    out=set()
    for c in v.children:out.update(anchors(c,lexical,auxiliary,include_aux,False))
    return out


def unique_span_head(ids,heads,analysis):
    ids=set(ids)
    ext=[i for i in ids if heads[i] not in ids and analysis[i]['upos'] not in {'PUNCT','SYM'}]
    return ext[0] if len(ext)==1 else None


def argument_support(ids,witness,lexical,auxiliary):
    root,nodes,leaves=witness;ids=set(ids)
    exact=[v for v in nodes if set(v.ids)==ids and category(v) in PHRASES]
    if not exact:return {'status':'no_exact_constituent','licensed_predicates':[]}
    exact.sort(key=lambda v:(function(v) is not None,depth(v)),reverse=True)
    argument=exact[0];child=argument;parent=argument.parent
    while parent:
        siblings=[c for c in parent.children if c is not child]
        candidates=set()
        for v in siblings:candidates.update(anchors(v,lexical,auxiliary,False,False))
        if candidates:
            return {'status':'explicit_constituent_domain','argument_category':argument.label,
                    'argument_span':interval(argument),'function':function(argument),
                    'governing_domain':parent.label,'governing_span':interval(parent),
                    'licensed_predicates':sorted(candidates)}
        # Do not escape a selected clause when its own predication is opaque.
        if category(parent)=='S' and function(parent) in {'SBJ','OBJ','COMP','ADV'}:break
        child=parent;parent=parent.parent
    return {'status':'no_local_predicate','argument_category':argument.label,'function':function(argument),'licensed_predicates':[]}


def coordination_support(a,b,witness,predicate):
    root,nodes,leaves=witness
    common=[v for v in nodes if a in v.ids and b in v.ids]
    if not common:return None
    v=min(common,key=lambda v:(len(v.ids),-depth(v)))
    ca=next((c for c in v.children if a in c.ids),None);cb=next((c for c in v.children if b in c.ids),None)
    if ca is None or cb is None or ca is cb:return None
    if predicate:
        for c in [ca,cb]:
            if category(c) in {'NP','PP','ADVP','PRN'}:return None
            if category(c)=='S' and function(c) in {'SBJ','OBJ','COMP','ADV'}:return None
    elif category(v)!='NP':return None
    return {'domain':v.label,'span':interval(v),'branches':[ca.label,cb.label]}


def reroot_component(heads,why,members,representative,evidence):
    """Reverse only the existing internal path; do not flatten or move dependents."""
    members=set(members)
    exits=[i for i in members if heads[i] not in members]
    if len(exits)!=1:return False
    top=exits[0];parent=heads[top];path=[representative]
    while path[-1]!=top:
        h=heads[path[-1]]
        if h not in members or h in path:return False
        path.append(h)
    if len(path)==1:return True
    revised=heads.copy();revised[representative]=parent
    for a,b in zip(path,path[1:]):revised[b]=a
    if validate(revised,len(heads)):return False
    for i in members:
        if heads[i]!=revised[i]:heads[i]=revised[i];why[i]=evidence
    return True


def orient_auxiliary(heads,why,inner,aux,evidence):
    parent=heads[inner]
    if parent==aux:return True
    candidate=heads.copy();candidate[inner]=aux;candidate[aux]=parent
    if validate(candidate,len(heads)):return False
    for token,rule in [(inner,'auxiliary_internal_edge'),(aux,'auxiliary_external_edge')]:
        if heads[token]!=candidate[token]:heads[token]=candidate[token];why[token]={'rule':rule,**evidence}
    return True


def dictionary_frame_support(evidence,role,argument_rows):
    frames=[f for e in evidence for f in e['frames']]
    if not frames:return []
    supported=[]
    for f in frames:
        pat=f['pattern']
        if role=='OBJ':ok=bool(re.search(r'-(?:을|를)',pat))
        elif role=='SBJ':ok=bool(re.search(r'N0-(?:이|가)',pat))
        elif role=='COMP':ok=('S' in pat or any(x in pat for x in ['-에','-로','-이','-와']))
        else:ok=False
        if ok:supported.append(f['frame_id'])
    return sorted(set(supported))


QUOTATION_PAIRS={'“':'”','‘':'’','「':'」','『':'』','〈':'〉','《':'》','"':'"',"'":"'",'`':"'",'``':"''"}
QUOTATIVE_FORMS={'고','라고','이라고','며','면서','면서도','라며','라면서','이라며','이라면서','는','라는','이라는','이란','란','이라','이라고만','였다는','이었다고'}


def nonquoting_apostrophes(rows):
    out=set()
    for k in range(len(rows)-4):
        if rows[k][1]==rows[k+3][1]=="'" and rows[k+2][1]=='-' and re.fullmatch(r'\d{2}',rows[k+1][1]) and re.fullmatch(r'\d{2}',rows[k+4][1]):
            out.update([int(rows[k][0]),int(rows[k+3][0])])
    return out


def paired_quotations(rows):
    stack=[];pairs=[];nonquotes=nonquoting_apostrophes(rows)
    for row in rows:
        i=int(row[0]);f=row[1]
        if i in nonquotes:continue
        if stack and f==stack[-1][1]:
            left,_=stack.pop();pairs.append((left,i))
        elif f in QUOTATION_PAIRS:stack.append((i,QUOTATION_PAIRS[f]))
    return pairs


def quotation_constituency(left,right,pred,witness,analysis):
    _,nodes,_=witness;inside={i for i in range(left+1,right) if analysis[i]['upos'] not in {'PUNCT','SYM'}}
    common=[v for v in nodes if left in v.ids and right in v.ids]
    if not common:return None
    domain=min(common,key=lambda v:(len(v.ids),-depth(v)))
    clauses=[v for v in nodes if pred in v.ids and category(v) in {'S','VP','ADJP'} and inside<=set(v.ids) and set(v.ids)<=set(range(left+1,right))]
    if category(domain) not in {'S','VP','ADJP'} and not clauses:return None
    return {'enclosing_domain':domain.label,'enclosing_span':interval(domain),'clause_projection':min(clauses,key=lambda v:len(v.ids)).label if clauses else domain.label}


def quotation_selection(pred,marker,governor,witness,allow_nominal=False):
    _,nodes,_=witness
    common=[v for v in nodes if pred in v.ids and governor in v.ids]
    if not common:return None
    v=min(common,key=lambda v:(len(v.ids),-depth(v)))
    inner=next((x for x in v.children if pred in x.ids),None)
    outer=next((x for x in v.children if governor in x.ids),None)
    if inner is None or outer is None or inner is outer or marker not in inner.ids:return None
    if category(inner) not in ({'S','VP','ADJP','NP'} if allow_nominal else {'S','VP','ADJP'}):return None
    return {'selecting_domain':v.label,'selecting_span':interval(v),'quotation_branch':inner.label,'quotation_span':interval(inner),'governor_branch':outer.label}


def apply_quotation_heads(rows,analysis,heads,why,witnesses,lexical,auxiliary,lookups,pb_roles,candidate_records=None,reviewed_nominal=None):
    events=[];journal=[]
    required=['original_penn']+(['harmonised'] if 'harmonised' in witnesses else [])
    for left,right in paired_quotations(rows):
        content=[i for i in range(left+1,right) if analysis[i]['upos'] not in {'PUNCT','SYM'}]
        if not content:continue
        marker=right+1
        named_review=(reviewed_nominal or {}).get(marker)
        is_name=bool(named_review and named_review['decision']=='name_title_or_quoted_expression')
        pred=named_review['internal_predicate'] if is_name else content[-1]
        if is_name:
            assert pred in content and unique_span_head(content,{i:int(r[6]) for i,r in enumerate(rows,1)},analysis)==pred,'name_quotation_original_head_changed'
        tags=analysis[pred]['xpos'].split('+')
        has_marker=marker<=len(rows) and rows[marker-1][1] in QUOTATIVE_FORMS
        mtags=set(analysis[marker]['xpos'].split('+')) if has_marker else set()
        finite=pred in lexical|auxiliary and any(t.startswith('EF') for t in tags)
        scope={key:quotation_constituency(left,right,pred,w,analysis) for key,w in witnesses.items()}
        joint_scope=all(scope.get(k) for k in required)
        governor=heads[pred];seen={pred}
        while governor and governor not in seen and (left<=governor<=right or (has_marker and governor==marker) or analysis[governor]['upos'] in {'PUNCT','SYM'}):
            seen.add(governor);governor=heads[governor]
        copular=has_marker and ('CO' in mtags or (analysis[pred]['upos'] in NOM and rows[marker-1][1].startswith(('이라','라','이란','란'))))
        source_review=(reviewed_nominal or {}).get(marker)
        if source_review:
            assert has_marker and source_review['pair']==[left,right] and source_review['internal_predicate']==pred and source_review['external_governor']==governor,'nominal_quote_review_scope_changed'
            assert source_review['form']==rows[marker-1][1] and source_review['predicate_form']==rows[pred-1][1] and source_review['external_form']==rows[governor-1][1],'nominal_quote_review_form_changed'
            assert int(rows[pred-1][6])==source_review['expected_original_predicate_head'] and int(rows[marker-1][6])==source_review['expected_original_marker_head'],'nominal_quote_review_HEAD_changed'
            assert copular or is_name,'reviewed_content_missing_copular_evidence'
        selection={key:quotation_selection(pred,marker,governor,w,(copular or is_name) and (key!='original_penn' or bool(source_review))) for key,w in witnesses.items()} if has_marker and governor else {}
        joint_selection=bool(selection) and all(selection.get(k) for k in required)
        if source_review:
            assert joint_selection and selection['original_penn']['quotation_branch']==source_review['original_quotation_branch'],'nominal_quote_review_source_structure_changed'
        functional=bool(mtags&{'CO','PAD','ECS','PAN','EAN'}) or (mtags=={'PAU'} and finite and joint_scope)
        original_marker_head=int(rows[marker-1][6]) if has_marker else None
        original_chain=has_marker and int(rows[pred-1][6])==marker and original_marker_head==governor
        bound=has_marker and (left<=original_marker_head<=right or original_chain)
        accepted_marker=has_marker and functional and bound and joint_selection and ((finite and joint_scope) or copular or is_name or (joint_scope and pred in lexical|auxiliary))
        kind='nominal_name' if is_name else 'nominal_complement' if source_review and source_review['decision']=='nominal_label_or_evaluation_complement' else 'verbal_finite' if finite and joint_scope else 'copular_nominal' if copular else 'source_supported_predication'
        if has_marker and candidate_records is not None:
            candidate_records.append({'pair':[left,right],'marker':marker,'form':rows[marker-1][1],
                'internal_predicate':pred,'external_governor':governor,'marker_tags':analysis[marker]['xpos'],
                'predicate_kind':kind if accepted_marker else None,'native_tag_discrepancy_source_clause':bool(accepted_marker and mtags=={'PAU'}),
                'status':'accepted' if accepted_marker else 'topic_particle_preserved' if mtags=={'PAU'} else 'nominal_or_partial_quote_without_clausal_selection_preserved',
                'constituency':selection,'dictionary':lookups.get(marker,[]),'source_review':source_review})
        if not accepted_marker and not (finite and joint_scope):continue
        if accepted_marker and (copular or is_name):
            for key,w in witnesses.items():
                if scope.get(key):continue
                v=next((v for v in sorted(w[1],key=lambda v:(len(v.ids),-depth(v))) if left in v.ids and right in v.ids and marker in v.ids and category(v) in PHRASES),None)
                assert v is not None
                scope[key]={'enclosing_domain':v.label,'enclosing_span':interval(v),'clause_projection':'source_reviewed_name_title_NP' if kind=='nominal_name' else 'source_reviewed_nominal_complement' if kind=='nominal_complement' else 'native_copular_nominal_predication','selection':selection[key]}
        ev={'pair':[left,right],'final_predicate':pred,'predicate_kind':kind,'constituency':scope,'markers':[]}
        for mark in [left,right]:
            before=heads[mark]
            if before!=pred:
                evidence={'rule':'quotation_marks_to_final_predicate','pair':[left,right],'final_predicate':pred,'predicate_kind':kind,'constituency':scope}
                if not change(heads,why,mark,pred,evidence):raise ValueError(('quotation_mark_cycle',left,right,pred))
                journal.append({'token_id':mark,'form':rows[mark-1][1],'before_quotation_head':before,'revised_head':pred,'basis':evidence})
        if accepted_marker:
            marker_scope={key:next(({'domain':v.label,'span':interval(v)} for v in sorted(w[1],key=lambda v:(len(v.ids),-depth(v))) if left in v.ids and right in v.ids and marker in v.ids and category(v) in PHRASES),None) for key,w in witnesses.items()}
            assert all(marker_scope.get(k) for k in required)
            dictionary=[]
            for token in sorted({pred,marker,governor}|set((source_review or {}).get('context_predicates',[]))):
                for entry in lookups.get(token,[]):
                    dictionary.append({'predicate_token':token,'function':'quoted_predicate_or_nominal_head' if token==pred else 'quotative_or_copula' if token==marker else 'external_selection' if token==governor else 'name_quotation_context','lemma':entry['lemma'],'status':entry['status'],'entry_ids':[q['entry_id'] for q in entry['entries']],'candidate_frame_ids':[f['frame_id'] for f in entry['frames']]})
            supporting_roles=[{'annotation_id':r['annotation_id'],'roleset':r['roleset'],'label':r['label']} for r in pb_roles if r['lexical_predicate']==governor and pred in r['argument_tokens']]
            marker_ev={'token_id':marker,'form':rows[marker-1][1],'governor':governor,'internal_predicate':pred,'external_governor':governor,'selecting_predicate':governor if governor in lexical|auxiliary else None,'source_marker_head':original_marker_head,'source_chain_already_encoded':bool(original_chain),'source_review':source_review,'predicate_kind':kind,'constituency':marker_scope,'external_selection':selection,'dictionary':dictionary,'PropBank':supporting_roles}
            candidate=heads.copy();candidate[marker]=governor;candidate[pred]=marker
            assert not validate(candidate,len(rows)),('quotative_head_not_tree',pred,marker,governor)
            ev['markers'].append(marker_ev)
            for token,target,rule in [(marker,governor,'quotation_marker_to_external_governor'),(pred,marker,'quotation_predicate_under_marker')]:
                before=heads[token]
                if before!=target:
                    evidence={'rule':rule,'pair':[left,right],**marker_ev}
                    if not change(heads,why,token,target,evidence):raise ValueError(('quotation_head_cycle',token,target))
                    journal.append({'token_id':token,'form':rows[token-1][1],'before_quotation_head':before,'revised_head':target,'basis':evidence})
        events.append(ev)
    accepted_reviewed={m['token_id'] for q in events for m in q['markers'] if m.get('source_review')}
    assert accepted_reviewed==set(reviewed_nominal or {}),'nominal_quote_review_not_applied'
    return events,journal



def apply_terminal_punctuation_heads(rows,analysis,heads,why,witnesses,auxgroups,lookups):
    """Attach a finite clause's terminal mark to its supported final auxiliary.

    Incoming lexical arguments, commas, nominal punctuation and source HEADs are
    not rerouted. The preceding finite AUX must be reached through an already
    established lexical/AUX chain in the original and harmonised clause scope.
    """
    edges={inner:aux for inner,aux in auxgroups}
    auxiliaries=set(edges.values());events=[];journal=[]
    required=['original_penn']+(['harmonised'] if 'harmonised' in witnesses else [])
    for row in rows:
        i=int(row[0]);a=analysis[i]
        if a['upos']!='PUNCT' or not any(t in {'SFN','SF'} for t in a['xpos'].split('+')):continue
        pred=i-1
        while pred>0 and analysis[pred]['upos'] in {'PUNCT','SYM'}:pred-=1
        if pred not in auxiliaries or not any(t.startswith('EF') for t in analysis[pred]['xpos'].split('+')):continue
        before=heads[i];chain=[before];seen=set()
        while chain[-1]!=pred and chain[-1] in edges and chain[-1] not in seen:
            seen.add(chain[-1]);chain.append(edges[chain[-1]])
        if chain[-1]!=pred:continue
        scope={key:next(({'domain':v.label,'span':interval(v)}
                         for v in sorted(w[1],key=lambda v:(len(v.ids),-depth(v)))
                         if category(v) in {'S','VP','ADJP'} and set(chain+[i])<=set(v.ids)),None)
               for key,w in witnesses.items()}
        if not all(scope.get(k) for k in required):continue
        dictionary=[{'predicate_token':token,'lemma':entry['lemma'],'status':entry['status'],
                     'entry_ids':[q['entry_id'] for q in entry['entries']],
                     'candidate_frame_ids':[q['frame_id'] for q in entry['frames']]}
                    for token in chain for entry in lookups.get(token,[])]
        event={'token_id':i,'form':row[1],'before_terminal_head':before,
               'final_predicate':pred,'auxiliary_chain':chain,'constituency':scope,
               'dictionary':dictionary,'scope':'finite_clause_terminal_mark'}
        if before!=pred:
            basis={'rule':'terminal_punctuation_to_final_auxiliary',**event}
            if not change(heads,why,i,pred,basis):raise ValueError(('terminal_punctuation_cycle',i,pred))
            journal.append({'token_id':i,'form':row[1],'before_terminal_head':before,'revised_head':pred,'basis':basis})
        events.append(event)
    return events,journal


def apply_reviewed_punctuation(rows,heads,why,witnesses,lookups,items):
    events=[];changes=[]
    for item in items:
        i=item['token_id'];target=item['revised_head']
        assert rows[i-1][1]==item['form'] and int(rows[i-1][6])==item['expected_original_head']
        already_satisfied=heads[i]==target and item['decision']=='repair' and why.get(i,{}).get('rule')=='quotation_marks_to_final_predicate'
        assert heads[i]==item['expected_input_head'] or already_satisfied,('punctuation_review_input_changed',i,heads[i],item)
        scopes={key:next(({'domain':v.label,'span':interval(v)}
                         for v in sorted(w[1],key=lambda v:(len(v.ids),-depth(v)))
                         if i in v.ids and target in v.ids and category(v) in PHRASES),None)
                for key,w in witnesses.items()}
        assert scopes.get('original_penn') and ('harmonised' not in witnesses or scopes.get('harmonised'))
        rawspan=scopes['original_penn']['span']
        dictionary=[{'predicate_token':v,'lemma':e['lemma'],'status':e['status'],
                     'entry_ids':[q['entry_id'] for q in e['entries']],
                     'candidate_frame_ids':[q['frame_id'] for q in e['frames']]}
                    for v in lookups if rawspan[0]<=v<=rawspan[1] for e in lookups[v]]
        event={**item,'constituency':scopes,'dictionary':dictionary,'satisfied_upstream':already_satisfied}
        if item['decision']=='repair' and not already_satisfied:
            assert heads[i]!=target
            if not change(heads,why,i,target,{'rule':'punctuation_scope_source_review',**event}):raise ValueError(('punctuation_review_cycle',i,target))
            changes.append(event)
        else:assert heads[i]==target
        events.append(event)
    return events,changes


def process(source,harm,pb,lexicon,out,guides):
    out.mkdir(parents=True,exist_ok=True);data=out/'data';data.mkdir(exist_ok=True)
    if (out/'validation.json').exists():(out/'validation.json').unlink()
    dictionary=Dictionary(lexicon);original_fingerprints={p.name:sha(p) for p in source.glob('*.conllu')}
    hindex={h['source_sent_id']:(h,r,split) for split in ['train','dev','test'] for h,r in blocks(harm/(split+'.conll9'))}
    pbindex={h['source_sent_id']:(h,r) for p in sorted((pb/'annotations/penn').glob('*.utf8')) for h,r in blocks(p)}
    counts=collections.Counter();review=[];edits=[];sentence_records=[];usage_records=[];projection_differences=[];decisions=[];all_output={}
    snapshot=out/'previous-head-snapshot.jsonl'
    previous={e['source_sent_id']:e['heads'] for e in map(json.loads,snapshot.open())} if snapshot.exists() else {}
    prior_comparison=[];quotation_changes=[];terminal_changes=[];punctuation_reviews=[];punctuation_changes=[];quotative_candidates=[]
    nominal_quotation_items=json.loads((ROOT/'resources/nominal-content-quotations.json').read_text())+json.loads((ROOT/'resources/nominal-complement-quotations.json').read_text())+json.loads((ROOT/'resources/name-title-quotations.json').read_text())
    assert len({(e['source_sent_id'],e['marker']) for e in nominal_quotation_items})==len(nominal_quotation_items)
    punctuation_items=json.loads((ROOT/'resources/punctuation-scope-adjudications.json').read_text())
    structural_repairs=json.loads((ROOT/'resources/original-graph-repairs.json').read_text())
    adjudications={(e['source_sent_id'],e['token_id']):e for e in json.loads((ROOT/'resources/argument-head-adjudications.json').read_text())}
    for p in sorted(source.glob('*.conllu')):
        records=[]
        for ordinal,(sh,srows) in enumerate(blocks(p),1):
            sid=p.stem+'.utf8-s'+f'{ordinal:05d}';hh,hr,split=hindex.get(sid,({},None,'_'))
            rows=[r.copy() for r in srows]
            if hr:
                assert len(rows)==len(hr) and all(norm(r[1])==norm(h[1]) for r,h in zip(rows,hr)),(sid,'surface_alignment')
                for r,h in zip(rows,hr):r[1]=h[1]
            n=len(rows);old={int(r[0]):int(r[6]) for r in rows}
            original_problems=validate(old,n)
            if original_problems:counts['original_graph_error_sentences']+=1
            heads=old.copy();why={i:{'rule':'original_head_preserved'} for i in heads}
            counts.update(sentences=1,tokens=n);counts['split_'+split]+=1;counts['harmonised' if hr else 'additional']+=1
            analysis={i:{'lemma':r[2],'xpos':r[4],'upos':r[3]} for i,r in enumerate(rows,1)}
            if hr:analysis={i:{'lemma':r[2],'xpos':r[3],'upos':r[4]} for i,r in enumerate(hr,1)}
            ph,pr=pbindex.get(sid,({},[]));mp={};pbcache={};uncertain_predicates=set();witnesses={}
            if pr:
                mp,miss,discrepancies=align_pb(pr,rows)
                if miss:raise ValueError((sid,'PB_alignment',miss))
                if discrepancies:
                    projection_differences.append({'sent_id':sid,'differences':discrepancies})
                    uncertain_predicates={int(e['target'][0]) for e in discrepancies if e['source'][2]!=e['target'][2]}
                witnesses['original_penn']=raw_tree(pr,mp,n);counts['original_constituency_sentences']+=1
                columns=ph['columns'].split()
                for t in json.loads(ph.get('targets','[]')):pbcache[t['annotation_id']]=srl_spans(pr,columns.index(t['column']))
            if hr:
                witnesses['source_aligned']=tree_from_rows(hr,(5,6))
                witnesses['harmonised']=tree_from_rows(hr)
                counts['paired_constituency_sentences']+=1
            lexical,auxiliary,lookups=lexical_inventory(analysis,witnesses,dictionary)
            for qleft,qright in paired_quotations(rows):
                qi=qright+1
                if qi<=len(rows) and rows[qi-1][1] in QUOTATIVE_FORMS and rows[qi-1][1].startswith(('이라','라','이란','란')) and qi not in lookups:
                    lookups[qi]=[{**dictionary.lookup('이다'),'recovery_basis':'copular_quotative_surface_candidate_native_POS_preserved'}]
            for item in nominal_quotation_items:
                if item['source_sent_id']!=sid or item['decision']=='name_title_or_quoted_expression':continue
                mi=item['marker']
                if not any(e['lemma']=='이다' for e in lookups.get(mi,[])):
                    lookups.setdefault(mi,[]).append({**dictionary.lookup('이다'),'recovery_basis':'source_reviewed_nominal_content_quotation_native_POS_preserved'})
            sentence_decisions=[]
            for repair in structural_repairs:
                if repair['source_sent_id']!=sid:continue
                i=repair['token_id'];h=repair['revised_head']
                assert old[i]==repair['expected_original_head'],(sid,'repair_source_changed',i)
                heads[i]=h
                struct={key:next(({'domain':v.label,'span':interval(v)} for v in sorted(w[1],key=lambda v:(len(v.ids),-depth(v))) if i in v.ids and h in v.ids and category(v) in PHRASES),None) for key,w in witnesses.items()}
                assert struct.get('original_penn') and (not hr or struct.get('harmonised')),(sid,'missing_repair_witness')
                why[i]={'rule':'source_graph_error_constituency_repair','reason':repair['reason'],'constituency':struct,'original_graph_errors':sorted({x['type'] for x in original_problems})}
                counts['original_graph_repair_edges']+=1
            assert not validate(heads,n),(sid,'unresolved_original_graph_error')
            for row in rows:
                i=int(row[0]);mark=heads[i]
                if not mark or analysis[i]['upos'] in {'PUNCT','SYM'} or analysis[mark]['upos']!='PUNCT':continue
                host=heads[mark]
                if not host or host==i or analysis[host]['upos'] in {'PUNCT','SYM'}:continue
                struct={key:next(({'domain':v.label,'span':interval(v)} for v in sorted(w[1],key=lambda v:(len(v.ids),-depth(v))) if i in v.ids and mark in v.ids and host in v.ids and category(v) in PHRASES),None) for key,w in witnesses.items()}
                if not struct.get('original_penn') or (hr and not struct.get('harmonised')):continue
                if change(heads,why,i,host,{'rule':'content_head_bypasses_punctuation','punctuation_token':mark,'content_host':host,'constituency':struct}):counts['content_under_punctuation_repaired']+=1
            def record(d):
                sentence_decisions.append(d);decisions.append({'source_sent_id':sid,'sent_id':hh.get('sent_id',sh.get('sent_id')),**d})
            # Establish lexical conjunction BEFORE any auxiliary rerooting.
            coord=Groups();coord_witness=[]
            for row in rows:
                a,b=int(row[0]),int(row[6])
                if not b or row[7].split(':')[0]!='conj':continue
                if analysis[a]['upos'] in {'PUNCT','SYM','CCONJ','SCONJ','ADP','PART'} or analysis[b]['upos'] in {'PUNCT','SYM','CCONJ','SCONJ','ADP','PART'}:continue
                pred=a in lexical and b in lexical
                nominal=analysis[a]['upos'] in NOM and analysis[b]['upos'] in NOM and a not in lexical and b not in lexical
                if not pred and not nominal:continue
                lo,hi=sorted([a,b]);cue=(any(t=='PCJ' for t in analysis[a]['xpos'].split('+')) or any(rows[j-1][1] in {',',';','、','및','또는','혹은','그리고'} or analysis[j]['upos']=='CCONJ' for j in range(lo+1,hi)))
                if nominal and not cue:continue
                support={key:coordination_support(a,b,w,pred) for key,w in witnesses.items()}
                required=['original_penn']+(['harmonised'] if hr else [])
                if not all(support.get(k) for k in required):
                    record({'type':'conjunction_candidate_retains_original_scope','members':[a,b],'constituency':support});continue
                coord.union(a,b);coord_witness.append({'members':[a,b],'constituency':support})
            coordgroups=[]
            for g in coord.components():
                evidence={'rule':'final_conjunct_path_reroot','members':sorted(g),'representative':max(g),'dependent_scope':'unchanged','constituency':[w for w in coord_witness if set(w['members'])<=set(g)]}
                if reroot_component(heads,why,g,max(g),evidence):coordgroups.append(sorted(g))
                else:record({'type':'conjunction_scope_conflict_original_retained','members':sorted(g)})
            # AUX can be shared by multiple lexical predicates. It must not merge
            # those predicates into one group or move their arguments.
            aux_candidates=collections.defaultdict(set)
            for row in rows:
                a,b=int(row[0]),int(row[6])
                if a in auxiliary and b and row[7].split(':')[0] in {'aux','flat'}:aux_candidates[a].add(b)
            for t in json.loads(ph.get('targets','[]')):
                preds={b for a in t.get('predicate_token_ids',[t.get('token_id')]) if a is not None for b in mp.get(a,[]) if b in lexical}
                for label,span in pbcache[t['annotation_id']]:
                    if label=='AUX':
                        for a in {b for x in span for b in mp.get(x,[]) if b in auxiliary}:aux_candidates[a].update(preds)
            auxgroups=[];aux_scopes=[]
            for aux,ps in sorted(aux_candidates.items()):
                ps={i for i in ps if i!=aux}
                original=witnesses.get('original_penn')
                if not original or not ps:continue
                possible=[v for v in original[1] if aux in v.ids and set(v.ids)&ps and category(v) in PHRASES]
                possible.sort(key=lambda v:(len(v.ids),-depth(v)))
                selected=None
                for domain in possible:
                    branch=next((c for c in domain.children if aux in c.ids),None)
                    siblings=[c for c in domain.children if c is not branch and set(c.ids)&ps]
                    candidates=set(i for c in siblings for i in c.ids)
                    if not candidates:continue
                    h=unique_span_head(candidates,heads,analysis)
                    if h is None or h not in lexical|auxiliary:continue
                    hs={key:next(({'domain':v.label,'span':interval(v)} for v in sorted(w[1],key=lambda v:(len(v.ids),-depth(v))) if h in v.ids and aux in v.ids and category(v) in PHRASES),None) for key,w in witnesses.items()}
                    if hr and not hs.get('harmonised'):continue
                    selected=(h,domain,hs);break
                if selected is None:
                    record({'type':'auxiliary_scope_not_uniquely_supported_original_retained','auxiliary':aux,'semantic_predicates':sorted(ps)});continue
                h,domain,struct=selected
                # The change is confined to the lexical/auxiliary edge and its
                # external attachment. Every incoming dependent is left alone.
                ev={'members':[h,aux],'representative':aux,'constituency':struct,'shared_semantic_predicates':sorted(ps),'dependent_scope':'incoming_heads_preserved'}
                if not orient_auxiliary(heads,why,h,aux,ev):
                    record({'type':'auxiliary_reroot_would_break_basic_tree_original_retained','members':[h,aux]});continue
                auxgroups.append([h,aux]);aux_scopes.append({'lexical_or_inner_head':h,'auxiliary':aux,'constituency':struct,'shared_semantic_predicates':sorted(ps)})
            pb_roles=[];annotation_ids=[];proposals=collections.defaultdict(list)
            for target in json.loads(ph.get('targets','[]')):
                aid=target['annotation_id'];annotation_ids.append(aid)
                pred_ids=sorted({b for a in target.get('predicate_token_ids',[target.get('token_id')]) if a is not None for b in mp.get(a,[])})
                if not pred_ids:raise ValueError((sid,'unmapped_target',aid))
                pred=(mp.get(target.get('token_id')) or pred_ids)[-1];evidence=lookups.get(pred,[])
                status=sorted({e['status'] for e in evidence})
                usage={'sent_id':sid,'public_sent_id':hh.get('sent_id'),'source_file':p.name,'split':split,'annotation_id':aid,'roleset':target['roleset'],'predicate_token':pred,'syntactic_predicate_head':pred,'native_analysis':analysis[pred],'lookup_lemmas':[e['lemma'] for e in evidence],'dictionary_status':status,'candidate_frame_ids':sorted({f['frame_id'] for e in evidence for f in e['frames']}),'sense_status':'candidate_not_uniquely_assigned','text':hh.get('text',sh.get('text','')),'arguments':[]}
                for label,span in pbcache[aid]:
                    if label in {'V','AUX'}:continue
                    projected=sorted({b for a in span for b in mp.get(a,[])})
                    if not projected:counts['PB_empty_only_role_spans']+=1;continue
                    if set(pred_ids)&set(projected):counts['PB_enclosing_predicate_spans']+=1;continue
                    dep=unique_span_head(projected,heads,analysis);original_dep=unique_span_head(projected,old,analysis)
                    support={key:argument_support(projected,w,lexical,auxiliary) for key,w in witnesses.items()}
                    oldgov=old[original_dep] if original_dep else None
                    licensed_union=set(i for x in support.values() for i in x['licensed_predicates'])
                    ev={'annotation_id':aid,'roleset':target['roleset'],'label':label,'argument_tokens':projected,'argument_head':dep,'original_argument_head':original_dep,'original_governor':oldgov,'lexical_predicate':pred,'syntactic_predicate_head':pred,'dictionary_lemmas':usage['lookup_lemmas'],'dictionary_status':status,'candidate_frame_ids':usage['candidate_frame_ids'],'constituency':support}
                    if label.startswith('R-'):
                        ev['decision']='nonlocal_reference_no_basic_arc';counts['PB_nonlocal_references']+=1
                    elif set(pred_ids)&uncertain_predicates:
                        ev['decision']='morphology_discrepancy_no_forced_arc';counts['PB_source_morphology_discrepancies_not_forced']+=1
                    elif dep is None or original_dep is None:
                        ev['decision']='multiple_surface_span_heads_original_retained';counts['PB_nonunique_span_original_retained']+=1
                    elif oldgov==pred or oldgov in licensed_union:
                        ev['decision']='original_head_licensed_by_predication_scope';counts['PB_original_scope_preserved']+=1
                    elif any(relative_reference(pred,dep,w[2],any(t in analysis[pred]['xpos'].split('+') for t in {'EAN','PAN'})) for w in witnesses.values()):
                        ev['decision']='relative_antecedent_no_basic_inverse_arc';counts['PB_nonlocal_references']+=1
                    else:
                        required=['original_penn']+(['harmonised'] if hr else [])
                        agreed=all(pred in support.get(k,{}).get('licensed_predicates',[]) for k in required)
                        roles={support.get(k,{}).get('function') for k in required}
                        functions=roles&{'SBJ','OBJ','COMP'}
                        frames=sorted({f for role in functions for f in dictionary_frame_support(evidence,role,[rows[i-1] for i in projected])})
                        if agreed and len(functions)==1 and (frames or status==['predicate_absent']):
                            ev['function_compatible_frame_ids']=frames
                            ev['dictionary_basis']='matched_frame_function' if frames else 'predicate_absent_source_structure_prediction'
                            adjudication=adjudications.get((sid,dep))
                            if adjudication:
                                assert old[dep]==adjudication['expected_original_head'],(sid,'adjudication_source_changed')
                                ev['source_review']=adjudication
                                if adjudication['decision']=='repair' and pred==adjudication['proposed_head']:
                                    ev['decision']='joint_constituency_dictionary_PB_candidate';proposals[dep].append(ev)
                                else:
                                    ev['decision']='source_review_preserves_argument_or_shared_scope';counts['PB_reviewed_original_scope_preserved']+=1
                            else:
                                ev['decision']='new_candidate_requires_source_review'
                                review.append({'sent_id':sid,'type':'new_argument_candidate','evidence':ev})
                        else:
                            ev['decision']='semantic_relation_without_joint_repair_evidence_original_retained';counts['PB_semantic_only_original_retained']+=1
                    pb_roles.append(ev);usage['arguments'].append(ev)
                usage_records.append(usage)
            for dep,pp in sorted(proposals.items()):
                targetset={e['lexical_predicate'] for e in pp}
                if len(targetset)!=1:
                    counts['PB_shared_predicate_scope_preserved']+=1
                    for e in pp:e['decision']='shared_semantic_arguments_original_scope_retained'
                    continue
                governor=next(iter(targetset))
                if heads[dep]==governor:continue
                evidence={'rule':'joint_source_constituency_PB_dictionary_repair','evidence':pp}
                if change(heads,why,dep,governor,evidence):
                    counts['PB_jointly_supported_repairs']+=1
                    for e in pp:e['decision']='joint_evidence_basic_head_repaired'
                else:
                    for e in pp:e['decision']='semantic_inverse_edge_rejected_original_retained'
                    counts['PB_semantic_links_not_basic_tree_arcs']+=1
            # Repair a mismatched quote pair only when its original enclosed
            # content has a unique head. Already matching local pairs are kept.
            nonquotes=nonquoting_apostrophes(rows)
            marks={'(':')','[':']','{':'}','“':'”','‘':'’','「':'」','『':'』','〈':'〉','《':'》','"':'"',"'":"'",'`':"'",'``':"''",'-LRB-':'-RRB-'};stack=[]
            for row in rows:
                i=int(row[0]);f=row[1]
                if i in nonquotes:continue
                if stack and f==stack[-1][1]:
                    left,_=stack.pop()
                    if heads[left]!=heads[i]:
                        host=unique_span_head(range(left+1,i),old,analysis)
                        if host and host not in {left,i}:
                            struct={key:next(({'domain':v.label,'span':interval(v)} for v in sorted(w[1],key=lambda v:(len(v.ids),-depth(v))) if left in v.ids and i in v.ids and host in v.ids and category(v) in PHRASES),None) for key,w in witnesses.items()}
                            if struct.get('original_penn') and (not hr or struct.get('harmonised')):
                                for mark in [left,i]:change(heads,why,mark,host,{'rule':'mismatched_pair_original_content_scope_repair','pair':[left,i],'original_content_head':host,'constituency':struct})
                                counts['mismatched_pairs_repaired']+=1
                elif f in marks:stack.append((i,marks[f]))
            candidates=[]
            nominal_reviews={e['marker']:e for e in nominal_quotation_items if e['source_sent_id']==sid}
            quotation_scopes,quote_changes=apply_quotation_heads(rows,analysis,heads,why,witnesses,lexical,auxiliary,lookups,pb_roles,candidates,nominal_reviews)
            counts['reviewed_nominal_content_quotations']+=sum(e['decision']=='content_quotation_under_nominal_projection' for e in nominal_reviews.values())
            counts['reviewed_nominal_complement_quotations']+=sum(e['decision']=='nominal_label_or_evaluation_complement' for e in nominal_reviews.values())
            counts['reviewed_name_title_quotations']+=sum(e['decision']=='name_title_or_quoted_expression' for e in nominal_reviews.values())
            quotative_candidates.extend({'source_sent_id':sid,'sent_id':hh.get('sent_id',sh.get('sent_id')),**x} for x in candidates)
            counts['clausal_quotation_pairs']+=len(quotation_scopes)
            counts['quotative_markers_supported']+=sum(len(e['markers']) for e in quotation_scopes)
            counts['quotation_scope_changed_sentences']+=bool(quote_changes)
            for e in quote_changes:
                quotation_changes.append({'source_sent_id':sid,'sent_id':hh.get('sent_id',sh.get('sent_id')),**e})
                counts['quotation_mark_tokens_updated' if e['basis']['rule']=='quotation_marks_to_final_predicate' else 'quoted_predicate_tokens_updated' if e['basis']['rule']=='quotation_predicate_under_marker' else 'quotative_marker_tokens_updated']+=1
            terminal_scopes,terminal_edits=apply_terminal_punctuation_heads(rows,analysis,heads,why,witnesses,auxgroups,lookups)
            counts['terminal_punctuation_scopes']+=len(terminal_scopes)
            counts['terminal_punctuation_tokens_updated']+=len(terminal_edits)
            counts['terminal_punctuation_changed_sentences']+=bool(terminal_edits)
            terminal_changes.extend({'source_sent_id':sid,'sent_id':hh.get('sent_id',sh.get('sent_id')),**e} for e in terminal_edits)
            for usage in usage_records:
                if usage['sent_id']==sid:
                    linked_marks=[q for q in terminal_scopes if usage['predicate_token'] in q['auxiliary_chain']]
                    if linked_marks:usage['terminal_punctuation']=linked_marks
            scope_events,scope_changes=apply_reviewed_punctuation(rows,heads,why,witnesses,lookups,[x for x in punctuation_items if x['source_sent_id']==sid])
            punctuation_reviews.extend(scope_events);punctuation_changes.extend(scope_changes)
            counts['punctuation_scope_reviewed_tokens']+=len(scope_events)
            counts['punctuation_scope_tokens_updated']+=len(scope_changes)
            for usage in usage_records:
                if usage['sent_id']==sid:
                    linked=[q for q in scope_events if any(d['predicate_token']==usage['predicate_token'] for d in q['dictionary'])]
                    if linked:usage['punctuation_scope_review']=linked
            # Lexical arguments and ordinary nominal/name punctuation retain
            # their established governors; quotation-boundary rules are explicit.
            for role in pb_roles:
                dep=role.get('argument_head')
                if dep:role['final_basic_head']=heads[dep];role['final_basic_arc_realised']=heads[dep]==role['lexical_predicate']
            assert not validate(heads,n),(sid,'revised_not_tree')
            linked={u['predicate_token'] for u in usage_records if u['sent_id']==sid}
            for i,evidence in lookups.items():
                if i in linked:continue
                usage_records.append({'sent_id':sid,'public_sent_id':hh.get('sent_id'),'source_file':p.name,'split':split,'annotation_id':'native-context:'+sid+':t'+str(i),'roleset':None,'predicate_token':i,'syntactic_predicate_head':i,'native_analysis':analysis[i],'lookup_lemmas':[e['lemma'] for e in evidence],'dictionary_status':sorted({e['status'] for e in evidence}),'candidate_frame_ids':sorted({f['frame_id'] for e in evidence for f in e['frames']}),'sense_status':'context_only_no_SRL_annotation_added','usage_class':'auxiliary' if i in auxiliary else 'predicate','terminal_punctuation':[q for q in terminal_scopes if i in q['auxiliary_chain']],'punctuation_scope_review':[q for q in scope_events if any(d['predicate_token']==i for d in q['dictionary'])],'text':hh.get('text',sh.get('text','')),'arguments':[]})
            reviewed_quotations=[q for q in quotation_scopes if any(m.get('source_review') for m in q['markers'])]
            if reviewed_quotations:
                for usage in usage_records:
                    if usage['sent_id']!=sid:continue
                    linked=[q for q in reviewed_quotations if usage['predicate_token'] in {q['final_predicate']}|{i for m in q['markers'] for i in [m['token_id'],m['external_governor']]+(m.get('source_review') or {}).get('context_predicates',[])}]
                    if linked:usage['reviewed_nominal_quotations']=linked
            changes=[]
            for r in rows:
                i=int(r[0]);r.append(str(heads[i]))
                if heads[i]!=old[i]:
                    lemmas=[{'predicate_token':v,'lookups':[{'lemma':e['lemma'],'status':e['status'],'entry_ids':[q['entry_id'] for q in e['entries']],'candidate_frame_ids':[q['frame_id'] for q in e['frames']]} for e in lookups.get(v,[])]} for v in {i,heads[i]} if v in lookups]
                    ev={'sent_id':sid,'public_sent_id':hh.get('sent_id'),'source_file':p.name,'split':split,'token_id':i,'form':r[1],'original_head':old[i],'revised_head':heads[i],'original_deprel':r[7],'basis':why[i],'governor_dictionary_evidence':lemmas}
                    changes.append(ev);edits.append(ev)
                if sid in previous and previous[sid][i-1]!=heads[i]:
                    prior_comparison.append({'source_sent_id':sid,'token_id':i,'form':r[1],'original_head':old[i],'superseded_head':previous[sid][i-1],'current_head':heads[i],'restored_original':heads[i]==old[i],'current_basis':why[i]})
            counts['changed_heads']+=len(changes);counts['changed_sentences']+=bool(changes);counts['PB_targets_linked']+=len(annotation_ids)
            header={'sent_id':hh.get('sent_id',sh.get('sent_id')),'text':hh.get('text',sh.get('text','')),'source_sent_id':sid,'original_ud_sent_id':sh.get('sent_id'),'source_file':p.name,'source_sentence':ordinal,'split':split,'dataset_group':'harmonised' if hr else 'additional','columns':'ID FORM LEMMA UPOS XPOS FEATS HEAD_ORIGINAL DEPREL DEPS MISC HEAD_REVISED','head_index_base':1,'coordination_head':'final_lexical_conjunct_internal_path','auxiliary_head':'final_component_internal_only_incoming_arguments_preserved','quotation_head':'final_internal_predicate','detached_quotative_marker_head':'external_selecting_governor','quoted_predicate_head':'detached_quotative_marker','terminal_punctuation_head':'finite_final_auxiliary_when_source_supported','deprel_status':'original_unchanged_not_revised_for_new_heads','constituency_witnesses':list(witnesses),'propbank_annotations':annotation_ids,'head_changes':len(changes)}
            if sid in PROTECTED:header['protected_constituency_source_preserved']=True
            forms=[{'id':i,'original':srows[i-1][1],'harmonised':r[1]} for i,r in enumerate(rows,1) if r[1]!=srows[i-1][1]]
            if forms:header['source_form_differences']=forms
            if hh.get('token_spans'):header['token_spans']=json.loads(hh['token_spans'])
            records.append('\n'.join('# '+k+' = '+(jd(v) if not isinstance(v,str) else v) for k,v in header.items())+'\n'+'\n'.join('\t'.join(r) for r in rows)+'\n\n')
            all_output[sid]=(srows,rows,heads,header)
            sentence_records.append({'source_sent_id':sid,'sent_id':header['sent_id'],'source_file':p.name,'split':split,'dataset_group':header['dataset_group'],'text':header['text'],'head_changes':len(changes),'constituency_witnesses':{key:{'root':w[0].label,'nodes':len(w[1]),'yield_count':len(w[0].ids)} for key,w in witnesses.items()},'propbank_roles':pb_roles,'auxiliary_groups':auxgroups,'auxiliary_scopes':aux_scopes,'conjunction_groups':coordgroups,'flat_groups':[],'decisions':sentence_decisions,'quotation_scopes':quotation_scopes,'terminal_punctuation_scopes':terminal_scopes,'punctuation_scope_decisions':scope_events})
        (data/p.name).write_text(''.join(records))
    assert counts['reviewed_nominal_content_quotations']+counts['reviewed_nominal_complement_quotations']+counts['reviewed_name_title_quotations']==len(nominal_quotation_items),'nominal_quote_review_coverage'
    assert not set(hindex)-set(all_output),'missing_harmonised_sentence'
    for sid,(sr,rr,heads,h) in all_output.items():
        assert all(a[0]==b[0] and a[2:10]==b[2:10] for a,b in zip(sr,rr)),(sid,'non_HEAD_annotation_changed')
    for p in source.glob('*.conllu'):assert sha(p)==original_fingerprints[p.name]
    for file,vals in [('head-changes.jsonl',edits),('sentence-evidence.jsonl',sentence_records),('review.jsonl',review),('dictionary-examples.jsonl',usage_records),('source-projection-differences.jsonl',projection_differences),('scope-decisions.jsonl',decisions),('superseded-head-revisions.jsonl',prior_comparison),('quotation-head-changes.jsonl',quotation_changes),('terminal-punctuation-head-changes.jsonl',terminal_changes),('punctuation-scope-changes.jsonl',punctuation_changes),('punctuation-scope-decisions.jsonl',punctuation_reviews),('quotative-candidates.jsonl',quotative_candidates)]:
        with (out/file).open('w',encoding='utf-8') as f:
            for v in vals:f.write(jd(v)+'\n')
    with (out/'semantic-links-not-basic-heads.jsonl').open('w',encoding='utf-8') as f:
        for sentence in sentence_records:
            for role in sentence['propbank_roles']:
                if role['decision'] not in {'original_head_licensed_by_predication_scope','joint_evidence_basic_head_repaired'}:f.write(jd({'source_sent_id':sentence['source_sent_id'],'sent_id':sentence['sent_id'],**role})+'\n')
    dest=out/'sejong-valency-with-penn-dependency-examples.sqlite'
    if dest.exists():dest.unlink()
    dx=sqlite3.connect(dest);dictionary.db.backup(dx)
    dx.executescript('''CREATE TABLE dependency_examples(example_id TEXT PRIMARY KEY,lemma TEXT,source_sent_id TEXT,sent_id TEXT,split TEXT,predicate_token INTEGER,example TEXT,evidence_json TEXT);
    CREATE TABLE dependency_frame_candidates(example_id TEXT,frame_id TEXT,status TEXT,PRIMARY KEY(example_id,frame_id));
    CREATE VIEW dependency_entry_examples AS SELECT f.lemma,e.frame_id,e.subsense,e.example,'dictionary_original' AS origin,NULL AS source_sent_id,NULL AS split,NULL AS evidence_json FROM examples e JOIN frames f USING(frame_id)
    UNION ALL SELECT lemma,NULL,NULL,example,'penn_dependency',source_sent_id,split,evidence_json FROM dependency_examples;''')
    for u in usage_records:
        for lemma in u['lookup_lemmas']:
            if lemma is None:continue
            eid=str(u['annotation_id'])+':'+lemma
            dx.execute('insert into dependency_examples values(?,?,?,?,?,?,?,?)',(eid,lemma,u['sent_id'],u['public_sent_id'],u['split'],u['predicate_token'],u['text'],jd(u)))
            dx.executemany('insert into dependency_frame_candidates values(?,?,?)',[(eid,f['frame_id'],'candidate_not_uniquely_assigned') for f in dictionary.lookup(lemma)['frames']])
    dx.commit();dx.close()
    counts['files']=len(original_fingerprints);counts['dictionary_lookups']=len(dictionary.cache);counts['review_records']=len(review);counts['protected_source_cases']=len(PROTECTED&set(all_output));counts['source_projection_difference_sentences']=len(projection_differences)
    counts['retracted_prior_changes']=sum(e['restored_original'] for e in prior_comparison)
    counts['revised_from_superseded_heads']=len(prior_comparison)
    summary={'counts':dict(counts),'validation':{'passed':True,'one_root_no_cycles':True,'harmonised_surface_alignment':True,'original_HEAD_DEPREL_and_other_annotation_columns_preserved':True,'source_files_unchanged':True},'review_types':{},'head_revision_rules':dict(collections.Counter(e['basis']['rule'] for e in edits)),'policy':'Original basic HEAD retained; original/source-aligned/harmonised constituency consulted jointly with dictionary and existing PropBank. No lexical argument promotion or global rightmost projection. Quotation marks select the final internal predicate, nominal-complement or quoted-name head. A detached quotative heads that internal head and is selected by the externally licensed governor (external governor -> marker -> quoted predicate). Finite clause terminal punctuation follows the source-supported final auxiliary, while lexical arguments and commas retain their scope.','input_sources':{'conllu':str(source),'harmonised':str(harm),'propbank':str(pb),'dictionary':str(lexicon),'guidelines':str(guides)},'input_fingerprints':original_fingerprints}
    (out/'summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n');print(json.dumps({k:v for k,v in summary.items() if not k.startswith('input')},ensure_ascii=False,indent=2))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for name in ['source','harmonised','propbank','dictionary']:p.add_argument('--'+name,type=Path,required=True)
    p.add_argument('--output',type=Path,default=ROOT/'output/penn-dependency-heads');p.add_argument('--guidelines',type=Path,default=None)
    a=p.parse_args();process(a.source,a.harmonised,a.propbank,a.dictionary,a.output,a.guidelines)
