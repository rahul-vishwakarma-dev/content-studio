import React from "react";
import { Composition, registerRoot } from "remotion";
import { Film } from "./Film";
import { FRAMES, FPS, WIDTH, HEIGHT } from "./layout";
registerRoot(() => <Composition id="Film" component={Film} durationInFrames={FRAMES} fps={FPS} width={WIDTH} height={HEIGHT} defaultProps={{ captions: true }} />);
