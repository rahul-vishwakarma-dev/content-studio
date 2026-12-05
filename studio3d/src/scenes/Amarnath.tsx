import React, {useEffect, useLayoutEffect, useMemo, useState} from "react";
import * as THREE from "three";
import {useThree} from "@react-three/fiber";
import {Environment, useGLTF} from "@react-three/drei";
import {EffectComposer, Bloom, DepthOfField, Vignette, ToneMapping} from "@react-three/postprocessing";
import {ToneMappingMode} from "postprocessing";
import {staticFile, useCurrentFrame, useVideoConfig, delayRender, continueRender} from "remotion";
import {fbm, noise3, rng} from "../engine/noise";
import {cameraAt, CamKey} from "../engine/camera";
import {usePBR} from "../engine/materials";

// ---------------------------------------------------------------- shot plan (one continuous camera, ~11 s)
export const CAM: CamKey[] = [
  {t: 0.0, pos: [7.5, 5.2, 42], look: [0, 7.0, 0], fov: 42, focus: 42},    // establishing: snow slope, cliff, cave mouth
  {t: 3.3, pos: [2.2, 2.6, 12], look: [0, 2.2, -3], fov: 40, focus: 12},    // crane down toward the mouth
  {t: 6.0, pos: [0.4, 1.8, 0.8], look: [0, 1.6, -12], fov: 38, focus: 7},   // through the mouth, lanterns pass by
  {t: 8.6, pos: [0.1, 1.65, -10.5], look: [0, 1.2, -20.6], fov: 35, focus: 10},
  {t: 11.2, pos: [0.25, 1.5, -15.0], look: [0, 1.05, -20.6], fov: 33, focus: 5.6}, // push in, focus on the ice lingam
];
const LINGAM = new THREE.Vector3(0, 0, -20.6);
const TUNNEL_LEN = 26;

// ---------------------------------------------------------------- camera rig
const Rig: React.FC<{sec: number}> = ({sec}) => {
  const {camera} = useThree();
  useLayoutEffect(() => {
    const c = cameraAt(CAM, sec);
    camera.position.copy(c.pos);
    // subtle handheld breathing (deterministic)
    camera.position.x += noise3(sec * 0.35, 0, 0) * 0.05; camera.position.y += noise3(0, sec * 0.35, 0) * 0.04;
    camera.lookAt(c.look);
    (camera as THREE.PerspectiveCamera).fov = c.fov; (camera as THREE.PerspectiveCamera).updateProjectionMatrix();
  }, [sec, camera]);
  return null;
};

// ---------------------------------------------------------------- environment
// mouth of the cave (arch) in the cliff wall at z = 0
const MOUTH_W = 2.3, MOUTH_H = 2.5;
const inMouth = (x: number, y: number) => Math.abs(x) < MOUTH_W && y < MOUTH_H + Math.sqrt(Math.max(0, MOUTH_W * MOUTH_W - x * x)) * 0.62;

// rock material with snow settled on every upward-facing ledge (world-normal blend in the shader)
function snowy(mat: THREE.MeshStandardMaterial, amount = 0.55) {
  mat.onBeforeCompile = (sh) => {
    sh.vertexShader = sh.vertexShader.replace("#include <common>", "#include <common>\nvarying vec3 vWN;")
      .replace("#include <beginnormal_vertex>", "#include <beginnormal_vertex>\nvWN = normalize(mat3(modelMatrix) * objectNormal);");
    sh.fragmentShader = sh.fragmentShader.replace("#include <common>", "#include <common>\nvarying vec3 vWN;")
      .replace("#include <map_fragment>", `#include <map_fragment>
        float sn = smoothstep(${amount.toFixed(2)}, ${(amount + 0.18).toFixed(2)}, vWN.y);
        diffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.93, 0.95, 0.99), sn);`)
      .replace("#include <roughnessmap_fragment>", "#include <roughnessmap_fragment>\nroughnessFactor = mix(roughnessFactor, 0.8, smoothstep(0.55,0.75,vWN.y));");
  };
  return mat;
}

