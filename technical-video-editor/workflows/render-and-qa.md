# Render and QA

Request approval of the final render configuration before rendering. Record aspect ratio, resolution, frame rate, duration target, output format, audio source, caption settings, and render strategy.

## MP4 checks

- File exists and size is greater than zero.
- ffprobe or an equivalent available inspector reports duration, resolution, frame rate, and expected audio stream.
- Duration and encoding match approved settings within explained tolerances.
- Decode the entire file or play representative sections, including beginning, transitions, and ending.
- Check voice synchronization, clipping/silence, caption timing, text readability, crop safety, presenter visibility, missing assets, black/frozen/corrupted frames, and visual consistency.
- Record each check as `pass`, `fail`, or `not available`, with evidence and limitations.

If a required check cannot run, do not claim full verification. If rendering fails, preserve diagnostic information and deliver only successfully generated artifacts. Do not relabel project source or a preview as a final MP4.
