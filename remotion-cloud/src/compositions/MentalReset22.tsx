import React from "react";
import {AbsoluteFill, Audio, Sequence, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig} from "remotion";

const FPS=30;
const scenes=[
 {start:0,len:123,bg:"#f01832",accent:"#ffe600",tag:"MENTAL BATTERY",caption:"YOU'RE EXHAUSTED.",line:"Ever feel exhausted, even when you’ve done absolutely nothing?",kind:"battery"},
 {start:123,len:99,bg:"#171c68",accent:"#ff3ca6",tag:"INVISIBLE BATTLES",caption:"NOBODY SEES THE FIGHT.",line:"Your mind has been fighting battles nobody can see.",kind:"battle"},
 {start:222,len:123,bg:"#6b24e8",accent:"#fff000",tag:"THE LOOP",caption:"TOO MUCH INSIDE.",line:"Overthinking. Pressure. Pretending you're okay.",kind:"wheel"},
 {start:345,len:135,bg:"#00a99a",accent:"#fff000",tag:"TAKE A BREATH",caption:"STOP. BREATHE.",line:"Maybe you don't need to try harder. Maybe you need to breathe.",kind:"release"},
 {start:480,len:180,bg:"#092b56",accent:"#ffd52a",tag:"YOU DESERVE REST",caption:"REST IS NOT WEAKNESS.",line:"Rest isn't weakness. You deserve a moment to feel human again.",kind:"sun"}
];

const ParticleField:React.FC<{frame:number;accent:string}> = ({frame,accent}) => <svg viewBox="0 0 1080 1920" style={{position:"absolute",inset:0,width:"100%",height:"100%"}}>
 {Array.from({length:42},(_,i)=>{const x=(i*173+Math.sin(frame/13+i)*32+1080)%1080;const y=(i*311-frame*(1+i%3)*1.8+1920*3)%(1920);const r=3+(i%5)*2;return <circle key={i} cx={x} cy={y} r={r} fill={i%3===0?"#fff":accent} opacity={.18+(i%5)*.09}/>})}
 </svg>;

const Hero:React.FC<{frame:number;kind:string}> = ({frame,kind})=>{
 const bounce=Math.sin(frame/5)*12;
 const tilt=kind==="wheel"?Math.sin(frame/4)*9:kind==="battle"?-8+Math.sin(frame/6)*8:Math.sin(frame/9)*4;
 const arms=kind==="battery"?"M380 690 Q290 610 250 690 M700 690 Q790 600 835 680":kind==="battle"?"M380 690 Q260 650 235 555 M700 690 Q810 650 845 555":kind==="wheel"?"M380 690 Q280 570 245 510 M700 690 Q820 570 855 510":kind==="release"?"M380 690 Q260 500 260 430 M700 690 Q820 500 820 430":"M380 690 Q260 610 250 560 M700 690 Q820 610 830 560";
 const leg=kind==="wheel"?Math.sin(frame/3)*22:Math.sin(frame/7)*10;
 return <div style={{position:"absolute",left:"50%",top:"48%",width:700,height:940,transform:`translate(-50%,-50%) translateY(${bounce}px) rotate(${tilt}deg)`,filter:"drop-shadow(0 35px 22px #0006)"}}>
 <svg viewBox="0 0 1080 1100" width="100%" height="100%" overflow="visible">
  <g stroke="#10131c" strokeWidth="34" strokeLinecap="round" strokeLinejoin="round" fill="none">
   <path d={arms}/>
   <path d={`M445 880 Q420 970 ${405+leg} 1030`}/><path d={`M635 880 Q660 970 ${675-leg} 1030`}/>
  </g>
  <path d="M410 620 Q540 585 670 620 L700 900 Q540 970 380 900Z" fill="#ffd22e" stroke="#10131c" strokeWidth="22"/>
  <path d="M490 630 L540 690 L590 630" fill="#fff0c8" stroke="#10131c" strokeWidth="14"/>
  <circle cx="540" cy="420" r="230" fill="#fffdf4" stroke="#10131c" strokeWidth="24"/>
  <path d="M350 285 Q380 165 540 170 Q705 175 730 290" fill="none" stroke="#24243c" strokeWidth="55" strokeLinecap="round"/>
  <ellipse cx="465" cy="420" rx="36" ry="48" fill="#10131c"/><ellipse cx="615" cy="420" rx="36" ry="48" fill="#10131c"/>
  <circle cx="475" cy="405" r="11" fill="#fff"/><circle cx="625" cy="405" r="11" fill="#fff"/>
  {kind==="release"||kind==="sun"?<path d="M480 505 Q540 565 600 505" stroke="#10131c" strokeWidth="18" fill="none" strokeLinecap="round"/>:<ellipse cx="540" cy="515" rx="42" ry="55" fill="#29121c" stroke="#10131c" strokeWidth="12"/>}
  <ellipse cx="390" cy="500" rx="35" ry="18" fill="#ff9b9b" opacity=".65"/><ellipse cx="690" cy="500" rx="35" ry="18" fill="#ff9b9b" opacity=".65"/>
  {kind==="battery"?<g fill="#3bdcff"><path d="M330 340 Q285 300 300 260 Q350 275 355 320Z"/><path d="M730 350 Q700 300 730 265 Q775 300 760 335Z"/></g>:null}
  <g transform={`translate(765 790) rotate(${Math.sin(frame/8)*12})`}><path d="M0 -55 L18 -18 L58 -12 L29 16 L35 55 L0 35 L-35 55 L-29 16 L-58 -12 L-18 -18Z" fill="#a34dff" stroke="#10131c" strokeWidth="12"/></g>
 </svg></div>;
};

