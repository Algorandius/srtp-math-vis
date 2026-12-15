# 数学概念可视化 · SRTP

面向工科大一学生的数学动画库。用 Manim 展示图形、公式与参数之间的关系。四部动画共 42 章，均提供 4K 60 fps 静音版和纯背景音乐版。

## 按课程浏览

| 课程 | 主题与源码 | 时长 | 章节 | 成片 |
| --- | --- | ---: | ---: | --- |
| 高等数学 · 极限 | [数列极限的 ε–N 定义](scenes/sequence_limit.py) | 10:09 | 14 | [静音](media/videos/sequence_limit/2160p60/SequenceLimit.mp4) · [音乐](media/with_bgm/SequenceLimit_MusicOnly_2160p60_bgm.mp4) |
| 高等数学 · 极限 | [函数极限的 ε–δ 定义](scenes/function_limit.py) | 06:25 | 10 | [静音](media/videos/function_limit/2160p60/FunctionLimit.mp4) · [音乐](media/with_bgm/FunctionLimit_MusicOnly_2160p60_bgm.mp4) |
| 高等数学 · 微分 | [导数的定义](scenes/derivative_definition.py) | 09:02 | 8 | [静音](media/videos/derivative_definition/2160p60/DerivativeDefinition.mp4) · [音乐](media/with_bgm/DerivativeDefinition_MusicOnly_2160p60_bgm.mp4) |
| 线性代数 · 向量与空间 | [向量、线性组合与基](scenes/vector_basis.py) | 15:21 | 10 | [静音](media/videos/vector_basis/2160p60/VectorBasis.mp4) · [音乐](media/with_bgm/VectorBasis_2160p60_bgm.mp4) |

时长四舍五入到秒。精确时码见[章节索引](web/assets/chapter-data.js)。

## 在本机观看

安装 Git LFS 和 Python 3 后，运行以下命令。播放已有视频无需安装 Manim 或 LaTeX。

```powershell
git lfs install
git clone https://github.com/Algorandius/srtp-math-vis.git
cd srtp-math-vis
git lfs pull
python tools/serve.py 8769
```

打开[首页](http://127.0.0.1:8769/web/index.html)或[概念库](http://127.0.0.1:8769/web/concepts.html)。播放页支持章节跳转和背景音乐切换，两部极限动画可进入定义实验台。项目自带的服务器支持 HTTP Range 请求，拖动进度条时可从对应位置读取视频。

GitHub 版默认播放静音片。配音音频、带旁白的成片和语音模型都保存在制作电脑上。线代首集共享[分镜讲稿](scenes/vector_basis.txt)与[录音对时表](assets/voice/vector_basis/cues.tsv)。本机备齐两个配音版本后，播放器自动显示配音开关。

## 按工作内容查找

| 工作内容 | 入口 |
| --- | --- |
| 项目进度与选题 | [项目状态](docs/STATUS.md) · [核心概念初选](docs/核心概念初选.md) · [协作约定](AGENTS.md) |
| 动画与字幕 | [场景源码](scenes/) · [公共组件与配色](scenes/_components.py) · [极限字幕](scenes/captiontext.md) · [导数脚本](scenes/derivative_script.json) |
| 制作说明 | [函数极限技术说明](docs/函数极限-技术说明.md) · [线代第一集及换声流程](docs/线代01-制作说明.md) |
| 网站 | [首页](web/index.html) · [概念清单](web/assets/concepts.js) · [网站文案](web/content.md) · [播放器](web/assets/player.js) |
| 成片与音乐 | [静音母版](media/videos/) · [纯音乐版](media/with_bgm/) · [背景音乐素材](assets/bgm/) |
| 制作工具 | [渲染与音轨工具](tools/) · [同步章节](tools/sync_chapters.py) |
| 参考资料 | [实验脚本](reference/) · [旧版网页样式与过渡脚本](reference/web/) |

## 制作与更新

开发环境使用 Python 3.14、Manim 0.22.0、MiKTeX 和 Microsoft YaHei。安装项目依赖后，先以低分辨率预览，再输出正式成片。

```powershell
python -m pip install -r requirements.txt
python -m manim -ql scenes/sequence_limit.py SequenceLimit
python -m manim -qk --save_sections scenes/sequence_limit.py SequenceLimit
python tools/sync_chapters.py sequence_limit
python tools/add_bgm.py media/videos/sequence_limit/2160p60/SequenceLimit.mp4 -18
```

用 `self.next_section` 标注章节。新增概念时更新 [concepts.js](web/assets/concepts.js)，同步正式成片、纯音乐版、章节 JSON 与网页章节索引。线代首集的分章渲染和合并步骤见[制作说明](docs/线代01-制作说明.md)。

### 颜色约定

极限动画中，橙色表示被检验的项或曲线，绿色表示目标和误差带，红色指出不满足条件的部分，蓝色标记 N 或 δ。线代首集用蓝、绿区分两个给定向量，橙色表示合向量，紫色表示第三个向量。灰色用于辅助信息。
