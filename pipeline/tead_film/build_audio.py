#!/usr/bin/env python3
"""Synthesise narration with Piper, measure real durations, and emit act timings.

The audio is authoritative: act boundaries in scene.html are rewritten to match
the measured speech, never the other way round.
"""
import json, subprocess, sys, os, re
from pathlib import Path

HERE = Path(__file__).parent
VOICE = sys.argv[1] if len(sys.argv) > 1 else os.environ.get("PIPER_VOICE", "")
OUT = HERE / "audio"; OUT.mkdir(exist_ok=True)
LEAD, TAIL, GAP = 0.9, 0.55, 0.65     # seconds of silence around speech
LENGTH_SCALE = "1.06"                  # slightly slower than default for clarity

def dur(p):
    r = subprocess.run(["ffprobe","-v","error","-show_entries","format=duration",
                        "-of","csv=p=0",str(p)], capture_output=True, text=True)
    return float(r.stdout.strip())

def main():
    if not VOICE or not Path(VOICE).exists():
        sys.exit("usage: build_audio.py /path/to/voice.onnx   (or set PIPER_VOICE)")
    seg = json.loads((HERE/"narration.json").read_text())["segments"]
    acts, t = [], 0.0
    parts = []
    for i, s in enumerate(seg):
        raw = OUT / f"raw_{s['act']}.wav"
        subprocess.run([sys.executable,"-I","-m","piper","--model",VOICE,
                        "--length-scale",LENGTH_SCALE,"--output-file",str(raw)],
                       input=s["text"], text=True, check=True,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        d = dur(raw)
        lead = LEAD if i == 0 else GAP
        padded = OUT / f"seg_{s['act']}.wav"
        subprocess.run(["ffmpeg","-y","-v","error","-i",str(raw),
            "-af", f"adelay={int(lead*1000)}|{int(lead*1000)},"
                   f"apad=pad_dur={TAIL},aresample=48000,"
                   f"loudnorm=I=-17:TP=-1.5:LRA=11",
            "-ac","2","-ar","48000",str(padded)], check=True)
        total = dur(padded)
        acts.append({"id": s["act"], "t0": round(t,3), "t1": round(t+total,3),
                     "speech": round(d,3), "words": len(s["text"].split())})
        t += total; parts.append(padded)
        print(f"  {s['act']}: speech {d:6.2f}s  slot {total:6.2f}s  -> {t:7.2f}s")

    lst = OUT/"concat.txt"
    lst.write_text("".join(f"file '{p.name}'\n" for p in parts))
    subprocess.run(["ffmpeg","-y","-v","error","-f","concat","-safe","0",
                    "-i",str(lst),"-c:a","pcm_s16le","-ar","48000","-ac","2",
                    str(HERE/"narration.wav")], check=True)
    DUR = dur(HERE/"narration.wav")
    (HERE/"timing.json").write_text(json.dumps({"duration":round(DUR,3),"acts":acts},indent=2))
    print(f"\n  narration.wav = {DUR:.2f}s ({DUR/60:.2f} min)")

    # rewrite ACTS + DURATION inside scene.html
    html = (HERE/"scene.html").read_text()
    arr = "const ACTS=[\n" + "".join(
        f' {{id:"{a["id"]}",t0:{a["t0"]},t1:{a["t1"]}}},\n' for a in acts) + "];"
    html = re.sub(r"const ACTS=\[.*?\];", arr, html, flags=re.S)
    html = re.sub(r"const DURATION=[\d.]+;", f"const DURATION={round(DUR,3)};", html)
    (HERE/"scene.html").write_text(html)
    print("  scene.html act boundaries rewritten from measured audio")

main()
