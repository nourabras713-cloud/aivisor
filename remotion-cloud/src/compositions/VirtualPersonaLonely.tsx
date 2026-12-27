import React from "react";
import {AbsoluteFill, Audio, interpolate, Sequence, spring, staticFile, useCurrentFrame, useVideoConfig} from "remotion";

const scenes = [
  {tag:"THE ELEVATOR", line:"You step inside. Nobody else is there.", kind:"approach", accent:"#20d9ff"},
  {tag:"THE DOORS CLOSE", line:"Then the lights begin to flicker.", kind:"close", accent:"#ffe14a"},
  {tag:"SOMETHING IN THE MIRROR", line:"A second figure appears behind you.", kind:"mirror", accent:"#ff4f9a"},
  {tag:"YOU TURN AROUND", line:"But the elevator is completely empty.", kind:"turn", accent:"#39f5d0"},
  {tag:"THE HALLWAY", line:"The doors open onto a corridor you don't recognise.", kind:"open", accent:"#ff9f43"},
  {tag:"IT LOOKS LIKE YOU", line:"Someone is waiting at the far end.", kind:"reveal", accent:"#5ee7ff"},
  {tag:"IT WAVES", line:"Slowly… it raises its hand and waves.", kind:"wave", accent:"#ffe14a"},
  {tag:"GET OUT", line:"You step back. The doors close. But was it really gone?", kind:"escape", accent:"#ff5d75"},
];

const Person: React.FC<{frame:number; pose?:string; distant?:boolean}> = ({frame, pose="idle", distant=false}) => {
  const bob = Math.sin(frame/5.5)*5;
  const step = pose==="walk" ? Math.sin(frame/3.8)*17 : pose==="run" ? Math.sin(frame/2.5)*25 : 0;
  const lean = pose==="fear" ? -9 : pose==="turn" ? 8 : pose==="walk" ? 3 : pose==="run" ? -12 : 0;
  const wave = pose==="wave" ? interpolate(frame,[0,24,48,72,96,120,150],[12,-70,-105,-70,-105,-70,12],{extrapolateRight:"clamp"}) : pose==="fear" ? -34 : pose==="turn" ? 34 : 12;
  const scale = distant ? .42 : 1;
  return <div style={{position:"absolute",left:"50%",bottom:distant?"2%":"-5%",width:300,height:650,transform:`translateX(-50%) translateY(${bob}px) scale(${scale}) rotate(${lean}deg)`,transformOrigin:"bottom center",filter:"drop-shadow(0 18px 24px rgba(0,0,0,.5))"}}>
    <div style={{position:"absolute",left:75,top:0,width:150,height:150,borderRadius:"48% 48% 45% 45%",background:"#fff0d8",border:"9px solid #101522",boxSizing:"border-box",zIndex:4}}>
      <div style={{position:"absolute",left:34,top:49,width:20,height:30,borderRadius:"50%",background:"#101522"}}/><div style={{position:"absolute",right:34,top:49,width:20,height:30,borderRadius:"50%",background:"#101522"}}/>
      <div style={{position:"absolute",left:56,top:94,width:27,height:10,borderBottom:"6px solid #101522",borderRadius:"50%"}}/>
    </div>
    <div style={{position:"absolute",left:43,top:135,width:214,height:280,background:"#17345f",border:"9px solid #101522",borderRadius:"55px 55px 24px 24px",boxSizing:"border-box",zIndex:3}}/>
    <div style={{position:"absolute",left:116,top:139,width:68,height:180,background:"#ffe02e",clipPath:"polygon(20% 0,80% 0,100% 100%,0 100%)",zIndex:5}}/>
    <div style={{position:"absolute",left:13,top:165,width:65,height:230,background:"#fff0d8",border:"8px solid #101522",borderRadius:40,transform:`rotate(${wave}deg)`,transformOrigin:"top center",zIndex:2}}/>
    <div style={{position:"absolute",right:13,top:165,width:65,height:230,background:"#fff0d8",border:"8px solid #101522",borderRadius:40,transform:`rotate(${pose==="fear"?-42:pose==="turn"?-55:-12}deg)`,transformOrigin:"top center",zIndex:2}}/>
    <div style={{position:"absolute",left:76,top:392,width:65,height:250,background:"#18233b",border:"8px solid #101522",borderRadius:34,transform:`rotate(${step}deg)`,transformOrigin:"top center"}}/>
    <div style={{position:"absolute",right:76,top:392,width:65,height:250,background:"#18233b",border:"8px solid #101522",borderRadius:34,transform:`rotate(${-step}deg)`,transformOrigin:"top center"}}/>
  </div>;
};

