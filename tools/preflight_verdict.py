#!/usr/bin/env python3
"""python3 tools/preflight_verdict.py <project> --stage pre_render [--budget SECONDS]

Answers one question for make_video.gates: is there a PASS verdict for the files as they are right now?
tools/preflight.py writes <project>/preflight.json with the hash of everything it read. This checks that a PASS
verdict exists for the same stage and the same hash. A verdict for files that have since changed is not a verdict.

Reconstructed 2026-12-10 from the call site in make_video.gates, which runs it as
    tools/preflight_verdict.py <pdir> --stage pre_render --budget 600
and refuses the film when it exits non-zero.
"""
import argparse, json, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('project')
    ap.add_argument('--stage', default='pre_render')
    ap.add_argument('--budget', type=int, default=600)
    a = ap.parse_args()
    pdir = Path(a.project)
    if not pdir.is_dir():
        print('preflight_verdict: %s is not a project directory' % a.project)
        return 2
    rec_p = pdir / 'preflight.json'
    if not rec_p.exists():
        print('preflight_verdict: no verdict for %s at stage %s. Run: python3 tools/preflight.py %s --stage %s'
              % (a.project, a.stage, a.project, a.stage))
        return 1
    try:
        rec = json.loads(rec_p.read_text(encoding='utf-8'))
    except Exception as e:
        print('preflight_verdict: %s does not parse (%s)' % (rec_p.name, e))
        return 1
    if rec.get('stage') != a.stage:
        print('preflight_verdict: the stored verdict is for stage %r, not %r' % (rec.get('stage'), a.stage))
        return 1
    if rec.get('verdict') != 'PASS':
        print('preflight_verdict: the stored verdict is %s, with %d failure(s). Fix them and run preflight again.'
              % (rec.get('verdict'), len(rec.get('fails') or [])))
        return 1
    r = subprocess.run([sys.executable, str(ROOT / 'tools' / 'preflight.py'), a.project, '--stage', a.stage,
                        '--budget', str(a.budget)], capture_output=True, text=True)
    sys.stdout.write(r.stdout)
    sys.stderr.write(r.stderr)
    if r.returncode:
        print('preflight_verdict: the files changed since the PASS verdict, or the re-run failed. No verdict for the '
              'files as they are.')
        return 1
    print('preflight_verdict: PASS for %s at stage %s' % (a.project, a.stage))
    return 0


if __name__ == '__main__':
    sys.exit(main())
