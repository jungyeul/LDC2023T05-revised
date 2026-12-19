#!/usr/bin/env python3
"""Apply the user-adopted functional-head ccomp rule to exactly 2,774 edges."""
import argparse
import collections
import hashlib
import json
import os
import shutil
from pathlib import Path

from corpus_io import blocks
from assess_deprels import export_review_tables, write_json

RULE = "aux_functional_ccomp_adopted"
DEFINITION = "어휘 술어 또는 기능핵이 취하는 서술 보충부의 핵을 해당 상위 핵에 ccomp로 연결한다."
REASON = "사용자가 채택한 기능핵 서술 보충부 기준을 적용했다. 기존 두 사전·원본 판정을 보존하고 현재 HEAD와 본용언 논항을 이동하지 않은 채 ccomp를 부착한다. 표준 UD의 aux를 역방향 부착한 것이 아니라 ccomp의 프로젝트별 정의 확장이다."


def key(e):
    return e["source_sent_id"], e["token_id"]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def validate(result, work):
    if (result / 'enumeration-comma-revision-summary.json').exists():
        from apply_enumeration_commas import validate as validate_comma_revision
        spec=json.loads((result/'summary.json').read_text())['enumeration_comma_revision'];validate_comma_revision(result/spec['head_output_relative_to_deprel'],result)
        old=json.loads((result/'auxiliary-policy-adoption-validation.json').read_text());assert old['passed'];old['later_enumeration_HEAD_revision_preserves_adopted_targets']=True
        write_json(result/'auxiliary-policy-adoption-validation.json',old);return old
    report = json.loads((result / "auxiliary-policy-adoption-summary.json").read_text())
    adopted = {key(e): e for e in map(json.loads, (result / "auxiliary-policy-adoption.jsonl").open())}
    before = {key(e): e for e in map(json.loads, (work / "target-before.jsonl").open())}
    assert len(adopted) == len(before) == 2774 and set(adopted) == set(before)
    unchanged = hashlib.sha256(); n = 0
    for line in (result / "token-decisions.jsonl").open():
        e = json.loads(line); k = key(e)
        if k not in adopted:
            unchanged.update(line.encode()); continue
        old = before[k]; a = adopted[k]
        assert (e["head"], e["form"], e["status"], e["proposed_deprel"], e["rule"]) == (old["head"], old["form"], "supported", "ccomp", RULE)
        restored = dict(e)
        restored.pop("auxiliary_policy_adoption")
        restored.update(restored.pop("initial_auxiliary_policy_assessment"))
        assert restored == old, ("unexpected_decision_change", k)
        assert e["auxiliary_policy_adoption"] == a
        assert old["status"] == "policy_review" and old["proposed_deprel"] == "_"
        n += 1
    assert n == 2774 and unchanged.hexdigest() == report["non_target_decision_digest"]
    changed = 0; actual = set()
    for p in (result / "data").glob("*.conllu"):
        sid = None; restored_lines = []
        for line in p.read_text().splitlines(keepends=True):
            if line.startswith("# source_sent_id = "):
                sid = line.strip().split(" = ", 1)[1]
            if line.strip() and not line.startswith("#"):
                cells = line.rstrip("\n").split("\t"); k = sid, int(cells[0])
                assert len(cells) == 12
                if k in adopted:
                    assert int(cells[10]) == adopted[k]["head"] and cells[11] == "ccomp"
                    cells[11] = "_"; line = "\t".join(cells) + "\n"
                    changed += 1; actual.add(k)
            restored_lines.append(line)
        assert hashlib.sha256("".join(restored_lines).encode()).hexdigest() == report["before_data_fingerprints"][p.name]
    assert changed == 2774 and actual == set(adopted)
    result_report = {"passed": True, "applied_edges": changed, "only_column_12_changes": True, "all_original_11_fields_and_headers_preserved": True, "all_HEADs_preserved": True, "all_non_target_labels_preserved": True, "non_target_decision_records_byte_identical": 132041 - n, "original_and_harmonised_constituency_preserved": True, "existing_PropBank_roles_preserved": True, "adopted_definition": DEFINITION, "standard_UD_definition_extension": True}
    write_json(result / "auxiliary-policy-adoption-validation.json", result_report)
    return result_report