const Terrain: React.FC = () => {
  const snow = usePBR("snow_02", [70, 70], {color: new THREE.Color("#e8edf5"), roughness: 0.9});
  const geo = useMemo(() => {
    const g = new THREE.PlaneGeometry(420, 260, 320, 200); g.rotateX(-Math.PI / 2); g.translate(0, 0, 130);   // z: 0 .. 260 in front of the cliff
    const p = g.attributes.position as THREE.BufferAttribute;
    for (let i = 0; i < p.count; i++) {
      const x = p.getX(i), z = p.getZ(i);
      let h = fbm(x * 0.018, 0, z * 0.018) * 7 + fbm(x * 0.15, 3, z * 0.15) * 0.35;
      h += Math.max(0, Math.abs(x) - 30) * 0.45 * (0.8 + 0.4 * fbm(x * 0.02, 1, z * 0.02));   // valley sides
      const path = Math.exp(-Math.pow(x / 6, 2));
      h = h * (1 - 0.85 * path) + 0.25 * fbm(x * 0.5, 9, z * 0.5) * path;
      h *= Math.min(1, z / 6);                                                              // meets the cliff foot at y~0
      p.setY(i, h - 0.08);
    }
    g.computeVertexNormals();
    return g;
  }, []);
  return <mesh geometry={geo} material={snow} receiveShadow />;
};

// the mountain: a rugged vertical cliff with the cave mouth cut out, snowy ledges, and snow fields rising behind it
const Mountain: React.FC = () => {
  const rockBase = usePBR("rock_face_03", [14, 2.2], {color: new THREE.Color("#8f8a86")});
  const rock = useMemo(() => snowy(rockBase.clone() as THREE.MeshStandardMaterial, 0.62), [rockBase]);
  const snow = usePBR("snow_02", [40, 40], {color: new THREE.Color("#eef2f8")});
  const wall = useMemo(() => {
    const g = new THREE.PlaneGeometry(120, 17, 480, 100); g.translate(0, 7.0, 0);
    const p = g.attributes.position as THREE.BufferAttribute;
    for (let i = 0; i < p.count; i++) {
      const x = p.getX(i), y = p.getY(i);
      const d = Math.hypot(x / MOUTH_W, (y - 1.8) / 2.9);
      let z = fbm(x * 0.12, y * 0.12, 1) * 3.2 + fbm(x * 0.6, y * 0.6, 2) * 0.7 + fbm(x * 2.2, y * 2.2, 3) * 0.12;
      z += -y * 0.12 - Math.pow(Math.abs(x) / 60, 2) * 10 + Math.max(0, y - 14) * -0.9;                // leans back, curves away at the sides
      z += Math.exp(-Math.pow(Math.max(0, d - 1), 2) * 1.6) * 1.1;        // rock bulges out around the mouth (a frame)
      p.setZ(i, z);
    }
    // cut the arch out of the index buffer
    const idx = g.index!.array as ArrayLike<number>; const keep: number[] = [];
    for (let t = 0; t < idx.length; t += 3) {
      const cx = (p.getX(idx[t]) + p.getX(idx[t + 1]) + p.getX(idx[t + 2])) / 3, cy = (p.getY(idx[t]) + p.getY(idx[t + 1]) + p.getY(idx[t + 2])) / 3;
      if (!inMouth(cx, cy)) keep.push(idx[t], idx[t + 1], idx[t + 2]);
    }
    g.setIndex(keep); g.computeVertexNormals();
    return g;
  }, []);
  const top = useMemo(() => {   // snow fields climbing behind the cliff top toward high peaks
    const g = new THREE.PlaneGeometry(420, 320, 260, 200); g.rotateX(-Math.PI / 2); g.translate(0, 0, -162);
    const p = g.attributes.position as THREE.BufferAttribute;
    for (let i = 0; i < p.count; i++) {
      const x = p.getX(i), z = p.getZ(i), back = -z;
      let h = 12.5 + back * 0.32 + fbm(x * 0.012, 5, z * 0.012) * 40 * Math.min(1, back / 60) + fbm(x * 0.05, 6, z * 0.05) * 6;
      h += Math.pow(Math.max(0, fbm(x * 0.008, 8, z * 0.008)), 1.0) * 140 * Math.min(1, back / 120);   // peaks
      p.setY(i, h);
    }
    g.computeVertexNormals(); return g;
  }, []);
  return (<>
    <mesh geometry={wall} material={rock} castShadow receiveShadow />
    <mesh geometry={top} material={snow} receiveShadow castShadow />
  </>);
};

