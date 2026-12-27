import React from "react";
import {AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig} from "remotion";

export const IntroVideo: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const titleProgress = spring({frame, fps, config:{damping:14, stiffness:100}});
  const subtitleOpacity = interpolate(frame,[70,100],[0,1],{extrapolateLeft:"clamp",extrapolateRight:"clamp"});
  const drift = interpolate(frame,[0,300],[0,-90]);
  return (
    <AbsoluteFill style={{background:"linear-gradient(145deg,#101827 0%,#243B55 55%,#141E30 100%)",color:"white",fontFamily:"Arial, sans-serif",justifyContent:"center",alignItems:"center",overflow:"hidden"}}>
      <div style={{position:"absolute",width:850,height:850,borderRadius:"50%",border:"2px solid rgba(255,255,255,.12)",transform:`translateY(${drift}px)`}} />
      <div style={{position:"absolute",width:620,height:620,borderRadius:"50%",border:"2px solid rgba(255,196,92,.2)",transform:`translateY(${-drift*.6}px)`}} />
      <div style={{fontSize:78,fontWeight:800,textAlign:"center",maxWidth:900,lineHeight:1.12,transform:`translateY(${interpolate(titleProgress,[0,1],[90,0])}px) scale(${interpolate(titleProgress,[0,1],[.86,1])})`,opacity:titleProgress}}>Mi primer video con Remotion</div>
      <div style={{marginTop:42,fontSize:34,letterSpacing:3,color:"#FFC45C",opacity:subtitleOpacity}}>CREADO EN LA NUBE</div>
      <div style={{position:"absolute",bottom:100,width:500,height:5,background:"rgba(255,255,255,.18)",borderRadius:20,overflow:"hidden"}}><div style={{height:"100%",width:`${(frame/299)*100}%`,background:"#FFC45C"}} /></div>
    </AbsoluteFill>
  );
};
