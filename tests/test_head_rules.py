import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from revise_penn_dependency_heads import orient_auxiliary,reroot_component,unique_span_head,validate

class ScopeTests(unittest.TestCase):
    def test_auxiliary_orientation_preserves_arguments_and_local_punctuation(self):
        heads={1:3,2:3,3:5,4:3,5:0,6:3};before=heads.copy()
        self.assertTrue(orient_auxiliary(heads,{},3,4,{}))
        self.assertEqual((heads[3],heads[4]),(4,5))
        for i in [1,2,6]:self.assertEqual(heads[i],before[i])
        self.assertFalse(validate(heads,6))

    def test_shared_auxiliary_does_not_merge_coordinated_predicates(self):
        heads={1:4,2:4,3:2,4:6,5:4,6:0};analysis={i:{'upos':'VERB'} for i in heads}
        inner=unique_span_head({2,3,4},heads,analysis)
        self.assertEqual(inner,4)
        self.assertTrue(orient_auxiliary(heads,{},inner,5,{}))
        self.assertEqual((heads[1],heads[2],heads[3]),(4,4,2))
        self.assertFalse(validate(heads,6))

    def test_final_conjunct_chain_is_preserved(self):
        heads={1:3,2:3,3:5,4:3,5:6,6:0};before=heads.copy()
        self.assertTrue(reroot_component(heads,{},[1,3,5],5,{}))
        self.assertEqual(heads,before)
        self.assertEqual(heads[4],3)  # comma stays with preceding conjunct

    def test_reroot_reverses_only_internal_path(self):
        heads={1:2,2:0,3:4,4:2};why={}
        self.assertTrue(reroot_component(heads,why,[2,4],4,{}))
        self.assertEqual(heads,{1:2,2:4,3:4,4:0})

    def test_nested_auxiliary_preserves_local_argument(self):
        heads={1:2,2:0,3:2,4:2};why={}
        self.assertTrue(orient_auxiliary(heads,why,2,3,{}))
        self.assertTrue(orient_auxiliary(heads,why,3,4,{}))
        self.assertEqual(heads,{1:2,2:3,3:4,4:0})

    def test_ambiguous_argument_span_has_no_guessed_last_head(self):
        heads={1:3,2:3,3:0};analysis={i:{'upos':'NOUN'} for i in heads}
        self.assertIsNone(unique_span_head({1,2},heads,analysis))


