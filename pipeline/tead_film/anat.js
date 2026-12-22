/* anat.js — deterministic anatomical descent for act A0.
 *
 * HONESTY NOTE, deliberately duplicated on screen:
 * nothing in this file is structural data. It is a hand-drawn illustration of
 * SCALE only, used to get the viewer from the patient to the protein. Every
 * later act is driven by deposited crystallographic coordinates. The canvas is
 * cleared and hidden the moment the molecular scene takes over.
 *
 * Pure function of u (0..1 within A0): no RAF, no wall clock, no randomness
 * that is not seeded -> frame capture is reproducible.
 */
(function(){
const W=1920,H=1080;
const cv=document.createElement("canvas");
cv.id="anat"; cv.width=W; cv.height=H;
cv.style.cssText="position:absolute;inset:0;width:100%;height:100%;display:none";
document.body.insertBefore(cv,document.getElementById("vig"));
const g=cv.getContext("2d");

// ---- deterministic PRNG (so organelles/chromatin are identical every run) ---
function rng(seed){let s=seed>>>0;return()=>{s=(s*1664525+1013904223)>>>0;return s/4294967296;};}

const ease=u=>u<.5?2*u*u:1-Math.pow(-2*u+2,2)/2;
const cl=u=>Math.max(0,Math.min(1,u));
// fade in over `fi` at the start of [a,b], out over `fo` at the end
function win(u,a,b,fi,fo){
  if(u<a||u>b) return 0;
  return Math.min(cl((u-a)/fi), cl((b-u)/fo));
}

function smooth(pts,close){
  g.beginPath(); g.moveTo(pts[0][0],pts[0][1]);
  for(let i=1;i<pts.length-1;i++){
    const mx=(pts[i][0]+pts[i+1][0])/2, my=(pts[i][1]+pts[i+1][1])/2;
    g.quadraticCurveTo(pts[i][0],pts[i][1],mx,my);
  }
  const n=pts.length-1;
  g.quadraticCurveTo(pts[n][0],pts[n][1],pts[n][0],pts[n][1]);
  if(close) g.closePath();
}

/* ---------------- beat 1 : the patient ---------------------------------- */
// right-hand half outline, head -> hand -> foot -> crotch (mirrored for left)
const HALF=[
 [0,20],[30,27],[47,63],[44,105],[30,133],[26,159],
 [63,173],[97,191],[109,221],
 [119,269],[127,331],[133,397],[139,471],[143,531],[141,557],
 [121,557],[117,521],[111,461],[103,387],[95,319],[85,273],[71,263],
 [61,301],[53,365],[51,429],[57,491],[61,541],
 [63,621],[59,707],[53,783],[49,857],[45,929],[45,957],
 [45,977],[23,981],[11,975],[9,953],
 [11,881],[13,801],[11,721],[7,661],[0,649]
];
function body(alpha,zoom){
  g.save(); g.globalAlpha=alpha;
  g.translate(W/2,H/2); g.scale(zoom,zoom); g.translate(0,-500);
  const pts=HALF.map(p=>[p[0],p[1]]).concat(HALF.slice().reverse().map(p=>[-p[0],p[1]]));
  const grd=g.createLinearGradient(0,0,0,1000);
  grd.addColorStop(0,"#1b2c4d"); grd.addColorStop(.45,"#16233d"); grd.addColorStop(1,"#101a2e");
  smooth(pts,true); g.fillStyle=grd; g.fill();
  g.strokeStyle="rgba(142,170,214,.55)"; g.lineWidth=2.6; g.stroke();

  // pleura / lung field, the site of the disease
  g.save();
  g.beginPath();
  g.ellipse(-30,300,38,78,-.07,0,7); g.ellipse(32,300,38,78,.07,0,7);
  g.fillStyle="rgba(110,168,255,.18)"; g.fill();
  g.strokeStyle="#6ea8ff"; g.lineWidth=3.2; g.stroke();
  // pleural lining: the outer envelope is what mesothelioma arises from
  g.beginPath(); g.ellipse(0,300,86,98,0,0,7);
  g.strokeStyle="rgba(255,122,69,.95)"; g.lineWidth=5; g.stroke();
  g.restore();

  // callout
  g.strokeStyle="rgba(255,122,69,.8)"; g.lineWidth=2.4;
  g.beginPath(); g.moveTo(-88,268); g.lineTo(-250,214); g.lineTo(-330,214); g.stroke();
  g.textAlign="right";
  g.fillStyle="#ffcf9a"; g.font="600 34px DejaVu Sans, Arial";
  g.fillText("pleura", -344, 206);
  g.fillStyle="#9fb0c8"; g.font="26px DejaVu Sans, Arial";
  g.fillText("lining of the lung", -344, 244);
  g.textAlign="left";
  g.restore();
}

/* ---------------- beat 2 : the pleural lining ---------------------------- */
function lining(alpha,zoom){
  const r=rng(7);
  g.save(); g.globalAlpha=alpha;
  g.translate(W/2,H/2); g.scale(zoom,zoom);
  // two sheets of flattened mesothelial cells, interrupted by the tumour
  for(let row=0;row<2;row++){
    const y=-300+row*260;
    for(let i=-6;i<=6;i++){
      const x=i*162+(row?80:0);
      if(row===1 && Math.abs(x-390)<270) continue;     // sheet broken by the nodule
      const w=148+r()*20, h=64+r()*12;
      g.beginPath(); g.ellipse(x,y,w/2,h/2,0,0,7);
      g.fillStyle=`rgba(32,52,88,${.80+r()*.12})`; g.fill();
      g.strokeStyle="rgba(142,170,214,.55)"; g.lineWidth=2.6; g.stroke();
      g.beginPath(); g.ellipse(x,y,17,13,0,0,7);
      g.fillStyle="rgba(110,168,255,.6)"; g.fill();
    }
  }
  // disordered tumour nodule breaking through the sheet
  g.save(); g.translate(390,-40);
  for(let i=0;i<34;i++){
    const a=r()*6.283, d=r()*150;
    const x=Math.cos(a)*d, y=Math.sin(a)*d*.66, rad=30+r()*20;
    g.beginPath(); g.ellipse(x,y,rad,rad*(.8+r()*.32),a,0,7);
    g.fillStyle=`rgba(104,38,32,${.76+r()*.2})`; g.fill();
    g.strokeStyle="rgba(255,122,69,.66)"; g.lineWidth=2.4; g.stroke();
    g.beginPath(); g.ellipse(x,y,rad*.4,rad*.36,0,0,7);
    g.fillStyle="rgba(255,122,69,.55)"; g.fill();
  }
  g.restore();
  g.strokeStyle="rgba(255,122,69,.8)"; g.lineWidth=2.4;
  g.beginPath(); g.moveTo(430,110); g.lineTo(520,190); g.lineTo(600,190); g.stroke();
  g.fillStyle="#ffcf9a"; g.font="600 34px DejaVu Sans, Arial";
  g.fillText("mesothelioma", 616, 182);
  g.fillStyle="#9fb0c8"; g.font="25px DejaVu Sans, Arial";
  g.fillText("architecture lost", 616, 220);
  g.restore();
}

/* ---------------- beat 3 : one cell ------------------------------------- */
function cell(alpha,zoom){
  const r=rng(19);
  g.save(); g.globalAlpha=alpha;
  g.translate(W/2,H/2); g.scale(zoom,zoom);
  const pts=[];
  for(let i=0;i<30;i++){
    const a=i/30*6.283, rad=330+Math.sin(a*3)*26+Math.cos(a*5)*17;
    pts.push([Math.cos(a)*rad,Math.sin(a)*rad*.86]);
  }
  pts.push(pts[0]);
  const grd=g.createRadialGradient(0,0,40,0,0,360);
  grd.addColorStop(0,"#16233d"); grd.addColorStop(1,"#0d1626");
  smooth(pts,true); g.fillStyle=grd; g.fill();
  g.strokeStyle="rgba(142,170,214,.68)"; g.lineWidth=4; g.stroke();
  // organelles
  for(let i=0;i<34;i++){
    const a=r()*6.283, d=90+r()*215;
    const x=Math.cos(a)*d, y=Math.sin(a)*d*.86;
    g.beginPath(); g.ellipse(x,y,9+r()*16,5+r()*8,r()*3.14,0,7);
    g.fillStyle="rgba(110,168,255,.22)"; g.fill();
  }
  // nucleus
  g.beginPath(); g.ellipse(-24,8,132,122,0,0,7);
  const ng=g.createRadialGradient(-24,8,10,-24,8,132);
  ng.addColorStop(0,"#2e4f8a"); ng.addColorStop(1,"#1d3157");
  g.fillStyle=ng; g.fill();
  g.strokeStyle="#6ea8ff"; g.lineWidth=4.5; g.stroke();
  g.fillStyle="#a9c8ff"; g.font="600 30px DejaVu Sans, Arial";
  g.fillText("nucleus", -70, 14);
  g.fillStyle="#9fb0c8"; g.font="25px DejaVu Sans, Arial";
  g.fillText("one mesothelial cell", 300, -300);
  g.fillText("TEAD works in here \u2014 not on the surface", 300, -262);
  g.restore();
}

/* ---------------- beat 4 : the nucleus ---------------------------------- */
function nucleus(alpha,zoom){
  const r=rng(43);
  g.save(); g.globalAlpha=alpha;
  g.translate(W/2,H/2); g.scale(zoom,zoom);
  g.beginPath(); g.arc(0,0,360,0,7);
  const ng=g.createRadialGradient(0,0,20,0,0,360);
  ng.addColorStop(0,"#24406f"); ng.addColorStop(1,"#131f36");
  g.fillStyle=ng; g.fill();
  // nuclear envelope, double membrane + pores
  g.strokeStyle="#6ea8ff"; g.lineWidth=5; g.stroke();
  g.beginPath(); g.arc(0,0,344,0,7); g.strokeStyle="rgba(110,168,255,.5)"; g.lineWidth=3; g.stroke();
  for(let i=0;i<22;i++){
    const a=i/22*6.283;
    g.beginPath(); g.arc(Math.cos(a)*352,Math.sin(a)*352,9,0,7);
    g.fillStyle="#05070c"; g.fill();
    g.strokeStyle="rgba(110,168,255,.8)"; g.lineWidth=2.4; g.stroke();
  }
  // chromatin
  g.lineCap="round";
  for(let s=0;s<16;s++){
    const pts=[]; let a=r()*6.283, d=40+r()*250;
    for(let i=0;i<13;i++){
      pts.push([Math.cos(a)*d,Math.sin(a)*d]);
      a+=(r()-.5)*1.5; d=Math.max(30,Math.min(320,d+(r()-.5)*120));
    }
    smooth(pts,false);
    g.strokeStyle=`rgba(143,182,242,${.14+r()*.2})`; g.lineWidth=5+r()*7; g.stroke();
  }
  // the YAP-TEAD complex, marked
  g.beginPath(); g.arc(70,-48,17,0,7);
  g.fillStyle="#38e8a0"; g.fill();
  g.shadowColor="#38e8a0"; g.shadowBlur=42; g.fill(); g.shadowBlur=0;
  g.strokeStyle="rgba(255,122,69,.85)"; g.lineWidth=2.4;
  g.beginPath(); g.moveTo(90,-56); g.lineTo(250,-128); g.lineTo(340,-128); g.stroke();
  g.fillStyle="#7dffc4"; g.font="600 32px DejaVu Sans, Arial";
  g.fillText("YAP\u2013TEAD on DNA", 354, -136);
  g.fillStyle="#9fb0c8"; g.font="25px DejaVu Sans, Arial";
  g.fillText("\u2248 3 nanometres across", 354, -98);
  g.restore();
}

/* ---------------- beat 5 : hand off to real coordinates ------------------ */
function handoff(alpha,zoom){
  const r=rng(101);
  g.save(); g.globalAlpha=alpha;
  g.translate(W/2,H/2);
  // chromatin streaking past as we dive in
  for(let s=0;s<40;s++){
    const a=r()*6.283, d0=120+r()*300, L=(260+r()*520)*zoom;
    g.beginPath();
    g.moveTo(Math.cos(a)*d0*zoom,Math.sin(a)*d0*zoom);
    g.lineTo(Math.cos(a)*(d0*zoom+L),Math.sin(a)*(d0*zoom+L));
    g.strokeStyle=`rgba(143,182,242,${.1+r()*.16})`; g.lineWidth=3+r()*6; g.stroke();
  }
  g.beginPath(); g.arc(0,0,22*zoom,0,7);
  g.fillStyle="#38e8a0"; g.shadowColor="#38e8a0"; g.shadowBlur=70*Math.min(zoom,4); g.fill();
  g.shadowBlur=0;
  g.restore();
}

/* chrome (scale ladder + honesty badge) is rendered in the HTML overlay,
   above the scrim, so it stays legible. draw() reports the current scale. */

/* ---------------- public entry ------------------------------------------ */
window.anat = {
  show(){ cv.style.display="block"; },
  hide(){ cv.style.display="none"; g.clearRect(0,0,W,H); },
  draw(u){
    g.clearRect(0,0,W,H);
    const b1=win(u,0.00,0.24,0.08,0.06),
          b2=win(u,0.20,0.44,0.05,0.06),
          b3=win(u,0.40,0.64,0.05,0.06),
          b4=win(u,0.60,0.86,0.05,0.06),
          b5=win(u,0.82,1.00,0.05,0.14);
    if(b1>0) body(b1,      0.78+0.30*ease(cl((u-0.00)/0.24)));
    if(b2>0) lining(b2,    0.78+0.62*ease(cl((u-0.20)/0.24)));
    if(b3>0) cell(b3,      0.74+0.58*ease(cl((u-0.40)/0.24)));
    if(b4>0) nucleus(b4,   0.76+0.56*ease(cl((u-0.60)/0.26)));
    if(b5>0) handoff(b5,   0.60+5.2*ease(cl((u-0.82)/0.18)));
    // scale readout follows whichever beat dominates
    const beats=[[b1,"1.7 m",300],[b2,"\u2248 200 \u00b5m",250],[b3,"\u2248 20 \u00b5m",210],
                 [b4,"\u2248 5 \u00b5m",170],[b5,"\u2248 3 nm",120]];
    beats.sort((p,q)=>q[0]-p[0]);
    return {label:beats[0][1], bar:beats[0][2]};
  }
};
})();
