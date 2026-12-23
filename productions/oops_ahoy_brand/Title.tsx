// Oops Ahoy brand art · THE LETTERING: OOPS slips, AHOY floats (its O is a lifebuoy). Drawn in three passes so no letter's ink covers its neighbour.
import React, { useEffect, useState } from "react";
import { continueRender, delayRender } from "remotion";
import chango from "./font/Chango-Regular.ttf";
export const INK = "#2a1720";
export const useFont = () => { const [h] = useState(() => delayRender("title font"));
  useEffect(() => { new FontFace("Chango", `url(${chango})`).load().then((f) => { (document.fonts as unknown as { add: (f: FontFace) => void }).add(f); continueRender(h); }); }, [h]); };
type L = { c: string; r?: number; y?: number; x?: number };
const OOPS: L[] = [{ c: "O", r: -5, y: 2 }, { c: "O", r: 5, y: -4 }, { c: "P", r: -4, y: 0 }, { c: "S", r: 13, y: 10, x: 6 }];
const AHOY: L[] = [{ c: "A", r: -3, y: 2 }, { c: "H", r: 2, y: -3 }, { c: "O", r: 12, y: 1 }, { c: "Y", r: 4, y: -2 }];
type Pass = "drop" | "ink" | "fill";
const Buoy: React.FC<{ s: number; pass: Pass; ink: number }> = ({ s, pass, ink }) => { const r = s * 0.355, w = s * 0.29, q = (2 * Math.PI * r) / 8, o = { overflow: "visible" as const, display: "block" };
  if (pass !== "fill") return <svg width={s} height={s} style={o}><circle cx={s / 2} cy={s / 2} r={r} fill="none" stroke={INK} strokeWidth={w + ink} /></svg>;
  return <svg width={s} height={s} style={o}><circle cx={s / 2} cy={s / 2} r={r} fill="none" stroke="#fff6e6" strokeWidth={w} /><circle cx={s / 2} cy={s / 2} r={r} fill="none" stroke="#e8452c" strokeWidth={w} strokeDasharray={`${q} ${q}`} strokeDashoffset={q / 2} /></svg>; };
const Row: React.FC<{ ls: L[]; size: number; colors: [string, string]; buoy?: number }> = ({ ls, size, colors, buoy }) => {
  const ink = size * 0.13;
  return <div style={{ position: "relative", height: size * 0.79, width: "100%" }}>{(["drop", "ink", "fill"] as Pass[]).map((pass) => (
    <div key={pass} style={{ position: "absolute", inset: 0, top: pass === "drop" ? size * 0.06 : 0, display: "flex", justifyContent: "center", alignItems: "center", fontFamily: "Chango", fontSize: size, lineHeight: 1 }}>
      {ls.map((l, i) => { const t = `translate(${l.x ?? 0}px, ${((l.y ?? 0) * size) / 200}px) rotate(${l.r ?? 0}deg)`;
        if (i === buoy) return <span key={i} style={{ transform: t, margin: `0 ${size * 0.03}px` }}><Buoy s={size * 0.8} pass={pass} ink={ink} /></span>;
        return <span key={i} style={{ display: "inline-block", transform: t, margin: `0 ${size * 0.012}px`, ...(pass === "fill" ? { color: "transparent", backgroundImage: `linear-gradient(${colors[0]} 48%, ${colors[1]} 78%)`, WebkitBackgroundClip: "text", backgroundClip: "text" }
          : { color: INK, WebkitTextStroke: `${ink}px ${INK}`, strokeLinejoin: "round" as const }) }}>{l.c}</span>; })}
    </div>))}</div>;
};
export const Title: React.FC<{ size: number }> = ({ size }) => { useFont();
  return <div style={{ width: size * 4.4, display: "flex", flexDirection: "column", alignItems: "center" }}>
    <Row ls={OOPS} size={size} colors={["#ffe04a", "#ffb81c"]} />
    <div style={{ height: size * 0.05 }} />
    <Row ls={AHOY} size={size} colors={["#ffffff", "#ffe9cc"]} buoy={2} />
    <div style={{ marginTop: size * 0.13, background: "#a3223a", border: `${size * 0.03}px solid ${INK}`, borderRadius: size * 0.09, padding: `${size * 0.035}px ${size * 0.13}px ${size * 0.045}px`, fontFamily: "Chango", fontSize: size * 0.185, lineHeight: 1, color: "#fff6e6", whiteSpace: "nowrap", transform: "rotate(-1deg)" }}>Superstitions gone silly</div>
  </div>; };
