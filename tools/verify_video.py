#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 FALE Network Solutions
# SPDX-License-Identifier: Apache-2.0
# Operation AUTOPILOT — https://falenetwork.com
"""Read-only integrity checks for a video in an educational workflow.

Does not establish AI provenance, inspect visual quality, or authorize publishing.
Exit 0 = automated checks passed; 1 = one or more checks failed; 2 = tool/input error.
"""
import argparse, hashlib, json, math, pathlib, subprocess, sys


def run(args):
    return subprocess.run(args, capture_output=True, text=True, check=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('video', type=pathlib.Path)
    parser.add_argument('--min-seconds', type=float, default=3)
    parser.add_argument('--max-seconds', type=float, default=60)
    parser.add_argument('--min-width', type=int, default=360)
    parser.add_argument('--require-audio', action='store_true')
    args = parser.parse_args()
    try:
        path = args.video.resolve(strict=True)
        if not path.is_file():
            raise ValueError('Expected a video file')
        if not (math.isfinite(args.min_seconds) and math.isfinite(args.max_seconds) and 0 < args.min_seconds <= args.max_seconds):
            raise ValueError('Invalid runtime range')
        if args.min_width <= 0:
            raise ValueError('Invalid minimum width')
        probe = run(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(path)])
        if probe.returncode:
            raise ValueError(f'ffprobe failed: {probe.stderr.strip()}')
        meta = json.loads(probe.stdout)
        streams = meta.get('streams', [])
        video = next((s for s in streams if s.get('codec_type') == 'video' and s.get('disposition',{}).get('attached_pic',0)==0), None)
        if video is None:
            raise ValueError('No video stream found')
        audio = any(s.get('codec_type') == 'audio' for s in streams)
        duration = float(meta.get('format',{}).get('duration', video.get('duration','nan')))
        width, height = int(video['width']), int(video['height'])
        # Honor display rotation where FFprobe reports a 90/270-degree rotation.
        rotation = next((s.get('rotation', 0) for s in video.get('side_data_list', []) if 'rotation' in s),0)
        if abs(float(rotation)) % 180 == 90:
            width,height=height,width
        decode = run(['ffmpeg','-v','error','-xerror','-i',str(path),'-map','0:v:0','-map','0:a?','-f','null','-'])
        # Sample decoded frames at three points. Different frame hashes show pixel change, not true motion/provenance.
        hashes = []
        if math.isfinite(duration) and duration>0:
            for frac in (.15,.5,.85):
                sample = run(['ffmpeg','-v','error','-ss',f'{duration*frac:.3f}','-i',str(path),'-map','0:v:0','-frames:v','1','-vf','scale=160:-2','-f','framemd5','-'])
                rows=[line for line in sample.stdout.splitlines() if line and not line.startswith('#')]
                if sample.returncode==0 and rows:
                    hashes.append(rows[-1].split(',')[-1].strip())
        digest=hashlib.sha256()
        with path.open('rb') as fh:
            for buf in iter(lambda:fh.read(1024*1024),b''):
                digest.update(buf)
        checks = {
            'mp4_container_and_extension': path.suffix.lower()=='.mp4' and 'mp4' in meta.get('format',{}).get('format_name','').split(','),
            'vertical_9_16': abs(width / height - 9/16) <= .005,
            'minimum_width': width >= args.min_width,
            'duration_in_range': math.isfinite(duration) and args.min_seconds <= duration <= args.max_seconds,
            'decode_no_reported_error': decode.returncode==0 and not decode.stderr.strip(),
            'three_sample_frames_at_least_two_different': len(hashes)==3 and len(set(hashes))>=2,
            'audio_if_required': audio or not args.require_audio,
        }
        report = {
            'file': str(path), 'sha256': digest.hexdigest(), 'size_bytes':path.stat().st_size,
            'dimensions_display':[width,height], 'video_codec': video.get('codec_name'),
            'frame_rate': video.get('avg_frame_rate'), 'duration_seconds':duration if math.isfinite(duration) else None,
            'audio_present': audio,'sample_frame_hashes':hashes,'checks':checks,'automated_checks_passed':all(checks.values()),
            'human_review_required':True,
            'limitations':'Pixel changes are not proof of generated footage or intentional motion. Watch picture/audio, inspect continuity, record the generation receipt and rights review separately. No publishing authorization.'
        }
        if decode.stderr.strip(): report['decode_errors']=decode.stderr.strip()
        print(json.dumps(report,indent=2))
        return 0 if all(checks.values()) else 1
    except (OSError,ValueError,KeyError,IndexError,ZeroDivisionError,json.JSONDecodeError) as exc:
        print(f'Inspection error: {exc}',file=sys.stderr)
        return 2


if __name__=='__main__':
    raise SystemExit(main())
