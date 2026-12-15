(() => {
  const slug = new URLSearchParams(location.search).get("c") || CONCEPTS[0]?.slug;
  if (!["sequence_limit", "function_limit"].includes(slug)) return;
  const sequence = slug === "sequence_limit";
  const canvas = document.getElementById("experiment-plot");
  const slider = document.getElementById("parameter");
  const output = document.getElementById("parameter-value");
  const result = document.getElementById("experiment-result");
  document.getElementById("experiment-prompt").textContent = sequence
    ? "固定 ε = 0.2，移动门 N。哪些点的误差达标？门后是否全部达标？"
    : "固定 ε = 0.3，调节蓝带的半宽 δ。带内的曲线能留在绿带里吗？";
  document.getElementById("parameter-label").textContent = sequence ? "门的位置 N" : "邻域半宽 δ";
  slider.min = sequence ? 1 : .03;
  slider.max = sequence ? 20 : .55;
  slider.step = sequence ? 1 : .01;
  slider.value = sequence ? 10 : .34;
  document.getElementById("experiment").hidden = false;
  const ctx = canvas.getContext("2d");
  function draw() {
    const w = canvas.clientWidth, h = canvas.clientHeight;
    if (!w || !h) return;
    const ratio = Math.min(devicePixelRatio || 1, 2);
    canvas.width = Math.round(w * ratio); canvas.height = Math.round(h * ratio);
    ctx.scale(ratio, ratio);
    const value = Number(slider.value);
    const x = sequence ? n => 27 + (w - 52) * n / 25 : t => 27 + (w - 52) * (t - .4) / 1.2;
    const y = sequence ? a => h - 23 - (h - 42) * (a + .2) / 1.2 : a => h - 23 - (h - 42) * a / 2.6;
    function line(x1,y1,x2,y2,color,weight=1) {
      ctx.beginPath(); ctx.moveTo(x1,y1); ctx.lineTo(x2,y2); ctx.strokeStyle=color; ctx.lineWidth=weight; ctx.stroke();
    }
    function label(text,px,py,color) {ctx.fillStyle=color;ctx.font="13px monospace";ctx.fillText(text,px,py)}
    const upper = sequence ? 0.2 : 1.3;
    const lower = sequence ? -0.2 : 0.7;
    ctx.fillStyle="#bfec8b23";ctx.fillRect(0,y(upper),w,y(lower)-y(upper));
    line(0,y(upper),w,y(upper),"#92b579");line(0,y(lower),w,y(lower),"#92b579");
    line(0,y(0),w,y(0),"#676a71");
    if(sequence) {
      for(let n=1;n<=25;n++){
        const py=y(1/n),px=x(n);
        const color=1/n>=.2?"#ff8387":"#ffca8a";
        line(px,y(0),px,py,color);ctx.beginPath();ctx.arc(px,py,3,0,Math.PI*2);ctx.fillStyle=color;ctx.fill();
      }
      line(x(value),8,x(value),h-12,"#8ecafa",2);
      label("N = "+value,x(value)+5,15,"#9bd7ff");
      result.textContent=value>=5
        ?"门后全部达标。最靠近门的下一项是 1/"+(value+1)+"，它已经小于 0.2。"
        :"门后仍有不合格项。例如第 "+(value+1)+" 项的值是 1/"+(value+1)+"，大于或等于 0.2。";
    } else {
      ctx.fillStyle="#6fbcff27";ctx.fillRect(x(1-value),0,x(1+value)-x(1-value),h-15);
      line(x(1-value),0,x(1-value),h-15,"#8ecafa");line(x(1+value),0,x(1+value),h-15,"#8ecafa");
      for(let i=1;i<=420;i++){
        const a=.4+1.2*(i-1)/420,b=.4+1.2*i/420,m=(a+b)/2;
        const bad=Math.abs(m-1)<value && Math.abs(m*m-1)>=.3;
        line(x(a),y(a*a),x(b),y(b*b),bad?"#ff8387":"#ffca8a",2.7);
      }
      ctx.beginPath();ctx.arc(x(1),y(1),4,0,Math.PI*2);ctx.fillStyle="#16171e";ctx.fill();ctx.strokeStyle="#ffca8a";ctx.stroke();
      label("x₀ = 1",x(1)-18,h-4,"#b7c8d7");
      const sup=2*value+value*value;
      result.textContent=(sup<=.3?"带内全部达标。":"带内有曲线越界。")+"误差的上确界为 "+Number(sup.toFixed(4))+"，允许误差为 0.3。";
    }
    output.value=sequence?String(value):value.toFixed(2);
  }
  slider.addEventListener("input",draw);
  new ResizeObserver(draw).observe(canvas);
})();
