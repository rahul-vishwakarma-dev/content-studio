import * as THREE from "three";
import {useMemo} from "react";
import {useTexture} from "@react-three/drei";
import {staticFile} from "remotion";
// PBR material library (Poly Haven CC0 scans). useTexture suspends until loaded, so no frame renders with missing textures.
export function usePBR(id: string, repeat: [number, number], opts: Partial<THREE.MeshStandardMaterialParameters> = {}) {
  const b = `assets/textures/${id}/`;
  const [map, normalMap, roughnessMap] = useTexture([staticFile(b + "Diffuse.jpg"), staticFile(b + "nor_gl.jpg"), staticFile(b + "Rough.jpg")]);
  return useMemo(() => {
    const ts = [map, normalMap, roughnessMap].map((t) => { const c = t.clone(); c.wrapS = c.wrapT = THREE.RepeatWrapping; c.repeat.set(...repeat); c.anisotropy = 8; c.needsUpdate = true; return c; });
    ts[0].colorSpace = THREE.SRGBColorSpace;
    return new THREE.MeshStandardMaterial({map: ts[0], normalMap: ts[1], roughnessMap: ts[2], roughness: 1, ...opts});
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [map, normalMap, roughnessMap]);
}
