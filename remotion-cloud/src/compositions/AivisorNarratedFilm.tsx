import React from "react";
import {AbsoluteFill,Audio,Img,interpolate,Sequence,staticFile,useCurrentFrame,useVideoConfig} from "remotion";
import plan from "../../public/production/scene-plan.json";

type SceneData={id:string;start:number;end:number;text:string;title:string;visual_asset:string;asset_ready?:boolean;shot_size:string;camera_move:string};
const scenes=(plan as any).scenes as SceneData[];
const fps=30;
const duration=Math.max(1,Math.ceil((plan as any).duration_seconds*fps));

const SceneVisual:React.FC<{scene:SceneData;index:number}> = ({scene,index})=>{
 const frame=useCurrentFrame();
 const {width,height}=useVideoConfig();
 const total=Math.max(1,(scene.end-scene.start)*fps);
 const progress=Math.min(1,frame/total);
 const zoom=interpolate(progress,[0,1],[1.02,index%2===0?1.13:1.09]);
 const drift=interpolate(progress,[0,1],[-22,22]);
 const asset=scene.asset_ready?staticFile(scene.visual_asset):null;
 const direction=index%4;
 const transform=direction===0?"translateX("+drift+"px) scale("+zoom+")":direction===1?"translateY("+drift+"px) scale("+zoom+")":direction===2?"scale("+zoom+") rotate("+(progress*.35-.17)+"deg)":"translate("+(drift*.45)+"px,"+(-drift*.3)+"px) scale("+zoom+")";
 return <AbsoluteFill style={{background:"#07111d",overflow:"hidden",fontFamily:"Arial,Helvetica,sans-serif"}}>
  {asset?<Img src={asset} style={{position:"absolute",width:"100%",height:"100%",objectFit:"cover",transform,filter:"saturate(1.04) contrast(1.04)"}}/>:<AbsoluteFill style={{background:"radial-gradient(ellipse at 70% 35%,#31516a,#07111d 70%)"}}/>}
  <AbsoluteFill style={{background:"linear-gradient(90deg,#020711aa,transparent 75%),linear-gradient(0deg,#02071199,transparent 55%)"}}/>
  <div style={{position:"absolute",left:width*.055,top:height*.065,color:"#e2bd7c",fontSize:18,letterSpacing:6,fontWeight:800}}>AIVISOR / ORIGINAL STORY</div>
  <div style={{position:"absolute",left:width*.055,bottom:height*.07,color:"#ffffffb8",fontSize:15,letterSpacing:4}}>CHAPTER {String(index+1).padStart(2,"0")}</div>
  <div style={{position:"absolute",left:width*.055,bottom:height*.045,width:width*.89,height:3,background:"#ffffff35"}}><div style={{height:3,width:"100%",background:"#e2bd7c",transformOrigin:"left",transform:"scaleX("+progress+")"}}/></div>
 </AbsoluteFill>;
};

export const AivisorNarratedFilm:React.FC=()=>{
 return <AbsoluteFill style={{background:"#050b14"}}>
  <Audio src={staticFile("production/narration.mp3")} volume={1}/>
  <Audio src={staticFile("production/ambient-score.mp3")} volume={0.18}/>
  {scenes.map((s,i)=>{
   const from=Math.round(s.start*fps),len=Math.max(1,Math.round((s.end-s.start)*fps));
   return <Sequence key={s.id} from={from} durationInFrames={len}><SceneVisual scene={s} index={i}/></Sequence>;
  })}
 </AbsoluteFill>;
};
export const AIVISOR_DURATION=duration;
