/* The centreline winds twice around the torus and q times through its hole.
   A circular cross-section makes the over- and under-crossings visible. */
(() => {
  const canvas = document.getElementById("knot");
  const ctx = canvas.getContext("2d");
  const winding = document.getElementById("winding");
  const motion = document.getElementById("motion");
  const reduced = matchMedia("(prefers-reduced-motion: reduce)");
  const tau = 2 * Math.PI, rings = 150, sides = 20;
  let yaw = -.32, pitch = .76, running = !reduced.matches, visible = true;
  let width, height, mesh, drag = null, raf = 0, last = 0;
  const cross = (a,b) => [a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0]];
  const unit = v => v.map(x => x / Math.hypot(...v));
  function build(q) {
    const points = [];
    for (let i=0;i<rings;i++) {
      const t=tau*i/rings, a=2*t, b=q*t;
      const r=1.55+.7*Math.cos(b), dr=-.7*q*Math.sin(b);
      const center=[r*Math.cos(a),r*Math.sin(a),.7*Math.sin(b)];
      const tangent=unit([dr*Math.cos(a)-2*r*Math.sin(a),dr*Math.sin(a)+2*r*Math.cos(a),.7*q*Math.cos(b)]);
      const u=unit(cross(tangent,[0,0,1])), v=cross(tangent,u);
      for(let j=0;j<sides;j++) {
        const phi=tau*j/sides;
        const normal=u.map((n,k)=>n*Math.cos(phi)+v[k]*Math.sin(phi));
        points.push({xyz:center.map((n,k)=>n+.185*normal[k]),normal});
      }
    }
    return points;
  }
  function paint() {
    if (!width || !height) return;
    ctx.clearRect(0,0,width,height);
    const cy=Math.cos(yaw),sy=Math.sin(yaw),cx=Math.cos(pitch),sx=Math.sin(pitch);
    function rotate([x,y,z]) {
      const a=cy*x-sy*y,b=sy*x+cy*y;
      return [a,cx*b-sx*z,sx*b+cx*z];
    }
    const points=mesh.map(p=>{
      const [x,y,z]=rotate(p.xyz), n=rotate(p.normal);
      const s=10/(10-z);
      return [x*s,-y*s,z,n[0]*-.36+n[1]*.49+n[2]*.78];
    });
    let left=Infinity,right=-Infinity,top=Infinity,bottom=-Infinity;
    for(const [x,y] of points){left=Math.min(left,x);right=Math.max(right,x);top=Math.min(top,y);bottom=Math.max(bottom,y)}
    const scale=Math.min(width*.85/(right-left),height*.93/(bottom-top));
    for(const p of points){
      p[0]=width*.5+(p[0]-(left+right)/2)*scale;
      p[1]=height*.5+(p[1]-(top+bottom)/2)*scale;
    }
    const faces=[];
    for(let i=0;i<rings;i++)for(let j=0;j<sides;j++){
      const a=i*sides+j,b=((i+1)%rings)*sides+j,c=((i+1)%rings)*sides+(j+1)%sides,d=i*sides+(j+1)%sides;
      faces.push({a,b,c,d,z:points[a][2]+points[c][2],j,i});
    }
    faces.sort((a,b)=>a.z-b.z);
    ctx.lineJoin="round"; ctx.lineWidth=.56;
    for(const f of faces){
      const p=points[f.a],b=points[f.b],c=points[f.c],d=points[f.d];
      const light=Math.max(0,(p[3]+c[3])*.5);
      const lum=25+light*48+(f.z+4)*1.9;
      const hue=248+15*Math.sin(tau*f.i/rings);
      ctx.fillStyle="hsl("+hue+" 68% "+lum+"%)";
      ctx.strokeStyle="hsla("+hue+" 67% "+Math.min(93,lum+15)+"% / .82)";
      ctx.beginPath();ctx.moveTo(p[0],p[1]);ctx.lineTo(b[0],b[1]);ctx.lineTo(c[0],c[1]);ctx.lineTo(d[0],d[1]);ctx.closePath();ctx.fill();ctx.stroke();
    }
  }
  function size() {
    const box=canvas.getBoundingClientRect(),d=Math.min(devicePixelRatio||1,2);
    width=box.width;height=box.height;canvas.width=Math.round(width*d);canvas.height=Math.round(height*d);
    ctx.setTransform(d,0,0,d,0,0);paint();
  }
  function frame(t){
    raf=0;if(!running||!visible||document.hidden||drag)return;
    if(!last||t-last>=48){yaw+=Math.min(t-(last||t),100)*.00013;last=t;paint()}
    raf=requestAnimationFrame(frame);
  }
  function refresh(){
    cancelAnimationFrame(raf);last=0;
    motion.textContent=running?"暂停旋转":"开始旋转";motion.setAttribute("aria-label",motion.textContent);
    if(running&&visible&&!document.hidden&&!drag)raf=requestAnimationFrame(frame);
  }
  function shape(){
    mesh=build(Number(winding.value));document.getElementById("knot-notation").textContent="(2, "+winding.value+")";paint();
  }
  motion.onclick=()=>{running=!running;refresh()}; winding.onchange=shape;
  canvas.onpointerdown=e=>{drag=[e.clientX,e.clientY];canvas.setPointerCapture(e.pointerId);refresh()};
  canvas.onpointermove=e=>{if(!drag)return;yaw+=(e.clientX-drag[0])*.009;pitch=Math.max(-1.5,Math.min(1.5,pitch+(drag[1]-e.clientY)*.008));drag=[e.clientX,e.clientY];paint()};
  canvas.onlostpointercapture=()=>{drag=null;refresh()};
  canvas.onkeydown=e=>{const angles={ArrowLeft:[-.13,0],ArrowRight:[.13,0],ArrowUp:[0,.13],ArrowDown:[0,-.13]};if(angles[e.key]){e.preventDefault();yaw+=angles[e.key][0];pitch+=angles[e.key][1];paint()}};
  reduced.addEventListener("change",()=>{running=!reduced.matches;refresh()});
  document.addEventListener("visibilitychange",refresh);
  shape();new ResizeObserver(size).observe(canvas);
  new IntersectionObserver(entries=>{visible=entries[0].isIntersecting;refresh()}).observe(canvas);
})();