const Environment: React.FC<{frame:number;kind:string;accent:string}> = ({frame,kind,accent}) => {
  const opening = kind==="approach" ? interpolate(frame,[0,35,115,190],[0,0.25,0.8,1],{extrapolateRight:"clamp"}) :
    kind==="open"||kind==="reveal"||kind==="wave"||kind==="escape" ? interpolate(frame,[0,25,90,145,220,255],kind==="escape"?[1,1,.75,.35,0,0]:[0,.05,.45,.9,1,1],{extrapolateRight:"clamp"}) :
    kind==="close"||kind==="mirror"||kind==="turn" ? interpolate(frame,[0,30,120,210,255],[1,.65,.12,.05,.05],{extrapolateRight:"clamp"}) : 0;
  const flicker = (kind==="close"||kind==="mirror"||kind==="turn") && Math.sin(frame*1.55)>0.28 ? .35 : 1;
  const fog = Math.sin(frame/17)*55;
  return <AbsoluteFill style={{background:"linear-gradient(145deg,#06152f 0%,#075b91 42%,#101a49 100%)"}}>
    <div style={{position:"absolute",inset:0,background:`radial-gradient(ellipse at 50% 30%, ${accent}88, transparent 58%)`,opacity:flicker}}/>
    <div style={{position:"absolute",left:"8%",right:"8%",top:"5%",bottom:"0%",background:"linear-gradient(90deg,#07152d,#1b4771 48%,#07152d)",borderLeft:"18px solid #030b1b",borderRight:"18px solid #030b1b",boxShadow:"inset 0 0 90px #020817"}}>
      <div style={{position:"absolute",left:"4%",right:"4%",top:"8%",bottom:0,background:"linear-gradient(90deg,#142c4b,#275a82 50%,#142c4b)",opacity:.85}}/>
      <div style={{position:"absolute",left:"50%",top:0,bottom:0,width:7,background:"#030b1b",transform:"translateX(-50%)"}}/>
      <div style={{position:"absolute",left:0,top:0,bottom:0,width:`${50-opening*49}%`,background:"linear-gradient(90deg,#09152b,#345b7d)",borderRight:"8px solid #020817",boxShadow:"8px 0 25px #020817",transform:`translateX(${-opening*7}px)`}}/>
      <div style={{position:"absolute",right:0,top:0,bottom:0,width:`${50-opening*49}%`,background:"linear-gradient(90deg,#345b7d,#09152b)",borderLeft:"8px solid #020817",boxShadow:"-8px 0 25px #020817",transform:`translateX(${opening*7}px)`}}/>
      <div style={{position:"absolute",left:"44%",top:"6%",width:"12%",height:16,background:accent,boxShadow:`0 0 35px 12px ${accent}`,opacity:flicker}}/>
    </div>
    <div style={{position:"absolute",left:"-12%",right:"-12%",bottom:"-8%",height:"34%",background:"linear-gradient(180deg,#28628b,#071329)",clipPath:"polygon(18% 0,82% 0,100% 100%,0 100%)"}}/>
    {Array.from({length:7},(_,i)=><div key={i} style={{position:"absolute",left:`${i*18-10}%`,bottom:`${5+(i%3)*5}%`,width:"48%",height:110,background:"#74eaff",opacity:.12,filter:"blur(28px)",transform:`translateX(${fog+i*8}px)`}}/>)}
    {(kind==="reveal"||kind==="wave"||kind==="escape")&&<div style={{position:"absolute",left:"50%",top:"18%",width:180,height:390,transform:"translateX(-50%)",opacity:interpolate(frame,[0,40,95],[0,.2,1],{extrapolateRight:"clamp"}),filter:"drop-shadow(0 0 36px #51dfff)"}}><Person frame={frame} pose={kind==="wave"?"wave":"idle"} distant/></div>}
    <div style={{position:"absolute",inset:0,background:"linear-gradient(0deg,rgba(1,7,20,.65),transparent 45%,rgba(1,7,20,.18))"}}/>
  </AbsoluteFill>;
};

