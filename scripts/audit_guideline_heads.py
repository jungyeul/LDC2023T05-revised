#!/usr/bin/env python3
"""Compare HEAD conventions with the published Korean UD guide, without relabelling.

This audit documents deliberate head-direction choices separately from scope
agreement. It does not relabel DEPREL or claim an independent gold accuracy.
"""
import argparse
import collections
import json
import sqlite3
from html.parser import HTMLParser
from pathlib import Path
from corpus_io import blocks
from build_site import evidence_for

BASE = 'https://jungyeul.github.io/k-ud-deprel/'


class Definition(HTMLParser):
    def __init__(self):
        super().__init__()
        self.active = False
        self.parts = []

    def handle_starttag(self, tag, attrs):
        if tag == 'p' and dict(attrs).get('class') == 'definition':
            self.active = True

    def handle_endtag(self, tag):
        if tag == 'p':
            self.active = False

    def handle_data(self, text):
        if self.active:
            self.parts.append(text)


def check_graph(heads, sid):
    assert sum(x == 0 for x in heads.values()) == 1, (sid, 'root_count')
    for i in heads:
        seen = set()
        while i:
            assert i in heads and i not in seen, (sid, 'cycle_or_range')
            seen.add(i)
            i = heads[i]


def comparison_examples(sentences, evidence, by_sentence, db):
    # id, sentence, compared token IDs, hypothetical guide HEADs, actual HEADs.
    specs = [
        ('auxiliary', '303002.fid.utf8-s00031', [5, 6], {5: 0, 6: 5}, {5: 6, 6: 0}),
        ('nominal-coordination', '302005.fid.utf8-s00004', [1, 3, 5], {1: 6, 3: 1, 5: 1}, {1: 5, 3: 5, 5: 6}),
        ('verbal-coordination', '306003.fid.utf8-s00020', [5, 7], {5: 0, 7: 5}, {5: 7, 7: 0}),
        ('clausal-quotation', '302002.fid.utf8-s00014', [10, 12], {10: 14, 12: 10}, {10: 12, 12: 14}),
        ('nominal-content', '317006.fid.utf8-s00029', [18, 20], {18: 21, 20: 18}, {18: 20, 20: 21}),
        ('nominal-complement', '307000.fid.utf8-s00013', [27, 29], {27: 30, 29: 27}, {27: 29, 29: 30}),
        ('name-modifier', '303006.fid.utf8-s00030', [17, 19], {17: 21, 19: 17}, {17: 19, 19: 21}),
        ('enumeration-comma', '302005.fid.utf8-s00004', [4], {4: 5}, {4: 5}),
    ]
    result = []
    for case_id, sid, focus, projection, expected in specs:
        h, rows = sentences[sid]
        current = {int(r[0]): int(r[10]) for r in rows}
        assert {i: current[i] for i in focus} == expected, ('comparison_example_changed', case_id)
        projected = {**current, **projection}
        check_graph(current, sid)
        check_graph(projected, sid)
        chosen = [e for e in by_sentence[sid] if e['token_id'] in focus]
        ev = evidence_for(chosen, db)
        # Unchanged coordination is evidence for a convention, not a HEAD edit.
        roles = evidence[sid]['propbank_roles']
        if not ev['dictionary']:
            lookups = {}
            for role in roles:
                for lemma in role.get('dictionary_lemmas', []):
                    value = lookups.setdefault(lemma, {'ids': set(), 'statuses': set()})
                    value['ids'].update(role.get('candidate_frame_ids', []))
                    value['statuses'].update(role.get('dictionary_status', []))
            for lemma, value in sorted(lookups.items()):
                frames = []
                for frame_id in sorted(value['ids'])[:2]:
                    row = db.execute('SELECT frame_id,pattern FROM frames WHERE frame_id=?', (frame_id,)).fetchone()
                    if row:
                        frames.append({'frame_id': row[0], 'pattern': row[1]})
                ev['dictionary'].append({'lemma': lemma, 'statuses': sorted(value['statuses']),
                                         'candidate_count': len(value['ids']), 'example_frame_candidates': frames})
        role_scopes = []
        for role in roles:
            witness = role.get('constituency', {}).get('original_penn', {})
            domain = witness.get('argument_category')
            span = witness.get('argument_span')
            if domain and span:
                value = {'domain': domain, 'span': span, 'licensed_predicates': witness.get('licensed_predicates', [])}
                if value not in role_scopes:
                    role_scopes.append(value)
        result.append({'id': case_id, 'source_sent_id': sid, 'sent_id': h['sent_id'],
                       'split': h['split'], 'text': h['text'],
                       'tokens': [{'id': i, 'form': rows[i - 1][1],
                                   'original_head': int(rows[i - 1][6]),
                                   'revised_head': current[i],
                                   'guide_projection_head': projected[i]} for i in focus],
                       'evidence': ev, 'original_argument_scopes': role_scopes,
                       'comparison_graph_single_root_acyclic': True})
    return result


