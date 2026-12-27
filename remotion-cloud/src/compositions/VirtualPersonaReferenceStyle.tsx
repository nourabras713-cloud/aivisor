import React from "react";
import {AbsoluteFill, Audio, Sequence, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig} from "remotion";

const D=26.2, FPS=30, PART=157;
const beats=[
 {k:"THE MOMENT",title:"Have you ever explained your feelings…",sub:"and somehow ended up apologizing?",bg:"#ff3b30",hot:"#ffe600",scene:"room"},
 {k:"YOU TRY AGAIN",title:"You choose every word carefully.",sub:"You explain what hurt you. Again.",bg:"#00c7b7",hot:"#ffef00",scene:"phone"},
 {k:"THEY MISS THE POINT",title:"They judge your reaction…",sub:"instead of what caused the pain.",bg:"#6a35ff",hot:"#ff4e9b",scene:"noise"},
 {k:"REMEMBER THIS",title:"Your feelings are not a courtroom case.",sub:"You do not have to prove they are real.",bg:"#ff8a00",hot:"#17213b",scene:"court"},
 {k:"CHOOSE YOUR PEACE",title:"Say what you need. Set your boundary.",sub:"Stop shrinking yourself to be understood.",bg:"#00a3ff",hot:"#fff000",scene:"sun"}
];

const Character:React.FC<{f:number;pose:number}> = ({f,pose})=>{
 const bob=Math.sin(f/8)*9;
 const lean=pose===1?-7:pose===3?7:0;
 const armL=(pose===0?-36:pose===2?-64:pose===4?-22:28)+Math.sin(f/5)*14;
 const armR=(pose===0?36:pose===2?55:pose===4?30:-24)+Math.sin(f/5+1.4)*14;
 return <div style={{position:"absolute",left:"50%",bottom:pose===3?75:48,width:430,height:590,transform:`translateX(-50%) translateY(${bob}px) rotate(${lean}deg)`,filter:"drop-shadow(0 24px 18px #10152255)"}}>
 <svg viewBox="0 0 430 590" width="100%" height="100%">
  <defs>
   <linearGradient id="skin" x1="0" x2="1" y1="0" y2="1"><stop stopColor="#fff9e9"/><stop offset="1" stopColor="#e9d9c7"/></linearGradient>
   <linearGradient id="shirt" x1="0" x2="1" y1="0" y2="1"><stop stopColor="#ffb52e"/><stop offset="1" stopColor="#ff6a00"/></linearGradient>
   <linearGradient id="cap" x1="0" x2="0" y1="0" y2="1"><stop stopColor="#1d2745"/><stop offset="1" stopColor="#070d1c"/></linearGradient>
  </defs>
  <ellipse cx="215" cy="558" rx="112" ry="17" fill="#071326" opacity=".22"/>
  <g stroke="#111827" strokeWidth="15" strokeLinecap="round" fill="none">
   <path d="M174 438 Q163 496 153 540" transform={`rotate(\u0024{Math.sin(f/6)*7} 174 438)`}/><path d="M256 438 Q267 496 279 540" transform={`rotate(\u0024{Math.sin(f/6+2)*7} 256 438)`}/>
   <path d="M150 540 q-25 7 -32 24"/><path d="M280 540 q25 7 32 24"/>
   <path d="M120 288 Q73 318 56 377" transform={`rotate(${armL} 120 288)`}/>
   <path d="M310 288 Q357 318 374 377" transform={`rotate(${armR} 310 288)`}/>
  </g>
  <g fill="url(#skin)" stroke="#111827" strokeWidth="9">
   <circle cx="54" cy="382" r="21"/><circle cx="376" cy="382" r="21"/>
   <ellipse cx="215" cy="300" rx="137" ry="153"/>
  </g>
  <path d="M80 255 Q72 126 211 123 Q345 120 351 258 Q322 205 284 201 Q216 171 145 204 Q110 218 80 255Z" fill="url(#cap)" stroke="#101827" strokeWidth="10"/>
  <path d="M103 199 Q216 155 330 205" fill="none" stroke="#46516c" strokeWidth="8" opacity=".8"/>
  <g fill="none" stroke="#101827" strokeWidth="11">
   <circle cx="163" cy="300" r="43"/><circle cx="267" cy="300" r="43"/><path d="M206 300 Q215 288 224 300"/>
  </g>
  <g fill="#fff"><circle cx="164" cy="300" r="29"/><circle cx="266" cy="300" r="29"/></g>
  <g fill="#101827"><circle cx="170" cy="303" r="10"/><circle cx="260" cy="303" r="10"/></g>
  <g fill="#fff"><circle cx="174" cy="296" r="4"/><circle cx="264" cy="296" r="4"/></g>
  <ellipse cx="215" cy="362" rx="17" ry="25" fill="#37131c" stroke="#101827" strokeWidth="7"/>
  <ellipse cx="133" cy="350" rx="22" ry="11" fill="#ff9a9a" opacity=".42"/><ellipse cx="298" cy="350" rx="22" ry="11" fill="#ff9a9a" opacity=".42"/>
  <path d="M92 257 Q76 239 83 218 Q105 228 106 250Z" fill="#3cc9ff" stroke="#fff" strokeWidth="3"/>
  <path d="M325 255 Q308 237 316 216 Q338 227 339 248Z" fill="#3cc9ff" stroke="#fff" strokeWidth="3"/>
  <path d="M115 425 Q215 397 315 425 L330 527 Q215 568 100 527Z" fill="url(#shirt)" stroke="#111827" strokeWidth="11"/>
  <path d="M184 419 L215 454 L246 419" fill="#ffe6bb" stroke="#111827" strokeWidth="7"/>
  <rect x="270" y="464" width="40" height="48" rx="6" fill="#f4f4e9" stroke="#111827" strokeWidth="5"/>
  <rect x="278" y="472" width="24" height="7" fill="#18b7a8"/><rect x="278" y="485" width="24" height="5" fill="#b4c0c9"/>
  <path d="M120 548 Q95 548 94 565 Q110 581 155 570" fill="#111827"/><path d="M278 570 Q322 581 337 565 Q336 548 310 548" fill="#111827"/>
 </svg></div>
};

