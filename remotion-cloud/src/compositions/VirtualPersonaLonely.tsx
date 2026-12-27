import React from "react";
import {AbsoluteFill, Audio, interpolate, Sequence, spring, staticFile, useCurrentFrame, useVideoConfig} from "remotion";

const scenes = [
  {tag:"SOME MOMENTS FEEL UNREAL",line:"Have you ever stepped into a place…",sub:"and felt that something was watching you?",kind:"hall",accent:"#22b8ff"},
  {tag:"THE ELEVATOR",line:"The doors close. The lights begin to flicker.",sub:"And suddenly, the silence feels much too loud.",kind:"inside",accent:"#ffd166"},
  {tag:"ONE FLOOR. TWO REFLECTIONS.",line:"You look up… and see someone standing behind you.",sub:"But you came in alone.",kind:"mirror",accent:"#ff4d8d"},
  {tag:"DON'T LOOK AWAY",line:"You turn around. Nobody is there.",sub:"Only the elevator… and that impossible reflection.",kind:"turn",accent:"#36d9c4"},
  {tag:"THE DOORS OPEN",line:"At last, the doors slide apart.",sub:"The hallway outside is empty. Almost.",kind:"open",accent:"#ffb347"},
  {tag:"A FIGURE IN THE DISTANCE",line:"At the far end, another version of you is waiting.",sub:"Still. Silent. Watching.",kind:"double",accent:"#65d6ff"},
  {tag:"IT STARTS TO MOVE",line:"It slowly raises one hand…",sub:"and you realise it is waving you closer.",kind:"wave",accent:"#ffe066"},
  {tag:"SOME QUESTIONS FOLLOW YOU",line:"You step back. The doors close.",sub:"But the next time you enter an elevator… will you look behind you?",kind:"end",accent:"#ff7b54"},
];

const Person: React.FC<{frame:number; pose?:string; distant?:boolean}> = ({frame,pose="still",distant=false}) => {
 const bob=Math.sin(frame/12)* (distant?2:5);
 const scale=distant?.62:1;
 const tilt=pose==="fear"?-5:pose==="turn"?7:pose==="wave"?-3:0;
 return <div style={{position:"absolute",left:"50%",bottom:distant?"7%":"-3%",width:300,height:650,transform:`translateX(-50%) scale(${scale}) translateY(${bob}px) rotate(${tilt}deg)`,transformOrigin:"bottom center",filter:"drop-shadow(0 18px 24px rgba(0,0,0,.42))"}}>
  <div style={{position:"absolute",left:75,top:0,width:150,height:150,borderRadius:"48% 48% 45% 45%",background:"#fff0d8",border:"9px solid #171923",boxSizing:"border-box",zIndex:3}}>
   <div style={{position:"absolute",left:34,top:52,width:19,height:28,borderRadius:"50%",background:"#171923"}}/><div style={{position:"absolute",right:34,top:52,width:19,height:28,borderRadius:"50%",background:"#171923"}}/>
   <div style={{position:"absolute",left:57,top:91,width:24,height:8,borderBottom:"6px solid #171923",borderRadius:"50%"}}/>
  </div>
  <div style={{position:"absolute",left:43,top:135,width:214,height:280,background:"#172c52",border:"9px solid #171923",borderRadius:"55px 55px 24px 24px",boxSizing:"border-box",zIndex:2}}/>
  <div style={{position:"absolute",left:116,top:139,width:68,height:170,background:"#ffd52f",clipPath:"polygon(20% 0,80% 0,100% 100%,0 100%)",zIndex:4,border:"3px solid #171923"}}/>
  <div style={{position:"absolute",left:13,top:165,width:65,height:230,background:"#fff0d8",border:"8px solid #171923",borderRadius:40,transform:pose==="wave"?"rotate(-48deg)":"rotate(12deg)",transformOrigin:"top center",zIndex:1}}/>
  <div style={{position:"absolute",right:13,top:165,width:65,height:230,background:"#fff0d8",border:"8px solid #171923",borderRadius:40,transform:pose==="fear"?"rotate(-28deg)":"rotate(-12deg)",transformOrigin:"top center",zIndex:1}}/>
  <div style={{position:"absolute",left:76,top:392,width:65,height:250,background:"#18233b",border:"8px solid #171923",borderRadius:34,transform:"rotate(3deg)"}}/>
  <div style={{position:"absolute",right:76,top:392,width:65,height:250,background:"#18233b",border:"8px solid #171923",borderRadius:34,transform:"rotate(-3deg)"}}/>
 </div>;
};

