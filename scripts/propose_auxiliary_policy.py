#!/usr/bin/env python3
"""Prepare discussion-only auxiliary labels; never modify corpus or decisions."""
import argparse
import collections
import csv
import hashlib
import json
import sqlite3
from pathlib import Path

from corpus_io import blocks
import build_site as ui

ROOT = Path(__file__).resolve().parents[1]
GROUPS = {
    "aspect": ("상·상태·시도", ["progressive", "result_state", "continuation_past", "continuation", "retention", "completion", "posterior_completion", "trial"], "후행 기능핵이 선행 사태의 진행·지속·완료·시도에 작용한다. 별개의 대등 사건이나 자유 부가절로 일괄 분석하지 않는다."),
    "change": ("상태·사태 실현", ["change"], "-게 되다의 실현·변화 기능과 그 대상 서술을 구별한다. 현재 논항은 하위 술어에 보존한다."),
    "polarity": ("부정·불능·금지", ["negative", "inability_negative", "prohibitive"], "부정·불능·금지가 적용되는 서술을 기능핵의 보충부로 기술한다. 본용언을 부정 부사로 재분류하지 않는다."),
    "modality": ("가능·당위·허용·충분·가치", ["ability", "inability", "obligation", "permission", "sufficiency", "worth"], "가능·당위·허용·평가가 적용되는 사태를 구성 전체의 서술 보충부로 기술한다. 수의 개별 HEAD나 품사를 변경하지 않는다."),
    "epistemic": ("추측", ["epistemic"], "것 같다·듯하다가 평가하는 명제적 서술을 보충부로 기록한다. 현재 명사 성분을 우회하는 연결임을 별도 표시한다."),
    "volition": ("의도·희망", ["intention", "desire"], "의도·희망의 내용이 되는 서술을 연결한다. 의미상 행위자 공유만으로 현재 그래프에 외부 통제 논항이 있다고 가정하지 않는다."),
    "benefactive": ("수혜·수혜 요청", ["benefactive", "request"], "수혜나 요청이 적용되는 행위를 연결한다. 수혜자·요청자 역할은 현재 논항 간선 및 기존 PropBank와 별도로 보존한다."),
    "affirmation": ("긍정·강조", ["affirmation"], "-기도/-기는 하다가 초점화하는 선행 서술을 보충부로 기록한다. 강조의 의미 때문에 내용 술어에 advmod를 붙이지 않는다."),
}
TYPE_GROUP = {t: k for k, (_, ts, _) in GROUPS.items() for t in ts}
SOURCES = {
    "aux": "https://universaldependencies.org/u/dep/aux_.html",
    "ccomp": "https://universaldependencies.org/u/dep/ccomp.html",
    "xcomp": "https://universaldependencies.org/u/dep/xcomp.html",
    "compound": "https://universaldependencies.org/u/dep/compound.html",
    "korean": "https://jungyeul.github.io/k-ud-deprel/",
}


