import React from "react";
import {Composition, AbsoluteFill} from "remotion";
import {ThreeCanvas} from "@remotion/three";
import * as THREE from "three";
import {AmarnathScene} from "./scenes/Amarnath";
import {Titles} from "./scenes/Titles";

const W = 1080, H = 1920, FPS = 30, DUR = 11.2;
const Amarnath: React.FC = () => (
  <AbsoluteFill style={{background: "#000"}}>
    <ThreeCanvas width={W} height={H} shadows gl={{antialias: true, toneMapping: THREE.NoToneMapping, preserveDrawingBuffer: true}}
      camera={{fov: 40, near: 0.05, far: 900, position: [0, 5, 40]}}>
      <AmarnathScene />
    </ThreeCanvas>
    <Titles />
  </AbsoluteFill>
);
export const Root: React.FC = () => (
  <Composition id="Amarnath" component={Amarnath} width={W} height={H} fps={FPS} durationInFrames={Math.round(DUR * FPS) + 1} />
);
