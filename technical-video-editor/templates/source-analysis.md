# Source analysis report

## Inputs and inspection method

- Video file name:
- Script/transcript source:
- Inspection tools actually used:
- Metadata report path (if generated):
- Contact sheet path and approximate sampled timestamps (if generated):
- Analysis date:
- Limitations:

## Observed media facts

- Duration:
- Resolution and aspect ratio:
- Frame rate:
- Video codec:
- Audio streams/codecs:
- Audio quality observations (only if listened to):
- Visually confirmed scene changes and timecodes:
- Automated FFmpeg scene-change candidates and threshold (review before treating as observed):
- Presenter position/background (only if visually inspected):

## Script and timing

- Transcript source and confidence:
- Dialogue coverage:
- Timing source (timecodes, observed speech, or estimate):
- Uncertain passages/questions:

## Teaching opportunities

| Time or dialogue | Technical concept | Candidate visual | Evidence/source | Confidence |
|---|---|---|---|---|
| | | | | |

## Inferences and unknowns

Separate observed facts, inference, and unknowns. Do not fill missing speech or interface details with guesses.

The local helper's scene-change list is an FFmpeg `scdet` heuristic with scores and approximate timestamps. The default threshold is 10 on FFmpeg's 0–100 scale; candidates can be missed or falsely added. See the [FFmpeg filter documentation](https://ffmpeg.org/ffmpeg-filters.html#scdet), and visually review each candidate against the source.
