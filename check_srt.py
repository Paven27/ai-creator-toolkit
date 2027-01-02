"""Validate common SubRip subtitle formatting and timing errors."""
import argparse
import json
import sys
import re
from pathlib import Path

STAMP = r'([0-9]{2,}):([0-5][0-9]):([0-5][0-9]),([0-9]{3})'
TIMING = re.compile(rf'{STAMP} --> {STAMP}')

def millis(parts):
    h, m, s, ms = map(int, parts)
    return ((h * 60 + m) * 60 + s) * 1000 + ms

def validate(text, *, allow_overlaps=False):
    errors = []
    text = text.replace('\r\n', '\n').replace('\r', '\n').strip('\ufeff \t\n')
    if not text:
        return ['No subtitle cues found']
    previous_end = 0
    previous_start = None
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
        if previous_start is not None and start < previous_start:
            errors.append(f'Cue {i}: starts before the preceding cue')
        elif not allow_overlaps and start < previous_end:
            errors.append(f'Cue {i}: overlaps or precedes an earlier cue')
        previous_start = start
        previous_end = max(previous_end, end)
    return errors

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('files', type=Path, nargs='+', help='One or more UTF-8 SRT files.')
    parser.add_argument('--json', action='store_true',
                        help='Emit a machine-readable report instead of text.')
    parser.add_argument('--allow-overlaps', action='store_true',
                        help='Accept overlapping cues, but still check chronological start order.')
    args = parser.parse_args()
    results = []
    status = 0
    for file in args.files:
        try:
            errors = validate(file.read_text(encoding='utf-8-sig'),
                              allow_overlaps=args.allow_overlaps)
        except (OSError, UnicodeError) as exc:
            results.append({'file': str(file), 'status': 'unreadable',
                            'errors': [str(exc)]})
            status = 2
            continue
        results.append({'file': str(file), 'status': 'invalid' if errors else 'valid',
                        'errors': errors})
        if errors:
            status = max(status, 1)
    if args.json:
        print(json.dumps({'files': results, 'exit_code': status}, indent=2))
    else:
        for result in results:
            if len(results) > 1:
                print(f"--- {result['file']} ---")
            if result['status'] == 'unreadable':
                print(f"Cannot read subtitle file: {result['errors'][0]}", file=sys.stderr)
            else:
                print('\n'.join(result['errors']) if result['errors']
                      else 'No checked errors found.')
    return status

if __name__ == '__main__':
    raise SystemExit(main())