# This class exercises the complete quotation rule against a minimal original
# clause, rather than only testing that a graph remains acyclic.
class QuotationTests(unittest.TestCase):
    def fixture(self):
        from revise_penn_dependency_heads import Node
        rows=[]
        for i,(word,pos,tags) in enumerate([('당국은','NOUN','NNC+PAU'),('"','PUNCT','SLQ'),('내용을','NOUN','NNC+PCA'),('인식하고','VERB','NNC+XSV+ECS'),('있다','AUX','VX+EFN'),('"','PUNCT','SRQ'),('고','ADP','PAD'),('설명했다','VERB','NNC+XSV+EPF+EFN')],1):
            rows.append([str(i),word,word,pos,tags,'_','0','_','_','_'])
        analysis={int(r[0]):{'lemma':r[2],'upos':r[3],'xpos':r[4]} for r in rows}
        nodes=[];leaves={}
        def leaf(i):
            v=Node('@'+str(i),ids=(i,));leaves[i]=v;return v
        def branch(label,*children):
            v=Node(label,children=list(children),ids=tuple(i for c in children for i in c.ids));nodes.append(v)
            for c in children:c.parent=v
            return v
        root=branch('S',branch('S-COMP',branch('NP-SBJ',leaf(1)),branch('VP',leaf(2),branch('VP',branch('NP-OBJ',leaf(3)),leaf(4)),leaf(5),leaf(6),leaf(7))),branch('VP',leaf(8)))
        w={'original_penn':(root,nodes,leaves),'harmonised':(root,nodes,leaves)}
        heads={1:4,2:4,3:4,4:5,5:8,6:4,7:4,8:0}
        for row in rows:row[6]=str(heads[int(row[0])])
        return rows,analysis,heads,w

    def test_quotative_heads_internal_auxiliary_and_selects_external_governor(self):
        from revise_penn_dependency_heads import apply_quotation_heads
        rows,a,h,w=self.fixture();events,changes=apply_quotation_heads(rows,a,h,{},w,{4,8},{5},{},[])
        self.assertEqual((h[2],h[6],h[7],h[5]),(5,5,8,7))
        self.assertEqual((h[1],h[3]),(4,4))
        self.assertEqual(len(changes),4)
        self.assertEqual(len(events),1)
        self.assertFalse(validate(h,8))

    def test_nominal_quote_is_not_rewritten_as_clausal_quotation(self):
        from revise_penn_dependency_heads import apply_quotation_heads
        rows,a,h,w=self.fixture();a[5]={'lemma':'이름','upos':'NOUN','xpos':'NNC'}
        before=h.copy();events,changes=apply_quotation_heads(rows,a,h,{},w,{4,8},set(),{},[])
        self.assertEqual(h,before);self.assertEqual(events,[]);self.assertEqual(changes,[])

    def test_nominal_copular_quotation_is_headed_by_its_marker(self):
        from revise_penn_dependency_heads import apply_quotation_heads
        rows,a,h,w=self.fixture();a[5]={'lemma':'것','upos':'NOUN','xpos':'NNX'}
        rows[6][1]='이라고';a[7]['xpos']='CO+EFN+PAD'
        events,changes=apply_quotation_heads(rows,a,h,{},w,{4,8},set(),{},[])
        self.assertEqual((h[5],h[7]),(7,8));self.assertEqual(events[0]['predicate_kind'],'copular_nominal')

    def test_copular_quotative_variants_keep_the_same_head_direction(self):
        from revise_penn_dependency_heads import apply_quotation_heads
        for form,tags in [('이라고만','CO+EFN+PAD+PAU'),('이었다고','CO+EPF+EFN+PAD'),('이란','PAN'),('란','PAN'),('이라','PAD'),('였다는','CO+EPF+EAN')]:
            with self.subTest(marker=form):
                rows,a,h,w=self.fixture();a[5]={'lemma':'것','upos':'NOUN','xpos':'NNX'}
                rows[6][1]=form;a[7]['xpos']=tags
                events,changes=apply_quotation_heads(rows,a,h,{},w,{4,8},set(),{},[])
                self.assertEqual((h[5],h[7]),(7,8))

    def test_topic_particle_after_quoted_name_is_preserved(self):
        from revise_penn_dependency_heads import apply_quotation_heads
        rows,a,h,w=self.fixture();a[5]={'lemma':'이름','upos':'NOUN','xpos':'NPR'}
        rows[6][1]='는';a[7]['xpos']='PAU';before=h.copy()
        events,changes=apply_quotation_heads(rows,a,h,{},w,{4,8},set(),{},[])
        self.assertEqual(h,before);self.assertEqual(events,[])

    def test_native_PAU_is_not_allowed_to_erase_source_clausal_annotation(self):
        from revise_penn_dependency_heads import apply_quotation_heads
        rows,a,h,w=self.fixture();rows[6][1]='는';a[7]['xpos']='PAU';candidates=[]
        events,changes=apply_quotation_heads(rows,a,h,{},w,{4,8},{5},{},[],candidates)
        self.assertEqual((h[5],h[7]),(7,8));self.assertTrue(candidates[0]['native_tag_discrepancy_source_clause'])

    def test_native_nominal_projection_keeps_original_clausal_evidence(self):
        from revise_penn_dependency_heads import apply_quotation_heads
        import copy
        rows,a,h,w=self.fixture();a[5]={'lemma':'것','upos':'NOUN','xpos':'NNX'}
        rows[6][1]='이라며';a[7]['xpos']='CO+ECS'
        hw=copy.deepcopy(w['harmonised'])
        for v in hw[1]:
            if v.label in {'S-COMP','VP'}:v.label='NP'
        w['harmonised']=hw
        events,changes=apply_quotation_heads(rows,a,h,{},w,{4,8},set(),{},[])
        self.assertEqual((h[5],h[7]),(7,8));self.assertEqual(events[0]['predicate_kind'],'copular_nominal')

    def nominal_content_fixture(self):
        rows,a,h,w=self.fixture();a[5]={'lemma':'계획','upos':'NOUN','xpos':'NNC'}
        rows[4][1]='계획';rows[6][1]='이라고';a[7]['xpos']='PAD'
        for tree in w.values():
            for node in tree[1]:
                if node.label=='S-COMP':node.label='NP-COMP'
        review={'decision':'content_quotation_under_nominal_projection','pair':[2,6],'internal_predicate':5,'external_governor':8,'form':'이라고','predicate_form':'계획','external_form':'설명했다','expected_original_predicate_head':8,'expected_original_marker_head':4,'original_quotation_branch':'NP-COMP'}
        return rows,a,h,w,review

    def test_reviewed_content_in_NP_COMP_uses_the_quotative_head_chain(self):
        from revise_penn_dependency_heads import apply_quotation_heads
        rows,a,h,w,review=self.nominal_content_fixture()
        events,changes=apply_quotation_heads(rows,a,h,{},w,{4,8},set(),{},[],reviewed_nominal={7:review})
        self.assertEqual((h[5],h[7]),(7,8));self.assertEqual((h[1],h[3]),(4,4))
        self.assertEqual(events[0]['markers'][0]['source_review'],review)
        self.assertFalse(validate(h,8))

    def test_nominal_projection_does_not_promote_unreviewed_names(self):
        from revise_penn_dependency_heads import apply_quotation_heads
        rows,a,h,w,review=self.nominal_content_fixture();before=h.copy()
        events,changes=apply_quotation_heads(rows,a,h,{},w,{4,8},set(),{},[])
        self.assertEqual(h,before);self.assertEqual(events,[])

    def test_reviewed_nominal_content_rejects_stale_original_HEAD(self):
        from revise_penn_dependency_heads import apply_quotation_heads
        rows,a,h,w,review=self.nominal_content_fixture();review['expected_original_marker_head']=8
        with self.assertRaisesRegex(AssertionError,'nominal_quote_review_HEAD_changed'):
            apply_quotation_heads(rows,a,h,{},w,{4,8},set(),{},[],reviewed_nominal={7:review})

    def test_reviewed_naming_complement_uses_marker_without_changing_NP_COMP(self):
        from revise_penn_dependency_heads import apply_quotation_heads
        rows,a,h,w,review=self.nominal_content_fixture()
        rows[4][1]='음모';a[5]={'lemma':'음모','upos':'NOUN','xpos':'NNC'}
        rows[6][1]='라고';rows[7][1]='규정하고'
        review.update(form='라고',predicate_form='음모',external_form='규정하고',decision='nominal_label_or_evaluation_complement')
        events,changes=apply_quotation_heads(rows,a,h,{},w,{4,8},set(),{},[],reviewed_nominal={7:review})
        self.assertEqual((h[7],h[5]),(8,7));self.assertEqual(events[0]['predicate_kind'],'nominal_complement')
        self.assertEqual(events[0]['markers'][0]['external_selection']['original_penn']['quotation_branch'],'NP-COMP')
        self.assertEqual((h[1],h[3]),(4,4));self.assertFalse(validate(h,8))

    def test_reviewed_name_modifier_uses_marker_and_retains_nominal_projection(self):
        from revise_penn_dependency_heads import apply_quotation_heads
        rows,a,h,w,review=self.nominal_content_fixture()
        rows[4][1]='쿨리오';a[5]={'lemma':'쿨리오','upos':'PROPN','xpos':'NPR'}
        rows[6][1]='라는';a[7]['xpos']='PAN';rows[7][1]='이름을'
        review.update(form='라는',predicate_form='쿨리오',external_form='이름을',decision='name_title_or_quoted_expression')
        events,changes=apply_quotation_heads(rows,a,h,{},w,{4},set(),{},[],reviewed_nominal={7:review})
        self.assertEqual((h[7],h[5]),(8,7));self.assertEqual(events[0]['predicate_kind'],'nominal_name')
        self.assertEqual(events[0]['markers'][0]['external_selection']['original_penn']['quotation_branch'],'NP-COMP')
        self.assertEqual((h[1],h[3]),(4,4));self.assertFalse(validate(h,8))

    def test_reviewed_parenthetical_name_preserves_the_original_head(self):
        from revise_penn_dependency_heads import apply_quotation_heads
        rows,a,h,w,review=self.nominal_content_fixture()
        rows[3][1]='쿨리오';a[4]={'lemma':'쿨리오','upos':'PROPN','xpos':'NPR'}
        rows[4][1]='Coolio';a[5]={'lemma':'Coolio','upos':'PROPN','xpos':'NPR'}
        rows[6][1]='라는';a[7]['xpos']='PAN';rows[7][1]='이름을'
        h[4]=8;h[5]=4;rows[3][6]='8';rows[4][6]='4'
        review.update(form='라는',predicate_form='쿨리오',internal_predicate=4,external_form='이름을',expected_original_predicate_head=8,decision='name_title_or_quoted_expression')
        events,changes=apply_quotation_heads(rows,a,h,{},w,set(),set(),{},[],reviewed_nominal={7:review})
        self.assertEqual((h[7],h[4],h[5]),(8,7,4));self.assertEqual(events[0]['final_predicate'],4)
        self.assertEqual((h[2],h[6]),(4,4));self.assertFalse(validate(h,8))

    def test_quoted_foreign_name_keeps_X_POS_and_original_nominal_scope(self):
        from revise_penn_dependency_heads import apply_quotation_heads
        rows,a,h,w,review=self.nominal_content_fixture()
        rows[4][1]='AG';a[5]={'lemma':'AG','upos':'X','xpos':'NFW'}
        rows[6][1]='란';a[7]['xpos']='PAN';rows[7][1]='이름으로'
        review.update(form='란',predicate_form='AG',external_form='이름으로',decision='name_title_or_quoted_expression')
        events,changes=apply_quotation_heads(rows,a,h,{},w,set(),set(),{},[],reviewed_nominal={7:review})
        self.assertEqual((h[7],h[5]),(8,7));self.assertEqual(a[5]['upos'],'X')
        self.assertEqual(events[0]['predicate_kind'],'nominal_name')

    def test_marker_selects_its_local_external_reporting_predicate(self):
        from revise_penn_dependency_heads import apply_quotation_heads,Node
        rows,a,h,w=self.fixture()
        rows.append(['9','전했다','전하다','VERB','VV+EPF+EFN','_','0','_','_','_'])
        a[9]={'lemma':'전하+었+다','upos':'VERB','xpos':'VV+EPF+EFN'};h[8]=9;h[9]=0
        for key,(old,nodes,leaves) in list(w.items()):
            last=Node('@9',ids=(9,));root=Node('S',children=[old,last],ids=tuple(range(1,10)));old.parent=root;last.parent=root
            w[key]=(root,nodes+[root],{**leaves,9:last})
        apply_quotation_heads(rows,a,h,{},w,{4,8,9},{5},{},[])
        self.assertEqual(h[7],8);self.assertEqual(h[5],7);self.assertNotEqual(h[7],9)
        self.assertFalse(validate(h,9))

    def test_connective_and_adnominal_markers_head_their_quoted_predicate(self):
        from revise_penn_dependency_heads import apply_quotation_heads
        for form,tags in [('며','ECS'),('면서','ECS'),('는','EAN'),('라는','PAN')]:
            with self.subTest(marker=form):
                rows,a,h,w=self.fixture();rows[6][1]=form;a[7]['xpos']=tags
                apply_quotation_heads(rows,a,h,{},w,{4,8},{5},{},[])
                self.assertEqual(h[7],8);self.assertEqual(h[5],7)
                self.assertEqual((h[1],h[3]),(4,4))

