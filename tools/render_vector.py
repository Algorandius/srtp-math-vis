"""同一 Manim Cairo 相机的分章直出路径，避免重复复制 4K 像素缓冲区。"""
import sys
import argparse
from pathlib import Path
import time
import json
import subprocess
import av
import cairo
from PIL import Image
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scenes"))
from vector_basis import LinearCamera, cues

FOLDER=ROOT/"media/videos/vector_basis/2160p60"
SECTIONS=FOLDER/"sections"


def canvas(w,h):
    frame=av.VideoFrame(w,h,"rgba")
    surf=cairo.ImageSurface.create_for_data(frame.planes[0],cairo.FORMAT_ARGB32,w,h,frame.planes[0].line_size)
    ctx=cairo.Context(surf)
    ctx.translate(w/2,h/2)
    ctx.scale(h/8,-h/8)
    return frame,ctx


def sheet(rows,frac,folder):
    folder.mkdir(exist_ok=True,parents=True)
    w,h=768,432
    frame,c=canvas(w,h)
    for row in rows:
        LinearCamera.paint(c,row,frac*row["length"])
        Image.fromarray(frame.to_ndarray(format="rgba")).convert("RGB").save(folder/(row["key"]+".png"))


def output(path,rows,codec):
    start=time.monotonic()
    frame,c=canvas(3840,2160)
    pts=0
    with av.open(str(path),"w") as out:
        stream=out.add_stream(codec,rate=60)
        stream.width=3840
        stream.height=2160
        if codec=="h264_nvenc":
            stream.pix_fmt="rgba"
            stream.options=dict(preset="p3",rc="constqp",qp="17",profile="high",bf="0")
        else:
            stream.pix_fmt="yuv420p"
            stream.options=dict(preset="veryfast",crf="16")
        stream.gop_size=120
        for row in rows:
            length=row["length"] if row else 5.5
            for i in range(round(length*60)):
                LinearCamera.paint(c,row,i/60)
                frame.pts=pts
                for packet in stream.encode(frame):
                    out.mux(packet)
                pts+=1
            print(row["key"] if row else "intro",pts,round(pts/(time.monotonic()-start),1),"fps",flush=True)
        for packet in stream.encode():
            out.mux(packet)
    with av.open(str(path)) as inp:
        if inp.streams.video[0].frames!=pts:
            raise ValueError("输出帧数错误")


def main():
    opts=argparse.ArgumentParser()
    opts.add_argument("--first",type=int,default=1)
    opts.add_argument("--last",type=int,default=10)
    opts.add_argument("--join",action="store_true")
    opts.add_argument("--preview",type=float)
    opts.add_argument("--codec",default="h264_nvenc")
    args=opts.parse_args()
    all_rows=cues()
    SECTIONS.mkdir(exist_ok=True,parents=True)
    info=[]
    for n in sorted(set(r["number"] for r in all_rows)):
        rows=[r for r in all_rows if r["number"]==n]
        name=f"VectorBasis_{n:02}.mp4"
        count=round((sum(r["length"] for r in rows)+(5.5 if n==1 else 0))*60)
        info.append(dict(name=rows[0]["chapter"],video=name,nb_frames=count))
        if not args.join and args.first<=n<=args.last:
            if args.preview is not None:
                sheet(rows,args.preview,ROOT/f"media/check{args.preview:.2f}")
            else:
                path=SECTIONS/name
                temp=path.with_suffix(".part.mp4")
                output(temp,([None] if n==1 else [])+rows,args.codec)
                temp.replace(path)
    if args.join:
        for sec in info:
            with av.open(str(SECTIONS/sec["video"])) as c:
                assert c.streams.video[0].frames==sec["nb_frames"]
        lines="".join("file '"+r["video"]+"'\n" for r in info)
        (SECTIONS/"list.txt").write_text(lines,encoding="utf8")
        subprocess.run(["ffmpeg","-loglevel","error","-y","-f","concat","-i",str(SECTIONS/"list.txt"),
                        "-c","copy","-movflags","+faststart",str(FOLDER/"VectorBasis.mp4")],check=True)
        (SECTIONS/"VectorBasis.json").write_text(json.dumps(info,ensure_ascii=False,indent=2),encoding="utf8")


if __name__=="__main__":
    main()