// scanned rocks dressing the approach and the chamber
const Rocks: React.FC = () => {
  const rf1 = useGLTF(staticFile("assets/models/rock_face_01/rock_face_01.gltf"));
  const rf2 = useGLTF(staticFile("assets/models/rock_face_02/rock_face_02.gltf"));
  const boulder = useGLTF(staticFile("assets/models/boulder_01/boulder_01.gltf"));
  const parts = useMemo(() => {
    const mk = (src: THREE.Object3D, pos: [number, number, number], rot: [number, number, number], s: number) => {
      const o = src.clone(true); o.position.set(...pos); o.rotation.set(...rot); o.scale.setScalar(s);
      o.traverse((m: any) => { if (m.isMesh) { m.castShadow = true; m.receiveShadow = true; m.material = snowy(m.material.clone(), 0.62); } });
      return o;
    };
    return [
      mk(rf1.scene, [-5.4, -0.3, 1.0], [0, 0.25, 0], 1.0),    // left jamb of the mouth
      mk(rf2.scene, [5.6, -0.2, 0.8], [0, -0.15, 0], 1.5),    // right jamb
      mk(rf1.scene, [-8.6, -0.4, 1.6], [0, 0.5, 0], 1.4),
      mk(rf2.scene, [6.4, -0.3, 1.2], [0, -0.4, 0], 1.9),
      mk(boulder.scene, [-3.0, -0.15, 5.0], [0, 0.6, 0], 1.7),
      mk(boulder.scene, [3.6, -0.2, 7.5], [0, 2.1, 0], 1.3),
      mk(boulder.scene, [-7.5, -0.2, 12], [0, 1.1, 0], 2.4),
      mk(boulder.scene, [2.4, -0.1, -17.6], [0, 1.0, 0], 1.0),
      mk(boulder.scene, [-2.6, -0.1, -19.4], [0, 2.6, 0], 1.2),
    ];
  }, [rf1, rf2, boulder]);
  return <>{parts.map((o, i) => <primitive key={i} object={o} />)}</>;
};

// cave tunnel: displaced open cylinder seen from inside, flat floor, widening into a dome chamber at the lingam
const Cave: React.FC = () => {
  const rock = usePBR("rock_face_03", [5, 9], {color: new THREE.Color("#7d746c"), side: THREE.BackSide});
  const geo = useMemo(() => {
    const g = new THREE.CylinderGeometry(1, 1, TUNNEL_LEN, 110, 180, true); g.rotateX(Math.PI / 2);
    const p = g.attributes.position as THREE.BufferAttribute;
    for (let i = 0; i < p.count; i++) {
      const x = p.getX(i), y = p.getY(i), zz = p.getZ(i); const z = zz - TUNNEL_LEN / 2 + 1.0;   // z: +1.0 .. -25
      const along = Math.max(0, -z) / TUNNEL_LEN;
      const chamber = Math.exp(-Math.pow((z - LINGAM.z) / 3.6, 2));
      const rough = Math.min(1, Math.max(0, -z) / 3);                                   // smooth near the mouth so it never shrinks inside the arch
      const r = 2.9 + 1.4 * along + 2.6 * chamber + rough * (fbm(x * 0.9, y * 0.9, z * 0.35) * 1.0 + fbm(x * 3, y * 3, z * 1.2) * 0.25);
      let X = x * r * 1.05, Y = y * r * 0.9 + r * 0.5;
      if (Y < 0) Y = -0.06 + Y * 0.04;
      p.setXYZ(i, X, Y, z);
    }
    g.computeVertexNormals();
    return g;
  }, []);
  const cap = useMemo(() => {   // back wall of the chamber (closes the tube)
    const g = new THREE.SphereGeometry(7.5, 80, 60, 0, Math.PI * 2, 0, Math.PI / 2); g.rotateX(-Math.PI / 2);
    const p = g.attributes.position as THREE.BufferAttribute;
    for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i), z = p.getZ(i); const n = 1 + fbm(x * 0.5, y * 0.5, z * 0.5) * 0.25;
      p.setXYZ(i, x * n * 1.05, Math.max(-0.06, y * n * 0.95 + 3.2), z * n * 0.6); }
    g.computeVertexNormals(); return g;
  }, []);
  return (<>
    <mesh geometry={geo} material={rock} receiveShadow castShadow />
    <mesh geometry={cap} material={rock} position={[0, 0, -24.2]} receiveShadow />
  </>);
};

