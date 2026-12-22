#!/usr/bin/env python3
"""Apply the Penn dependency annotation patch; Python standard library only."""
import argparse
import gzip
import hashlib
import json
import re
import shutil
import sys
import tempfile
from pathlib import Path

PATCH_NAME = '00-penn-korean-dependencies.patch.json.gz'
SCHEMA = 'penn-korean-dependencies-field-patch-1'
COLUMNS = 'ID FORM LEMMA UPOS XPOS FEATS HEAD DEPREL DEPS MISC'


def digest(data):
    return hashlib.sha256(data).hexdigest()


def read_normalized(path):
    return path.read_bytes().decode('utf-8-sig').replace('\r\n', '\n').replace('\r', '\n').encode('utf-8')


def parse(data, columns):
    result, headers, rows = [], [], []
    for line in data.decode('utf-8').splitlines() + ['']:
        if not line.strip():
            if headers or rows:
                if not rows:
                    raise ValueError('Sentence has no token rows')
                result.append((headers, rows))
                headers, rows = [], []
        elif line.startswith('#'):
            if rows:
                raise ValueError('Header occurs after token rows')
            headers.append(line)
        else:
            row = line.split('\t')
            if len(row) != columns or row[0] != str(len(rows) + 1):
                raise ValueError('Unexpected columns or nonconsecutive integer token IDs')
            rows.append(row)
    return result


def serialize(sentences):
    return ''.join('\n'.join(headers + ['\t'.join(r) for r in rows]) + '\n\n'
                   for headers, rows in sentences).encode('utf-8')


def header_value(headers, key):
    prefix = '# ' + key + ' = '
    matches = [line[len(prefix):] for line in headers if line.startswith(prefix)]
    if len(matches) != 1:
        raise ValueError('Expected exactly one ' + key + ' header')
    return matches[0]


def edit_string(source, pieces):
    result = []
    for piece in pieces:
        if isinstance(piece, str):
            result.append(piece)
        elif (isinstance(piece, list) and len(piece) == 2
              and all(type(v) is int for v in piece)
              and 0 <= piece[0] <= piece[1] <= len(source)):
            result.append(source[piece[0]:piece[1]])
        else:
            raise ValueError('Invalid source-relative string edit')
    return ''.join(result)


def updates(rows, entries, column):
    seen = set()
    for position, value in entries:
        if type(position) is not int or not 1 <= position <= len(rows) or position in seen:
            raise ValueError('Invalid or duplicate token update')
        if not isinstance(value, str) or any(c in value for c in '\t\n\r'):
            raise ValueError('Invalid token field')
        rows[position - 1][column] = value
        seen.add(position)


def validate_graph(rows):
    heads = [int(row[10]) for row in rows]
    if heads.count(0) != 1 or any(h < 0 or h > len(rows) for h in heads):
        raise ValueError('Revised dependency tree has invalid roots or HEAD indices')
    for token, row in enumerate(rows, 1):
        if row[11] in ('', '_') or (row[11] == 'root') != (heads[token - 1] == 0):
            raise ValueError('Missing or inconsistent revised DEPREL')
        visited, current = set(), token
        while current:
            if current in visited:
                raise ValueError('Cycle in revised dependency tree')
            visited.add(current)
            current = heads[current - 1]


def reconstruct(original, spec, pool):
    source = parse(original, 10)
    if len(source) != len(spec['sentences']):
        raise ValueError('Sentence count mismatch')
    result = []
    for (old_headers, old_rows), change in zip(source, spec['sentences']):
        if header_value(old_headers, 'sent_id') != change['source_sent_id']:
            raise ValueError('Original sentence ID mismatch')
        if len(old_rows) != change['tokens']:
            raise ValueError('Token count mismatch')
        headers = []
        for entry in change['headers']:
            if entry[0] == 'copy':
                headers.append(old_headers[entry[1]])
            elif entry[0] == 'literal':
                headers.append(pool[entry[1]])
            elif entry[0] == 'edit':
                headers.append(edit_string(old_headers[entry[1]], entry[2]))
            else:
                raise ValueError('Unknown header instruction')
        if any(not h.startswith('#') or '\n' in h or '\r' in h for h in headers):
            raise ValueError('Invalid output header')
        rows = [r[:] + [r[6], r[7]] for r in old_rows]
        updates(rows, change.get('heads', []), 10)
        updates(rows, change.get('deprels', []), 11)
        for position, pieces in change.get('forms', []):
            if type(position) is not int or not 1 <= position <= len(rows):
                raise ValueError('Invalid FORM update')
            rows[position - 1][1] = edit_string(rows[position - 1][1], pieces)
        validate_graph(rows)
        result.append((headers, rows))
    return result


