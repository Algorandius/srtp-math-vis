"""离线生成分段占位旁白。可用同编号真人录音覆盖任意一句，不改动画。"""
import argparse
import json
from pathlib import Path
import sys
import wave

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "media/onnx_tts"))
import numpy as np

BASE = ROOT / "assets/voice/vector_basis"
SCRIPT = ROOT / "scenes/vector_basis.txt"
CACHE = ROOT / "media/vector_lines"
SPEED = .94



def init_tts():
    import sherpa_onnx as s
    m = ROOT / "media/vits-melo-tts-zh_en"
    model = s.OfflineTtsVitsModelConfig(
        model=str(m / "model.onnx"), tokens=str(m / "tokens.txt"),
        lexicon=str(m / "lexicon.txt"), noise_scale=.5, noise_scale_w=.55)
    config = s.OfflineTtsConfig(
        model=s.OfflineTtsModelConfig(vits=model, num_threads=4),
        rule_fsts=str(m / "new_heteronym.fst"), max_num_sentences=12)
    return s.OfflineTts(config)


def save(path, pcm, rate):
    with wave.open(str(path), "wb") as f:
        f.setparams((1, 2, rate, 0, "NONE", "not compressed"))
        f.writeframes(pcm.astype("<i2").tobytes())


def synth(tts, line, path, lead="好。"):
    audio = tts.generate(lead+line.replace("一般地，","一般的，"), sid=0, speed=SPEED)
    pcm = np.asarray(audio.samples)
    rate = audio.sample_rate
    # 整句合成，避免模型在每个逗号后重置。丢弃前导试音字及其后半段静音。
    first,last = np.flatnonzero(abs(pcm) > .008)[[0,-1]]
    win=rate//100
    start=first+win*(13 if lead=="好。" else 25)
    energy=abs(pcm[start:start+win*48]).reshape(-1,win).max(axis=1)
    quiet=np.flatnonzero(np.convolve((energy<.014).astype(int),np.ones(6),"valid")==6)
    if not quiet.size and lead=="好。":
        return synth(tts,line,path,lead="开始。")
    if not quiet.size:
        raise ValueError("未检测到前导停顿")
    pcm = pcm[start+(quiet[0]+4)*win:last+rate//6]
    scale = min(.085 / np.sqrt(np.mean(pcm**2)), .94 / np.max(abs(pcm)))
    save(path, pcm * scale * 32767, rate)
    return len(pcm)/rate


def retake(missing):
    CACHE.mkdir(exist_ok=True)
    data=json.loads((BASE/"timeline.json").read_text(encoding="utf8"))
    lines={row.split("|")[0]:row.split("|")[-1] for row in
           SCRIPT.read_text(encoding="utf-8-sig").splitlines() if "|" in row}
    tts=init_tts()
    for row in data:
        key=row["key"]
        if (CACHE/(key+".wav")).exists() and missing:
            continue
        duration=synth(tts,lines[key],CACHE/(key+".wav"))
        print(key,round(duration,3),round(row["length"]-duration,3),flush=True)


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--missing",action="store_true",help="仅生成缺失的音频")
    retake(parser.parse_args().missing)
