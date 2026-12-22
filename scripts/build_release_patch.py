#!/usr/bin/env python3
"""Build a sparse Penn dependency patch from licensed source and adjudicated files."""
import argparse
import difflib
import gzip
import json
import sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from apply_patch import SCHEMA, digest, header_value, parse, read_normalized, reconstruct, serialize


def delta(source, target):
    pieces = []
    for tag, a, b, c, d in difflib.SequenceMatcher(None, source, target, autojunk=False).get_opcodes():
        if tag == 'equal':
            pieces.append([a, b])
        elif tag in ('insert', 'replace'):
            pieces.append(target[c:d])
    return pieces


def build(original_dir, revised_dir, output):
    original_files = sorted(original_dir.glob('*.conllu'))
    revised_files = sorted(revised_dir.glob('*.conllu'))
    if not original_files or [f.name for f in original_files] != [f.name for f in revised_files]:
        raise ValueError('Original and revised filename sets must match exactly')
    pool, pool_indices, files, counts = [], {}, [], Counter()
    for original_path, revised_path in zip(original_files, revised_files):
        original = read_normalized(original_path)
        revised = read_normalized(revised_path)
        source, target = parse(original, 10), parse(revised, 12)
        if len(source) != len(target):
            raise ValueError('Sentence alignment mismatch: ' + original_path.name)
        spec = dict(name=original_path.name, source_sha256=digest(original),
                    revised_sha256=digest(revised), sentences=[])
        for (oh, ors), (rh, rrs) in zip(source, target):
            sid = header_value(oh, 'sent_id')
            if sid != header_value(rh, 'original_ud_sent_id') or len(ors) != len(rrs):
                raise ValueError('Sentence or token alignment mismatch: ' + sid)
            change = dict(source_sent_id=sid, tokens=len(ors), headers=[])
            original_headers = {line: i for i, line in enumerate(oh)}
            original_text = next(i for i, h in enumerate(oh) if h.startswith('# text = '))
            for h in rh:
                if h in original_headers:
                    change['headers'].append(['copy', original_headers[h]])
                elif h.startswith('# text = '):
                    pieces = delta(oh[original_text], h)
                    change['headers'].append(['edit', original_text, pieces])
                    counts['text_headers_adjusted'] += 1
                    counts['text_characters_inserted'] += sum(len(x) for x in pieces if isinstance(x, str))
                else:
                    if h not in pool_indices:
                        pool_indices[h] = len(pool)
                        pool.append(h)
                    change['headers'].append(['literal', pool_indices[h]])
            for index, (before, after) in enumerate(zip(ors, rrs), 1):
                for column in range(10):
                    if before[column] != after[column]:
                        if column != 1:
                            raise ValueError('Unexpected change to original field: ' + sid)
                        change.setdefault('forms', []).append([index, delta(before[column], after[column])])
                        counts['forms_adjusted'] += 1
                if before[6] != after[10]:
                    change.setdefault('heads', []).append([index, after[10]])
                    counts['heads_changed'] += 1
                if before[7] != after[11]:
                    change.setdefault('deprels', []).append([index, after[11]])
                    counts['deprels_changed'] += 1
            counts['sentences'] += 1
            counts['tokens'] += len(ors)
            spec['sentences'].append(change)
        if serialize(reconstruct(original, spec, pool)) != revised:
            raise ValueError('Exact reconstruction failed: ' + original_path.name)
        files.append(spec)
        counts['files'] += 1
    patch = dict(schema=SCHEMA, source_resource='Penn Korean Universal Dependency Treebank (LDC2023T05)',
                 source_url='https://catalog.ldc.upenn.edu/LDC2023T05',
                 normalization='UTF-8; remove optional BOM and normalize CRLF/CR to LF',
                 counts=dict(counts), header_literals=pool, files=files)
    if any(h.startswith('# text = ') for h in pool):
        raise ValueError('A complete sentence text must never be embedded as a header literal')
    output.parent.mkdir(parents=True, exist_ok=True)
    payload = (json.dumps(patch, ensure_ascii=False, separators=(',', ':')) + '\n').encode('utf-8')
    output.write_bytes(gzip.compress(payload, mtime=0))
    print(json.dumps(dict(counts, patch_bytes=output.stat().st_size), indent=2))


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--original', type=Path, required=True)
    p.add_argument('--revised', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    a = p.parse_args()
    build(a.original, a.revised, a.output)
