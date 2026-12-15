/* 时间与章名来自 tools/sync_chapters.py 读取的正式成片数据。 */
const CONCEPTS = [
  {
    slug: "sequence_limit",
    title: "数列极限的 ε–N 定义",
    course: "高等数学",
    chapter: "第一章 · 极限",
    summary: "给出误差 ε，怎样找到一道门，让它后面的每一项都达标？",
    video: "../media/videos/sequence_limit/2160p60/SequenceLimit.mp4",
    videoBg: "../media/with_bgm/SequenceLimit_MusicOnly_2160p60_bgm.mp4",
    tags: ["极限", "ε–N", "收敛"]
  },
  {
    slug: "function_limit",
    title: "函数极限的 ε–δ 定义",
    course: "高等数学",
    chapter: "第一章 · 极限",
    summary: "在 x² 的图像上收紧误差带，检验邻域里的每个函数值。",
    video: "../media/videos/function_limit/2160p60/FunctionLimit.mp4",
    videoBg: "../media/with_bgm/FunctionLimit_MusicOnly_2160p60_bgm.mp4",
    tags: ["极限", "ε–δ", "左右极限"]
  },
  {
    slug: "derivative_definition",
    title: "导数的定义",
    course: "高等数学",
    chapter: "第二章 · 导数与微分",
    summary: "沿抛物线从左右两侧逼近同一点，观察割线斜率的极限，再从位置与时间的关系求瞬时速度。",
    video: "../media/videos/derivative_definition/2160p60/DerivativeDefinition.mp4",
    videoBg: "../media/with_bgm/DerivativeDefinition_MusicOnly_2160p60_bgm.mp4",
    tags: ["导数", "割线与切线", "微分"]
  },
  {
    slug: "vector_basis",
    title: "向量、线性组合与基",
    course: "线性代数",
    chapter: "第 01 集 · 向量与空间",
    summary: "两支箭头能到达平面上的每一个点吗？从终点的轨迹理解张成空间，再看为什么换一组基，同一个向量的坐标就变了。",
    video: "../media/videos/vector_basis/2160p60/VectorBasis.mp4",
    videoBg: "../media/with_bgm/VectorBasis_2160p60_bgm.mp4",
    videoVoice: "../media/with_voice/VectorBasis_2160p60_voice.mp4",
    videoVoiceBg: "../media/with_voice/VectorBasis_2160p60_mix.mp4",
    tags: ["线性组合", "张成空间", "线性无关", "基与坐标"]
  }
].map(concept => {
  const { duration, chapters } = CHAPTER_DATA[concept.slug];
  return {
    ...concept, duration,
    chapters: chapters.map((chapter, i) => ({
      ...chapter, end: chapters[i + 1]?.start ?? duration
    }))
  };
});
