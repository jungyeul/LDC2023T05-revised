# Penn Korean dependency patch

**English patch guide** · [한국어 배경 및 상세 설명](https://github.com/jungyeul/LDC2023T05-revised/blob/main/README.ko.md)

Apply the revised dependency annotation to your own copy of the **Penn Korean Universal Dependency Treebank (LDC2023T05)**. The patch restores the revised HEAD, DEPREL, and sentence metadata while retaining the original filenames and sentence order.

## Download and apply

Save these two files in the same directory:

- **[Download the patch · approximately 565 KiB](https://github.com/jungyeul/LDC2023T05-revised/raw/refs/heads/main/00-penn-korean-dependencies.patch.json.gz)**
- [Download apply_patch.py](https://github.com/jungyeul/LDC2023T05-revised/raw/refs/heads/main/apply_patch.py)

Use **Python 3.9 or later**; no additional packages are required. Run the following command from the directory containing both downloaded files. Replace the input path with the directory containing your original 112 `.fid.conllu` files.

```sh
python3 apply_patch.py --input /path/to/original/data --output ./revised-data
```

The output contains **112 files, 5,010 sentences, and 132,041 tokens**. Choose a new output directory; the original files are never overwritten. Files remain separate, with `train`, `dev`, or `test` recorded in the sentence headers. The 20 sentences additional to the harmonised constituency treebank are retained with `dataset_group=additional` and `split=_`.

## Output formats

The default **12-column audit format** exactly reconstructs the revised release:

| Columns | Contents |
| --- | --- |
| 1–6 | ID, FORM, LEMMA, UPOS, XPOS, FEATS |
| 7–8 | Original HEAD and DEPREL |
| 9–10 | Original DEPS and MISC |
| **11–12** | **Revised HEAD and DEPREL** |

Column 12 retains the historical field name `DEPREL_PROPOSED`, but all labels in this release have been assigned.

For **standard 10-column CoNLL-U**, place the revised HEAD and DEPREL in columns 7 and 8:

```sh
python3 apply_patch.py --input /path/to/original/data --output ./revised-conllu --format conllu
```

Both formats contain the same revised dependency trees. The patch changes **19,218 HEAD values** and **40,716 DEPREL values** relative to the original annotation. It also restores the sentence headers and 12 declared FORM normalizations; token rows are neither added nor removed.

## Verify the input

Check your original files without creating output:

```sh
python3 apply_patch.py --input /path/to/original/data --check
```

The application checks the source files before applying the patch and verifies the reconstructed output before completing the output directory. Modified or missing source files are rejected. UTF-8 BOM and line-ending differences are accepted.

Exact reconstruction of all 112 revised files, the standard CoNLL-U export, and preservation of the original input have been verified. See the [validation report](https://github.com/jungyeul/LDC2023T05-revised/blob/main/reports/patch-validation.json).

## Source data and further details

Obtain the original treebank separately from [LDC2023T05](https://catalog.ldc.upenn.edu/LDC2023T05). Its existing usage conditions continue to apply. This repository distributes the annotation patch and application tool; it does not redistribute the complete original corpus.

The patch is a compressed JSON field patch and must be applied with `apply_patch.py`, rather than the system `patch` command.

For the linguistic background, revision criteria, examples, and full preparation workflow, see the **[Korean background and detailed documentation](https://github.com/jungyeul/LDC2023T05-revised/blob/main/README.ko.md)**. [Detailed patch instructions in Korean](https://github.com/jungyeul/LDC2023T05-revised/blob/main/PATCH.md) are also available.
