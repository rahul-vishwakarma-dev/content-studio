// Oops Ahoy engine · compositions: Film (the film) and Sheet (only the frames listed in sheet.json, to look a film over before the full render).
import React from "react";
import { Composition, registerRoot, useCurrentFrame } from "remotion";
import { Film, C } from "./Film";
import { FPS, WIDTH, HEIGHT } from "./layout";
import SHEET from "./sheet.json";
const Whole: React.FC = () => <Film F={useCurrentFrame()} />;
const Sheet: React.FC = () => <Film F={(SHEET as number[])[useCurrentFrame()]} />;
registerRoot(() => <><Composition id="Film" component={Whole} durationInFrames={C.frames} fps={FPS} width={WIDTH} height={HEIGHT} /><Composition id="Sheet" component={Sheet} durationInFrames={SHEET.length} fps={FPS} width={WIDTH} height={HEIGHT} /></>);
