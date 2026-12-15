"""从 4K 成片及 Manim --save_sections 产物导出网站章节时间。"""
import argparse
import json
from pathlib import Path

import av

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "web" / "assets" / "chapter-data.js"
PREFIX = "const CHAPTER_DATA = "


def read_sections(slug):
    folder = ROOT / "media" / "videos" / slug / "2160p60"
    movies = list(folder.glob("*.mp4"))
    if len(movies) != 1:
        raise ValueError(f"{folder} 需要有一部正式成片")
    movie = movies[0]
    with av.open(str(movie)) as container:
        stream = container.streams.video[0]
        duration = float(stream.duration * stream.time_base)
        # 视频编码顺序可能与呈现顺序不同。用成片 PTS 定位，保留分段封装产生的微小时差。
        times = sorted(float(packet.pts * stream.time_base) for packet in container.demux(stream)
                       if packet.pts is not None)
        total = len(times)
    index = folder / "sections" / (movie.stem + ".json")
    if not index.is_file():
        raise FileNotFoundError(f"缺少 {index}，请用 --save_sections 渲染")
    chapters = []
    frame = 0
    for section in json.loads(index.read_text(encoding="utf-8")):
        count = int(section["nb_frames"])
        if count <= 0 or frame + count > total:
            raise ValueError(f"{section['name']} 的帧数与成片不符")
        chapters.append({"name": section["name"], "start": times[frame] - times[0]})
        frame += count
    if not total or frame != total:
        raise ValueError(f"{slug} 章节合计 {frame} 帧，正式成片 {total} 帧")
    return {"duration": duration, "chapters": chapters}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("slugs", nargs="+", help="例如 sequence_limit function_limit")
    args = parser.parse_args()
    data = {}
    if OUTPUT.exists():
        saved = OUTPUT.read_text(encoding="utf-8").strip()
        data = json.loads(saved.removeprefix(PREFIX).removesuffix(";"))
    for slug in args.slugs:
        data[slug] = read_sections(slug)
    content = json.dumps(data, ensure_ascii=False, indent=2)
    temp = OUTPUT.with_suffix(".tmp")
    temp.write_text(PREFIX + content + ";\n", encoding="utf-8")
    temp.replace(OUTPUT)


if __name__ == "__main__":
    main()