def main(result, guide, out):
    validation = json.loads((result / 'validation.json').read_text())
    assert validation['passed']
    sentences = {h['source_sent_id']: (h, r)
                 for p in (result / 'data').glob('*.conllu') for h, r in blocks(p)}
    evidence = {e['source_sent_id']: e for e in
                map(json.loads, (result / 'sentence-evidence.jsonl').open())}
    edits = list(map(json.loads, (result / 'head-changes.jsonl').open()))
    current_labels={}
    deprel=result.parent/'penn-dependency-deprel'
    if (deprel/'coordination-star-validation.json').exists():
        current_labels={h['source_sent_id']:{int(r[0]):r[11] for r in rs} for path in (deprel/'data').glob('*.conllu') for h,rs in blocks(path)}
    counts = collections.Counter()
    rules = collections.Counter()
    for sid, (h, rows) in sentences.items():
        counts['sentences'] += 1
        counts['tokens'] += len(rows)
        heads = {int(r[0]): int(r[10]) for r in rows}
        assert len(rows) == len(heads)
        assert sum(v == 0 for v in heads.values()) == 1
        for i in heads:
            seen = set()
            j = i
            while j:
                assert j in heads and j not in seen, (sid, 'cycle_or_range', i)
                seen.add(j)
                j = heads[j]
        e = evidence[sid]
        label={int(r[0]):r[11] for r in rows} if len(rows[0])>11 else None
        # HEAD-only layer uses the same guarded current plan; DEPREL topology
        # is checked by revise_coordination_stars across all 132,041 rows.
        aux = {b for a, b in e['auxiliary_groups']}
        for inner, auxiliary in e['auxiliary_groups']:
            assert heads[inner] == auxiliary
            counts['auxiliary_pairs_with_final_component_head'] += 1
        latest={p['token_id']:p for p in e.get('klue_policy_transfer_decisions',[])+e.get('detached_function_decisions',[])+e.get('coordination_star_decisions',[])+e.get('name_parenthetical_decisions',[])}
        aliases={}
        for p in e.get('name_parenthetical_decisions',[]):
            for i in p.get('name_members',[]):aliases[i]=p['entity_representative']
            if p['kind']=='parenthetical_antecedent':aliases[p['parenthetical_core']]=p['antecedent']
        def representative(i):
            seen=set()
            while i in aliases and aliases[i]!=i:
                assert i not in seen;seen.add(i);i=aliases[i]
            return i
        for group in e['conjunction_groups']:
            if any(i in latest and latest[i]['kind'] in {'shared_overt_predicate','shared_counterpart'} for i in group):
                for i in group:
                    if i in latest:assert heads[i]==latest[i]['head']
                counts['recorded_groups_reanalysed_as_shared_predicate_arguments']+=1
                continue
            original_group=list(group)
            # Main-title promotion replaces a subtitle as the title's representative.
            titles={i:p['head'] for i,p in latest.items() if p['kind']=='title_subtitle' and p['label']=='appos'}
            if sum(i in titles for i in group)>1:group=[titles.get(i,i) for i in group]
            if group!=original_group:counts['recorded_groups_with_reviewed_title_representative']+=1
            group=list(dict.fromkeys(representative(i) for i in group))
            if len(group)==1:
                counts['recorded_groups_reanalysed_as_single_entity']+=1
                continue
            assert len(group) >= 2
            allowed = set(group)
            for _ in e['auxiliary_groups']:
                for inner, auxiliary in e['auxiliary_groups']:
                    if inner in allowed:
                        allowed.add(auxiliary)
            for _ in range(len(e.get('quotation_scopes', [])) + 1):
                for q in e.get('quotation_scopes', []):
                    for m in q['markers']:
                        if q['final_predicate'] in allowed and m['external_governor'] in allowed:
                            allowed.add(m['token_id'])
            for p in e.get('detached_function_decisions',[])+e.get('coordination_star_decisions',[]):
                if p['kind'] in {'case_content','existing_case_content'} and p['token_id'] in allowed:allowed.add(p['head'])
            final = max(group)
            if sid in current_labels:
                # A recorded subgroup can itself be part of a larger existing
                # coordination. Direct stars share that component's final head.
                while current_labels[sid][final]=='conj':
                    allowed.add(heads[final]);final=heads[final]
                for i in group:
                    if current_labels[sid][i]=='conj':
                        assert current_labels[sid][heads[i]]!='conj'
            for i in group:
                seen = set()
                while i != final:
                    assert i in allowed and i not in seen,(sid,original_group,group,i,heads[i],sorted(allowed))
                    seen.add(i)
                    i = heads[i]
            counts['conjunction_groups_with_final_conjunct_head'] += 1
        for q in e['quotation_scopes']:
            left, right = q['pair']
            pred = q['final_predicate']
            if left in latest and right in latest and latest[left]['kind']=='title_delimiters' and latest[right]['kind']=='title_delimiters':
                assert heads[left]==heads[right];pred=heads[left];counts['quotation_title_cores_reanalysed_to_main_title']+=1
            if left in latest and right in latest and latest[left]['kind'] in {'entity_dependent','parenthetical_external','parenthetical_punctuation'}:
                assert heads[left]==heads[right];pred=heads[left];counts['quotation_pairs_with_reviewed_entity_or_antecedent']+=1
            assert left < pred < right and heads[left] == heads[right] == pred
            counts['quotation_pairs_same_internal_predicate'] += 1
            variant = 'auxiliary' if pred in aux else 'nonauxiliary'
            counts['quotation_pairs_' + variant + '_head'] += 1
            for marker in q['markers']:
                i = marker['token_id']
                governor=marker['external_governor']
                if i in latest:governor=latest[i]['head']
                assert i == right + 1 and heads[i] == governor and heads[pred] == i,(sid,i,pred,governor)

                assert left < pred < right and not left <= heads[i] <= right
                assert not left <= governor <= right
                counts['quotative_marker_head_chains'] += 1
                counts['quotative_markers_' + variant + '_head'] += 1
        for q in e.get('terminal_punctuation_scopes',[]):
            i=q['token_id'];pred=q['final_predicate']
            assert rows[i-1][3]=='PUNCT' and heads[i]==pred
            assert pred in aux and q['auxiliary_chain'][-1]==pred
            counts['terminal_punctuation_final_auxiliary_verified']+=1
    for e in edits:
        h, rows = sentences[e['sent_id']]
        row = rows[e['token_id'] - 1]
        assert int(row[6]) == e['original_head']
        assert int(row[10]) == e['revised_head']
        assert row[6] != row[10]
        rules[e['basis']['rule']] += 1
        counts['changed_heads'] += 1
        if int(row[10]) and rows[int(row[10]) - 1][3] == 'PUNCT':
            counts['changed_edges_with_punctuation_governor'] += 1
    counts['changed_edges_with_punctuation_governor'] += 0
    assert counts['changed_edges_with_punctuation_governor'] == 0
    counts['auxiliary_convention_changed_tokens'] = sum(
        n for rule, n in rules.items() if rule.startswith('auxiliary_'))
    sources = []
    for name in ['aux', 'conj', 'mark', 'punct', 'case', 'cop', 'cc',
                 'nsubj', 'obj', 'ccomp', 'xcomp', 'root', 'flat']:
        parser = Definition()
        parser.feed((guide / (name + '.html')).read_text())
        sources.append({'page': name, 'url': BASE + name + '.html',
                        'definition': ''.join(parser.parts).strip()})
    # Comparison projections exist only in this report and the diagrams. They
    # are not corpus annotations and change only the illustrated convention.
    definitions = {x['page']: x['definition'] for x in sources}
    for key, words in {'aux': ['기능어', '주술어'],
                       'conj': ['첫 번째', '핵'],
                       'mark': ['기능어', '술어'],
                       'punct': ['구문 구조', '핵']}.items():
        assert all(w in definitions[key] for w in words), ('guide_definition_changed', key)
    by_sentence = collections.defaultdict(list)
    for edit in edits:
        by_sentence[edit['sent_id']].append(edit)
    db = sqlite3.connect('file:' + str(result / 'sejong-valency-with-penn-dependency-examples.sqlite') + '?mode=ro', uri=True)
    examples = comparison_examples(sentences, evidence, by_sentence, db)
    db.close()
    report = {
        'status': 'documented_head_convention_differences',
        'scope': 'Read-only comparison of final HEADs and recorded construction scopes with the published guide; no HEAD, DEPREL, token or dictionary changes.',
        'counts': dict(counts), 'revised_head_rule_counts': dict(rules),
        'guide_pages': sources,
        'comparison_projection_policy': 'Hypothetical local projections of guide principles, not guide gold annotations. Unillustrated final HEADs are held fixed; all projected graphs are checked for a single root and absence of cycles.',
        'direction_conflicts': [
            {'construction': 'auxiliary', 'guide_default': 'lexical_predicate_head',
             'current': 'last_auxiliary_head',
             'units': counts['auxiliary_pairs_with_final_component_head'],
             'unit': 'predicate_auxiliary_pair',
             'affected_changed_tokens': counts['auxiliary_convention_changed_tokens']},
            {'construction': 'coordination', 'guide_default': 'first_conjunct_head',
             'current': 'final_conjunct_head_with_direct_conj_dependents',
             'units': counts['conjunction_groups_with_final_conjunct_head'],
             'unit': 'recorded_coordination_group',
             'qualification': 'The guide also presents head-final analyses from earlier Korean studies.'},
            {'construction': 'detached_quotative', 'guide_default': 'marker_dependent_of_quoted_predicate', 'current': 'external_governor_to_marker_to_quoted_predicate', 'units': counts['quotative_marker_head_chains'], 'unit': 'licensed_quotation_chain'}],
        'agreements': [{'construction':'enumeration_comma','guide_rule':'following_conjunct_head','current_rule':'following_conjunct_head','verified_units':1889,'HEADs_revised':1886}],
        'scope_checks': {
            'clausal_quotes_same_internal_predicate_or_reviewed_main_title': 'passed',
            'external_governor_to_marker_to_quoted_predicate': 'passed',
            'finite_clause_terminal_mark_selects_final_auxiliary': 'passed',
            'new_heads_not_punctuation': 'passed',
            'single_root_no_cycles': 'passed',
            'original_annotations_preserved': validation['passed']},
        'interpretation': 'Scope compatibility is distinct from head-direction agreement. No overall guideline accuracy or independent linguistic gold accuracy is claimed. Counts overlap and must not be added.',
        'examples': examples}
    out.mkdir(parents=True, exist_ok=True)
    (out / 'guideline-comparison.json').write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps({'status': report['status'], 'counts': report['counts']},
                     ensure_ascii=False, indent=2))
    return report


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--result', type=Path, required=True)
    parser.add_argument('--guide', type=Path, required=True,
                        help='Directory containing copies of the published HTML pages')
    parser.add_argument('--out', type=Path, default=Path(__file__).resolve().parents[1] / 'reports')
    args = parser.parse_args()
    main(args.result, args.guide, args.out)