// ---------------------------------------------------------------- ice lingam (the subject)
const IceLingam: React.FC<{sec: number}> = ({sec}) => {
  const frost = usePBR("snow_02", [3, 4]);
  const geo = useMemo(() => {
    const pts: THREE.Vector2[] = [];
    for (let i = 0; i <= 40; i++) {           // smooth rounded column, slightly wider at the base like a stalagmite
      const t = i / 40, y = t * 1.95;
      const r = (0.48 - 0.1 * t) * Math.sqrt(Math.max(0, 1 - Math.pow(Math.max(0, (t - 0.78) / 0.22), 2))) + (t < 0.06 ? (0.06 - t) * 3 : 0);
      pts.push(new THREE.Vector2(Math.max(0.001, r), y));
    }
    const g = new THREE.LatheGeometry(pts, 96);
    const p = g.attributes.position as THREE.BufferAttribute;
    for (let i = 0; i < p.count; i++) {
      const x = p.getX(i), y = p.getY(i), z = p.getZ(i);
      const n = 1 + fbm(x * 4, y * 2.2, z * 4) * 0.13 + fbm(x * 9, y * 0.7, z * 9) * 0.09 + noise3(x * 16, y * 10, z * 16) * 0.02;  // frozen drips (vertical streaks) and ripples
      p.setXYZ(i, x * n, y, z * n);
    }
    g.computeVertexNormals();
    return g;
  }, []);
  const glow = 0.85 + 0.15 * Math.sin(sec * 2.1) * Math.sin(sec * 0.7);
  return (
    <group position={LINGAM.toArray()}>
      <mesh geometry={geo} castShadow>
        <meshPhysicalMaterial color="#eef8ff" transmission={0.68} thickness={1.4} roughness={0.2} ior={1.31} normalMap={frost.normalMap} normalScale={new THREE.Vector2(0.6, 0.6)}
          attenuationColor={new THREE.Color("#a9dcff")} attenuationDistance={2.6} clearcoat={1} clearcoatRoughness={0.08}
          emissive={new THREE.Color("#3a7bd5")} emissiveIntensity={0.16 * glow} envMapIntensity={1.4} />
      </mesh>
      <pointLight position={[0, 0.9, 0]} intensity={6 * glow} distance={6} color="#9fd4ff" decay={2} />
      <pointLight position={[0.2, 1.4, -1.4]} intensity={14} distance={5} color="#7fbfff" decay={2} />{/* cool back light: glows through the ice */}
      <SnowMound />
      <Offerings />
    </group>
  );
};

const SnowMound: React.FC = () => {
  const snow = usePBR("snow_02", [3, 3], {color: new THREE.Color("#eef3f8")});
  const geo = useMemo(() => {
    const g = new THREE.CircleGeometry(1.7, 96, 0, Math.PI * 2); g.rotateX(-Math.PI / 2);
    const p = g.attributes.position as THREE.BufferAttribute;
    for (let i = 0; i < p.count; i++) { const x = p.getX(i), z = p.getZ(i), d = Math.hypot(x, z);
      p.setY(i, Math.max(0, 0.32 * (1 - d / 1.7)) + fbm(x * 3, 0, z * 3) * 0.05); }
    g.computeVertexNormals(); return g;
  }, []);
  return <mesh geometry={geo} material={snow} receiveShadow position={[0, -0.02, 0]} />;
};

