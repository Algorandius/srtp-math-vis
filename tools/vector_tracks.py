"""为 LA01 装配独立音轨。换任意数量的镜头录音，只重封装两个配音版。"""
import argparse
import json
from pathlib import Path
import subprocess
import tempfile
import wave
import numpy as np
from add_bgm import build, FFMPEG, ROOT

ASSETS=ROOT/"assets/voice/vector_basis"
VIDEO=ROOT/"media/videos/vector_basis/2160p60/VectorBasis.mp4"
MUSIC=ROOT/"media/with_bgm/VectorBasis_2160p60_bgm.mp4"
CACHE=ROOT/"media/vector_lines"
OUT=ROOT/"media/with_voice"
RATE=44100
OFFSET=.43


def stamp(t):
    ms=round(t*1000)
    return f"{ms//60000:02d}:{ms//1000%60:02d}.{ms%1000:03d}"


def ffmpeg(*args, capture=False):
    res=subprocess.run([FFMPEG,"-v","error","-y",*map(str,args)],
                       check=True,stdout=subprocess.PIPE if capture else None)
    return res.stdout


def wav(path, data):
    with wave.open(str(path),"wb") as h:
        h.setparams((1,2,RATE,0,"NONE","not compressed"))
        h.writeframes(data.tobytes())


def voice(data, retakes=None):
    end=data[-1]["start"]+data[-1]["length"]
    if retakes:
        with wave.open(str(ASSETS/"voice.wav"),"rb") as f:
            assert (f.getframerate(),f.getnchannels(),f.getsampwidth())==(RATE,1,2)
            pcm=np.frombuffer(f.readframes(f.getnframes()),dtype="<i2").copy()
            assert len(pcm)==round(end*RATE)
        if not any((retakes/(r["key"]+".wav")).is_file() for r in data):
            raise ValueError("替换目录中没有与镜头编号匹配的 WAV 文件")
    else:
        pcm=np.zeros(round(end*RATE),dtype="<i2")
    lines={row.split("|")[0]:row.split("|")[-1] for row in
           (ROOT/"scenes/vector_basis.txt").read_text(encoding="utf-8-sig").splitlines() if "|" in row}
    table=["镜头编号\t章节\t画面起点\t配音起点\t画面终点\t可录秒数\t旁白稿"]
    for row in data:
        name=row["key"]
        path=(retakes or CACHE)/(name+".wav")
        if retakes and not path.exists():
            continue
        start=row["start"]+OFFSET
        stop=row["start"]+row["length"]
        available=stop-start-.25
        raw=ffmpeg("-i",path,"-ar",RATE,"-ac",1,"-f","s16le","-",capture=True)
        take=np.frombuffer(raw,dtype="<i2")
        duration=len(take)/RATE
        if duration>available:
            raise ValueError(f"{name} 时长 {duration:.3f}s 超过可录时长 {available:.3f}s")
        i=round(start*RATE)
        pcm[round(row["start"]*RATE):round(stop*RATE)]=0
        pcm[i:i+len(take)]=take
        if retakes:
            print("已替换",name)
        table.append("\t".join([name,row["chapter"],stamp(row["start"]),stamp(start),stamp(stop),
                                f"{available:.2f}",lines[name]]))
        row["speech"]=round(len(take)/RATE,3)
    if retakes:
        target=ASSETS/"replacement.wav"
    else:
        target=ASSETS/"voice.wav"
        (ASSETS/"cues.tsv").write_text("\n".join(table)+"\n",encoding="utf-8-sig")
        (ASSETS/"timeline.json").write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding="utf8")
    wav(target,pcm)
    print(target, len(pcm)/RATE)
    return target


def pack(stem, music):
    OUT.mkdir(parents=True,exist_ok=True)
    if music or not MUSIC.is_file():
        build(VIDEO,-18,MUSIC)
    if music or not (ASSETS/"music.m4a").is_file():
        ffmpeg("-i",MUSIC,"-map","0:a:0","-c:a","copy",ASSETS/"music.m4a")
    if not stem.is_file():
        print("未提供本机配音，已保留静音版与纯音乐版。")
        return
    with tempfile.TemporaryDirectory(dir=OUT) as work:
        for mixed in (False,True):
            name="VectorBasis_2160p60"+("_mix" if mixed else "_voice")+".mp4"
            cmd=["-i",VIDEO,"-i",stem]
            if mixed:
                cmd+=["-i",ASSETS/"music.m4a","-filter_complex",
                      "[2:a]volume=-7dB[m];[1:a]aformat=channel_layouts=stereo[v];"
                      "[v][m]amix=inputs=2:duration=first:normalize=0,"
                      "alimiter=limit=0.97:level=0:latency=1[a]"]
            temp=Path(work)/name
            ffmpeg(*cmd,"-map","0:v:0","-map","[a]" if mixed else "1:a:0",
                   "-c:v","copy","-c:a","aac","-b:a","192k","-movflags","+faststart",temp)
            temp.replace(OUT/name)
            print(OUT/name)


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    group=cli.add_mutually_exclusive_group()
    group.add_argument("--collect",action="store_true",help="从本机合成缓存生成 AI 旁白母轨与对时表")
    group.add_argument("--replace",type=Path,help="用编号命名的真人 WAV 替换相应镜头，保留原始占位轨")
    cli.add_argument("--audio-only",action="store_true")
    cli.add_argument("--music",action="store_true",help="从项目曲库重新生成独立音乐及纯音乐版")
    args=cli.parse_args()
    timeline=json.loads((ASSETS/"timeline.json").read_text(encoding="utf8"))
    stem=voice(timeline,args.replace) if args.collect or args.replace else ASSETS/"voice.wav"
    if not args.audio_only:
        pack(stem,args.music)
