// Oops Ahoy engine · the pencils of the picture props: every picture is SVG on 100 x 100, flat colours, ink line from `svgOf`.

export const p = (d, f, x = "") => `<path d="${d}" fill="${f}" ${x}/>`, c = (x, y, r, f, e = "") => `<circle cx="${x}" cy="${y}" r="${r}" fill="${f}" ${e}/>`;
export const e = (x, y, a, b, f, r = 0, ex = "") => `<ellipse cx="${x}" cy="${y}" rx="${a}" ry="${b}" fill="${f}" transform="rotate(${r} ${x} ${y})" ${ex}/>`;
export const r = (x, y, w, h, f, q = 3, ex = "") => `<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${q}" fill="${f}" ${ex}/>`;
export const l = (d, w = 5, col = "#321D26") => `<path d="${d}" fill="none" stroke="${col}" stroke-width="${w}"/>`, NS = `stroke="none"`, dot = (x, y, q = 3.5) => c(x, y, q, "#321D26", NS);
export const t = (x, y, s, str, f = "#321D26", ex = "") => `<text x="${x}" y="${y}" font-size="${s}" font-weight="900" font-family="Arial Black, Arial, sans-serif" text-anchor="middle" lengthAdjust="spacingAndGlyphs" fill="${f}" stroke="none" ${ex}>${str}</text>`;
export const g = (tr, s) => `<g transform="${tr}">${s}</g>`;
