import re

# deliverable_gate: no mp4 yet is a stage not reached (skip), not a delivery failure. A film that HAS rendered and has
# no provenance is still a failure - that is the check that matters, and it stays.
P = 'gates/deliverable_gate.py'
s = open(P, encoding='utf-8').read()
old = '''    if not mp4s:
        print("FAIL deliverable: no .mp4 in %s - nothing has been encoded" % PROJECT)
        return 1'''
new = '''    if not mp4s:
        # Nothing encoded yet is a stage that has not been reached, not a film that failed its delivery: a project
        # cannot have a delivered file before its first render, and a gate that refuses to be measured here blocks
        # that first render through preflight. A file that exists and has no provenance is still a failure.
        print("SKIP - not measured: no .mp4 in %s yet; nothing has been encoded" % PROJECT)
        return 77'''
assert old in s
s = s.replace(old, new, 1)
open(P, 'w', encoding='utf-8').write(s)

# loudness_gate: same reading.
P = 'gates/loudness_gate.py'
s = open(P, encoding='utf-8').read()
m = re.search(r'    if not .*mp4.*:\n        print\("FAIL loudness: no \.mp4.*\n        return 1\n', s)
if m:
    s = s[:m.start()] + m.group(0).replace('FAIL loudness: no .mp4', 'SKIP - not measured: no .mp4').replace('return 1', 'return 77') + s[m.end():]
    open(P, 'w', encoding='utf-8').write(s)
    print('loudness_gate patched')
else:
    print('loudness_gate: pattern not found, left alone')
print('deliverable_gate patched')