def apply(result, proposals, work):
    initial = json.loads((result / "summary.json").read_text())
    if initial.get("auxiliary_policy_adoption"):
        print(json.dumps(validate(result, work), ensure_ascii=False, indent=2)); return
    plan = {key(e): e for e in map(json.loads, proposals.open())}
    assert len(plan) == 2774 and all(e["proposal_status"] == "discussion_only_not_applied" and e["discussion_deprel"] == "ccomp" for e in plan.values())
    assert initial["counts"]["policy_review"] == 4148
    work.mkdir(parents=True, exist_ok=True)
    assert not (work / "target-before.jsonl").exists(), "Existing application preimages must be preserved."
    write_json(work / "before-summary.json", initial)
    stage = work / "stage"; stage.mkdir(); (stage / "data").mkdir()
    names = ["token-decisions.jsonl", "proposals.jsonl", "review.jsonl", "dictionary-example-links.jsonl", "auxiliary-policy-adoption.jsonl"]
    handles = {n: (stage / n).open("w") for n in names}
    prior = (work / "target-before.jsonl").open("w")
    counts = collections.Counter(); rule_counts = collections.Counter(); labels = collections.Counter(); original_labels = collections.Counter(); differences = collections.Counter(); sentence_ok = {}; examples = collections.defaultdict(list)
    non_target = hashlib.sha256(); adopted = {}; seen = set()
    for line in (result / "token-decisions.jsonl").open():
        e = json.loads(line); k = key(e)
        if k in plan:
            p = plan[k]
            assert (e["head"], e["form"], e["status"], e["proposed_deprel"]) == (p["head"], p["form"], "policy_review", "_")
            assert e["rule"] in {"aux_confirmed_policy", "aux_nominal_modal_policy"}
            assert e["auxiliary_rejudgment"]["stdict_references"] == p["stdict_references"]
            prior.write(line)
            a = {name: p[name] for name in ["source_sent_id", "sent_id", "split", "token_id", "form", "head", "head_form", "semantic_type", "semantic_name", "selected_sejong_frames", "additional_discussion_frames", "stdict_references", "discussion_conditions", "text"]}
            a.update(status="supported", proposed_deprel="ccomp", rule=RULE, definition=DEFINITION, reason=REASON, user_adopted=True, applied=True, previous_deprel="_", HEAD_changed=False, new_PropBank_roles=0)
            e["initial_auxiliary_policy_assessment"] = {name: e[name] for name in ["status", "rule", "group", "reason", "candidates", "proposed_deprel"]}
            e["auxiliary_policy_adoption"] = a
            e.update(status="supported", proposed_deprel="ccomp", candidates=["ccomp"], rule=RULE, group="채택한 기능핵의 서술 보충부", reason=REASON)
            line = json.dumps(e, ensure_ascii=False, separators=(",", ":")) + "\n"
            handles["auxiliary-policy-adoption.jsonl"].write(json.dumps(a, ensure_ascii=False) + "\n")
            adopted[k] = a; seen.add(k)
            pool = examples[RULE]; pool.append({name: e[name] for name in ["source_sent_id", "sent_id", "token_id", "form", "head", "head_form", "original_deprel", "proposed_deprel", "candidates", "status", "rule", "reason", "constituency", "dictionary", "dictionary_case_bindings", "propbank", "text", "auxiliary_policy_adoption"]});pool.sort(key=lambda x: (len(x["text"]), x["source_sent_id"]));del pool[5:]
        else:
            non_target.update(line.encode())
        handles["token-decisions.jsonl"].write(line)
        handles["proposals.jsonl" if e["status"] == "supported" else "review.jsonl"].write(line)
        counts["tokens"] += 1; counts[e["status"]] += 1; rule_counts[e["rule"]] += 1; original_labels[e["original_deprel"]] += 1
        if e["status"] == "supported":
            labels[e["proposed_deprel"]] += 1; differences["label_retained" if e["original_deprel"] == e["proposed_deprel"] else "label_changed"] += 1
        sentence_ok[e["source_sent_id"]] = sentence_ok.get(e["source_sent_id"], True) and e["status"] == "supported"
    prior.close(); assert seen == set(plan)
    for line in (result / "dictionary-example-links.jsonl").open():
        e = json.loads(line); k = key(e)
        if k in adopted:
            e["initial_auxiliary_policy_dictionary_link"] = {name: e[name] for name in ["status", "proposed_deprel", "candidates", "reason"]}
            e.update(status="supported", proposed_deprel="ccomp", candidates=["ccomp"], reason=REASON)
            e["auxiliary_policy_adoption"] = adopted[k]
            line = json.dumps(e, ensure_ascii=False, separators=(",", ":")) + "\n"
        handles["dictionary-example-links.jsonl"].write(line)
    for h in handles.values(): h.close()
    fingerprints = {}; changes = 0
    for path in sorted((result / "data").glob("*.conllu")):
        fingerprints[path.name] = sha(path); sid = None; lines = []
        for line in path.read_text().splitlines(keepends=True):
            if line.startswith("# source_sent_id = "):
                sid = line.strip().split(" = ", 1)[1]
            if line.strip() and not line.startswith("#"):
                cells = line.rstrip("\n").split("\t"); a = adopted.get((sid, int(cells[0])))
                if a:
                    assert len(cells) == 12 and int(cells[10]) == a["head"] and cells[11] == "_"
                    cells[11] = "ccomp"; line = "\t".join(cells) + "\n"; changes += 1
            lines.append(line)
        (stage / "data" / path.name).write_text("".join(lines)); counts["files"] += 1
    counts["sentences"] = len(sentence_ok)
    assert changes == 2774 and counts["supported"] == 126894 and counts["policy_review"] == 1374 and counts["context_review"] == 3773
    summary = dict(initial);summary["counts"] = dict(counts);summary["supported_labels"] = dict(labels);summary["original_labels"] = dict(original_labels);summary["supported_vs_original"] = dict(differences)
    summary["sentence_status"] = {"fully_supported": sum(sentence_ok.values()), "has_review": sum(not x for x in sentence_ok.values())}
    for rule in summary["rules"]: rule["tokens"] = rule_counts[rule["id"]]
    summary["rules"].append({"id": RULE, "status": "supported", "label": "ccomp", "group": "채택한 기능핵의 서술 보충부", "reason": REASON, "tokens": 2774})
    report = {"status": "user_adopted_and_applied", "targets": 2774, "definition": DEFINITION, "rule": RULE, "counts_before": initial["counts"], "counts_after": summary["counts"], "non_target_decision_digest": non_target.hexdigest(), "before_data_fingerprints": fingerprints, "all_HEADs_preserved": True, "only_column_12_changed": True, "standard_UD_definition_extension": True, "semantic_types": dict(collections.Counter(p["semantic_type"] for p in plan.values()))}
    summary["auxiliary_policy_adoption"] = {k: v for k, v in report.items() if k not in {"before_data_fingerprints", "non_target_decision_digest"}}
    write_json(stage / "summary.json", summary); write_json(stage / "auxiliary-policy-adoption-summary.json", report)
    old_examples = json.loads((result / "examples.json").read_text());old_examples.pop("aux_confirmed_policy", None);old_examples.pop("aux_nominal_modal_policy", None);old_examples.update(examples);write_json(stage / "examples.json", old_examples)
    for name in [*names, "summary.json", "examples.json", "auxiliary-policy-adoption-summary.json"]: os.replace(stage / name, result / name)
    for p in (stage / "data").iterdir(): os.replace(p, result / "data" / p.name)
    shutil.rmtree(stage)
    export_review_tables(result, summary)
    print(json.dumps(validate(result, work), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for name in ["result", "proposals", "work"]: p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args(); apply(a.result, a.proposals, a.work)
