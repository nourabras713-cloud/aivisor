import React from "react";
import {AbsoluteFill, Audio, interpolate, Sequence, spring, staticFile, useCurrentFrame, useVideoConfig} from "remotion";

const scenes = [
  {eyebrow:"THE STRANGE FEELING",line:"You can be surrounded by people… and still feel alone.",sub:"Because being seen is not the same as being understood.",kind:"crowd",tone:"#101a2b"},
  {eyebrow:"YOU PLAY YOUR PART",line:"You laugh at the right moments. You join the conversation.",sub:"But a part of you feels somewhere else.",kind:"kitchen",tone:"#24202a"},
  {eyebrow:"THE UNSENT WORDS",line:"There are things you wish you could say.",sub:"But you don't know who would really listen.",kind:"phone",tone:"#182331"},
  {eyebrow:"EVEN AT HOME",line:"The room gets quiet… and the feeling gets louder.",sub:"That empty space is hard to explain.",kind:"bed",tone:"#2a211e"},
  {eyebrow:"WHAT YOU REALLY MISS",line:"Maybe you don't need more people around you.",sub:"Maybe you need one person you can be completely honest with.",kind:"mirror",tone:"#171b2a"},
  {eyebrow:"A SMALL TRUTH",line:"You don't have to pretend you're okay to be accepted.",sub:"The right connection makes room for the real you.",kind:"window",tone:"#111827"},
  {eyebrow:"LET SOMEONE IN",line:"Start with one honest sentence. One small step.",sub:"You don't have to explain everything at once.",kind:"window2",tone:"#283344"},
  {eyebrow:"REMEMBER THIS",line:"Being alone is not proof that you are unlovable.",sub:"You deserve connection where you can finally exhale.",kind:"dawn",tone:"#44352f"},
];

const Person: React.FC<{frame:number;kind:string}> = ({frame,kind}) => {
  const sway = Math.sin(frame/34)*7;
  const look = kind==="phone" ? -8 : kind==="dawn" ? 8 : 0;
  return <div style={{position:"absolute",left:kind==="crowd"?"56%":"50%",top:kind==="bed"?"40%":"34%",width:300,height:720,transform:`translateX(-50%) translateY(${sway}px) rotate(${look}deg)`,filter:"drop-shadow(0 24px 45px rgba(0,0,0,.45))"}}>
    <div style={{position:"absolute",left:94,top:0,width:116,height:126,borderRadius:"48% 48% 44% 44%",background:"#b7a69b",boxShadow:"inset -18px -10px 0 rgba(0,0,0,.2)"}}/>
    <div style={{position:"absolute",left:52,top:112,width:200,height:310,borderRadius:"48% 48% 18% 18%",background:"linear-gradient(110deg,#344354,#151e2b 70%)"}}/>
    <div style={{position:"absolute",left:20,top:142,width:60,height:280,borderRadius:40,background:"#b7a69b",transform:"rotate(12deg)"}}/>
    <div style={{position:"absolute",right:8,top:142,width:60,height:280,borderRadius:40,background:"#9e8e85",transform:"rotate(-12deg)"}}/>
    <div style={{position:"absolute",left:76,top:390,width:66,height:310,borderRadius:35,background:"#141b25",transform:"rotate(3deg)"}}/>
    <div style={{position:"absolute",right:68,top:390,width:66,height:310,borderRadius:35,background:"#111923",transform:"rotate(-3deg)"}}/>
  </div>;
};

