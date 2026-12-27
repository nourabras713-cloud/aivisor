import React from "react";
import {AbsoluteFill, Audio, Sequence, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig} from "remotion";

const scenes = [
  {tag:"YOU KEEP EXPLAINING", line:"You explain what hurt you… again.", sub:"But they keep missing the point.", bg:["#ff4d6d","#ff9a3c"], accent:"#fff12e", prop:"chat"},
  {tag:"YOU CHOOSE YOUR WORDS", line:"You rewrite the message ten times.", sub:"Trying to make your feelings impossible to misunderstand.", bg:["#5b3df5","#18b7d8"], accent:"#ffea00", prop:"phone"},
  {tag:"THEY HEAR… BUT DON'T LISTEN", line:"They focus on your tone.", sub:"Not on the pain that made you speak.", bg:["#ff7a18","#ff2e88"], accent:"#70ffdc", prop:"sound"},
  {tag:"SO YOU TRY HARDER", line:"You give more details. More proof.", sub:"As if the perfect sentence could create empathy.", bg:["#00a896","#02c39a"], accent:"#fff12e", prop:"papers"},
  {tag:"HERE IS THE SHIFT", line:"You don't need endless explanations.", sub:"Your feelings deserve to be heard without a courtroom.", bg:["#263b80","#7b2ff7"], accent:"#ffdf3d", prop:"heart"},
  {tag:"SAVE YOUR ENERGY", line:"Explain once. Set your boundary.", sub:"The right people will try to understand.", bg:["#f72585","#4361ee"], accent:"#baff29", prop:"sun"},
];

const Character: React.FC<{frame:number; mood:number}> = ({frame,mood}) => {
 const bob=Math.sin(frame/7)*7;
 const arm=mood===2?-42:mood===4?28:mood===5?-18:10;
 return <div style={{position:"absolute",left:"50%",bottom:-38,width:310,height:610,transform:`translateX(-50%) translateY(${bob}px)`,filter:"drop-shadow(0 20px 24px #09102b66)"}}>
  <div style={{position:"absolute",left:79,top:0,width:152,height:152,borderRadius:"48%",background:"#fff0d8",border:"9px solid #101522",boxSizing:"border-box",zIndex:4}}>
   <div style={{position:"absolute",left:34,top:49,width:20,height:29,borderRadius:"50%",background:"#101522"}}/><div style={{position:"absolute",right:34,top:49,width:20,height:29,borderRadius:"50%",background:"#101522"}}/>
   <div style={{position:"absolute",left:54,top:95,width:34,height:15,borderBottom:"6px solid #101522",borderRadius:"50%"}}/>
  </div>
  <div style={{position:"absolute",left:43,top:137,width:224,height:275,background:"#17345f",border:"9px solid #101522",borderRadius:"55px 55px 25px 25px",boxSizing:"border-box",zIndex:3}}/>
  <div style={{position:"absolute",left:122,top:142,width:68,height:176,background:"#ffe02e",clipPath:"polygon(20% 0,80% 0,100% 100%,0 100%)",zIndex:5}}/>
  <div style={{position:"absolute",left:12,top:165,width:67,height:224,background:"#fff0d8",border:"8px solid #101522",borderRadius:40,transform:`rotate(${arm}deg)`,transformOrigin:"top center",zIndex:2}}/>
  <div style={{position:"absolute",right:12,top:165,width:67,height:224,background:"#fff0d8",border:"8px solid #101522",borderRadius:40,transform:`rotate(${-arm/2}deg)`,transformOrigin:"top center",zIndex:2}}/>
  <div style={{position:"absolute",left:78,top:390,width:66,height:245,background:"#18233b",border:"8px solid #101522",borderRadius:34}}/>
  <div style={{position:"absolute",right:78,top:390,width:66,height:245,background:"#18233b",border:"8px solid #101522",borderRadius:34}}/>
 </div>;
};