const Scene: React.FC<{index:number}> = ({index}) => {
  const frame=useCurrentFrame(); const {fps}=useVideoConfig(); const s=scenes[index];
  const enter=spring({frame,fps,config:{damping:15,stiffness:95}});
  const fade=interpolate(frame,[0,8,246,255],[0,1,1,0],{extrapolateRight:"clamp"});
  const zoom=interpolate(frame,[0,255],[index%2===0?1.18:1.02,index%2===0?1.04:1.17]);
  const pan=interpolate(frame,[0,255],[index%2===0?-42:38,index%2===0?35:-38]);
  const pose=index===0?"walk":index===3?"turn":index===6?"fear":index===7?"run":"idle";
  const showMain=index!==5&&index!==6;
  return <AbsoluteFill style={{opacity:fade,overflow:"hidden"}}>
    <div style={{position:"absolute",inset:-80,transform:`translateX(${pan}px) scale(${zoom})`,transformOrigin:index%2===0?"50% 55%":"42% 50%"}}><Environment frame={frame} kind={s.kind} accent={s.accent}/></div>
    {showMain&&<div style={{position:"absolute",left:index===0?"38%":index===4?"34%":"50%",bottom:0,width:300,height:650,transform:`translateX(-50%) translateX(${index===0?interpolate(frame,[0,255],[100,-40]):index===7?interpolate(frame,[0,255],[0,100]):0}px)`}}><Person frame={frame} pose={pose}/></div>}
    <div style={{position:"absolute",top:74,left:62,right:62,fontFamily:"Arial,sans-serif",fontSize:22,fontWeight:900,letterSpacing:5,color:s.accent,textShadow:"0 2px 12px #00152a"}}>{s.tag}</div>
    <div style={{position:"absolute",left:55,right:55,bottom:90,padding:"22px 28px",background:"linear-gradient(90deg,rgba(2,10,28,.78),rgba(2,10,28,.2))",borderLeft:`7px solid ${s.accent}`,fontFamily:"Arial,sans-serif",fontWeight:900,fontSize:43,lineHeight:1.14,color:"#fff8e9",textShadow:"0 3px 18px #061329",transform:`translateY(${interpolate(enter,[0,1],[38,0])}px)`,opacity:interpolate(frame,[5,22],[0,1],{extrapolateRight:"clamp"})}}>{s.line}</div>
    <div style={{position:"absolute",top:34,right:58,fontFamily:"Arial,sans-serif",fontSize:17,fontWeight:800,letterSpacing:4,color:"rgba(255,255,255,.75)"}}>VIRTUAL PERSONA</div>
    <div style={{position:"absolute",inset:18,border:"2px solid rgba(255,255,255,.16)"}}/>
  </AbsoluteFill>;
};

export const VirtualPersonaLonely: React.FC = () => (
  <AbsoluteFill style={{background:"#06152f"}}>
    <Audio src={staticFile("lonely-voiceover.mp3")} volume={1}/>
    {scenes.map((_,i)=><Sequence key={i} from={i*255} durationInFrames={255}><Scene index={i}/></Sequence>)}
  </AbsoluteFill>
);
