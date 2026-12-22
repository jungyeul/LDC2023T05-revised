#!/usr/bin/env python3
"""Verify exact patch recovery, standard export, refusal paths and source preservation."""
import argparse
import gzip
import json
import shutil
import sys
import tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from apply_patch import apply, digest, load_patch, parse, read_normalized


def verify(original, revised, patch, report_path):
    before = {p.name: digest(p.read_bytes()) for p in original.glob('*.conllu')}
    spec = load_patch(patch)
    results = {}
    with tempfile.TemporaryDirectory(prefix='penn-patch-verification-') as name:
        work = Path(name)
        checked = apply(patch, original, check=True)
        assert checked['input_verified']
        results['input_preflight'] = True
        audit, standard = work / 'audit', work / 'standard'
        apply(patch, original, audit)
        assert sorted(p.name for p in audit.iterdir()) == sorted(before)
        assert all((audit / n).read_bytes() == (revised / n).read_bytes() for n in before)
        results['all_audit_files_byte_identical'] = True
        apply(patch, original, standard, 'conllu')
        sentences = tokens = 0
        for name in sorted(before):
            a = parse((audit / name).read_bytes(), 12)
            b = parse((standard / name).read_bytes(), 10)
            assert len(a) == len(b)
            for (ah, ar), (bh, br) in zip(a, b):
                assert br == [r[:6] + r[10:12] + r[8:10] for r in ar]
                assert sum(r[6] == '0' for r in br) == 1
                assert all(r[7] not in ('', '_') for r in br)
                assert all(r[8] == '_' for r in br)
                sentences += 1
                tokens += len(br)
        results['standard_export_exact_field_mapping'] = True
        results['standard_export_complete_labels_single_roots'] = True
        assert sentences == spec['counts']['sentences'] and tokens == spec['counts']['tokens']
        source_copy = work / 'source'
        shutil.copytree(original, source_copy, copy_function=shutil.copyfile)
        source_copy.chmod(0o700)
        # Official release integrity checks tolerate transport line endings and a BOM.
        first = source_copy / spec['files'][0]['name']
        raw = first.read_bytes()
        first.write_bytes(b'\xef\xbb\xbf' + raw.replace(b'\n', b'\r\n'))
        apply(patch, source_copy, work / 'normalized')
        assert all((work / 'normalized' / n).read_bytes() == (revised / n).read_bytes() for n in before)
        results['bom_and_crlf_input_recovery'] = True
        first.write_bytes(raw + b'# tampered\n')
        try:
            apply(patch, source_copy, work / 'should-not-exist')
        except ValueError:
            assert not (work / 'should-not-exist').exists()
        else:
            raise AssertionError('Modified source accepted')
        results['modified_input_rejected_without_output'] = True
        first.unlink()
        try:
            apply(patch, source_copy, work / 'missing-output')
        except ValueError:
            assert not (work / 'missing-output').exists()
        else:
            raise AssertionError('Missing source accepted')
        results['missing_input_rejected_without_output'] = True
        try:
            apply(patch, original, audit)
        except ValueError:
            pass
        else:
            raise AssertionError('Existing output accepted')
        assert all((audit / n).read_bytes() == (revised / n).read_bytes() for n in before)
        results['existing_output_preserved'] = True
        broken = load_patch(patch)
        broken['files'][0]['revised_sha256'] = '0' * 64
        bad_patch = work / 'broken.json.gz'
        bad_patch.write_bytes(gzip.compress(json.dumps(broken).encode(), mtime=0))
        try:
            apply(bad_patch, original, work / 'broken-output')
        except ValueError:
            assert not (work / 'broken-output').exists()
            assert not list(work.glob('.broken-output-*'))
        else:
            raise AssertionError('Bad reconstructed output accepted')
        results['incorrect_target_rejected_and_staging_removed'] = True
        broken['files'][0]['name'] = '../escape.conllu'
        bad_patch.write_bytes(gzip.compress(json.dumps(broken).encode(), mtime=0))
        try:
            load_patch(bad_patch)
        except ValueError:
            pass
        else:
            raise AssertionError('Unsafe filename accepted')
        results['unsafe_patch_path_rejected'] = True
    assert before == {p.name: digest(p.read_bytes()) for p in original.glob('*.conllu')}
    results['official_original_files_unchanged'] = True
    assert not any(h.startswith('# text = ') for h in spec['header_literals'])
    results['no_complete_sentence_text_literals_in_patch'] = True
    report = dict(patch=patch.name, patch_sha256=digest(patch.read_bytes()),
                  patch_bytes=patch.stat().st_size, counts=spec['counts'], checks=results,
                  passed=all(results.values()))
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--original', type=Path, required=True)
    p.add_argument('--revised', type=Path, required=True)
    p.add_argument('--patch', type=Path, default=Path(__file__).resolve().parents[1] / '00-penn-korean-dependencies.patch.json.gz')
    p.add_argument('--report', type=Path, default=Path(__file__).resolve().parents[1] / 'reports/patch-validation.json')
    a = p.parse_args()
    verify(a.original, a.revised, a.patch, a.report)
