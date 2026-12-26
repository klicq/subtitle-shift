# Subtitle Shift

Repair subtitle offsets and clock drift using one or two reference points.

When every cue is late by half a second, move them all earlier.

```sh
python shift.py example.srt corrected.srt --offset -500
```

If the drift grows, specify two pairs of timestamps in milliseconds. Here the first
second should line up with 1.2 s and the eighth second with 8.6 s.

```sh
python shift.py example.srt scaled.srt --anchors 1000 1200 8000 8600
```

The tool scales time linearly, clips cues at zero and drops cues entirely before
zero. It renumbers remaining blocks and preserves multiline text and positioning
suffixes. Input must be numbered UTF-8 SRT. Output must be a new file.

## Tests

Run `python3 -m unittest -v` in the project directory with Python 3.11+.