const Hall: React.FC<{frame:number;kind:string;accent:string}> = ({frame,kind,accent}) => {
 const flicker=kind==="inside" ? (Math.sin(frame*1.7)>0.15?1:.48):1;
 const door=interpolate(frame,[0,65,115,255],kind==="open"?[0,0,.48,1]:[0,0,0,0],{extrapolateRight:"clamp"});
 const fogX=Math.sin(frame/19)*36;
 return <AbsoluteFill style={{background:"linear-gradient(145deg,#10264c 0%,#164c79 45%,#09152d 100%)"}}>
  <div style={{position:"absolute",inset:0,background:`radial-gradient(ellipse at 50% 35%, ${accent}55, transparent 52%)`,opacity:flicker}}/>
  <div style={{position:"absolute",left:"9%",right:"9%",top:"7%",bottom:"0%",borderLeft:"16px solid #091329",borderRight:"16px solid #091329",background:"linear-gradient(90deg,#0c1931,#1a3c61 48%,#0c1931)",boxShadow:"inset 0 0 60px #050b1a"}}>
   <div style={{position:"absolute",left:"8%",right:"8%",top:"0%",height:16,background:"#071127"}}/>
   {kind==="inside"||kind==="mirror"||kind==="turn" ? <><div style={{position:"absolute",left:"4%",top:"8%",bottom:"0%",width:"44%",background:"linear-gradient(90deg,#253c5b,#14233e)",borderRight:"5px solid #071127"}}/><div style={{position:"absolute",right:"4%",top:"8%",bottom:"0%",width:"44%",background:"linear-gradient(90deg,#14233e,#253c5b)",borderLeft:"5px solid #071127"}}/><div style={{position:"absolute",left:"48%",top:0,bottom:0,width:8,background:"#071127"}}/></>:
    <><div style={{position:"absolute",left:0,top:0,bottom:0,width:`${50-door*45}%`,background:"linear-gradient(90deg,#0a142a,#284b70)",borderRight:"8px solid #071127"}}/><div style={{position:"absolute",right:0,top:0,bottom:0,width:`${50-door*45}%`,background:"linear-gradient(90deg,#284b70,#0a142a)",borderLeft:"8px solid #071127"}}/></>}
   <div style={{position:"absolute",left:"46%",top:"6%",width:"8%",height:13,background:accent,boxShadow:`0 0 22px ${accent}`}}/>
  </div>
  <div style={{position:"absolute",left:"-10%",right:"-10%",bottom:"-7%",height:"35%",background:"linear-gradient(180deg,#274d70,#0a142b)",clipPath:"polygon(18% 0,82% 0,100% 100%,0 100%)"}}/>
  {Array.from({length:5},(_,i)=><div key={i} style={{position:"absolute",left:`${i*24-5}%`,bottom:`${8+i*3}%`,width:"42%",height:85,background:"#8bdfff",opacity:.07,filter:"blur(22px)",transform:`translateX(${fogX}px)`}}/>)}
  {kind==="double"||kind==="wave" ? <div style={{position:"absolute",left:"50%",top:"23%",width:220,height:470,transform:"translateX(-50%)",opacity:.85,filter:"drop-shadow(0 0 32px #65d6ff)"}}><Person frame={frame} pose={kind==="wave"?"wave":"still"} distant/></div>:null}
  {kind==="hall" && <div style={{position:"absolute",left:"50%",top:"19%",width:5,height:"52%",background:accent,opacity:.35,filter:"blur(18px)"}}/>}
  <div style={{position:"absolute",inset:0,background:"linear-gradient(0deg,rgba(2,7,20,.68),transparent 42%,rgba(2,7,20,.2))"}}/>
 </AbsoluteFill>;
};

const Scene: React.FC<{index:number}> = ({index}) => {
 const frame=useCurrentFrame(); const {fps}=useVideoConfig(); const s=scenes[index];
 const enter=spring({frame,fps,config:{damping:16,stiffness:85}});
 const fade=interpolate(frame,[0,10,242,255],[0,1,1,0],{extrapolateRight:"clamp"});
 const zoom=interpolate(frame,[0,255],[1.12,1.0]);
 const pose=index===2||index===3?"fear":index===4?"turn":index===6?"wave":"still";
 return <AbsoluteFill style={{opacity:fade,overflow:"hidden"}}>
  <div style={{position:"absolute",inset:-35,transform:`scale(${zoom})`}}><Hall frame={frame} kind={s.kind} accent={s.accent}/></div>
  {index!==5&&index!==6&&index!==7&&<Person frame={frame} pose={pose}/>}
  {index===5&&<Person frame={frame} pose="fear"/>}
  <AbsoluteFill style={{justifyContent:"flex-end",padding:"0 78px 155px",boxSizing:"border-box"}}>
   <div style={{fontFamily:"Arial,sans-serif",fontWeight:800,fontSize:25,letterSpacing:5,color:s.accent,marginBottom:26,opacity:enter}}>{s.tag}</div>
   <div style={{fontFamily:"Arial,sans-serif",fontWeight:900,fontSize:67,lineHeight:1.12,color:"#fff8eb",maxWidth:920,textShadow:"0 5px 28px #071225",transform:`translateY(${interpolate(enter,[0,1],[55,0])}px)`}}>{s.line}</div>
   <div style={{fontFamily:"Arial,sans-serif",fontSize:34,lineHeight:1.3,color:"#e0edff",marginTop:26,maxWidth:900,opacity:interpolate(frame,[18,48],[0,1],{extrapolateRight:"clamp"})}}>{s.sub}</div>
  </AbsoluteFill>
  <div style={{position:"absolute",top:58,left:78,fontFamily:"Arial,sans-serif",fontSize:21,fontWeight:800,letterSpacing:6,color:"rgba(255,255,255,.7)"}}>VIRTUAL PERSONA</div>
  <div style={{position:"absolute",inset:22,border:"2px solid rgba(255,255,255,.13)"}}/>
 </AbsoluteFill>;
};

export const VirtualPersonaLonely: React.FC = () => {
 const frame=useCurrentFrame();
 return <AbsoluteFill style={{background:"#071225"}}>
  <Audio src={staticFile("lonely-voiceover.mp3")} volume={1}/>
  <Audio src={staticFile("lonely-ambient.wav")} volume={interpolate(frame,[0,50,1950,2040],[0,.16,.16,0],{extrapolateRight:"clamp"})}/>
  {scenes.map((_,i)=><Sequence key={i} from={i*255} durationInFrames={255}><Scene index={i}/></Sequence>)}
 </AbsoluteFill>;
};
