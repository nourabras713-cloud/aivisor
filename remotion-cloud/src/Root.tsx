import React from "react";
import {Composition} from "remotion";
import {IntroVideo} from "./compositions/IntroVideo";
import {VirtualPersona} from "./compositions/VirtualPersona";
import {VirtualPersonaLonely} from "./compositions/VirtualPersonaLonely";
import {VirtualPersonaDirect} from "./compositions/VirtualPersonaDirect";
import {FacebookPost} from "./compositions/FacebookPost";
import {VirtualPersonaReferenceStyle} from "./compositions/VirtualPersonaReferenceStyle";
import {MentalReset22} from "./compositions/MentalReset22";
import {AivisorNarratedFilm,AIVISOR_DURATION} from "./compositions/AivisorNarratedFilm";

export const RemotionRoot: React.FC = () => {
  return (
    <>
      <Composition id="AIVISOR_NARRATED_FILM" component={AivisorNarratedFilm} durationInFrames={AIVISOR_DURATION} fps={30} width={1920} height={1080} />
      <Composition id="IntroVideo" component={IntroVideo} durationInFrames={300} fps={30} width={1080} height={1920} />
      <Composition id="VirtualPersona" component={VirtualPersona} durationInFrames={2040} fps={30} width={1080} height={1920} />
      <Composition id="VirtualPersonaLonely" component={VirtualPersonaLonely} durationInFrames={2040} fps={30} width={1080} height={1920} />
      <Composition id="VirtualPersonaDirect" component={VirtualPersonaDirect} durationInFrames={810} fps={30} width={1080} height={1920} />
      <Composition id="VirtualPersonaReferenceStyle" component={VirtualPersonaReferenceStyle} durationInFrames={785} fps={30} width={1080} height={1920} />
      <Composition id="MentalReset22" component={MentalReset22} durationInFrames={660} fps={30} width={1080} height={1920} />
      <Composition id="FacebookPost1" component={FacebookPost} durationInFrames={1} fps={30} width={1080} height={1350} defaultProps={{title:"Small steps create big changes.", background:"#14213D", accent:"#FCA311"}} />
      <Composition id="FacebookPost2" component={FacebookPost} durationInFrames={1} fps={30} width={1080} height={1350} defaultProps={{title:"Your story is still being written.", background:"#264653", accent:"#E9C46A"}} />
      <Composition id="FacebookPost3" component={FacebookPost} durationInFrames={1} fps={30} width={1080} height={1350} defaultProps={{title:"Choose progress over perfection.", background:"#3D405B", accent:"#F2CC8F"}} />
    </>
  );
};