def standard_conllu(sentences):
    result = []
    # Audit-specific status headers describe the historical extra columns.
    retained = {'sent_id', 'text', 'source_sent_id', 'original_ud_sent_id',
                'source_file', 'source_sentence', 'split', 'dataset_group',
                'source_form_differences', 'protected_constituency_source_preserved'}
    for headers, rows in sentences:
        new_headers = [h for h in headers if h.startswith('# ')
                       and h[2:].split(' = ', 1)[0] in retained]
        new_headers += ['# columns = ' + COLUMNS,
                        '# dependency_annotation = revised_HEAD_and_DEPREL']
        new_rows = [r[:6] + r[10:12] + r[8:10] for r in rows]
        result.append((new_headers, new_rows))
    return result


def load_patch(path):
    with gzip.open(path, 'rt', encoding='utf-8') as stream:
        patch = json.load(stream)
    if patch.get('schema') != SCHEMA:
        raise ValueError('Unsupported patch format')
    names = [s['name'] for s in patch['files']]
    if len(names) != len(set(names)) or any(not re.fullmatch(r'[0-9]+\.fid\.conllu', n) for n in names):
        raise ValueError('Unsafe or duplicate output filename')
    return patch


def apply(patch_path, input_dir, output_dir=None, output_format='audit', check=False):
    patch = load_patch(patch_path)
    input_dir = Path(input_dir).resolve()
    if not input_dir.is_dir():
        raise ValueError('Input must be the original .conllu directory')
    original = {}
    for spec in patch['files']:
        path = input_dir / spec['name']
        if not path.is_file():
            raise ValueError('Missing original file: ' + spec['name'])
        data = read_normalized(path)
        if digest(data) != spec['source_sha256']:
            raise ValueError('Original file does not match the required release: ' + spec['name'])
        original[spec['name']] = data
    report = dict(patch['counts'], input_verified=True, format=output_format)
    if check:
        return report
    if output_dir is None:
        raise ValueError('--output is required unless --check is used')
    output_dir = Path(output_dir).resolve()
    if output_dir.exists() or output_dir.is_relative_to(input_dir):
        raise ValueError('Output must be a new directory outside the original input directory')
    output_dir.parent.mkdir(parents=True, exist_ok=True)
    staging = Path(tempfile.mkdtemp(prefix='.' + output_dir.name + '-', dir=output_dir.parent))
    try:
        for spec in patch['files']:
            sentences = reconstruct(original[spec['name']], spec, patch['header_literals'])
            data = serialize(sentences)
            if digest(data) != spec['revised_sha256']:
                raise ValueError('Reconstructed output does not match the verified target: ' + spec['name'])
            if output_format == 'conllu':
                data = serialize(standard_conllu(sentences))
            (staging / spec['name']).write_bytes(data)
        if output_dir.exists():
            raise ValueError('Output directory appeared during application')
        staging.rename(output_dir)
    except BaseException:
        shutil.rmtree(staging, ignore_errors=True)
        raise
    return dict(report, output_verified=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', required=True, type=Path, help='Original LDC2023T05 .conllu directory')
    parser.add_argument('--output', type=Path, help='New output directory; original files are never overwritten')
    parser.add_argument('--patch', type=Path, default=Path(__file__).with_name(PATCH_NAME))
    parser.add_argument('--format', choices=('audit', 'conllu'), default='audit',
                        help='audit: exact 12-column release; conllu: revised standard 10-column files')
    parser.add_argument('--check', action='store_true', help='Check original input without writing output')
    args = parser.parse_args()
    try:
        print(json.dumps(apply(args.patch, args.input, args.output, args.format, args.check), ensure_ascii=False, indent=2))
    except (ValueError, KeyError, IndexError, TypeError, OSError, UnicodeError) as error:
        parser.exit(1, 'Patch not applied: ' + str(error) + '\n')


if __name__ == '__main__':
    main()
