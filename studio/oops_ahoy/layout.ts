// Oops Ahoy engine · numbers shared by the set and the characters. Metres on the deck: x = bow (towards the camera), y = up, z = starboard (screen left).
export const FPS = 30, WIDTH = 1080, HEIGHT = 1920;
export const D_SCALE = 0.5;   // 1 D (head width) in metres
export const m2D = (m: number) => m / D_SCALE;
export const BARREL = { at: [-0.35, 1.3] as [number, number], height: 0.9 };
export const barrelRadius = (y: number, H = BARREL.height) => { const u = Math.min(0.5, Math.max(-0.5, y / H - 0.5)), R = H * 0.34; return R * (1 - 0.56 * u * u); };
export const barrelLid = (H = BARREL.height) => H - 0.015;
export const barrelLidRadius = (H = BARREL.height) => barrelRadius(H, H) * 0.85;
export const MAST: [number, number] = [-0.75, 0];
/** places on deck, [x, z]; L is screen left */
export const SLOTS: Record<string, [number, number]> = { C: [1.0, 0], L: [1.0, 0.55], R: [1.0, -0.55], LL: [0.95, 1.02], RR: [0.95, -1.02], BL: [0.1, 0.7], BR: [0.1, -0.7], B: [-0.05, 0], F: [1.7, 0], FL: [1.6, 0.42], FR: [1.6, -0.42], offL: [0.9, 1.95], offR: [0.9, -1.95], MAST: [-0.75, -0.5], H: [-3.2, 0], HL: [-3.2, 1.0], HR: [-3.2, -1.0] };
