// The one place where output size is set. The canvas is allocated at exactly this many pixels and every
// line, leaf and letter is rasterised straight onto it. Nothing downstream resizes the picture.
export const RENDER = { resolution_x: 1080, resolution_y: 1920, resolution_percentage: 100, fps: 30 };
