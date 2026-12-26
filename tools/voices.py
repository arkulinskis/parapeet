"""Make the shipped voices: theme/assets/pv-<lang>-<group>.json = {clip id: base64 MP3} (Kokoro, on this PC, offline).

    "C:/Program Files/Python311/python.exe" tools/voices.py [--work DIR] [--only fr] [--check]

Groups = the places of client_code/pocket_data.py, "office" (the sample phrases and their answers) and "sounds" (slow,
normal, street). Clip ids: "station" (to a stranger), "station~" (to a friend), "r:station:0" (an answer),
"p:1-Basic" (a sample phrase), "s:sais:street". Clips are cached by text in DIR, so a second run only makes new ones.
Street clips are read from sounds (street.py `say`), not from spelling. --check lets Whisper write down every clip and
prints the ones it hears differently, to be judged by a person.
"""
import base64
import hashlib
import json
import os
import pathlib
import re
import subprocess
import sys
import unicodedata

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "client_code"), str(ROOT / "server_code")]
import pocket_data as D  # noqa: E402
import sample_phrases  # noqa: E402
import street  # noqa: E402

MOODS = ["Basic", "Colleague", "Client", "Boss", "Agressive", "Frustrated", "Sad", "Lover", "Impressed", "Stupid"]
VOICE = {"fr": ("f", "ff_siwis", "ff_siwis"), "es": ("e", "ef_dora", "em_alex"), "it": ("i", "if_sara", "im_nicola")}


def clips(lang):
    """[(group, clip id, text to read, sounds or None, voice 1 or 2, speed)]"""
    out = []
    place = {}
    for p in D.TRAVEL:
        formal, familiar = p[lang]
        place[p["id"]] = p["place"]
        out.append((p["place"], p["id"], formal, None, 1, 0.95))
        if familiar:
            out.append((p["place"], p["id"] + "~", familiar, None, 1, 0.98))
    samples = dict((p["id"], p) for p in sample_phrases.PHRASES)
    for key, byl in D.REPLIES.items():
        group = place.get(key, "office")
        if "-" in key:
            line, mood = key.split("-")
            out.append(("office", "p:" + key, samples[int(line)][lang][MOODS.index(mood)], None, 1, 0.95))
        for n, (text, word, en) in enumerate(byl[lang]):
            out.append((group, "r:%s:%d" % (key, n), text, None, 2, 1.0))
    for s in street.SOUNDS[lang]:
        out.append(("sounds", "s:%s:slow" % s["id"], s["full"], None, 1, 1.0001))  # the normal reading, stretched below
        out.append(("sounds", "s:%s:normal" % s["id"], s["full"], None, 1, 1.0))
        out.append(("sounds", "s:%s:street" % s["id"], s["street"], s["say"], 1, 1.12))
    return out


def plain(s):
    s = unicodedata.normalize("NFD", s.lower())
    return " ".join(re.sub(r"[^a-z0-9 ]", " ", "".join(c for c in s if not unicodedata.combining(c))).split())


def main():
    import warnings
    warnings.filterwarnings("ignore")
    os.environ["HF_HUB_OFFLINE"] = "1"
    import numpy as np
    import soundfile as sf
    from kokoro import KPipeline
    a = sys.argv
    work = pathlib.Path(a[a.index("--work") + 1] if "--work" in a else ROOT / "tools" / ".voices")
    work.mkdir(parents=True, exist_ok=True)
    only = [a[a.index("--only") + 1]] if "--only" in a else ["fr", "es", "it"]
    heard = None
    if "--check" in a:
        from faster_whisper import WhisperModel
        heard = WhisperModel("mobiuslabsgmbh/faster-whisper-large-v3-turbo", device="cuda", compute_type="float16")
    for lang in only:
        code, v1, v2 = VOICE[lang]
        pipe = KPipeline(lang_code=code, repo_id="hexgrad/Kokoro-82M")
        packs, odd = {}, []
        for group, cid, text, say, who, speed in clips(lang):
            voice = v1 if who == 1 else v2
            h = hashlib.sha1(("%s|%s|%s|%s|2" % (voice, say or text, bool(say), speed)).encode("utf-8")).hexdigest()[:16]
            mp3, wav = work / (h + ".mp3"), work / (h + ".wav")
            if not mp3.exists():
                gen = pipe.generate_from_tokens(say, voice=voice, speed=speed) if say else pipe(text, voice=voice, speed=speed)
                x = np.concatenate([np.asarray(r.audio) for r in gen if r.audio is not None])
                loud = np.where(np.abs(x) > 0.012)[0]
                x = x[max(0, loud[0] - 1200):loud[-1] + 2400]
                x = x / max(1e-6, float(np.abs(x).max())) * 0.89
                sf.write(str(wav), np.concatenate([x, np.zeros(1200)]), 24000)
                subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(wav), "-ac", "1", "-ar", "24000",
                                "-b:a", "32k"] + (["-af", "atempo=0.64"] if speed == 1.0001 else []) + [str(mp3)], check=True)
            if heard is not None:
                segs, _ = heard.transcribe(str(mp3), language=lang, beam_size=5)
                got = " ".join(s.text for s in segs)
                if plain(got) != plain(text):
                    odd.append("%s | %s | heard: %s" % (cid, text, got.strip()))
            packs.setdefault(group, {})[cid] = base64.b64encode(mp3.read_bytes()).decode("ascii")
        total = 0
        for group, pack in packs.items():
            data = json.dumps(pack, separators=(",", ":")).encode("ascii")
            (ROOT / "theme" / "assets" / ("pv-%s-%s.json" % (lang, group))).write_bytes(data)
            total += len(data)
        print(lang, sum(len(p) for p in packs.values()), "clips", total // 1024, "KB")
        for o in odd:
            print("   ?", o)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