const Prop:React.FC<{scene:string;f:number;hot:string}> = ({scene,f,hot})=>{
 const pulse=1+Math.sin(f/7)*.05, drift=Math.sin(f/11)*18;
 if(scene==="room") return <div style={{position:"absolute",right:"4%",top:"22%",transform:`rotate(7deg) scale(${pulse}) translateY(${drift}px)`,background:"#fff",border:"9px solid #111827",borderRadius:34,padding:"28px 24px",fontSize:35,fontWeight:1000,color:"#111827",boxShadow:"0 18px 0 #11182755"}}>“You're too<br/>sensitive.”</div>;
 if(scene==="phone") return <div style={{position:"absolute",right:"5%",top:"17%",width:270,height:430,border:"13px solid #111827",borderRadius:45,background:"#f9fbff",boxSizing:"border-box",padding:20,transform:`rotate(8deg) translateY(${drift}px)`,boxShadow:"0 20px 0 #11182744"}}><div style={{height:14,width:75,background:"#111827",borderRadius:20,margin:"0 auto 26px"}}/><div style={{background:"#d9f7ff",padding:17,borderRadius:18,fontSize:22,fontWeight:900,color:"#17213b",marginBottom:17}}>I just wanted you to understand…</div><div style={{background:"#ffdce8",padding:17,borderRadius:18,fontSize:22,fontWeight:900,color:"#17213b"}}>You're making a big deal.</div></div>;
 if(scene==="noise") return <div style={{position:"absolute",right:"4%",top:"23%",fontSize:160,fontWeight:1000,color:hot,textShadow:"9px 10px 0 #111827",transform:`rotate(-9deg) scale(${pulse})`}}>?!</div>;
 if(scene==="court") return <div style={{position:"absolute",right:"4%",top:"19%",background:"#fff5cf",border:"9px solid #111827",borderRadius:20,padding:22,transform:`rotate(-5deg) translateY(${drift}px)`,boxShadow:"0 18px 0 #11182755"}}><div style={{fontSize:28,fontWeight:1000,color:"#111827"}}>PROVE IT?</div><div style={{height:10,width:180,background:"#ff3b30",marginTop:20}}/><div style={{height:10,width:130,background:"#111827",marginTop:13}}/><div style={{height:10,width:155,background:"#111827",marginTop:13}}/></div>;
 return <div style={{position:"absolute",right:"3%",top:"17%",width:245,height:245,borderRadius:"50%",background:"radial-gradient(circle,#fffda8 0 32%,#ffe500 33% 57%,#ff8a00 58%)",border:"10px solid #111827",boxShadow:"0 0 90px #fff500",transform:`scale(${pulse}) translateY(${drift}px)`}}/>;
};