const Backdrop: React.FC<{kind:string;frame:number}> = ({kind,frame}) => {
 const drift = Math.sin(frame/95)*24;
 const glow = kind==="dawn" || kind==="window2" ? "#e9ad79" : "#d18d65";
 return <AbsoluteFill>
  <div style={{position:"absolute",inset:-40,background:"radial-gradient(ellipse at 52% 42%, rgba(108,125,145,.25), transparent 48%)",transform:`translateX(${drift}px)`}}/>
  {(kind==="window"||kind==="window2"||kind==="dawn") && <>
   <div style={{position:"absolute",right:"8%",top:"8%",width:"42%",height:"55%",background:"linear-gradient(160deg,#172b43,#52677a 55%,#d19a79)",border:"14px solid #0a1019",boxShadow:"0 0 80px rgba(186,139,105,.2)"}}>
    {Array.from({length:9},(_,i)=><div key={i} style={{position:"absolute",bottom:0,left:`${i*12}%`,height:`${20+(i*17)%58}%`,width:"8%",background:"#101a28",opacity:.9}}/>)}
    <div style={{position:"absolute",left:"48%",top:0,bottom:0,width:8,background:"#0b111b"}}/>
   </div>
   <div style={{position:"absolute",right:"8%",top:"62%",width:"43%",height:18,background:"#0a1019"}}/>
  </>}
  {kind==="crowd" && Array.from({length:7},(_,i)=><div key={i} style={{position:"absolute",left:`${5+i*14}%`,top:`${24+(i%3)*7}%`,width:100,height:340,opacity:.28,filter:"blur(2px)"}}><div style={{width:68,height:68,borderRadius:"50%",background:["#b89b8a","#8e9aa5","#c6a38e"][i%3],margin:"auto"}}/><div style={{height:260,marginTop:8,borderRadius:"45% 45% 8% 8%",background:["#3c4b5c","#5a4346","#273342"][i%3]}}/></div>)}
  {(kind==="phone"||kind==="kitchen"||kind==="bed"||kind==="mirror") && <div style={{position:"absolute",left:"12%",right:"12%",bottom:"12%",height:kind==="bed"?150:24,background:"#090f18",boxShadow:"0 18px 50px rgba(0,0,0,.5)"}}/>}
  {kind==="phone" && <div style={{position:"absolute",left:"54%",top:"47%",width:100,height:180,border:"8px solid #070b11",borderRadius:22,background:"#d5b18c",boxShadow:"0 0 65px rgba(255,195,135,.35)"}}/>}
  {kind==="kitchen" && <><div style={{position:"absolute",left:"10%",top:"15%",width:"25%",height:"55%",background:"#3c302c",boxShadow:"inset 0 0 35px #0a0c12"}}/><div style={{position:"absolute",left:"12%",top:"20%",width:8,height:"42%",background:glow,filter:"blur(18px)"}}/></>}
  {kind==="mirror" && <div style={{position:"absolute",right:"12%",top:"12%",width:"42%",height:"60%",border:"10px solid #74685e",borderRadius:"48% 48% 8% 8%",background:"linear-gradient(140deg,#394453,#151b27)",boxShadow:"0 0 70px rgba(0,0,0,.6)"}}/>}
  {kind==="bed" && <div style={{position:"absolute",left:0,right:0,bottom:"10%",height:190,background:"linear-gradient(90deg,#202b3c,#111925)",transform:"skewY(-4deg)"}}/>}
  {kind==="dawn" && <div style={{position:"absolute",right:"12%",top:"10%",width:210,height:210,borderRadius:"50%",background:"#f4c59b",filter:"blur(2px)",boxShadow:"0 0 110px rgba(244,197,155,.5)"}}/>}
  <div style={{position:"absolute",inset:0,background:"linear-gradient(90deg,rgba(5,9,16,.65),rgba(5,9,16,.04) 75%),linear-gradient(0deg,rgba(4,7,13,.78),transparent 68%)"}}/>
 </AbsoluteFill>;
};

const Scene: React.FC<{index:number}> = ({index}) => {
 const frame=useCurrentFrame(); const {fps}=useVideoConfig(); const s=scenes[index];
 const enter=spring({frame,fps,config:{damping:18,stiffness:75}});
 const opacity=interpolate(frame,[0,12,230,255],[0,1,1,0],{extrapolateLeft:"clamp",extrapolateRight:"clamp"});
 const zoom=interpolate(frame,[0,255],[1.08,1.0]);
 return <AbsoluteFill style={{background:s.tone,opacity,overflow:"hidden"}}>
  <div style={{position:"absolute",inset:-25,transform:`scale(${zoom})`}}><Backdrop kind={s.kind} frame={frame}/></div>
  {s.kind!=="dawn" && <Person frame={frame} kind={s.kind}/>}
  <AbsoluteFill style={{justifyContent:"flex-end",padding:"0 92px 180px",boxSizing:"border-box"}}>
   <div style={{fontFamily:"Arial,sans-serif",fontSize:25,fontWeight:700,letterSpacing:6,color:"#e9b88f",marginBottom:32,opacity:enter}}>{s.eyebrow}</div>
   <div style={{fontFamily:"Arial,sans-serif",fontSize:66,fontWeight:800,lineHeight:1.14,color:"#f6f1eb",maxWidth:900,transform:`translateY(${interpolate(enter,[0,1],[42,0])}px)`,textShadow:"0 5px 35px rgba(0,0,0,.5)"}}>{s.line}</div>
   <div style={{fontFamily:"Arial,sans-serif",fontSize:34,lineHeight:1.35,color:"#d7c8bd",marginTop:30,maxWidth:860,opacity:interpolate(frame,[22,48],[0,1],{extrapolateRight:"clamp"})}}>{s.sub}</div>
   <div style={{height:3,width:190,background:"#dca77f",marginTop:42,transformOrigin:"left",transform:`scaleX(${interpolate(frame,[0,255],[0,1])})`}}/>
  </AbsoluteFill>
  <div style={{position:"absolute",top:72,left:92,fontFamily:"Arial,sans-serif",fontSize:22,letterSpacing:5,color:"rgba(255,255,255,.55)"}}>VIRTUAL PERSONA</div>
  <div style={{position:"absolute",inset:24,border:"1px solid rgba(255,255,255,.08)",pointerEvents:"none"}}/>
 </AbsoluteFill>;
};

export const VirtualPersonaLonely: React.FC = () => {
 const frame=useCurrentFrame();
 return <AbsoluteFill style={{background:"#090e17"}}>
  <Audio src={staticFile("lonely-voiceover.mp3")} volume={1}/>
  <Audio src={staticFile("lonely-ambient.wav")} volume={interpolate(frame,[0,40,1980,2040],[0,.075,.075,0],{extrapolateRight:"clamp"})}/>
  {scenes.map((_,i)=><Sequence key={i} from={i*255} durationInFrames={255}><Scene index={i}/></Sequence>)}
 </AbsoluteFill>;
};
