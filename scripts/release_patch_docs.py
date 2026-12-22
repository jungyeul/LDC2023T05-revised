"""Root download notices shared by the existing site builder and release preparation."""
from pathlib import Path

REPO = 'https://github.com/jungyeul/LDC2023T05-revised'
RAW = REPO + '/raw/refs/heads/main/'
PATCH = '00-penn-korean-dependencies.patch.json.gz'
START, END = '<!-- release-patch:start -->', '<!-- release-patch:end -->'


def markdown_section():
    return '\n'.join([
        START,
        '## 수정본 패치 다운로드', '',
        f'**[패치 다운로드 ({PATCH}, 약 565 KiB)]({RAW + PATCH})** · '
        f'[적용 도구 apply_patch.py]({RAW}apply_patch.py) · '
        f'[사용 방법]({REPO}/blob/main/PATCH.md)', '',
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
    return (START + '<section id="release-patch"><h2>수정본 패치 다운로드</h2>'
            '<p>원래 LDC2023T05의 파일별 <code>.conllu</code>만 있으면 현재 수정 HEAD·DEPREL과 문장 헤더를 복원할 수 있습니다.</p>'
            f'<p><strong><a href="{RAW + PATCH}">패치 다운로드 · 약 565 KiB</a></strong> · '
            f'<a href="{RAW}apply_patch.py">적용 도구</a> · '
            f'<a href="{REPO}/blob/main/PATCH.md">사용 방법</a></p>'
            '<pre><code>python3 apply_patch.py --input /path/to/original/data --output ./revised-data</code></pre>'
            '<p>Python 3.9 이상. 기본 출력은 원래·수정 주석을 보존하는 12열이며, '
            '<code>--format conllu</code>는 수정 주석의 표준 10열 출력입니다. '
            '112개 파일·5,010문장·132,041토큰 전체의 정확한 복원을 검증했습니다. 원본 파일은 덮어쓰지 않습니다.</p>'
            '</section>' + END)


def refresh(root):
    for name in ('README.md', 'index.html'):
        path = root / name
        text = path.read_text()
        if START in text:
            a = text.index(START)
            b = text.index(END, a) + len(END)
            text = text[:a] + text[b:]
        if name == 'README.md':
            title, rest = text.split('\n', 1)
            text = title + '\n\n' + markdown_section() + '\n' + rest.lstrip('\n')
            text = text.replace('UPOS·XPOS·DEPREL·DEPS는 원래 값을 유지합니다.',
                                '원래 7·8열의 HEAD·DEPREL과 형태·품사·DEPS는 보존하며, 수정 HEAD·DEPREL은 11·12열입니다.')
            text = text.replace('새로운 DEPREL 주석을 제공하는 문서가 아닙니다.',
                                'HEAD 차이의 설명이며, 현재 HEAD·DEPREL 수정본은 최상위 패치로 제공합니다.')
        else:
            anchor = '<p>원본 Penn 구구조·통합 구구조·세종사전 문형과 기존 PropBank를 대조해 HEAD를 정했습니다.'
            if anchor not in text:
                raise ValueError('Overview insertion point not found')
            text = text.replace(anchor, html_section() + anchor, 1)
            text = text.replace('원래 HEAD와 POS·DEPREL·DEPS는 보존하며, 새 HEAD에 맞춘 DEPREL 변경은 별도 작업입니다.',
                                '원래 HEAD·DEPREL과 형태·품사·DEPS는 보존하며, 최상위 패치에서 수정 HEAD·DEPREL을 함께 제공합니다.')
        path.write_text(text)


if __name__ == '__main__':
    refresh(Path(__file__).resolve().parents[1])
