(async () => {
  const slug=new URLSearchParams(location.search).get("c");
  const concept=slug?CONCEPTS.find(item=>item.slug===slug):CONCEPTS[0];
  const title=document.getElementById("title"), viewer=document.getElementById("viewer");
  if(!concept){title.textContent="没有找到这个概念";viewer.hidden=true;viewer.style.display="none";return}
  title.textContent=concept.title;document.title=concept.title+" · 数学概念可视化";
  document.getElementById("summary").textContent=concept.summary;
  document.getElementById("course").textContent=concept.course+" / "+concept.chapter;
  const video=document.getElementById("video"), bgm=document.getElementById("bgm");
  const voice=document.getElementById("voice");
  // 仓库分发静音和纯音乐版。仅在本机检测到两份配音成片时启用配音。
  async function hasLocalNarration(){
    if(!concept.videoVoice || !concept.videoVoiceBg ||
       !["127.0.0.1","localhost","[::1]"].includes(location.hostname))return false;
    try{
      const responses=await Promise.all([concept.videoVoice,concept.videoVoiceBg].map(url=>
        fetch(url,{method:"HEAD",cache:"no-store",signal:AbortSignal.timeout(2000)})));
      return responses.every(r=>r.ok && r.headers.get("Content-Type")?.startsWith("video/"));
    }catch{return false}
  }
  let narrated=await hasLocalNarration();
  voice.hidden=!narrated;
  const track=document.getElementById("track"), list=document.getElementById("chapter-list");
  const message=document.getElementById("media-message");
  const buttons=[],segments=[],playhead=document.createElement("span");
  playhead.className="playhead";
  let active=-1, bg=false, pending=null;
  function duration(){return Number.isFinite(video.duration)&&video.duration>0?video.duration:concept.duration}
  function seek(time){
    if(video.readyState===0){pending={at:time,play:true};return}
    video.currentTime=Math.min(time,duration());video.play().catch(()=>{});
  }
  function selectSource(withMusic){
    pending=pending||{at:video.currentTime||0,play:!video.paused,rate:video.playbackRate};
    bg=withMusic;bgm.setAttribute("aria-pressed",String(bg));bgm.textContent=bg?"关闭背景音乐":"开启背景音乐";
    voice.setAttribute("aria-pressed",String(narrated));
    voice.textContent=narrated?"关闭配音":"开启配音";
    video.src=narrated?(bg?concept.videoVoiceBg:concept.videoVoice):(bg?concept.videoBg:concept.video);
  }
  concept.chapters.forEach((ch,i)=>{
    const btn=document.createElement("button");btn.type="button";btn.textContent=ch.name;
    const stamp=document.createElement("span");stamp.className="chapter-time";stamp.textContent=fmtTime(ch.start);
    btn.append(stamp);btn.onclick=()=>seek(ch.start);list.append(btn);buttons.push(btn);
    const seg=document.createElement("button");seg.type="button";seg.title=ch.name+" · "+stamp.textContent;seg.setAttribute("aria-label",seg.title);
    seg.onclick=btn.onclick;track.append(seg);segments.push(seg);
  });
  track.append(playhead);
  function widths(){
    const total=duration();
    concept.chapters.forEach((ch,i)=>{
      const end=i+1<segments.length?Math.min(concept.chapters[i+1].start,total):total;
      segments[i].style.width=(100*Math.max(0,end-ch.start)/total)+"%";
    })
  }
  function sync(){
    const time=video.currentTime||0;
    playhead.style.left=Math.min(time/duration()*100,100)+"%";
    const index=concept.chapters.reduce((prev,ch,i)=>ch.start<=time?i:prev,0);
    if(active!==index){
      if(active>=0){buttons[active].classList.remove("active");buttons[active].removeAttribute("aria-current");segments[active].classList.remove("active")}
      buttons[index].classList.add("active");buttons[index].setAttribute("aria-current","true");segments[index].classList.add("active");active=index;
    }
    document.getElementById("now").textContent=fmtTime(time)+" / "+fmtTime(duration())+" · "+concept.chapters[index].name;
  }
  video.addEventListener("loadedmetadata",()=>{
    if(pending){const {at,play,rate}=pending;pending=null;video.playbackRate=rate||1;video.currentTime=Math.min(at,duration());if(play)video.play().catch(()=>{})}
    widths();sync();
  });
  video.addEventListener("error",()=>{
    if(bg){message.textContent="音乐版加载失败，已关闭背景音乐。";selectSource(false)}
    else if(narrated){message.textContent="配音版加载失败，已切回静音版。";narrated=false;selectSource(false)}
    else message.textContent="视频加载失败，请检查成片是否已下载。";
  });
  for(const event of ["timeupdate","seeked","ended"])video.addEventListener(event,sync);
  bgm.onclick=()=>{message.textContent="";selectSource(!bg)};
  voice.onclick=()=>{message.textContent="";narrated=!narrated;selectSource(bg)};
  selectSource(false);widths();sync();
})();
