import React from "react";
import {Composition, staticFile} from "remotion";
import {Katha, Cover, Props} from "./Video";

const calc = async ({props}: {props: Props}) => {
  const res = await fetch(staticFile("props.json"));
  const p = (await res.json()) as Props;
  return {durationInFrames: Math.ceil(p.duration * 30), props: p};
};

export const Root: React.FC = () => (
  <>
    <Composition id="Katha" component={Katha as any} width={1080} height={1920} fps={30} durationInFrames={300} defaultProps={{} as any} calculateMetadata={calc as any} />
    <Composition id="Cover" component={Cover as any} width={1080} height={1920} fps={30} durationInFrames={1} defaultProps={{} as any} calculateMetadata={calc as any} />
  </>
);
