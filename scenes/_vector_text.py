"""Manim 排版与透明矢量图层缓存。用同一套 4K 图层做预览和正式输出。"""
from pathlib import Path
from functools import lru_cache
import re
import hashlib
import cairo
from manim import Camera, Text, MathTex, Write, Unwrite, WHITE, BLACK, GREY_B, PURPLE_A
from _components import C_TERM, C_EPS, C_N, FONT

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "media/vector_layers"
SCRIPT = ROOT / "scenes/vector_basis.txt"
UNIT = 270
NAMES = {"U":"u", "V":"v", "W":"w", "K":"k", "I":"e_1", "J":"e_2", "A":"p", "B":"q"}
PALETTE = [C_N,C_EPS,C_TERM,PURPLE_A,C_N,C_EPS,C_N,C_EPS]
LABELS = ("U","V","W","K","I","J","A","B","x","y","z","O","P","Q","a","b","c",
          "aU","bV","-K","(3,1)","(1,2)",r"\mathbf0",r"\tfrac12",r"\times")
TEXT = ("向量、线性组合与基","线性代数  ·  01")


def script():
    for line in SCRIPT.read_text(encoding="utf-8-sig").splitlines():
        if line.startswith("# "):
            chapter = line[2:]
        elif line:
            key, title, f1, f2, voice = line.split("|")
            yield dict(key=key, title=title, f1=f1, f2=f2, chapter=chapter, voice=voice)


def formula(text, size):
    macros = {k:r"\mathbf{"+v+"}" for k,v in NAMES.items()}
    tex = re.sub(r"(?<!mathcal )[UVWKIJAB]", lambda m:macros[m[0]], text)
    colors = {macros[k]:v for k,v in zip(NAMES,PALETTE) if macros[k] in tex}
    return MathTex(tex, tex_to_color_map=colors, font_size=size)


def typeset(name, typ):
    """静帧和书写动画使用完全相同的排版、边界和像素原点。"""
    if typ in ("math","label"):
        mob = formula(name, 38 if typ=="math" else 28)
    else:
        size = dict(title=48, caption=32, sub=23, chapter=22, tick=17)[typ]
        mob = Text(name, font=FONT, font_size=size, disable_ligatures=True,
                   color=GREY_B if typ in ("sub","chapter","tick") else WHITE)
    maxwidth = {"math":5.4,"caption":13}.get(typ,13)
    if mob.width>maxwidth:
        mob.scale_to_fit_width(maxwidth)
    mob.move_to([0,0,0])
    w,h = int(mob.width*UNIT)+14, int(mob.height*UNIT)+14
    cam = Camera(pixel_width=w,pixel_height=h,frame_width=w/UNIT,frame_height=h/UNIT,
                 background_color=BLACK,background_opacity=0.)
    surface = cairo.ImageSurface.create_for_data(cam.pixel_array, cairo.FORMAT_ARGB32,w,h)
    return mob, cam, surface


def layer(name, typ):
    path = CACHE / (hashlib.sha1(f"v3{typ}{name}".encode()).hexdigest()+".png")
    if path.exists():
        return path
    CACHE.mkdir(parents=True,exist_ok=True)
    mob,cam,surface = typeset(name,typ)
    cam.capture_mobjects([mob])
    surface.mark_dirty()
    surface.write_to_png(str(path))
    return path


@lru_cache(maxsize=12)
def writing_layer(name, typ, erase):
    # Unwrite 会反转子对象顺序，进场与退场各用一份独立的字形。
    mob,cam,surface = typeset(name, typ)
    animation = Unwrite(mob) if erase else Write(mob)
    animation.begin()
    return animation,cam,surface


def writing_frame(name, typ, alpha, erase):
    """以当前镜头的局部时间驱动 Manim。返回的透明层在下一帧复用。"""
    animation,cam,surface = writing_layer(name, typ, erase)
    animation.interpolate(alpha)
    surface.flush()
    cam.reset()
    cam.capture_mobjects([animation.mobject])
    surface.mark_dirty()
    return surface


if __name__ == "__main__":
    layer(TEXT[0],"title")
    layer(TEXT[1],"sub")
    for name in LABELS:
        layer(name,"label")
    for char in "−0123456789.+=() ,":
        if char!=" ":
            layer(char,"tick")
    for row in script():
        print(row["key"],flush=True)
        for k in ("title","chapter","f1","f2"):
            layer(row[k],dict(title="caption",chapter="chapter").get(k,"math"))