class TerminalPunctuationTests(unittest.TestCase):
    def fixture(self,nested=False,reported=False):
        from revise_penn_dependency_heads import Node
        spec=[('주어가','NOUN','NNC+PCA'),('일을','NOUN','NNC+PCA'),('맡아','VERB','VV+ECS'),('왔다','AUX','VX+EFN'),('.','PUNCT','SFN')]
        heads={1:3,2:3,3:4,4:0,5:3};groups=[[3,4]]
        if nested:
            spec[3]=('오고','AUX','VX+ECS');spec.insert(4,('있다','AUX','VX+EFN'))
            heads={1:3,2:3,3:4,4:5,5:0,6:3};groups.append([4,5])
        if reported:
            spec.append(('말했다','VERB','VV+EFN'));heads[4]=6;heads[6]=0
        rows=[[str(i),f,f,p,t,'_',str(heads[i]),'_','_','_'] for i,(f,p,t) in enumerate(spec,1)]
        analysis={int(r[0]):{'lemma':r[2],'upos':r[3],'xpos':r[4]} for r in rows}
        leaves={i:Node('@'+str(i),ids=(i,)) for i in heads}
        clause_ids=tuple(range(1,6 if reported else len(rows)+1))
        inner=Node('S-COMP' if reported else 'S',children=[leaves[i] for i in clause_ids],ids=clause_ids)
        nodes=[inner]
        for c in inner.children:c.parent=inner
        root=inner
        if reported:
            root=Node('S',children=[inner,leaves[6]],ids=tuple(heads));inner.parent=root;leaves[6].parent=root;nodes.append(root)
        witness={'original_penn':(root,nodes,leaves),'harmonised':(root,nodes,leaves)}
        return rows,analysis,heads,witness,groups

    def apply(self,nested=False,reported=False,mutate=None):
        from revise_penn_dependency_heads import apply_terminal_punctuation_heads
        rows,a,h,w,groups=self.fixture(nested,reported)
        if mutate:mutate(a,h)
        before=h.copy();events,changes=apply_terminal_punctuation_heads(rows,a,h,{},w,groups,{})
        self.assertFalse(validate(h,len(rows)))
        return before,h,events,changes

    def test_terminal_mark_follows_auxiliary_but_arguments_stay(self):
        before,h,events,changes=self.apply()
        self.assertEqual(h[5],4)
        self.assertEqual((h[1],h[2]),(before[1],before[2]))
        self.assertEqual(events[0]['auxiliary_chain'],[3,4]);self.assertEqual(len(changes),1)

    def test_comma_is_not_terminal_punctuation(self):
        before,h,events,changes=self.apply(mutate=lambda a,h:a[5].update(xpos='SCM'))
        self.assertEqual(h,before);self.assertEqual(events,[])

    def test_nonfinite_auxiliary_does_not_license_terminal_move(self):
        before,h,events,changes=self.apply(mutate=lambda a,h:a[4].update(xpos='VX+EAN'))
        self.assertEqual(h,before);self.assertEqual(changes,[])

    def test_adjacent_auxiliary_does_not_override_another_original_scope(self):
        before,h,events,changes=self.apply(mutate=lambda a,h:h.update({5:1}))
        self.assertEqual(h,before);self.assertEqual(events,[])

    def test_nested_auxiliary_uses_final_component(self):
        before,h,events,changes=self.apply(nested=True)
        self.assertEqual(h[6],5);self.assertEqual(events[0]['auxiliary_chain'],[3,4,5])
        self.assertEqual((h[1],h[2]),(3,3))

    def test_internal_clause_mark_does_not_select_external_reporting_verb(self):
        before,h,events,changes=self.apply(reported=True)
        self.assertEqual(h[5],4);self.assertNotEqual(h[5],6)
        self.assertEqual(events[0]['constituency']['original_penn']['domain'],'S-COMP')


