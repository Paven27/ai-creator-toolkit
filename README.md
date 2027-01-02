# AI Creator Toolkit

A small, free toolkit for creators working with AI-assisted video and captions. The first utility validates common SubRip (.srt) subtitle errors locally, without API keys or paid services.

## Quick start

Requires Python 3. Download or clone this repository, then run from its folder:

```sh
python check_srt.py examples/sample.srt
python -m unittest -v
```

Replace the example path with your own UTF-8 subtitle file. You can check several language versions in one command:

```sh
python check_srt.py english.srt malay.srt tamil.srt
python check_srt.py --json english.srt malay.srt tamil.srt
```

The JSON report includes a status and list of errors for each file plus an overall exit code. This makes it suitable for automated pre-export checks. Paths are included; caption text is not. Everything runs locally, with no network or external dependencies. An unreadable file does not stop the remainder of the batch.

Exit codes: 0 = all checked files pass; 1 = one or more fail validation; 2 = at least one file cannot be read or arguments are invalid.

## Checks

Sequential cue numbering, timestamp syntax, missing text, reversed timing and overlapping cues. Overlaps can be intentional in some workflows. To allow intentional overlaps (for example, simultaneous bilingual subtitles), run `python check_srt.py --allow-overlaps your-subtitles.srt`. Chronological cue start order and all other checks still apply. This is a basic validator, not a complete SRT parser, audio accuracy checker or automatic repair tool. Nonstandard positioning extensions are not supported. Blank-line separators, Windows and classic Mac line endings, and UTF-8 subtitle text in multiple languages are supported. Timestamp digits must use ASCII 0–9.

## Test coverage

The regression suite covers valid files, invalid timestamps, cue numbering, missing captions, overlaps, reversed times, multiple blank separators, newline formats, UTF-8 multilingual text and command-line exit codes, batch reports and continuation after unreadable files. Run the tests with `python -m unittest -v`.

## Bahasa Melayu

Alat percuma untuk menyemak format dan masa sari kata SRT. Jalankan arahan di atas menggunakan fail sari kata anda.

## Contributing

Bug reports and small improvements are welcome. Include a minimal non-confidential example and add tests for code changes. Do not upload private transcripts.

## License

MIT. This initial implementation was developed with AI assistance.