// brass kalash + marigold petals at the base (scanned brass pot)
const Offerings: React.FC = () => {
  const pot = useGLTF(staticFile("assets/models/brass_pot_01/brass_pot_01.gltf"));
  const petals = useMemo(() => {
    const r = rng(7); const m = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.04, 0.04, 0.012, 10), new THREE.MeshStandardMaterial({color: "#ff8a00", roughness: 0.6, emissive: "#ff5a00", emissiveIntensity: 0.15}), 260);
    const o = new THREE.Object3D();
    for (let i = 0; i < 260; i++) { const a = r() * Math.PI * 2, d = 0.55 + r() * 0.75;
      o.position.set(Math.cos(a) * d, 0.2 * (1 - d / 1.7) + 0.03, Math.sin(a) * d); o.scale.set(1, 1, 0.8 + r() * 0.5); o.rotation.set((r() - 0.5) * 0.6, r() * 6, (r() - 0.5) * 0.6); o.updateMatrix(); m.setMatrixAt(i, o.matrix);
      m.setColorAt(i, new THREE.Color().setHSL(0.07 + r() * 0.05, 1, 0.45 + r() * 0.1)); }
    m.castShadow = true; return m;
  }, []);
  const k1 = useMemo(() => pot.scene.clone(true), [pot]);
  const k2 = useMemo(() => pot.scene.clone(true), [pot]);
  return (<>
    <primitive object={petals} />
    <primitive object={k1} position={[0.95, 0.12, 0.55]} scale={1.6} />
    <primitive object={k2} position={[-1.0, 0.1, 0.4]} scale={1.3} rotation={[0, 1.2, 0]} />
  </>);
};

// ---------------------------------------------------------------- hanging brass diya lanterns with flickering flames
const Lanterns: React.FC<{sec: number}> = ({sec}) => {
  const lan = useGLTF(staticFile("assets/models/brass_diya_lantern/brass_diya_lantern.gltf"));
  const spots = useMemo(() => [[-1.5, 3.0, -2.5], [1.6, 3.1, -6.2], [-1.6, 3.2, -9.8], [1.7, 3.3, -13.4], [-2.2, 3.6, -17.0], [2.3, 3.7, -17.8]] as [number, number, number][], []);
  const objs = useMemo(() => spots.map(() => lan.scene.clone(true)), [lan, spots]);
  return (<>{spots.map((s, i) => {
    const fl = 0.8 + 0.2 * noise3(sec * 9 + i * 13, i, 0) + 0.1 * noise3(sec * 23, i * 7, 1);
    const sway = Math.sin(sec * 1.3 + i) * 0.04;
    return (
      <group key={i} position={s} rotation={[sway, 0, sway * 0.6]}>
        <primitive object={objs[i]} scale={3.2} position={[0, 0, 0]} />
        <mesh position={[0.02, 3.6, 0]}><cylinderGeometry args={[0.008, 0.008, 6, 6]} /><meshStandardMaterial color="#3b2a1a" roughness={0.9} /></mesh>
        <mesh position={[0.14, -0.33, 0]} scale={[0.035, 0.07 * fl, 0.035]}>
          <sphereGeometry args={[1, 12, 12]} />
          <meshBasicMaterial color={new THREE.Color(4.5 * fl, 2.2 * fl, 0.6)} toneMapped={false} />
        </mesh>
        <pointLight position={[0.14, -0.25, 0]} intensity={5.5 * fl} distance={7} decay={2} color="#ffae55" />
      </group>);
  })}</>);
};

// ---------------------------------------------------------------- light shaft from a crack in the chamber roof
const Shaft: React.FC<{sec: number}> = ({sec}) => {
  const mat = useMemo(() => new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, fog: false,
    uniforms: {uT: {value: 0}},
    vertexShader: `varying vec2 vUv; varying vec3 vN; varying vec3 vV; void main(){ vUv=uv; vec4 mv = modelViewMatrix*vec4(position,1.0);
      vN = normalize(normalMatrix*normal); vV = normalize(-mv.xyz); gl_Position=projectionMatrix*mv; }`,
    // brightness falls off toward the silhouette (fresnel) and along the beam, with drifting dust bands -> reads as light in air, not a solid
    fragmentShader: `varying vec2 vUv; varying vec3 vN; varying vec3 vV; uniform float uT;
      void main(){ float face = pow(abs(dot(vN, vV)), 2.5); float fall = smoothstep(0.0, 0.35, vUv.y) * smoothstep(1.0, 0.7, vUv.y);
      float dust = 0.75 + 0.25 * sin(vUv.y * 22.0 + uT * 0.8) * sin(vUv.x * 40.0 - uT * 0.3);
      gl_FragColor = vec4(vec3(1.0, 0.85, 0.6) * face * fall * dust * 0.075, 1.0);} `,
  }), []);
  mat.uniforms.uT.value = sec;
  return (<group position={[0.45, 0, LINGAM.z]} rotation={[0, 0, 0.1]}>
    <mesh material={mat} position={[0, 4.2, 0]}><cylinderGeometry args={[0.25, 1.05, 8.4, 64, 1, true]} /></mesh>
  </group>);
};

