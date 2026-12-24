# 05 — Technical verification and creative QA

A file having moving pixels is not enough. Verify provenance (how it was generated), basic media integrity, and creative compliance separately.

## Technical checks
Requires Python 3 and the FFmpeg / FFprobe command-line tools on PATH.

```bash
python3 tools/verify_video.py path/to/clip.mp4 --min-seconds 3 --max-seconds 12 --min-width 360
```

Run from the repository root. The verifier reports container, displayed aspect ratio, width, runtime, decoding, sampled frame differences and SHA-256. Add `--require-audio` only when audio is expected. Exit code 0 means automated checks passed, 1 means one or more checks failed, and 2 indicates an input/tool error.

## Reproduce a synthetic test, not AI footage
Generate an original moving color test pattern and run the verifier. This needs no external video source and makes no claim about real creative footage.

```bash
ffmpeg -n -f lavfi -i "testsrc2=size=360x640:rate=24:duration=5" -c:v libx264 -pix_fmt yuv420p qa-moving-test.mp4
python3 tools/verify_video.py qa-moving-test.mp4 --min-seconds 4 --max-seconds 6
ffmpeg -n -f lavfi -i "color=c=blue:s=360x640:r=24:d=5" -c:v libx264 -pix_fmt yuv420p qa-frozen-test.mp4
python3 tools/verify_video.py qa-frozen-test.mp4 --min-seconds 4 --max-seconds 6
```

The moving fixture should pass; the frozen fixture should fail the sampled-frame-change check. Both are synthetic test patterns. Pixel differences may be camera motion, noise, or artifacts; the verifier cannot prove AI provenance or that the intended action happened.

## Human review checklist
- Does the requested physical action occur?
- Are the subjects, wardrobe, props and room consistent?
- Is the opening frame coherent, and does the final frame suit the next shot?
- Are motion, anatomy, occlusion and object contact plausible?
- Are there unwanted text, logos or borrowed assets?
- Is audio as intended; do captions align if applicable?
- Are licenses/provenance and disclosure recorded?
- Has the creator approved this exact private final before any publication?

A failed creative criterion cannot be overridden by a passing automated report. Revise, retry within budget, or change the plan with the director.

---

**Attribution:** Operation AUTOPILOT — Bobby Falero, FALE Network Solutions ([falenetwork.com](https://falenetwork.com)). [Source repository](https://github.com/CyberSecFale/FNS-Operation-AUTOPILOT) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). AI-JAKK assisted with research and documentation. © 2026 FALE Network Solutions, to the extent it holds applicable rights.
