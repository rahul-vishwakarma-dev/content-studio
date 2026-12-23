// Oops Ahoy brand art: two stills, "Banner" (2560x1440) and "Icon" (square, safe inside YouTube's circle). Drawn by render.json mode "art".
import React from "react";
import { AbsoluteFill, Composition, registerRoot } from "remotion";
import { Scene } from "./Scene";
import { Title } from "./Title";
import { BANNER, ICON } from "./layout";
const Banner: React.FC = () => <AbsoluteFill style={{ backgroundColor: "#cfe3f2" }}><Scene kind="banner" width={BANNER.w} height={BANNER.h} />
  <AbsoluteFill style={{ justifyContent: "center", alignItems: "center" }}><div style={{ transform: "translateX(28px)" }}><Title size={186} /></div></AbsoluteFill></AbsoluteFill>;
const Icon: React.FC = () => <Scene kind="icon" width={ICON} height={ICON} />;
registerRoot(() => <><Composition id="Banner" component={Banner} durationInFrames={1} fps={30} width={BANNER.w} height={BANNER.h} /><Composition id="Icon" component={Icon} durationInFrames={1} fps={30} width={ICON} height={ICON} /></>);
