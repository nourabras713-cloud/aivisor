import React from "react";
import {AbsoluteFill, Sequence, useCurrentFrame, interpolate, Easing, Audio, staticFile} from "remotion";
import {ThreeCanvas} from "@remotion/three";
import {Box, Ball, Cyl} from "../style/toon";
import {Person, Lights} from "../style/kit";
import {Floor, WallDoor, Glow, Dust} from "../style/props";
import type {Look} from "../style/puppet";

// C1 survival sequence — corrected cloud render build.
const FPS=30;
const hero: Look={skin:"#fffdf7",body:"#f5b900",outfit:"shirt",shirt:"#17213d",hair:"short",hairColor:"#10152c",shoe:"#343943"};
const clamp=(v:number)=>Math.max(0,Math.min(1,v));
const seg=(t:number,a:number,b:number)=>clamp((t-a)/(b-a));
const Caption:React.FC<{from:number;children:string}> = ({from,children})=>{
 const f=useCurrentFrame(); const k=interpolate(f,[0,8,54,64],[0,1,1,0],{extrapolateLeft:"clamp",extrapolateRight:"clamp"});
 return <div style={{position:"absolute",top:105,left:34,right:34,textAlign:"center",fontFamily:"Arial",fontWeight:900,fontSize:48,color:"#fff",WebkitTextStroke:"3px #090d18",paintOrder:"stroke",textShadow:"0 5px 12px #000",opacity:k,transform:`translateY(${(1-k)*22}px)`}}>{children}</div>;
};
const Shot:React.FC<{from:number;duration:number;children:React.ReactNode}> = ({from,duration,children})=><Sequence from={from} durationInFrames={duration}>{children}</Sequence>;
const Scene:React.FC<{mode:number}> = ({mode})=>{
 const f=useCurrentFrame(); const t=f/FPS;
 const walk=mode===0? t*5 : mode===1? (t<1.6?t*5:8):mode===2? t*4: t*5;
 const x=mode===0? -2.2+Math.min(2.2,t*1.15):mode===1?0.2:mode===2? 1.0+Math.sin(t*1.2)*0.08:Math.max(-1.4,1.2-t*0.7);
 const mood=mode===0?"worry":mode===1?(t<1.4?"shock":"worry"):mode===2?"angry":"grin";
 const arms=mode===0?"up":mode===1?"head":mode===2?"up":"up";
 return <AbsoluteFill style={{background:mode===3?"#172b35":"#101827"}}>
  <ThreeCanvas width={720} height={1280} camera={{fov:58,position:[0,3.2,10],near:0.1,far:100}} gl={{antialias:true}}>
   <color attach="background" args={[mode===3?"#253b42":"#111b2a"]}/>
   <Lights warm={mode===3?"#ffd28a":"#9dc9ff"}/>
   <Floor kind="tile" a={mode===1?"#33434a":"#26333b"} b="#18232d" w={28} d={28}/>
   <WallDoor z={-7} W={28} kind="plain" a={mode===3?"#53605b":"#26323d"} b="#202b35" base="#111820"/>
   {[-5,-3,3,5].map((q,i)=><React.Fragment key={i}><Ball p={[q,5+(i%2),-5]} r={1.4} color={mode===1?"#4c5558":"#394650"} s={[1.5,1.2,1.1]}/><Ball p={[q+0.4,2,-4.8]} r={0.75} color="#59616a"/></React.Fragment>)}
   <Glow p={[mode===3?0:4,5,-5.8]} r={mode===3?5:2.4} color={mode===3?"#ffd47a":"#e2a64a"} o={mode===3?0.5:0.18}/>
   <Dust t={t} area={[7,6,5]} color="rgba(210,225,235,.8)" n={18}/>
   {mode===1? <><Box p={[0,0.12,-0.5]} s={[9,.25,8]} color="#34515b"/><Box p={[0,1.2,-5.9]} s={[2.3,2.4,.5]} color="#202b35"/></>:null}
   {mode===2? <><Box p={[2.5,1.0,-2.5]} s={[1.4,2,.9]} color="#8a6c42"/><Cyl p={[2.5,2.25,-2.5]} rt={.08} h={.5} color="#c5a66b"/></>:null}
   <Person p={[x,mode===1?Math.sin(t*3)*.08:0,0]} h={3.8} look={hero} f={f} pose={{mood,walk,speed:mode===0?0.72:mode===3?0.4:0.12,arms,armK:mode===1?0.9:0.72,nerv:mode===1?0.9:0.18,sweat:mode===1?1:0,tilt:mode===1?Math.sin(t*8)*.035:0,lookX:mode===0?0.4:mode===2?-0.5:0}}/>
  </ThreeCanvas>
 </AbsoluteFill>;
};
const Overlay:React.FC<{text:string;sub?:string}> = ({text,sub})=><AbsoluteFill style={{justifyContent:"flex-end",alignItems:"center",paddingBottom:210,pointerEvents:"none"}}><div style={{fontFamily:"Arial",fontWeight:900,fontSize:47,color:"#fff",textAlign:"center",textShadow:"0 4px 16px #000",padding:"12px 24px",background:"rgba(4,9,18,.58)",borderRadius:18}}>{text}</div>{sub?<div style={{fontFamily:"Arial",fontWeight:700,fontSize:25,color:"#ffd36a",marginTop:16,textShadow:"0 3px 8px #000"}}>{sub}</div>:null}</AbsoluteFill>;
export const C1Survival:React.FC=()=> <AbsoluteFill style={{background:"#101827"}}>
 <Audio src={staticFile("mix.wav")} volume={0.72}/>
 <Shot from={0} duration={150}><Scene mode={0}/><Caption from={0}>HE HEARD SOMETHING BELOW</Caption><Overlay text="THE CAVE WAS COLLAPSING"/></Shot>
 <Shot from={150} duration={150}><Scene mode={1}/><Caption from={0}>THERE WAS NO WAY BACK</Caption><Overlay text="ROCKS FELL AROUND HIM" sub="ONE WRONG MOVE…"/></Shot>
 <Shot from={300} duration={150}><Scene mode={2}/><Caption from={0}>THEN HE SAW A SMALL OPENING</Caption><Overlay text="A TINY GAP. A LAST CHANCE."/></Shot>
 <Shot from={450} duration={150}><Scene mode={3}/><Caption from={0}>HE REFUSED TO GIVE UP</Caption><Overlay text="HE MADE IT OUT" sub="THEN LEFT A MARK TO GUIDE THE NEXT SURVIVOR"/></Shot>
 </AbsoluteFill>;
