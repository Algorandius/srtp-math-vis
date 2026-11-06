/* 概念数据：驱动首页列表与播放页章节时间轴
 *
 * 每个概念的 chapters 来自 dry-run 实测（不写像素，只累计渲染时间），
 * 因此 start/end 与成片时间轴严格对应。
 * add: 新动画做完后，在这里追加一项，并在 media/videos/<slug>/2160p60/ 放成片。
 *
 * 注意 duration 必须等于成片真实时长，而 chapters 最后一项的 end 可能略大于它：
 * dry-run 不计最后一帧的停留，尾部会多出几秒。播放页一律以 video.duration 为准，
 * 这里的 duration 只是没加载视频前的兜底值。
 */

const CONCEPTS = [
  {
    slug: "sequence_limit",
    title: "数列极限的 ε-N 定义",
    course: "高等数学",
    chapter: "第一章 · 极限",
    summary:
      "自变量的 N 像一道门：ε 每缩小一次，门就被迫往右挪一次；一旦越过 N，后面所有项永不出界。",
    duration: 631.77,
    video: "../media/videos/sequence_limit/2160p60/SequenceLimit.mp4",
    videoBg: "../media/with_bgm/SequenceLimit_bgm.mp4",
    tags: ["极限", "ε-N", "收敛"],
    chapters: [
      { name: "片头",            start: 0.0,    end: 6.4 },
      { name: "直觉",            start: 6.4,    end: 31.07 },
      { name: "青蛙游戏",        start: 31.07,  end: 60.8 },
      { name: "坐标系",          start: 60.8,   end: 71.2 },
      { name: "逐项展开",        start: 71.2,   end: 91.8 },
      { name: "ε 带",            start: 91.8,   end: 109.73 },
      { name: "门 N",            start: 109.73, end: 132.0 },
      { name: "ε 缩小 · 核心",   start: 132.0,  end: 273.67 },
      { name: "通式",            start: 273.67, end: 308.8 },
      { name: "振荡数列",        start: 308.8,  end: 398.53 },
      { name: "反例",            start: 398.53, end: 466.47 },
      { name: "N 不唯一",        start: 466.47, end: 542.8 },
      { name: "三个误解",        start: 542.8,  end: 596.6 },
      { name: "定义收束",        start: 596.6,  end: 643.67 },
    ],
  },
  {
    slug: "function_limit",
    title: "函数的极限 · ε-δ 定义",
    course: "高等数学",
    chapter: "第一章 · 极限",
    summary:
      "数列只有一道门，函数却要两边都守住：ε 收窄一档，δ 就被逼窄一层。",
    duration: 384.9,
    video: "../media/videos/function_limit/2160p60/FunctionLimit.mp4",
    videoBg: "../media/with_bgm/FunctionLimit_2160p60_bgm.mp4",
    tags: ["极限", "ε-δ", "左右极限"],
    chapters: [
      { name: "片头",          start: 0.0,   end: 7.27 },
      { name: "从门到带",      start: 7.27,  end: 38.4 },
      { name: "ε 带",          start: 38.4,  end: 74.6 },
      { name: "δ 带",          start: 74.6,  end: 99.4 },
      { name: "越界标红",      start: 99.4,  end: 126.33 },
      { name: "δ 被逼窄",      start: 126.33, end: 184.53 },
      { name: "去心邻域",      start: 184.53, end: 224.87 },
      { name: "左右极限",      start: 224.87, end: 258.47 },
      { name: "δ 的求法",      start: 258.47, end: 326.07 },
      { name: "定义收束",      start: 326.07, end: 388.8 },
    ],
  },
];