const Scene:React.FC<{index:number}> = ({index})=>{
 const f=useCurrentFrame(),{fps}=useVideoConfig(),s=beats[index];
 const intro=spring({frame:f,fps,config:{damping:15,stiffness:85}});
 const zoom=interpolate(f,[0,PART],[1.06,1.23]);
 const pan=interpolate(f,[0,PART],[index%2?24:-20,index%2?-25:28]);
 return <AbsoluteFill style={{background:s.bg,overflow:"hidden"}}>
  <div style={{position:"absolute",inset:-100,transform:`translateX(${pan}px) scale(${zoom})`}}>
   <div style={{position:"absolute",right:-130,top:-150,width:700,height:700,borderRadius:"50%",background:s.hot,opacity:.24}}/>
   <div style={{position:"absolute",left:-180,bottom:-160,width:620,height:620,borderRadius:"50%",background:"#fff",opacity:.15}}/>
   {Array.from({length:26},(_,i)=><div key={i} style={{position:"absolute",left:`${(i*43)%100}%`,top:`${(i*29)%100}%`,width:9+(i%5)*8,height:9+(i%5)*8,borderRadius:i%2?"50%":"2px",background:"#fff",opacity:.35,transform:`rotate(${f*1.2+i*22}deg)`}}/> )}
   {Array.from({length:7},(_,i)=><div key={"line"+i} style={{position:"absolute",left:`${i*17}%`,top:-40,width:5,height:"120%",background:"#fff",opacity:.08,transform:`rotate(18deg) translateX(${Math.sin(f/9+i)*20}px)`}}/> )}
  </div>
  <div style={{position:"absolute",inset:0,background:"linear-gradient(180deg,#08111b30,transparent 42%,#08111b65)"}}/>
  <div style={{position:"absolute",top:46,left:54,fontSize:24,fontWeight:1000,letterSpacing:4,color:"#fff",textShadow:"0 4px 10px #111827"}}>VIRTUAL PERSONA</div>
  <div style={{position:"absolute",top:100,left:55,right:55,fontSize:25,fontWeight:1000,letterSpacing:4,color:s.hot,textShadow:"0 4px 8px #111827"}}>{s.k}</div>
  <Prop scene={s.scene} f={f} hot={s.hot}/>
  <Character f={f} pose={index}/>
  <div style={{position:"absolute",left:48,right:48,bottom:62,padding:"27px 28px 25px",borderRadius:25,background:"#081426eF",border:"4px solid #fff",boxShadow:"0 14px 0 #07111e66",transform:`translateY(${interpolate(intro,[0,1],[75,0])}px) scale(${interpolate(f,[0,10],[.9,1],{extrapolateRight:"clamp"})})`,opacity:interpolate(f,[0,9],[0,1],{extrapolateRight:"clamp"})}}>
   <div style={{fontSize:43,lineHeight:1.05,fontWeight:1000,color:"#fff",textShadow:"0 4px 8px #0008"}}>{s.title}</div>
   <div style={{fontSize:29,lineHeight:1.15,fontWeight:900,color:s.hot,marginTop:14}}>{s.sub}</div>
  </div>
  <div style={{position:"absolute",top:22,right:40,width:160,height:11,background:"#fff8",borderRadius:20}}><div style={{width:`${(index+1)/5*100}%`,height:"100%",background:s.hot,borderRadius:20}}/></div>
 </AbsoluteFill>;
};

export const VirtualPersonaReferenceStyle:React.FC=()=>(
 <AbsoluteFill style={{background:"#07111e",fontFamily:"Arial, Helvetica, sans-serif"}}>
  <Audio src={staticFile("reference-voice.mp3")} volume={1}/>
  <Audio src={staticFile("reference-ambience.wav")} volume={0.12}/>
  {beats.map((_,i)=><Sequence key={i} from={i*PART} durationInFrames={PART}><Scene index={i}/></Sequence>)}
 </AbsoluteFill>
);