def dump(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n")


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for part in iter(lambda: f.read(1024 * 1024), b""):
            h.update(part)
    return h.hexdigest()


def snapshots(result):
    paths = list((result / "data").glob("*.conllu"))
    paths += [p for p in result.iterdir() if p.is_file()]
    return {str(p.relative_to(result)): digest(p) for p in sorted(paths)}


def propose(result, head_result, dictionary, stdict, out, site):
    if json.loads((result / "summary.json").read_text()).get("auxiliary_policy_adoption"):
        render(json.loads((site / "reports/auxiliary-policy-proposals.json").read_text()), site)
        print("The user-adopted ccomp rule is already applied; the initial proposal ledger is preserved.")
        return
    out.mkdir(parents=True, exist_ok=True)
    assert result.resolve() != out.resolve()
    before = snapshots(result)
    ledger = list(map(json.loads, (result / "auxiliary-rejudgment.jsonl").open()))
    targets = [a for a in ledger if a["status"] == "policy_review"]
    assert len(targets) == 2774
    assert all(a["unit"] == "inter_eojeol" and a["proposed_deprel"] == "_" for a in targets)
    assert len({(a["source_sent_id"], a["token_id"]) for a in targets}) == 2774
    evidence = {e["source_sent_id"]: e for e in map(json.loads, (head_result / "sentence-evidence.jsonl").open())}
    sentences = {h["source_sent_id"]: (h, rows) for p in sorted((result / "data").glob("*.conllu")) for h, rows in blocks(p)}
    std = json.loads(stdict.read_text())
    entries = {e["word_no"]: e for v in std["terms"].values() for e in v["entries"]}
    db = sqlite3.connect("file:" + str(dictionary.resolve()) + "?mode=ro", uri=True)
    db.row_factory = sqlite3.Row
    decisions = {}
    target_keys = {(a["source_sent_id"], a["token_id"]) for a in targets}
    for line in (result / "token-decisions.jsonl").open():
        e = json.loads(line)
        if (e["source_sent_id"], e["token_id"]) in target_keys:
            decisions[e["source_sent_id"], e["token_id"]] = e
    proposals = []
    refs_checked = frames_checked = 0
    for a in targets:
        sid, token = a["source_sent_id"], a["token_id"]
        headers, rows = sentences[sid]
        row, head_row = rows[token - 1], rows[a["head"] - 1]
        assert (int(row[0]), row[1], int(row[10]), row[11]) == (token, a["form"], a["head"], "_")
        assert head_row[1] == a["head_form"]
        d = decisions[sid, token]
        assert d["status"] == "policy_review" and d["proposed_deprel"] == "_"
        main = {token}
        pairs = evidence[sid]["auxiliary_groups"]
        for _ in range(len(pairs) + 1):
            for inner, aux in pairs:
                if aux in main:
                    main.add(inner)
        subjects = [{"token_id": int(r[0]), "form": r[1], "head": int(r[10]), "deprel": r[11]} for r in rows if int(r[10]) in main and r[11].split(":")[0] in {"nsubj", "csubj"}]
        refs = a["stdict_references"]
        assert refs
        for ref in refs:
            actual = entries[ref["word_no"]]
            sense = actual["senses"][ref["sense_index_in_snapshot"]]
            assert actual["url"] == ref["url"]
            assert sense["pos"] == ref["pos"] and sense["sense_example_id"] == ref["sense_example_id"]
            refs_checked += 1
        for f in a["selected_sejong_frames"]:
            row_f = db.execute("SELECT pattern FROM frames WHERE frame_id=?", (f["frame_id"],)).fetchone()
            assert row_f and row_f[0] == f["pattern"]
            frames_checked += 1
        # All entries and candidate IDs are checked without equating existence
        # or a numbered dictionary argument with a resolved syntactic function.
        for lookup in a["sejong_rechecked"]:
            assert lookup["status"] == "entry_with_frames"
            for entry_id in lookup["entry_ids"]:
                assert db.execute("SELECT 1 FROM entries WHERE entry_id=?", (entry_id,)).fetchone()
        discussion_frames = []
        if a["normalized_lemma"] in {"만하다", "같다"}:
            frame_id = "va:만하다:1.1.1.1" if a["normalized_lemma"] == "만하다" else "va:같다:1.9.1.1"
            f = db.execute("SELECT frame_id,pattern,subsenses_json FROM frames WHERE frame_id=?", (frame_id,)).fetchone()
            assert f
            discussion_frames.append(dict(f))
        gid = TYPE_GROUP[a["semantic_type"]]
        rationale = GROUPS[gid][2]
        conditions = ["기능핵 HEAD와 내용 술어의 기존 논항 연결을 보존", "aux·xcomp의 기존 정의를 역전하거나 완화한 확정 주석으로 취급하지 않음"]
        alternatives = {
            "aux": "의존소는 보조 성분이 아니라 내용 술어 또는 하위 서술이므로 기존 정의와 역할이 반대이다.",
            "xcomp": "현재 주어 연결과 외부 필수 통제를 함께 확인해야 한다. 무주어 표면형이나 의미상 동일 주어만으로 부착하지 않는다.",
            "compound": "이 대상 전체가 하나의 형태통사적 합성어나 연쇄동사라는 근거는 없다. 보조 구성의 기능과 서술 보충부를 보존하는 안을 우선한다.",
            "advcl/conj": "선택된 보조 구성을 자유 부가절 또는 동등한 술어 병렬로 바꾸는 분석을 일괄 적용하지 않는다.",
        }
        if a["rule"] == "aux_nominal_modal_policy":
            conditions.append("수/것을 포함한 복합 구성의 선택 관계를 현재 기능핵에 투영하는 정의 확장이 필요")
            alternatives["acl"] = "현재 HEAD가 명사 수/것이 아니므로 명사 수식절 정의를 그대로 적용할 수 없다."
        if a["semantic_type"] == "worth":
            conditions.append("세종 X=S0-을 A와 Penn VP+VX의 차이를 보존; csubj 대안을 별도 논의")
            alternatives["csubj"] = "세종의 S0 평가 문형은 중요한 대안 근거이나 Penn 원본은 VP+VX로 나타낸다. 사전의 S0만으로 절 주어 기능을 확정하지 않으며 ccomp를 임시 권고한다."
        if a["semantic_type"] in {"permission", "sufficiency"}:
            conditions.append("허용·충분성의 보조 용법과 독립된 되다에 붙는 양보·조건 부가절을 구별")
        proposal = {
            "source_sent_id": sid, "sent_id": a["sent_id"], "split": a["split"],
            "token_id": token, "form": a["form"], "head": a["head"], "head_form": a["head_form"],
            "native_analysis": {"lemma": row[2], "upos": row[3], "xpos": row[4]},
            "head_native_analysis": {"lemma": head_row[2], "upos": head_row[3], "xpos": head_row[4]},
            "current_status": a["status"], "current_deprel": "_", "discussion_deprel": "ccomp",
            "proposal_status": "discussion_only_not_applied", "standard_ud_application": False,
            "interpretation": "기능핵이 취하는 서술 보충부",
            "required_definition": "ccomp를 기능핵이 취하는 서술 보충부까지 확장한다. 별도의 독립 명제나 원본 S 노드 존재를 요구하는 분석으로 해석하지 않는다.",
            "semantic_type": a["semantic_type"], "semantic_name": a["semantic_name"],
            "group": gid, "group_name": GROUPS[gid][0], "reason": rationale,
            "prior_policy_rule": a["rule"], "prior_reason": a["reason"],
            "historical_subject_flag": a["own_graph_subject"], "current_subjects_in_lower_predicate_chain": subjects,
            "current_subject_test": "12열의 nsubj/csubj 및 그 하위 유형만 사용; 원래 8열의 예전 표지를 혼합하지 않음",
            "original_local_projection": a["original_local_projection"], "constituency": a["constituency"],
            "canonical_connector": a["canonical_connector"], "normalized_lemma": a["normalized_lemma"],
            "sejong_rechecked": a["sejong_rechecked"], "selected_sejong_frames": a["selected_sejong_frames"],
            "sejong_frame_correspondence": a["sejong_frame_correspondence"], "additional_discussion_frames": discussion_frames,
            "stdict_references": refs, "existing_propbank": a["propbank"],
            "sense_certainty": "기존 후보 상태 보존; DEPREL 제안이 유일 어의 확정을 뜻하지 않음",
            "alternatives": alternatives, "discussion_conditions": conditions,
            "text": a["text"], "HEAD_changed": False, "corpus_label_changed": False,
        }
        proposals.append(proposal)
    db.close()
    with (out / "proposals.jsonl").open("w") as f:
        for p in proposals:
            f.write(json.dumps(p, ensure_ascii=False) + "\n")
    csv_fields = ["source_sent_id", "sent_id", "split", "token_id", "form", "head", "head_form", "semantic_name", "current_deprel", "discussion_deprel", "proposal_status", "standard_ud_application", "group_name", "current_subject_count", "sejong_frame_ids", "stdict_entry_ids", "discussion_conditions", "text"]
    with (out / "proposals.csv").open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=csv_fields); w.writeheader()
        for p in proposals:
            q = {k: p[k] for k in csv_fields if k in p}
            q.update(current_subject_count=len(p["current_subjects_in_lower_predicate_chain"]), sejong_frame_ids=";".join(v["frame_id"] for v in p["selected_sejong_frames"] + p["additional_discussion_frames"]), stdict_entry_ids=";".join(str(v["word_no"]) for v in p["stdict_references"]), discussion_conditions="; ".join(p["discussion_conditions"]))
            w.writerow(q)
    # Separate lexical-example links preserve proposal/annotation distinction.
    with (out / "dictionary-proposal-links.jsonl").open("w") as f:
        for p in proposals:
            q = {k: p[k] for k in ["source_sent_id", "sent_id", "split", "token_id", "head", "semantic_name", "proposal_status", "discussion_deprel", "sejong_rechecked", "selected_sejong_frames", "additional_discussion_frames", "stdict_references", "text"]}
            q["argument_span"] = p["constituency"]["original_penn"]["span"]
            f.write(json.dumps(q, ensure_ascii=False) + "\n")
    counts = collections.Counter(p["group"] for p in proposals)
    current_subject = sum(bool(p["current_subjects_in_lower_predicate_chain"]) for p in proposals)
    mismatch = sum(p["historical_subject_flag"] != bool(p["current_subjects_in_lower_predicate_chain"]) for p in proposals)
    assert (current_subject, mismatch) == (2200, 23)
    assert snapshots(result) == before
    validation = {
        "passed": True, "proposal_records": len(proposals), "unique_target_coverage": len(target_keys),
        "proposal_label_counts": dict(collections.Counter(p["discussion_deprel"] for p in proposals)),
        "corpus_files_byte_identical": sum(k.startswith("data/") for k in before),
        "all_existing_result_files_byte_identical": len(before),
        "existing_dictionary_copy_byte_identical": True, "all_existing_labels_and_HEADs_preserved": True,
        "standard_dictionary_references_checked": refs_checked, "selected_sejong_frames_checked": frames_checked,
        "current_subject_present": current_subject, "current_subject_not_present": len(proposals) - current_subject,
        "historical_subject_flag_differs": mismatch, "new_PropBank_roles": 0,
        "independent_gold_accuracy": None, "applied": False,
    }
    dump(out / "validation.json", validation)
    summary = {
        "title": "보조용언 2,774건의 관계표지 논의안", "status": "discussion_only_not_applied",
        "interpretation": "기능핵이 취하는 서술 보충부", "counts": {"total": 2774, "ordinary_auxiliary": 2193, "nominal_modal": 581},
        "validation": validation, "sources": SOURCES, "groups": [], "types": [],
    }
    for gid, (name, types, reason) in GROUPS.items():
        summary["groups"].append({"id": gid, "name": name, "count": counts[gid], "proposed_label": "ccomp", "reason": reason})
    for typ, n in collections.Counter(p["semantic_type"] for p in proposals).most_common():
        p = next(p for p in proposals if p["semantic_type"] == typ)
        # Public report contains one selected example per construction, not a corpus export.
        e = {k: p[k] for k in ["source_sent_id", "sent_id", "split", "token_id", "form", "head", "head_form", "semantic_type", "semantic_name", "group_name", "reason", "current_subjects_in_lower_predicate_chain", "historical_subject_flag", "selected_sejong_frames", "additional_discussion_frames", "constituency", "discussion_conditions", "text"]}
        e["stdict_references"] = [{k: v for k, v in ref.items() if k != "matched_grammar"} for ref in p["stdict_references"]]
        summary["types"].append({"type": typ, "name": p["semantic_name"], "count": n, "label": "ccomp", "example": e})
    dump(out / "summary.json", summary)
    (site / "reports").mkdir(exist_ok=True)
    dump(site / "reports/auxiliary-policy-proposals.json", summary)
    render(summary, site)
    print(json.dumps(validation, ensure_ascii=False, indent=2))