const Prop:React.FC<{kind:string;frame:number;accent:string}> = ({kind,frame,accent})=>{
 const pulse=1+Math.sin(frame/5)*.07, float=Math.sin(frame/8)*24;
 if(kind==="battery") return <div style={{position:"absolute",right:40,top:310,width:330,height:560,transform:`rotate(${-8+Math.sin(frame/5)*5}deg) scale(${pulse}) translateY(${float}px)`,border:"24px solid #111827",borderRadius:55,background:"linear-gradient(180deg,#fff 0 17%,#ffcf24 18% 31%,#f01832 32%)",boxShadow:"0 30px 0 #0005,0 0 70px #ffec00"}}><div style={{position:"absolute",top:-75,left:95,width:100,height:60,background:"#111827",borderRadius:"18px 18px 0 0"}}/><div style={{fontSize:92,fontWeight:1000,color:"#111827",textAlign:"center",marginTop:180}}>0%</div></div>;
 if(kind==="battle") return <div style={{position:"absolute",inset:0,pointerEvents:"none"}}>{Array.from({length:4},(_,i)=><div key={i} style={{position:"absolute",left:`${5+i*24}%`,top:`${25+(i%2)*13}%`,fontSize:150+i*20,color:i%2?"#ff3ca6":"#fff",fontWeight:1000,textShadow:"9px 12px 0 #080b2d",transform:`translateY(${Math.sin(frame/4+i)*35}px) rotate(${Math.sin(frame/7+i)*18}deg)`}}>{i%2?"?":"!"}</div>)}</div>;
 if(kind==="wheel") return <div style={{position:"absolute",left:"50%",top:"47%",width:850,height:850,border:"28px solid #fff",borderRadius:"50%",transform:`translate(-50%,-50%) rotate(${frame*2.6}deg) scale(${pulse})`,boxShadow:"0 0 0 20px #10131c,0 0 100px #ffef00",opacity:.88}}><div style={{position:"absolute",inset:100,border:"18px dashed #ffe600",borderRadius:"50%"}}/>{Array.from({length:8},(_,i)=><div key={i} style={{position:"absolute",left:"50%",top:"50%",width:34,height:210,background:i%2?"#ff3ca6":"#fff",transform:`translate(-50%,-50%) rotate(${i*45}deg) translateY(-300px)`,borderRadius:20}}/>)}</div>;
 if(kind==="release") return <div style={{position:"absolute",inset:0}}>{Array.from({length:12},(_,i)=><div key={i} style={{position:"absolute",left:`${(i*79)%92+4}%`,top:`${(i*43+frame*1.8)%88+5}%`,fontSize:60,color:i%2?"#ffe500":"#fff",transform:`rotate(${frame*3+i*30}deg) scale(${pulse})`,textShadow:"0 4px 20px #fff"}}>✦</div>)}</div>;
 return <div style={{position:"absolute",right:-130,top:180,width:540,height:540,borderRadius:"50%",background:"radial-gradient(circle,#fff 0 25%,#ffe600 26% 48%,#ff9b00 49% 68%,#ff3d70 69%)",border:"22px solid #111827",boxShadow:"0 0 150px #ffe600",transform:`translateY(${float}px) scale(${pulse})`}}/>;
};

