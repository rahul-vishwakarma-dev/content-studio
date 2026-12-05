import React from "react";
import {AbsoluteFill, useCurrentFrame, useVideoConfig, staticFile, interpolate} from "remotion";
// Caption layer (reuses the Katha Kosh look: big Devanagari serif, gold edge). Lines are timed to the narration.
export const LINES: {t: number; e: number; text: string}[] = [
  {t: 0.15, e: 3.3, text: "हिमालय की इस गुफा में"},
  {t: 3.3, e: 6.6, text: "हर साल बर्फ़ से अपने आप शिवलिंग बनता है"},
  {t: 6.6, e: 11.2, text: "मान्यता है, यहीं महादेव ने माता पार्वती को अमर कथा सुनाई"},
];
export const Titles: React.FC = () => {
  const f = useCurrentFrame(); const {fps} = useVideoConfig(); const t = Math.max(0, f - 1) / fps;
  const l = LINES.find((x) => t >= x.t && t < x.e);
  if (!l) return null;
  const k = interpolate(t, [l.t, l.t + 0.25, l.e - 0.2, l.e], [0, 1, 1, 0], {extrapolateLeft: "clamp", extrapolateRight: "clamp"});
  return (
    <AbsoluteFill style={{justifyContent: "flex-end", alignItems: "center", paddingBottom: 330}}>
      <style>{`@font-face{font-family:KSerif;src:url(${staticFile("fonts/NotoSerifDevanagari-Bold.ttf")})}`}</style>
      <div style={{width: 940, textAlign: "center", fontFamily: "KSerif", fontSize: 74, lineHeight: 1.3, color: "#fff7e6", opacity: k,
        transform: `translateY(${(1 - k) * 16}px)`, textShadow: "0 0 18px rgba(0,0,0,.85), 0 3px 0 #3a1d05, 0 0 40px rgba(255,170,80,.35)"}}>{l.text}</div>
    </AbsoluteFill>
  );
};
