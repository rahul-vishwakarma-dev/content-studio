// Oops Ahoy engine · the pencils of the picture props: every picture is SVG on 100 x 100, flat colours, ink line from `svgOf`.
export type Pic = [number, number, number, string];
export const p = (d: string, f: string, x = "") => `<path d="${d}" fill="${f}" ${x}/>`, c = (x: number, y: number, r: number, f: string, e = "") => `<circle cx="${x}" cy="${y}" r="${r}" fill="${f}" ${e}/>`;
export const e = (x: number, y: number, a: number, b: number, f: string, r = 0, ex = "") => `<ellipse cx="${x}" cy="${y}" rx="${a}" ry="${b}" fill="${f}" transform="rotate(${r} ${x} ${y})" ${ex}/>`;
export const r = (x: number, y: number, w: number, h: number, f: string, q = 3, ex = "") => `<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${q}" fill="${f}" ${ex}/>`;
export const l = (d: string, w = 5, col = "#321D26") => `<path d="${d}" fill="none" stroke="${col}" stroke-width="${w}"/>`, NS = `stroke="none"`, dot = (x: number, y: number, q = 3.5) => c(x, y, q, "#321D26", NS);
export const t = (x: number, y: number, s: number, str: string, f = "#321D26", ex = "") => `<text x="${x}" y="${y}" font-size="${s}" font-weight="900" font-family="Arial Black, Arial, sans-serif" text-anchor="middle" lengthAdjust="spacingAndGlyphs" fill="${f}" stroke="none" ${ex}>${str}</text>`;
export const g = (tr: string, s: string) => `<g transform="${tr}">${s}</g>`;