class PunctuationReviewTests(unittest.TestCase):
    def test_short_years_are_not_a_quotation_pair(self):
        from revise_penn_dependency_heads import nonquoting_apostrophes,paired_quotations
        rows=[[str(i),f] for i,f in enumerate(["'",'92','-',"'",'93','시즌'],1)]
        self.assertEqual(nonquoting_apostrophes(rows),{1,4})
        self.assertEqual(paired_quotations(rows),[])

    def test_real_quotation_keeps_pairing(self):
        from revise_penn_dependency_heads import nonquoting_apostrophes,paired_quotations
        rows=[[str(i),f] for i,f in enumerate(["'",'92년','사건',"'"],1)]
        self.assertEqual(nonquoting_apostrophes(rows),set())
        self.assertEqual(paired_quotations(rows),[(1,4)])

    def test_source_review_changes_only_the_named_punctuation(self):
        from revise_penn_dependency_heads import apply_reviewed_punctuation
        rows,a,heads,w,groups=TerminalPunctuationTests().fixture()
        before=heads.copy();item={'token_id':5,'form':'.','expected_original_head':3,'expected_input_head':3,'revised_head':4,'decision':'repair','kind':'test','reason':'finite clause'}
        events,changes=apply_reviewed_punctuation(rows,heads,{},w,{},[item])
        self.assertEqual(heads,{**before,5:4});self.assertEqual(len(changes),1)
        with self.assertRaises(AssertionError):apply_reviewed_punctuation(rows,heads,{},w,{},[item])


if __name__=='__main__':unittest.main()
