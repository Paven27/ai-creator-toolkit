"""Validate common SubRip subtitle formatting and timing errors."""
import argparse
import re
from pathlib import Path

STAMP = r'([0-9]{2,}):([0-5][0-9]):([0-5][0-9]),([0-9]{3})'
TIMING = re.compile(rf'{STAMP} --> {STAMP}')

def millis(parts):
    h, m, s, ms = map(int, parts)
    return ((h * 60 + m) * 60 + s) * 1000 + ms

def validate(text):
    errors = []
    text = text.replace('\r\n', '\n').replace('\r', '\n').strip('\ufeff \t\n')
    if not text:
        return ['No subtitle cues found']
    previous_end = 0
    for i, block in enumerate(re.split(r'\n(?:[ \t]*\n)+', text), 1):
        lines = block.splitlines()
        if len(lines) < 3 or not any(line.strip() for line in lines[2:]):
            errors.append(f'Cue {i}: missing index, timing or text')
            continue
        if lines[0].strip() != str(i):
            errors.append(f'Cue {i}: unexpected index')
        match = TIMING.fullmatch(lines[1].strip())
        if not match:
            errors.append(f'Cue {i}: invalid timestamp format')
            continue
        start, end = millis(match.groups()[:4]), millis(match.groups()[4:])
        if end <= start:
            errors.append(f'Cue {i}: end must follow start')
            continue
        if start < previous_end:
            errors.append(f'Cue {i}: overlaps or precedes an earlier cue')
        previous_end = max(previous_end, end)
    return errors

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('file', type=Path)
    args = parser.parse_args()
    try:
        errors = validate(args.file.read_text(encoding='utf-8-sig'))
    except (OSError, UnicodeError) as exc:
        parser.exit(2, f'Cannot read subtitle file: {exc}\n')
    print('\n'.join(errors) if errors else 'No checked errors found.')
    return int(bool(errors))

if __name__ == '__main__':
    raise SystemExit(main())
