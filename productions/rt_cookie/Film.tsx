import React, { useEffect, useMemo, useState } from "react";
import { AbsoluteFill, continueRender, delayRender, staticFile, useCurrentFrame } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { useFrame, useThree } from "@react-three/fiber";
import * as THREE from "three";
import { EffectComposer } from "three/examples/jsm/postprocessing/EffectComposer.js";
import { RenderPass } from "three/examples/jsm/postprocessing/RenderPass.js";
import { GTAOPass } from "three/examples/jsm/postprocessing/GTAOPass.js";
import { UnrealBloomPass } from "three/examples/jsm/postprocessing/UnrealBloomPass.js";
import { OutputPass } from "three/examples/jsm/postprocessing/OutputPass.js";
import { World } from "./world";
import { update, redFlash, LINES, WIDTH, HEIGHT } from "./story";

/** the same random numbers in every browser tab, so the soft shading does not flicker between frames */
const seeded = <T,>(f: () => T): T => { const old = Math.random; let s = 7; Math.random = () => { s = (s * 16807) % 2147483647; return s / 2147483647; }; try { return f(); } finally { Math.random = old; } };
const Inner: React.FC = () => {
  const F = useCurrentFrame(), { camera, scene, gl } = useThree();
  const w = useMemo(() => { gl.toneMapping = THREE.ACESFilmicToneMapping; gl.toneMappingExposure = 1.0; gl.shadowMap.enabled = true; gl.shadowMap.type = THREE.PCFSoftShadowMap; return new World(); }, [gl]);
  const fx = useMemo(() => seeded(() => {   // soft contact shadows and a light glow around lamps and candles
    const size = gl.getDrawingBufferSize(new THREE.Vector2()), c = new EffectComposer(gl, new THREE.WebGLRenderTarget(size.x, size.y, { type: THREE.HalfFloatType, samples: 4 })); c.setPixelRatio(1); c.setSize(size.x, size.y); c.addPass(new RenderPass(scene, camera));
    const ao = new GTAOPass(scene, camera, size.x, size.y); ao.updateGtaoMaterial({ radius: .9, distanceExponent: 1.4, thickness: 1, scale: 1.15, samples: 12 }); ao.blendIntensity = .85; c.addPass(ao);
    c.addPass(new UnrealBloomPass(size.clone(), .13, .45, 1)); c.addPass(new OutputPass()); return c; }), [gl, scene, camera]);
  update(w, F, camera as THREE.PerspectiveCamera, scene);
  useFrame(() => fx.render(), 1);
  return <primitive object={w.root} dispose={null} />;
};
const YELLOW = ["midnight", "must", "hundred", "chicken", "cookie", "half", "bigger", "lonely", "us", "hide"], RED = ["monster", "empty", "knock", "knocks", "huge", "terrible"];
/** One word at a time, white with a black edge, the key words in yellow or red. */
const Captions: React.FC = () => {
  const F = useCurrentFrame(), all = LINES.flat(), i = all.findIndex((x, n) => F >= x.f0 && F < (all[n + 1] && all[n + 1].f0 - x.f1 < 5 ? all[n + 1].f0 : x.f1 + 3));
  if (i < 0) return null;
  const x = all[i], t = F - x.f0, s = [.8, 1.1, 1.05][t] ?? 1, k = x.t.toLowerCase().replace(/[^a-z']/g, ""), c = YELLOW.includes(k) ? "#ffd83a" : RED.includes(k) ? "#ff5548" : "#fff";
  return <div style={{ position: "absolute", left: 0, right: 0, top: HEIGHT * .67, textAlign: "center", fontFamily: "Cap", fontWeight: 900, fontSize: 118, color: c, transform: `scale(${s})`, WebkitTextStroke: "22px #0d0a14", paintOrder: "stroke fill", textShadow: "0 9px 0 #0d0a14", letterSpacing: 1 }}>{x.t.replace(/[.,!]/g, "").toUpperCase()}</div>;
};
const Scene: React.FC = () => { const F = useCurrentFrame(), r = redFlash(F); return <>
  <ThreeCanvas width={WIDTH} height={HEIGHT} shadows gl={{ antialias: false, preserveDrawingBuffer: true }} camera={{ fov: 50, near: .1, far: 900 }}><Inner /></ThreeCanvas>
  <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 46%, transparent 56%, #05030f90 100%)" }} />
  {r > 0 && <AbsoluteFill style={{ background: "#ff2a1c", opacity: r * .4 }} />}
  <Captions /></>; };
export const Film: React.FC = () => {   // the signs in the town are drawn with the caption font, so it loads first
  const [h] = useState(() => delayRender("font")), [ok, setOk] = useState(false);
  useEffect(() => { const f = new FontFace("Cap", `url(${staticFile("fonts/Montserrat-Variable.ttf")})`, { weight: "100 900" }); f.load().then((x) => { document.fonts.add(x); setOk(true); }); }, []);
  useEffect(() => { if (ok) continueRender(h); }, [ok, h]);
  return <AbsoluteFill style={{ background: "#0b1238" }}>{ok && <Scene />}</AbsoluteFill>;
};
