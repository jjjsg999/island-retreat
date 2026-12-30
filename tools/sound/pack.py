# pack.py wavfolder publicfolder lines.json : turns the recordings into small sound files, and writes down how long each one is,
# so that the length of a course is known before its sounds have loaded.
import json, os, subprocess, sys
import soundfile as sf
wav, pub, lines = sys.argv[1:4]; L = json.load(open(lines)); out = {}
for who in ('woman', 'man', 'sayo', 'grace'):
    d = f'{pub}/sound/{who}'; os.makedirs(d, exist_ok=True); keep = {f'{s}.mp3' for s, _ in L[who]} | {'lips.json', 'beats.json'}; out[who] = {}
    for f in os.listdir(d):
        if f not in keep: os.remove(f'{d}/{f}')
    for s, _ in L[who]:
        a, b = f'{wav}/{who}/{s}.wav', f'{d}/{s}.mp3'; i = sf.info(a); out[who][s] = round(i.frames / i.samplerate, 2)
        if not os.path.exists(b): subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', a, '-ac', '1', '-c:a', 'libmp3lame', '-b:a', '56k', b], check=True)
open(f'{pub}/js/lengths.js', 'w').write('// Made by tools/sound/pack.py: how many seconds each sentence lasts.\nexport const LENGTHS = ' + json.dumps(out, separators=(',', ':')) + ';\n'); print({w: round(sum(v.values())) for w, v in out.items()}, 'seconds')
