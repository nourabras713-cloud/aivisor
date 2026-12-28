import React from "react";
import {AbsoluteFill,Audio,Img,interpolate,Sequence,staticFile,useCurrentFrame,useVideoConfig} from "remotion";
import plan from "../../public/production/scene-plan.json";

type SceneData={id:string;start:number;end:number;text:string;title:string;visual_asset:string;asset_ready?:boolean;shot_size:string;camera_move:string};
const scenes=(plan as any).scenes as SceneData[];
const fps=30;
const duration=Math.max(1,Math.ceil((plan as any).duration_seconds*fps));

const SceneVisual:React.FC<{scene:SceneData;index:number}> = ({scene,index})=>{
 const f=useCurrentFrame(); const {width,height}=useVideoConfig();
 const scale=interpolate(f,[0,Math.max(1,(scene.end-scene.start)*fps)],[1.02,1.12],{extrapolateRight:"clamp"});
 const x=interpolate(f,[0,Math.max(1,(scene.end-scene.start)*fps)],[-18,18],{extrapolateRight:"clamp"});
 const hue=(index*47+208)%360;
 const colors=["#071827","#102d3c","#233a45","#17263c"];
 const bg=colors[index%colors.length];
 const asset=scene.asset_ready ? staticFile(scene.visual_asset) : null;
 return <AbsoluteFill style={{background:bg,overflow:"hidden",fontFamily:"Arial,Helvetica,sans-serif"}}>
  <div style={{position:"absolute",inset:-60,transform:`translateX(${x}px) scale(${scale})`,background:`radial-gradient(ellipse at ${25+(index*19)%60}% ${20+(index*13)%55}%, hsla(${hue},55%,48%,.48), transparent 48%), linear-gradient(135deg,${bg},#050b14)`}}/>
  <div style={{position:"absolute",inset:0,background:"linear-gradient(90deg,#02060bb8,transparent 72%),linear-gradient(0deg,#02060bd9,transparent 68%)"}}/>
  <div style={{position:"absolute",right:width*.07,top:height*.13,width:width*.46,height:height*.58,borderRadius:24,border:"1px solid #ffffff22",background:"linear-gradient(145deg,#ffffff12,#ffffff03)",boxShadow:"0 30px 90px #0006",overflow:"hidden"}}>
   {asset ? <Img src={asset} style={{width:"100%",height:"100%",objectFit:"cover"}}/> : <div style={{width:"100%",height:"100%",display:"flex",alignItems:"center",justifyContent:"center",padding:40,boxSizing:"border-box",color:"#ffffffaa",fontSize:22,letterSpacing:4,textAlign:"center"}}>SCENE ARTWORK PENDING</div>}
   <div style={{position:"absolute",inset:0,display:"flex",alignItems:"center",justifyContent:"center",color:"#ffffff55",fontSize:24,letterSpacing:5,fontWeight:700}}>ORIGINAL SCENE ASSET</div>
  </div>
  <div style={{position:"absolute",left:width*.075,top:height*.12,color:"#d7b77a",fontSize:18,letterSpacing:6,fontWeight:800}}>AIVISOR  /  STORY FILM</div>
  <div style={{position:"absolute",left:width*.075,top:height*.27,width:width*.46,color:"#fff",fontSize:Math.min(56,width*.033),fontWeight:800,lineHeight:1.12,textShadow:"0 5px 24px #0009"}}>{scene.title}</div>
  <div style={{position:"absolute",left:width*.075,bottom:height*.12,width:width*.36,height:4,background:"#ffffff30"}}><div style={{height:4,width:"100%",background:"#d7b77a",transformOrigin:"left",transform:`scaleX(${Math.min(1,f/Math.max(1,(scene.end-scene.start)*fps))})`}}/></div>
  <div style={{position:"absolute",right:width*.075,bottom:height*.09,color:"#ffffff88",fontSize:16,letterSpacing:3}}>SCENE {String(index+1).padStart(3,"0")}</div>
 </AbsoluteFill>;
};

export const AivisorNarratedFilm:React.FC=()=>{
 return <AbsoluteFill style={{background:"#050b14"}}>
  <Audio src={staticFile("production/narration.mp3")} volume={1}/>
  {scenes.map((s,i)=>{
    const from=Math.round(s.start*fps),len=Math.max(1,Math.round((s.end-s.start)*fps));
    return <Sequence key={s.id} from={from} durationInFrames={len}><SceneVisual scene={s} index={i}/></Sequence>;
  })}
 </AbsoluteFill>;
};
export const AIVISOR_DURATION=duration;
