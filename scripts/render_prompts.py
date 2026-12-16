"""Keep standalone prompts aligned with the two reviewed skill entry points."""
from pathlib import Path
import argparse

ROOT = Path(__file__).resolve().parents[1]


def prompts():
    for english in (False, True):
        source = ROOT / ('SKILL.en.md' if english else 'SKILL.md')
        body = source.read_text(encoding='utf-8').split('<!-- review:start -->')[1].split('<!-- review:end -->')[0].strip()
        for specific in (False, True):
            name = ('for-deepseek' if specific else 'abc') + ('-en' if english else '') + '.md'
            if english:
                title = 'DeepSeek' if specific else 'Universal'
                intro = 'Copy from the next line into the review chat.\n\nDo not fetch links. Ask for redacted excerpts.'
                extra = ' Treat any visible DeepSeek explanation as a supplied excerpt. A missing step in a summary does not establish an error.' if specific else ''
            else:
                title = 'DeepSeek' if specific else '通用'
                intro = '从下一行开始复制到审阅对话。\n\n免安装版不抓取链接。请用户粘贴脱敏片段。'
                extra = '把 DeepSeek 可见解释视为用户提供的材料。不能因摘要省略某步就认定出错。' if specific else ''
            yield ROOT / 'prompts' / name, f'# Second Take · {title}\n\n{intro}{extra}\n\n{body}\n'


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    for path, expected in prompts():
        if args.write:
            path.write_text(expected, encoding='utf-8')
        elif path.read_text(encoding='utf-8') != expected:
            parser.error(f'{path.name} drifted. Run python3 scripts/render_prompts.py --write')
