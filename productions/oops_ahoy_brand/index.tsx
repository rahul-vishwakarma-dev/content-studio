// Oops Ahoy brand art: two stills, "Banner" (2560x1440) and "Icon" (square, safe inside YouTube's circle). Drawn by render.json mode "art".
import React from "react";
import { AbsoluteFill, Composition, registerRoot } from "remotion";
import { Scene } from "./Scene";
import { Title } from "./Title";
import { BANNER, ICON } from "./layout";
const Banner: React.FC = () => <AbsoluteFill style={{ backgroundColor: "#cfe3f2" }}><Scene kind="banner" width={BANNER.w} height={BANNER.h} />
  <AbsoluteFill style={{ justifyContent: "center", alignItems: "center" }}><Title size={196} /></AbsoluteFill></AbsoluteFill>;
const Icon: React.FC = () => <AbsoluteFill style={{ backgroundColor: "#19b3bd" }}>
  <svg viewBox="0 0 100 100" style={{ position: "absolute", inset: 0 }}><path d="M0 72 Q12.5 64 25 72 T50 72 T75 72 T100 72 V100 H0Z" fill="#0a8394" /></svg><Scene kind="icon" width={ICON} height={ICON} /></AbsoluteFill>;
registerRoot(() => <><Composition id="Banner" component={Banner} durationInFrames={1} fps={30} width={BANNER.w} height={BANNER.h} /><Composition id="Icon" component={Icon} durationInFrames={1} fps={30} width={ICON} height={ICON} /></>);