// prayer flags strung across the mouth, fluttering in the wind
const Flags: React.FC<{sec: number}> = ({sec}) => {
  const cols = ["#1f5fbf", "#f4f4f0", "#c81e1e", "#1f8a3b", "#f2c11b"];
  const lines = useMemo(() => [
    {a: new THREE.Vector3(-7.5, 6.2, 1.6), b: new THREE.Vector3(7.8, 5.4, 1.4), n: 34, sag: 1.4},
    {a: new THREE.Vector3(-9.5, 4.2, 3.2), b: new THREE.Vector3(3.0, 7.6, 0.9), n: 28, sag: 1.0},
  ], []);
  const geo = useMemo(() => new THREE.PlaneGeometry(0.34, 0.42, 4, 4), []);
  return (<>{lines.map((L, li) => Array.from({length: L.n}, (_, i) => {
    const t = (i + 0.5) / L.n; const p = L.a.clone().lerp(L.b, t); p.y -= L.sag * 4 * t * (1 - t);
    const w = sec * 3.1 + i * 0.55 + li * 2;
    return (<mesh key={li + "-" + i} geometry={geo} position={[p.x, p.y - 0.22, p.z]} rotation={[0.25 * Math.sin(w), 0.5 * Math.sin(w * 0.8) + 0.2, 0.08 * Math.sin(w * 1.3)]} castShadow>
      <meshStandardMaterial color={cols[i % 5]} roughness={0.85} side={THREE.DoubleSide} />
    </mesh>);
  }))}</>);
};

// snowy deodar/pine trees on the slopes (procedural, instanced)
const Pines: React.FC = () => {
  const trees = useMemo(() => {
    const r = rng(11); const out: {x: number; z: number; s: number; y: number}[] = [];
    while (out.length < 70) { const x = (r() - 0.5) * 110, z = 4 + r() * 70; if (Math.abs(x) < 9 + z * 0.12) continue;
      const h = fbm(x * 0.018, 0, z * 0.018) * 7 + Math.max(0, Math.abs(x) - 30) * 0.45 * (0.8 + 0.4 * fbm(x * 0.02, 1, z * 0.02));
      out.push({x, z, s: 0.8 + r() * 1.1, y: h * Math.min(1, z / 6) - 0.2}); }
    return out;
  }, []);
  const green = useMemo(() => new THREE.MeshStandardMaterial({color: "#1f3424", roughness: 0.95}), []);
  const snowM = useMemo(() => new THREE.MeshStandardMaterial({color: "#eef3fa", roughness: 0.8}), []);
  const trunk = useMemo(() => new THREE.MeshStandardMaterial({color: "#3a2a1e", roughness: 1}), []);
  return (<>{trees.map((t, i) => (
    <group key={i} position={[t.x, t.y, t.z]} scale={t.s}>
      <mesh material={trunk} position={[0, 0.6, 0]} castShadow><cylinderGeometry args={[0.12, 0.18, 1.2, 6]} /></mesh>
      {[0, 1, 2, 3].map((k) => (<group key={k} position={[0, 1.1 + k * 1.05, 0]}>
        <mesh material={green} castShadow receiveShadow><coneGeometry args={[1.6 - k * 0.33, 1.9, 9]} /></mesh>
        <mesh material={snowM} position={[0, 0.18, 0]} castShadow><coneGeometry args={[(1.6 - k * 0.33) * 0.82, 1.2, 9]} /></mesh>
      </group>))}
    </group>))}</>);
};