def render(summary, site):
    title = summary["title"]
    intro = "제안 단계이며 자료에는 적용하지 않았습니다. 현재 HEAD·12열 DEPREL·원래 분석·기존 사전과 PropBank는 그대로입니다. 2,774건 모두에 대해 ccomp를 기능핵의 서술 보충부까지 확장하는 방안을 임시 권고합니다. 이는 기존 UD 정의를 그대로 적용한 확정 주석이 아닙니다."
    adopted = summary.get("adoption")
    if adopted:
        title = "보조용언 2,774건의 ccomp 확장과 적용"
        intro = "사용자가 기능핵의 서술 보충부에 ccomp를 사용하는 확장안을 채택하여 2,774건에 적용했습니다. 현재 HEAD와 원래 11열·구구조·기존 의미역은 보존했습니다. 아래 대안은 판단 근거로 남기되 현재 부착 표지는 ccomp입니다."
    lines = ["# " + title, "", intro, ""]
    body = '<div class="hero"><p class="eyebrow">PENN KOREAN · DISCUSSION ONLY</p><h1>' + title + '</h1><p>' + intro + '</p></div>'

    def section(heading, paragraphs):
        nonlocal body
        lines.extend(["## " + heading, ""])
        body += "<section><h2>" + heading + "</h2>"
        for p in paragraphs:
            lines.extend([p, ""])
            body += "<p>" + ui.esc(p) + "</p>"
        body += "</section>"

    section("표기 원칙으로 남았던 이유", [
        "2,193건은 사전에서 확인한 보조 구성입니다. 현재 기능핵이 내용 술어를 지배하므로 내용 술어에 aux를 붙이면 기존 aux가 가리키는 의존소의 역할이 뒤집힙니다. 진행·부정 등의 뜻을 모르는 사례와 구별해야 합니다.",
        "나머지 581건은 수 있다 433건, 수 없다 132건, 것 같다 16건입니다. 표준국어대사전의 형용사 어의와 원본의 복합 구성을 확인했지만, 현재 간선은 명사 수/것이 아니라 후행 술어로 향합니다. 따라서 acl을 기존 명사 수식 관계처럼 바로 부착할 수 없습니다. 추측 18건 가운데 나머지 2건은 듯하다이며 앞의 2,193건에 속합니다.",
        "이전 보수적 주어 판정은 원래 8열과 현재 표지를 함께 참조하여 2,223건을 표시했습니다. 이번에는 현재 12열의 nsubj/csubj와 하위 유형만으로 다시 세었습니다. 하위 보조 사슬 안에 주어 연결이 있는 것은 2,200건, 없는 것은 574건이며 23건에서 이전 표시와 다릅니다. 이 차이도 건별 목록에 기록했습니다. 주어 연결 부재만으로 필수 통제를 증명할 수는 없습니다.",
    ])
    section("권고하는 해석", [
        "현재 구조에서 후행 보조 성분은 시제·상·부정·양태 등이 적용되는 서술을 취하는 기능핵입니다. 본용언과 그 논항은 그 아래에 남습니다. ccomp를 이 서술 보충부에 사용하는 안이 핵 방향과 논항 위치를 함께 유지하면서 관계의 역할을 설명하기에 가장 일관됩니다.",
        "권고 정의는 ‘상위 어휘 술어 또는 기능핵이 취하는 서술 보충부의 핵을 해당 상위 핵에 연결한다’입니다. 기능핵이 취하는 비독립적 서술까지 포함한다는 부분이 추가 논의 대상입니다. 기능핵이 별도 의미역을 부여하는 본동사라는 주장이나, 모든 보조 구성이 두 개의 독립절이라는 주장은 아닙니다. 원본 VP를 S로 바꾸지도 않습니다.",
        "전체 대상에 같은 표지를 제안하되 24개 의미·구성 유형과 사전별 차이는 별도 정보로 보존합니다. 진행·완료·부정 등의 의미마다 새 DEPREL을 만들지 않습니다. 현재의 다른 토큰이나 이미 부착한 xcomp/ccomp에 이 원칙을 소급 적용하지 않았습니다.",
    ])
    rows = [[g["name"], f'{g["count"]:,}', "ccomp", g["reason"]] for g in summary["groups"]]
    def table(headers, rows):
        nonlocal body
        lines.extend(["| " + " | ".join(headers) + " |", "| " + " | ".join("---" for _ in headers) + " |"])
        body += '<div class="table-scroll"><table><thead><tr>' + "".join("<th>" + ui.esc(h) + "</th>" for h in headers) + "</tr></thead><tbody>"
        for row in rows:
            lines.append("| " + " | ".join(str(v).replace("|", "/") for v in row) + " |")
            body += "<tr>" + "".join("<td>" + ui.esc(str(v)) + "</td>" for v in row) + "</tr>"
        body += "</tbody></table></div>"; lines.append("")
    section("유형별 제안", [])
    table(["구성", "건수", "권고 표지", "해석"], rows)
    table(["세부 구성", "건수", "권고 표지"], [[t["name"], f'{t["count"]:,}', t["label"]] for t in summary["types"]])
    section("대안과 채택하지 않은 이유", [
        "aux의 방향을 뒤집는 안은 단순한 핵 방향의 변경을 넘어 그 표지가 보조 성분을 나타낸다는 해석도 뒤집습니다. 이 안보다 내용 서술의 보충부 관계를 표시하는 ccomp 확장안을 우선합니다.",
        "xcomp는 자체 주어 부재와 외부 논항의 필수 통제를 요구합니다. 현재 하위 주어를 상위 기능핵으로 옮기거나 생략된 외부 논항을 가정하지 않습니다. 따라서 현재 대상 전체를 xcomp로 바꾸는 안은 권고하지 않습니다.",
        "compound:svc는 연쇄동사의 형태통사적 기준이 필요합니다. 보조용언이라는 이유나 의미의 긴밀성만으로 부정·가능·추측까지 모두 연쇄동사로 묶지 않습니다. compound:lvc도 명사 내용 성분과 경동사의 구성에 대한 표지이므로 이 전체 대상의 대체 표지가 아닙니다.",
        "conj는 대등한 술어, advcl은 부가절에 대한 표지입니다. 전체 보조 구성을 병렬이나 자유 부가절로 바꾸지 않습니다. 다만 -으면 되다 3건과 -어도 되다 1건에서는 독립된 되다에 붙는 조건·양보 부가절 분석과 현재 사전의 보조 용법 분석을 논의 때 명시적으로 대조합니다.",
        "만하다 12건에는 세종 문형 va:만하다:1.1.1.1의 X=S0-을 A가 있어 csubj가 중요한 대안입니다. 반면 Penn은 VP+VX의 보조 구성으로 나타냅니다. 사전의 S0만으로 원본의 절 주어 기능을 확정하지 않고, 이번에는 다른 기능핵과 같은 ccomp를 임시 권고하되 이 12건을 별도 논의 대상으로 표시했습니다.",
    ])
    section("구성별 실제 예문과 사전 근거", ["화살표는 핵 → 의존소입니다. 아래 간선의 ccomp는 모두 논의안이며 현재 12열은 _입니다. 표준국어대사전의 품사와 native XPOS가 다른 경우에도 원래 형태소·품사는 변경하지 않았습니다."])
    for t in summary["types"]:
        e = t["example"]
        arrow = f'{e["head_form"]}_{e["head"]} → {e["form"]}_{e["token_id"]}'
        heading = t["name"] + f' · {t["count"]:,}건'
        lines.extend(["### " + heading, "", e["text"], "", "**" + arrow + "** · 제안 `ccomp` · 현재 `_`", "", "`" + e["source_sent_id"] + "` · " + e["split"], "", e["reason"], ""])
        body += '<article class="example"><h3>' + heading + '</h3><p class="sentence">' + ui.esc(e["text"]) + '</p><p><strong>' + ui.esc(arrow) + '</strong> · 제안 <code>ccomp</code> · 현재 <code>_</code></p><p class="meta">' + e["source_sent_id"] + ' · ' + e["split"] + '</p><p>' + ui.esc(e["reason"]) + '</p>'
        frames = e["selected_sejong_frames"] + e["additional_discussion_frames"]
        for f in frames:
            p = f['frame_id'] + ' · ' + f['pattern']
            lines.append("- 세종 후보 " + p); body += '<p>세종 후보 <code>' + ui.esc(p) + '</code></p>'
        if not frames:
            p = "세종 항목은 조회되었으나 이 용법의 특정 문형 대응은 미확정입니다. 이를 사전 부재로 표시하지 않습니다."
            lines.append("- " + p); body += '<p>' + p + '</p>'
        for ref in e["stdict_references"]:
            label = ref["headword"] + " · " + ref["pos"] + " · " + str(ref["word_no"])
            lines.append("- 표준 [" + label + "](" + ref["url"] + ")")
            body += '<p>표준 <a href="' + ref["url"] + '">' + ui.esc(label) + '</a></p>'
        domain = e["constituency"]["original_penn"]
        p = "Penn 원본의 국소 분지 " + str(domain["branch"]) + "; 상위 " + str(domain["parent"]) + "; 실제 토큰 범위 " + str(domain["span"])
        lines.extend(["- " + p, ""]); body += '<p class="meta">' + ui.esc(p) + '</p></article>'
    section("이후 논의에서 결정할 사항", [
        "첫째, ccomp를 현재 기능핵 분석의 서술 보충부까지 확장할지 결정해야 합니다. 채택해도 표준 UD의 aux 분석과 동일한 주석이라고 설명하지 않습니다.",
        "둘째, 수/것을 포함한 581건에서 복합 구성의 선택 관계를 마지막 기능핵에 투영하는 해석을 채택할지 결정해야 합니다. 만하다의 csubj 대안과 되다의 조건·허용 분석도 별도 항목으로 남겼습니다.",
        "셋째, 현재 주어 연결을 보존한 ccomp 확장안과 이미 사용 중인 xcomp의 경계를 지침에 명시해야 합니다. 이 논의안은 기존 xcomp 판정의 일괄 변경이나 전체 자료의 정답률을 주장하지 않습니다.",
        "모든 건별 제안에는 현재 HEAD, 원래 미정 사유, 권고 표지, 적용 여부, 두 사전의 항목·문형 후보, 원본 범위, 기존 의미역 및 대안을 기록했습니다. 사전 예문과 연결할 별도 목록에도 제안 단계임을 명시했습니다.",
    ])
    v = summary.get("proposal_creation_validation", summary["validation"])
    section("보존 검증과 결과 파일", [
        f'2,774개 대상은 중복 없이 모두 포함했습니다. 기존 {v["corpus_files_byte_identical"]}개 자료 파일과 판정·검토 목록·사전 사본을 포함한 기존 산출물 {v["all_existing_result_files_byte_identical"]}개가 바이트 단위로 동일합니다. 현재 HEAD와 12열 표지는 변경하지 않았습니다.',
        "전체 건별 파일은 별도 출력 디렉터리의 proposals.csv와 proposals.jsonl입니다. dictionary-proposal-links.jsonl은 출처·split·논항 범위와 사전 후보를 연결하며 기존 사전 예문을 덮어쓰지 않습니다. 전체 코퍼스와 건별 원문 목록은 Git에 포함하지 않습니다.",
    ])
    lines.extend(["## 참조 정의", ""])
    body += '<section><h2>참조 정의</h2><ul>'
    for name, url in summary["sources"].items():
        lines.append("- [" + name + "](" + url + ")")
        body += '<li><a href="' + url + '">' + name + '</a></li>'
    body += '</ul><p><a href="AUXILIARY_POLICY_PROPOSALS.md">GitHub 문서</a> · <a href="reports/auxiliary-policy-proposals.json">집계와 대표 예문</a> · <a href="INPUTS.md">재현 절차</a></p></section>'
    if adopted:
        replacements = {
            "권고하는 해석": "채택한 해석",
            "유형별 제안": "유형별 적용",
            "권고 표지": "적용 표지",
            "전체 대상에 같은 표지를 제안하되": "전체 대상에 같은 표지를 부착하되",
            "권고 정의는": "채택한 정의는",
            "기능핵이 취하는 비독립적 서술까지 포함한다는 부분이 추가 논의 대상입니다.": "기능핵이 취하는 비독립적 서술까지 포함한다는 부분을 명시적으로 채택했습니다.",
            "아래 간선의 ccomp는 모두 논의안이며 현재 12열은 _입니다.": "아래 간선의 현재 12열은 모두 ccomp입니다.",
            "제안 `ccomp` · 현재 `_`": "부착 `ccomp` · 이전 `_`",
            "제안 <code>ccomp</code> · 현재 <code>_</code>": "부착 <code>ccomp</code> · 이전 <code>_</code>",
            "이후 논의에서 결정할 사항": "채택한 기준과 보존한 대안",
            "첫째, ccomp를 현재 기능핵 분석의 서술 보충부까지 확장할지 결정해야 합니다. 채택해도 표준 UD의 aux 분석과 동일한 주석이라고 설명하지 않습니다.": "ccomp를 현재 기능핵 분석의 서술 보충부까지 확장하는 기준을 채택했습니다. 표준 UD의 aux 분석과 동일한 주석이라고 설명하지 않습니다.",
            "둘째, 수/것을 포함한 581건에서 복합 구성의 선택 관계를 마지막 기능핵에 투영하는 해석을 채택할지 결정해야 합니다. 만하다의 csubj 대안과 되다의 조건·허용 분석도 별도 항목으로 남겼습니다.": "수/것을 포함한 581건도 같은 해석으로 적용했습니다. 만하다의 csubj 대안과 되다의 조건·허용 분석은 검토한 대안으로 보존하며 현재 ccomp 적용에서 제외하지 않았습니다.",
            "이번에는 다른 기능핵과 같은 ccomp를 임시 권고하되 이 12건을 별도 논의 대상으로 표시했습니다.": "이번에는 다른 기능핵과 같은 ccomp를 적용하고 이 12건의 대안 분석 근거를 보존했습니다.",
            "사전 예문과 연결할 별도 목록에도 제안 단계임을 명시했습니다.": "최초 제안 기록은 보존하고 적용 원장과 사전 예문 연결에 채택·적용 상태를 기록했습니다.",
        }
        old_preservation = f'2,774개 대상은 중복 없이 모두 포함했습니다. 기존 {v["corpus_files_byte_identical"]}개 자료 파일과 판정·검토 목록·사전 사본을 포함한 기존 산출물 {v["all_existing_result_files_byte_identical"]}개가 바이트 단위로 동일합니다. 현재 HEAD와 12열 표지는 변경하지 않았습니다.'
        replacements[old_preservation] = '2,774개 대상의 12열만 _에서 ccomp로 변경했습니다. 모든 HEAD와 원래 11열·헤더를 보존했고 대상 밖 129,267개 판정 기록도 바이트 단위로 동일합니다. 사전 사본의 같은 용례 2,774건에도 적용 근거를 연결했습니다.'
        text = "\n".join(lines)
        for old_text, new_text in replacements.items():
            text = text.replace(old_text, new_text); body = body.replace(old_text, new_text)
        lines = text.split("\n")
        body += '<section><h2>적용 검증</h2><p>보조용언 적용 직후에는 부착 126,894건, 미부착 5,147건이었습니다. 이후 인용 내부 재판정을 포함한 현재 집계는 새로운 UD 가이드라인에서 확인합니다.</p><p><a href="reports/auxiliary-policy-adoption.json">채택 기준과 적용 검증</a></p></section>'
        lines.extend(["", "## 적용 검증", "", "보조용언 적용 직후에는 부착 126,894건, 미부착 5,147건이었습니다. 이후 인용 내부 재판정을 포함한 현재 집계는 새로운 UD 가이드라인에서 확인합니다.", "", "[채택 기준과 적용 검증](reports/auxiliary-policy-adoption.json)", ""])
    (site / "AUXILIARY_POLICY_PROPOSALS.md").write_text(ui.markdown_document_links("\n".join(lines)).rstrip() + "\n")
    ui.page(site, "auxiliary-policy-proposals.html", title, body)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ["result", "head-result", "dictionary", "stdict", "out"]:
        p.add_argument("--" + name, type=Path)
    p.add_argument("--site", type=Path, default=ROOT)
    a = p.parse_args()
    if a.result:
        assert all([a.head_result, a.dictionary, a.stdict, a.out])
        propose(a.result, a.head_result, a.dictionary, a.stdict, a.out, a.site)
    else:
        render(json.loads((a.site / "reports/auxiliary-policy-proposals.json").read_text()), a.site)


if __name__ == "__main__":
    main()
