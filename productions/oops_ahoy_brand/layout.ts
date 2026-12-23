// Oops Ahoy brand art · LAYOUT as plain numbers. Metres on the deck: x = bow (towards the camera), y = up, z = starboard (screen left). Pixels are banner pixels.
export const D_SCALE = 0.5;
export const BARREL = { at: [0.5, 1.72] as [number, number], height: 0.9 };
export const barrelRadius = (y: number, H = BARREL.height) => { const u = Math.min(0.5, Math.max(-0.5, y / H - 0.5)), R = H * 0.34; return R * (1 - 0.56 * u * u); };
export const barrelLid = (H = BARREL.height) => H - 0.015;
export const barrelLidRadius = (H = BARREL.height) => barrelRadius(H, H) * 0.85;

/** YouTube banner: 2560x1440 is the TV picture, the middle 2560x423 the desktop strip, the middle 1546x423 what every phone shows (YouTube's 1235x338 at 2048x1152) */
export const BANNER = { w: 2560, h: 1440 }, SAFE = { w: 1546, h: 423 }, ICON = 1600;
export const CAPTAIN_AT: [number, number] = [1.3, 1.18], SAILOR_AT: [number, number] = [1.3, -1.13];
export const BANNER_CAM = { pos: [5.05, 1.2, 0] as const, target: [1.3, 1.515, 0] as const, fov: 46 };
export const ICON_CAM = { dist: 4, view: 1.12, up: 0.16 };   // metres; `view` = height of the picture at the head