// ---------------------------------------------------------------- snow / dust particles (deterministic positions)
const Particles: React.FC<{sec: number}> = ({sec}) => {
  const N = 2600;
  const base = useMemo(() => { const r = rng(42); const a = new Float32Array(N * 4);
    for (let i = 0; i < N; i++) { a[i * 4] = (r() - 0.5) * 60; a[i * 4 + 1] = r() * 22; a[i * 4 + 2] = -24 + r() * 74; a[i * 4 + 3] = r(); } return a; }, []);
  const geo = useMemo(() => { const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.BufferAttribute(new Float32Array(N * 3), 3)); return g; }, []);
  const p = geo.attributes.position as THREE.BufferAttribute;
  for (let i = 0; i < N; i++) {
    const sp = 0.35 + base[i * 4 + 3] * 0.5; const inside = base[i * 4 + 2] < 0;
    let y = base[i * 4 + 1] - sec * sp * (inside ? 0.08 : 1); y = ((y % 22) + 22) % 22; if (inside) y = 0.3 + (y / 22) * 4.2;
    p.setXYZ(i, base[i * 4] * (inside ? 0.06 : 1) + Math.sin(sec * 0.7 + i) * 0.3 + sec * 0.15, y, base[i * 4 + 2]);
  }
  p.needsUpdate = true;
  const dot = useMemo(() => { const c = document.createElement("canvas"); c.width = c.height = 64; const x = c.getContext("2d")!;
    const g = x.createRadialGradient(32, 32, 0, 32, 32, 32); g.addColorStop(0, "rgba(255,255,255,1)"); g.addColorStop(0.45, "rgba(255,255,255,.65)"); g.addColorStop(1, "rgba(255,255,255,0)");
    x.fillStyle = g; x.fillRect(0, 0, 64, 64); const t = new THREE.CanvasTexture(c); return t; }, []);
  return <points geometry={geo}><pointsMaterial size={0.07} map={dot} alphaTest={0.01} color="#ffffff" transparent opacity={0.75} sizeAttenuation depthWrite={false} /></points>;
};

// ---------------------------------------------------------------- whole scene
export const AmarnathScene: React.FC = () => {
  const frame = useCurrentFrame(); const {fps} = useVideoConfig();
  const sec = Math.max(0, frame - 1) / fps;   // frame 0 is a hidden pre-roll (Remotion captures it before the WebGL chain has drawn); the film starts at frame 1
  const c = cameraAt(CAM, sec);
  const focusPoint = c.pos.clone().add(c.look.clone().sub(c.pos).normalize().multiplyScalar(c.focus));
  const inside = Math.min(1, Math.max(0, (2 - c.pos.z) / 8));       // 0 outside .. 1 deep in the cave
  return (<>
    <Rig sec={sec} />
    <color attach="background" args={["#cfd8e6"]} />
    <fogExp2 attach="fog" args={[new THREE.Color().lerpColors(new THREE.Color("#e7cdb0"), new THREE.Color("#07090d"), inside), 0.0045 + inside * 0.035]} />
    <Environment files={staticFile("assets/hdri/qwantani_sunrise_puresky.hdr")} background={inside < 0.9} backgroundIntensity={0.8 - inside * 0.75} environmentIntensity={0.55 - inside * 0.42} />
    <directionalLight position={[60, 18, 25]} intensity={3.4 * (1 - inside * 0.7)} color="#ffcf9e" castShadow
      shadow-mapSize={[2048, 2048]} shadow-camera-left={-40} shadow-camera-right={40} shadow-camera-top={40} shadow-camera-bottom={-40} shadow-bias={-0.0004} />
    <hemisphereLight args={["#bcd3ff", "#2b2622", 0.25 * (1 - inside * 0.8)]} />
    <spotLight position={[0.9, 8.5, LINGAM.z + 0.2]} target-position={LINGAM.toArray()} angle={0.17} penumbra={0.55} intensity={220} distance={14} decay={2} color="#ffe2b8" castShadow shadow-mapSize={[1024, 1024]} />
    <Terrain />
    <Mountain />
    <Rocks />
    <Cave />
    <Lanterns sec={sec} />
    <IceLingam sec={sec} />
    <Shaft sec={sec} />
    <Flags sec={sec} />
    <Pines />
    <Particles sec={sec} />
    <EffectComposer multisampling={4}>
      <DepthOfField target={focusPoint} focalLength={0.02} bokehScale={3.2} />
      <Bloom luminanceThreshold={0.85} luminanceSmoothing={0.2} intensity={0.9} mipmapBlur />
      <ToneMapping mode={ToneMappingMode.ACES_FILMIC} />
      <Vignette offset={0.28} darkness={0.55} />
    </EffectComposer>
  </>);
};