const Scene:React.FC<{index:number}> = ({index})=>{
 const frame=useCurrentFrame(),{fps}=useVideoConfig(),s=scenes[index];
 const enter=spring({frame,fps,config:{damping:14,stiffness:100}});
 const zoom=interpolate(frame,[0,s.len],[1.08,1.24]);
 const shake=index<3?Math.sin(frame*2.8)*9:Math.sin(frame/7)*3;
 const capY=interpolate(enter,[0,1],[120,0]);
 return <AbsoluteFill style={{background:s.bg,overflow:"hidden",fontFamily:"Arial,Helvetica,sans-serif"}}>
  <div style={{position:"absolute",inset:-100,transform:`scale(${zoom}) translate(${shake}px,${Math.sin(frame/3)*7}px)`,background:"radial-gradient(circle at 50% 38%,#ffffff28,transparent 45%),linear-gradient(145deg,#00000020,transparent 45%,#00000055)"}}/>
  <ParticleField frame={frame} accent={s.accent}/>
  <div style={{position:"absolute",left:-160,top:250,width:650,height:650,borderRadius:"50%",background:s.accent,opacity:.16,filter:"blur(8px)"}}/>
  <div style={{position:"absolute",top:65,left:60,right:60,display:"flex",justifyContent:"space-between",fontSize:27,fontWeight:1000,letterSpacing:5,color:"#fff",textShadow:"0 5px 12px #0008"}}><span>VIRTUAL PERSONA</span><span>0{index+1}/05</span></div>
  <div style={{position:"absolute",top:160,left:60,right:60,fontSize:34,fontWeight:1000,letterSpacing:5,color:s.accent,textShadow:"0 5px 10px #000",transform:`translateY(${capY}px)`,opacity:interpolate(enter,[0,1],[0,1])}}>{s.tag}</div>
  <Prop kind={s.kind} frame={frame} accent={s.accent}/>
  <Hero frame={frame} kind={s.kind}/>
  <div style={{position:"absolute",left:55,right:55,bottom:95,padding:"32px 30px",borderRadius:32,background:"#071426ed",border:"5px solid #fff",boxShadow:"0 18px 0 #0005",transform:`translateY(${interpolate(enter,[0,1],[100,0])}px) scale(${interpolate(frame,[0,10],[.88,1],{extrapolateRight:"clamp"})})`,opacity:interpolate(frame,[0,8],[0,1],{extrapolateRight:"clamp"})}}>
   <div style={{fontSize:52,lineHeight:1.05,fontWeight:1000,color:"#fff",textAlign:"center",textShadow:"0 5px 0 #0008"}}>{s.caption}</div>
  </div>
  <div style={{position:"absolute",left:60,right:60,bottom:45,height:10,borderRadius:10,background:"#ffffff55"}}><div style={{height:"100%",width:`${(frame/s.len)*100}%`,background:s.accent,borderRadius:10}}/></div>
  <div style={{position:"absolute",inset:0,border:"18px solid #ffffff12",pointerEvents:"none"}}/>
 </AbsoluteFill>;
};

export const MentalReset22:React.FC=()=> <AbsoluteFill style={{background:"#071426"}}>
 <Audio src={staticFile("mental-voice.mp3")} volume={1}/>
 <Audio src={staticFile("mental-music.wav")} volume={0.19}/>
 <Audio src={staticFile("mental-sfx.wav")} volume={0.68}/>
 {scenes.map((s,i)=><Sequence key={s.kind} from={s.start} durationInFrames={s.len}><Scene index={i}/></Sequence>)}
</AbsoluteFill>;
