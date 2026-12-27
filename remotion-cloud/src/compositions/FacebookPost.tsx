import React from "react";
import {AbsoluteFill} from "remotion";

type Props = {title:string; background:string; accent:string};
export const FacebookPost: React.FC<Props> = ({title,background,accent}) => (
  <AbsoluteFill style={{background,justifyContent:"center",alignItems:"center",padding:100,fontFamily:"Arial, sans-serif",color:"#fff"}}>
    <div style={{position:"absolute",inset:42,border:`3px solid ${accent}`,opacity:.85}} />
    <div style={{width:110,height:10,background:accent,marginBottom:70}} />
    <div style={{fontSize:88,fontWeight:800,lineHeight:1.12,textAlign:"center",maxWidth:850}}>{title}</div>
    <div style={{position:"absolute",bottom:105,fontSize:24,letterSpacing:7,color:accent,fontWeight:700}}>A THOUGHT TO KEEP</div>
  </AbsoluteFill>
);
