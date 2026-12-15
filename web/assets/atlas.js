const fmtTime = seconds => {
  const whole = Math.max(0, Math.floor(seconds || 0));
  return Math.floor(whole / 60) + ":" + String(whole % 60).padStart(2, "0");
};

function drawCover(canvas, slug) {
  const sequence = slug === "sequence_limit";
  const w=canvas.clientWidth, h=canvas.clientHeight, d=Math.min(devicePixelRatio||1,2);
  if(!w||!h)return;
  canvas.width=w*d; canvas.height=h*d;
  const g=canvas.getContext("2d");g.scale(d,d);
  g.fillStyle=sequence?"#242c22":slug==="vector_basis"?"#182733":"#292638";g.fillRect(0,0,w,h);
  function line(x,y,x2,y2,color,l=1){g.strokeStyle=color;g.lineWidth=l;g.beginPath();g.moveTo(x,y);g.lineTo(x2,y2);g.stroke()}
  for(let i=0;i<w;i+=18)line(i,0,i,h,"#ffffff0e");
  for(let i=0;i<h;i+=18)line(0,i,w,i,"#ffffff0e");
  if(slug==="vector_basis"){
    const x=w*.18,y=h*.75,unit=Math.min(w*.22,h*.34);
    line(0,y,w,y,"#c2bfd06b");line(x,0,x,h,"#c2bfd06b");
    function arrow(ax,ay,bx,by,color){
      const a=Math.atan2(by-ay,bx-ax);
      line(ax,ay,bx,by,color,2.3);
      for(const side of [-1,1])line(bx,by,bx-8*Math.cos(a+side*.45),by-8*Math.sin(a+side*.45),color,2.3);
    }
    arrow(x,y,x+2*unit,y,"#58c4dd");
    arrow(x+2*unit,y,x+3*unit,y-unit,"#9dd17d");
    arrow(x,y,x+3*unit,y-unit,"#ffad50");
  }else if(sequence){
    const base=h*.7;
    g.fillStyle="#c8ef8030";g.fillRect(0,base-h*.095,w,h*.19);
    line(0,base,w,base,"#d9e6c47a");
    for(let n=1;n<=19;n++){
      const x=w*(.04+.05*n),y=base-h*.60/n**.74;
      line(x,base,x,y,"#d2ed9865");g.fillStyle="#d9f8a2";g.beginPath();g.arc(x,y,2.3,0,Math.PI*2);g.fill()
    }
  }else{
    const px=x=>w*(.1+.4*x),py=y=>h*(.88-.23*y);
    if (slug === "derivative_definition") {
      line(px(.45),py(-.1),px(1.85),py(2.7),"#b5e997",2);
    } else {
      g.fillStyle="#bcabf32d";g.fillRect(0,py(1.35),w,py(.65)-py(1.35));
    }
    line(px(1),0,px(1),h,"#b6b4dd5c");line(0,py(0),w,py(0),"#c2bfd04d");
    g.beginPath();for(let i=0;i<=120;i++){const x=i/58;i?g.lineTo(px(x),py(x*x)):g.moveTo(px(x),py(x*x))}
    g.strokeStyle="#c8b9ff";g.lineWidth=2.4;g.stroke();g.beginPath();g.arc(px(1),py(1),3.5,0,Math.PI*2);g.fillStyle="#e3dcff";g.fill()
  }
}
const grid=document.getElementById("grid");
if(grid){
  for(const concept of CONCEPTS){
    const card=document.createElement("a");card.className="card";
    card.href="watch.html?c="+encodeURIComponent(concept.slug);
    card.innerHTML='<div class="cover"><canvas aria-hidden="true"></canvas></div><div class="card-copy"><span class="meta"></span><h3></h3><span class="time"></span></div>';
    card.querySelector(".meta").textContent=concept.course+" / "+concept.tags[0];
    card.querySelector("h3").textContent=concept.title;
    card.querySelector(".time").textContent=fmtTime(concept.duration)+" · "+concept.chapters.length+" 章";
    grid.append(card);
    const cover=card.querySelector("canvas");
    new ResizeObserver(()=>drawCover(cover,concept.slug)).observe(cover);
  }
  const count=document.getElementById("collection-count");if(count)count.textContent=CONCEPTS.length+" 部动画";
}
SiteContent.load(err=>{
  if(err)return;
  SiteContent.apply();
  const github=document.getElementById("github-link");
  if(github && SiteContent.get("github_link"))github.href=SiteContent.get("github_link");
});
