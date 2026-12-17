#!/usr/bin/env python3
"""Compare HEAD conventions with the published Korean UD guide, without relabelling.

This audit separates scope checks from unresolved head-direction choices. It does
not treat old DEPREL values as labels for revised arcs or report a gold accuracy.
"""
import argparse
import collections
import json
from html.parser import HTMLParser
from pathlib import Path
from corpus_io import blocks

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


def main(result, guide, out):
    validation = json.loads((result / 'validation.json').read_text())
    assert validation['passed']
    sentences = {h['source_sent_id']: (h, r)
                 for p in (result / 'data').glob('*.conllu') for h, r in blocks(p)}
    evidence = {e['source_sent_id']: e for e in
                map(json.loads, (result / 'sentence-evidence.jsonl').open())}
    edits = list(map(json.loads, (result / 'head-changes.jsonl').open()))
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
        aux = {b for a, b in e['auxiliary_groups']}
        for inner, auxiliary in e['auxiliary_groups']:
            assert heads[inner] == auxiliary
            counts['auxiliary_pairs_with_final_component_head'] += 1
        for group in e['conjunction_groups']:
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
            final = max(group)
            for i in group:
                seen = set()
                while i != final:
                    assert i in allowed and i not in seen
                    seen.add(i)
                    i = heads[i]
            counts['conjunction_groups_with_final_conjunct_head'] += 1
        for q in e['quotation_scopes']:
            left, right = q['pair']
            pred = q['final_predicate']
            assert left < pred < right and heads[left] == heads[right] == pred
            counts['quotation_pairs_same_internal_predicate'] += 1
            variant = 'auxiliary' if pred in aux else 'nonauxiliary'
            counts['quotation_pairs_' + variant + '_head'] += 1
            for marker in q['markers']:
                i = marker['token_id']
                assert i == right + 1 and heads[i] == marker['external_governor'] and heads[pred] == i
                assert left < pred < right and not left <= heads[i] <= right
                assert not left <= marker['external_governor'] <= right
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
    examples = []
    for sid, token_ids, issue in [
        ('302002.fid.utf8-s00014', [5, 9, 10, 11, 12], 'auxiliary_and_quote_head'),
        ('302005.fid.utf8-s00004', [1, 2, 3, 4, 5], 'coordination_and_protected_comma')]:
        h, rows = sentences[sid]
        examples.append({'source_sent_id': sid, 'text': h['text'], 'issue': issue,
                         'tokens': [{'id': i, 'form': rows[i - 1][1],
                                     'original_head': int(rows[i - 1][6]),
                                     'revised_head': int(rows[i - 1][10])}
                                    for i in token_ids]})
    report = {
        'status': 'head_policy_choice_pending',
        'scope': 'All revised HEADs plus recorded auxiliary, coordination, quotation and terminal-punctuation scopes; no DEPREL reassignment.',
        'counts': dict(counts), 'revised_head_rule_counts': dict(rules),
        'guide_pages': sources,
        'direction_conflicts': [
            {'construction': 'auxiliary', 'guide_default': 'lexical_predicate_head',
             'current': 'last_auxiliary_head',
             'units': counts['auxiliary_pairs_with_final_component_head'],
             'unit': 'predicate_auxiliary_pair',
             'affected_changed_tokens': counts['auxiliary_convention_changed_tokens']},
            {'construction': 'coordination', 'guide_default': 'first_conjunct_head',
             'current': 'final_conjunct_head_with_original_internal_path',
             'units': counts['conjunction_groups_with_final_conjunct_head'],
             'unit': 'recorded_coordination_group',
             'qualification': 'The guide also presents head-final analyses from earlier Korean studies.'},
            {'construction': 'enumeration_comma',
             'guide_example': 'following_conjunct_head',
             'current': 'preceding_conjunct_head_in_user_confirmed_example',
             'source_sent_id': '302005.fid.utf8-s00004', 'dependent': 4,
             'current_head': 3, 'guide_example_head': 5},
            {'construction': 'detached_quotative', 'guide_default': 'marker_dependent_of_quoted_predicate', 'current': 'external_governor_to_marker_to_quoted_predicate', 'units': counts['quotative_marker_head_chains'], 'unit': 'licensed_quotation_chain'}],
        'scope_checks': {
            'clausal_quotes_same_internal_predicate': 'passed',
            'external_governor_to_marker_to_quoted_predicate': 'passed',
            'finite_clause_terminal_mark_selects_final_auxiliary': 'passed',
            'new_heads_not_punctuation': 'passed',
            'single_root_no_cycles': 'passed',
            'original_annotations_preserved': validation['passed']},
        'interpretation': 'Scope compatibility is distinct from head-direction agreement. No overall guideline accuracy or independent linguistic gold accuracy is claimed. Counts overlap and must not be added.',
        'examples': examples}
    out.mkdir(parents=True, exist_ok=True)
    (out / 'guideline-alignment.json').write_text(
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
