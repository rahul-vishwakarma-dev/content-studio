import React, { useEffect, useMemo, useState } from "react";
import { AbsoluteFill, continueRender, delayRender, staticFile, useCurrentFrame } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { useThree } from "@react-three/fiber";
import * as THREE from "three";
import { World } from "./world";
import { update, redFlash, LINES, FRAMES, WIDTH, HEIGHT } from "./story";

const Inner: React.FC = () => {
  const F = useCurrentFrame(), { camera, scene, gl } = useThree();
  const w = useMemo(() => { gl.toneMapping = THREE.ACESFilmicToneMapping; gl.toneMappingExposure = 1.25; gl.shadowMap.enabled = true; gl.shadowMap.type = THREE.PCFSoftShadowMap; return new World(); }, [gl]);
  update(w, F, camera as THREE.PerspectiveCamera, scene);
  return <primitive object={w.root} dispose={null} />;
};
/** One word at a time, white with a black edge, the scary words in yellow or red. */
const Captions: React.FC = () => {
  const F = useCurrentFrame(), all = LINES.flat(), i = all.findIndex((x, n) => F >= x.f0 && F < (all[n + 1] && all[n + 1].f0 - x.f1 < 9 ? all[n + 1].f0 : x.f1 + 6));
  if (i < 0) return null;
  const x = all[i], t = F - x.f0, s = [.8, 1.1, 1.05][t] ?? 1, k = x.t.toLowerCase().replace(/[^a-z']/g, ""), c = ["never", "midnight"].includes(k) ? "#ffd83a" : ["knocked", "mom's"].includes(k) ? "#ff5548" : "#fff";
  return <div style={{ position: "absolute", left: 0, right: 0, top: HEIGHT * .655, textAlign: "center", fontFamily: "Cap", fontWeight: 900, fontSize: 118, color: c, transform: `scale(${s})`, WebkitTextStroke: "22px #0d0a14", paintOrder: "stroke fill", textShadow: "0 9px 0 #0d0a14", letterSpacing: 1 }}>{x.t.replace(/[.,]/g, "").toUpperCase()}</div>;
};
export const Film: React.FC = () => {
  const F = useCurrentFrame(), [h] = useState(() => delayRender("font")), r = redFlash(F);
  useEffect(() => { const f = new FontFace("Cap", `url(${staticFile("fonts/Montserrat-Variable.ttf")})`, { weight: "100 900" }); f.load().then((x) => { document.fonts.add(x); continueRender(h); }); }, [h]);
  return <AbsoluteFill style={{ background: "#0b1238" }}>
    <ThreeCanvas width={WIDTH} height={HEIGHT} shadows gl={{ antialias: true, preserveDrawingBuffer: true }} camera={{ fov: 50, near: .1, far: 900 }}><Inner /></ThreeCanvas>
    <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 46%, transparent 52%, #05030fb0 100%)" }} />
    {r > 0 && <AbsoluteFill style={{ background: "#ff2a1c", opacity: r * .45 }} />}
    <Captions />
  </AbsoluteFill>;
};
