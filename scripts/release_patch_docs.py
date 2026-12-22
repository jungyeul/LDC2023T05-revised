"""English patch README, Korean background, and the site's download notice."""
from pathlib import Path

REPO = 'https://github.com/jungyeul/LDC2023T05-revised'
RAW = REPO + '/raw/refs/heads/main/'
PATCH = '00-penn-korean-dependencies.patch.json.gz'
START, END = '<!-- release-patch:start -->', '<!-- release-patch:end -->'
LANG_START, LANG_END = '<!-- readme-language-links:start -->', '<!-- readme-language-links:end -->'


def english_readme():
    return f'''# Penn Korean dependency patch

**English patch guide** · [한국어 배경 및 상세 설명]({REPO}/blob/main/README.ko.md)

Apply the revised dependency annotation to your own copy of the **Penn Korean Universal Dependency Treebank (LDC2023T05)**. The patch restores the revised HEAD, DEPREL, and sentence metadata while retaining the original filenames and sentence order.

## Download and apply

Save these two files in the same directory:

- **[Download the patch · approximately 565 KiB]({RAW}{PATCH})**
- [Download apply_patch.py]({RAW}apply_patch.py)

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

Exact reconstruction of all 112 revised files, the standard CoNLL-U export, and preservation of the original input have been verified. See the [validation report]({REPO}/blob/main/reports/patch-validation.json).

## Source data and further details

Obtain the original treebank separately from [LDC2023T05]({"https://catalog.ldc.upenn.edu/LDC2023T05"}). Its existing usage conditions continue to apply. This repository distributes the annotation patch and application tool; it does not redistribute the complete original corpus.

The patch is a compressed JSON field patch and must be applied with `apply_patch.py`, rather than the system `patch` command.

For the linguistic background, revision criteria, examples, and full preparation workflow, see the **[Korean background and detailed documentation]({REPO}/blob/main/README.ko.md)**. [Detailed patch instructions in Korean]({REPO}/blob/main/PATCH.md) are also available.
'''


def markdown_section():
    return '\n'.join([
        START,
        '## 수정본 패치 다운로드', '',
        f'**[패치 다운로드 ({PATCH}, 약 565 KiB)]({RAW + PATCH})** · '
        f'[적용 도구 apply_patch.py]({RAW}apply_patch.py) · '
        f'[패치 적용 방법]({REPO}/blob/main/PATCH.md)', '',
        '원래 LDC2023T05의 파일별 `.conllu`만 있으면 현재 수정 HEAD·DEPREL과 문장 헤더를 복원할 수 있습니다. '
        '두 파일을 같은 폴더에 저장한 뒤 실행합니다. Python 3.9 이상이며 추가 패키지는 필요하지 않습니다.', '',
        '```sh',
        'python3 apply_patch.py --input /path/to/original/data --output ./revised-data',
        '```', '',
        '기본 출력은 원래 주석과 수정 주석을 함께 보존하는 **12열**입니다. '
        '표준 10열 CoNLL-U는 `--format conllu`로 선택합니다. '
        '**112개 파일·5,010문장·132,041토큰** 전체에서 현재 수정본의 정확한 복원을 검증했습니다. '
        '원본은 덮어쓰지 않으며 전체 코퍼스는 저장소에 포함하지 않습니다.',
        END, '',
    ])


def html_section():
    return (START + '<section id="release-patch"><h2>Download and apply the patch</h2>'
            '<p>Reconstruct the revised HEAD, DEPREL, and sentence metadata from your original LDC2023T05 '
            '<code>.conllu</code> files.</p>'
            f'<p><strong><a href="{RAW + PATCH}">Download patch · approximately 565 KiB</a></strong> · '
            f'<a href="{RAW}apply_patch.py">Application tool</a> · '
            f'<a href="{REPO}/blob/main/README.md">English patch guide</a> · '
            f'<a href="{REPO}/blob/main/README.ko.md">한국어 배경 및 상세 설명</a></p>'
            '<pre><code>python3 apply_patch.py --input /path/to/original/data --output ./revised-data</code></pre>'
            '<p>Python 3.9 or later; no additional packages. The default 12-column output preserves both annotations. '
            'Use <code>--format conllu</code> for standard 10-column output. '
            'Exact reconstruction has been verified for all 112 files, 5,010 sentences, and 132,041 tokens. '
            'Original files are never overwritten.</p></section>' + END)


def remove_block(text, start, end):
    if start in text:
        a = text.index(start)
        b = text.index(end, a) + len(end)
        return text[:a] + text[b:]
    return text


def write_readmes(root, korean_text):
    """Keep the complete Korean background and place the English patch guide first."""
    korean_text = remove_block(korean_text, START, END)
    korean_text = remove_block(korean_text, LANG_START, LANG_END)
    _, body = korean_text.split('\n', 1)
    navigation = (LANG_START + '\n'
                  f'[English patch guide]({REPO}/blob/main/README.md) · **한국어 배경 및 상세 설명**\n'
                  + LANG_END)
    korean_text = ('# Penn Korean 의존구조 수정 배경과 상세 기록\n\n' + navigation + '\n\n'
                   + markdown_section() + '\n' + body.lstrip('\n'))
    korean_text = korean_text.replace(
        'UPOS·XPOS·DEPREL·DEPS는 원래 값을 유지합니다.',
        '원래 7·8열의 HEAD·DEPREL과 형태·품사·DEPS는 보존하며, 수정 HEAD·DEPREL은 11·12열입니다.')
    korean_text = korean_text.replace(
        '이 문서는 최종 HEAD 차이를 설명하며, 새로운 DEPREL 주석을 제공하는 문서가 아닙니다.',
        '이 문서는 수정의 배경과 근거를 설명하며, 현재 HEAD·DEPREL 수정본은 최상위 패치로 제공합니다.')
    korean_text = korean_text.replace(
        '이 문서는 최종 HEAD 차이를 설명하며, HEAD 차이의 설명이며, 현재 HEAD·DEPREL 수정본은 최상위 패치로 제공합니다.',
        '이 문서는 수정의 배경과 근거를 설명하며, 현재 HEAD·DEPREL 수정본은 최상위 패치로 제공합니다.')
    (root/'README.ko.md').write_text(korean_text)
    (root/'README.md').write_text(english_readme())


def refresh(root):
    korean = root/'README.ko.md'
    write_readmes(root, (korean if korean.exists() else root/'README.md').read_text())
    path = root/'index.html'
    text = remove_block(path.read_text(), START, END)
    anchor = '<p>원본 Penn 구구조·통합 구구조·세종사전 문형과 기존 PropBank를 대조해 HEAD를 정했습니다.'
    if anchor not in text:
        raise ValueError('Overview insertion point not found')
    text = text.replace(anchor, html_section() + anchor, 1)
    text = text.replace('원래 HEAD와 POS·DEPREL·DEPS는 보존하며, 새 HEAD에 맞춘 DEPREL 변경은 별도 작업입니다.',
                        '원래 HEAD·DEPREL과 형태·품사·DEPS는 보존하며, 최상위 패치에서 수정 HEAD·DEPREL을 함께 제공합니다.')
    path.write_text(text)


if __name__ == '__main__':
    refresh(Path(__file__).resolve().parents[1])