const Prop: React.FC<{kind:string;frame:number;accent:string}> = ({kind,frame,accent}) => {
 const pop=spring({frame,fps:30,config:{damping:10,stiffness:100}});
 const float=Math.sin(frame/8)*14;
 if(kind==="chat") return <div style={{position:"absolute",right:"7%",top:"21%",width:310,height:190,borderRadius:36,background:"#fff",transform:`rotate(7deg) scale(${pop})`,boxShadow:"0 18px 0 #10152233",padding:24,color:"#18233b",fontSize:28,fontWeight:900}}>“You’re too sensitive.”<div style={{position:"absolute",bottom:-28,left:42,width:55,height:55,background:"#fff",clipPath:"polygon(0 0,100% 0,0 100%)"}}/></div>;
 if(kind==="phone") return <div style={{position:"absolute",right:"8%",top:"17%",width:210,height:340,border:"12px solid #101522",borderRadius:38,background:"#fff",transform:`rotate(9deg) translateY(${float}px) scale(${pop})`,padding:18,boxSizing:"border-box"}}><div style={{height:12,width:60,background:"#101522",borderRadius:20,margin:"0 auto 24px"}}/><div style={{background:"#d9f8ff",borderRadius:18,padding:12,marginBottom:14,color:"#15233c",fontWeight:800}}>I just wanted you to understand…</div><div style={{background:"#ffe6ef",borderRadius:18,padding:12,color:"#15233c",fontWeight:800}}>ok.</div></div>;
 if(kind==="sound") return <div style={{position:"absolute",right:"8%",top:"22%",fontSize:115,fontWeight:1000,color:accent,textShadow:"8px 8px 0 #101522",transform:`rotate(-9deg) scale(${pop})`}}>?!</div>;
 if(kind==="papers") return <div style={{position:"absolute",right:"7%",top:"19%",transform:`rotate(8deg) translateY(${float}px) scale(${pop})`}}>{[0,1,2].map(i=><div key={i} style={{width:220,height:105,background:i===1?"#fff0a8":"#fff",border:"5px solid #101522",marginBottom:-55,boxShadow:"0 10px 0 #10152233",transform:`rotate(${i*7-7}deg)`}}><div style={{height:8,background:"#263b80",margin:22,width:"65%"}}/><div style={{height:7,background:"#9aa5b1",margin:"-10px 22px",width:"42%"}}/></div>)}</div>;
 if(kind==="heart") return <div style={{position:"absolute",right:"8%",top:"20%",fontSize:180,color:accent,textShadow:"8px 10px 0 #101522",transform:`scale(${pop}) rotate(${float/5}deg)`}}>♥</div>;
 return <div style={{position:"absolute",right:"8%",top:"18%",width:230,height:230,borderRadius:"50%",background:"radial-gradient(circle,#fff98a 0 35%,#ffb703 36% 58%,#fb5607 59%)",border:"10px solid #101522",boxShadow:"0 0 80px #fff98a",transform:`translateY(${float}px) scale(${pop})`}}/>;
};

const Scene: React.FC<{index:number}> = ({index}) => {
 const f=useCurrentFrame(); const {fps}=useVideoConfig(); const s=scenes[index];
 const enter=spring({frame:f,fps,config:{damping:14,stiffness:90}});
 const zoom=interpolate(f,[0,134],[index%2?1.14:1.02,index%2?1.02:1.16]);
 const pan=interpolate(f,[0,134],[index%2?35:-30,index%2?-25:30]);
 return <AbsoluteFill style={{overflow:"hidden",background:`linear-gradient(135deg,${s.bg[0]},${s.bg[1]})`}}>
  <div style={{position:"absolute",inset:-80,transform:`translateX(${pan}px) scale(${zoom})`}}>
   <div style={{position:"absolute",width:680,height:680,borderRadius:"50%",right:-180,top:-220,background:s.accent,opacity:.23}}/>
   <div style={{position:"absolute",width:430,height:430,borderRadius:"50%",left:-180,bottom:-120,background:"#fff",opacity:.12}}/>
   {Array.from({length:18},(_,i)=><div key={i} style={{position:"absolute",left:`${(i*37)%100}%`,top:`${(i*23)%100}%`,width:12+(i%4)*8,height:12+(i%4)*8,borderRadius:i%2?"50%":"3px",background:"#fff",opacity:.28,transform:`rotate(${f*0.7+i*17}deg)`}}/> )}
  </div>
  <div style={{position:"absolute",inset:0,background:"linear-gradient(0deg,#10152255,transparent 52%)"}}/>
  <div style={{position:"absolute",top:55,left:58,fontFamily:"Arial",fontSize:21,fontWeight:1000,letterSpacing:4,color:"#fff",textShadow:"0 3px 12px #10152266"}}>VIRTUAL PERSONA</div>
  <div style={{position:"absolute",top:105,left:55,right:55,fontFamily:"Arial",fontSize:25,fontWeight:1000,letterSpacing:3,color:s.accent,textShadow:"0 3px 8px #101522"}}>{s.tag}</div>
  <Prop kind={s.prop} frame={f} accent={s.accent}/>
  <Character frame={f} mood={index}/>
  <div style={{position:"absolute",left:52,right:52,bottom:74,padding:"23px 25px",background:"rgba(12,20,45,.82)",border:"3px solid rgba(255,255,255,.78)",borderRadius:22,boxShadow:"0 12px 0 #10152244",transform:`translateY(${interpolate(enter,[0,1],[50,0])}px)`,opacity:interpolate(f,[0,12],[0,1],{extrapolateRight:"clamp"})}}>
   <div style={{fontFamily:"Arial",fontSize:40,lineHeight:1.06,fontWeight:1000,color:"#fff",textShadow:"0 3px 8px #0008"}}>{s.line}</div>
   <div style={{fontFamily:"Arial",fontSize:25,lineHeight:1.2,fontWeight:800,color:s.accent,marginTop:12}}>{s.sub}</div>
  </div>
  <div style={{position:"absolute",top:22,right:42,width:115,height:10,borderRadius:9,background:"#ffffff66"}}><div style={{height:"100%",width:`${(index+1)/6*100}%`,background:s.accent,borderRadius:9}}/></div>
 </AbsoluteFill>;
};

export const VirtualPersonaDirect: React.FC = () => (
 <AbsoluteFill style={{background:"#101522"}}>
  <Audio src={staticFile("direct-voiceover.mp3")} volume={1}/>
  {scenes.map((_,i)=><Sequence key={i} from={i*135} durationInFrames={135}><Scene index={i}/></Sequence>)}
 </AbsoluteFill>
);
