// Places of the Vikram and Betaal series (Katha Kosh, Hindi): shamshan (burning ground), shamtree (the same with Betaal's old tree), chakra (the yogi's fire circle),
// mahal (palace pavilion), gaon (Indian village), nadi (river bank with steps), vindhya (the demon's rocks). First built for the English trial film of 24 Dec 2026. Same rules as history_sets.h, which includes this file.
#pragma once
namespace vb {
N skull(vec3 at, double turn, double s = 1) {
  Mat bone = surf("#e9e2cc", {.pattern = Pat::None}), hole = surf("#241c22", {.pattern = Pat::None}); auto g = group({mesh(sphereGeo(0.12, 16, 12), bone, {0, 0.13, 0}), box({0.12, 0.09, 0.1}, {0, 0.045, 0.05}, bone, {.r = 0.025}), mesh(coneGeo(0.016, 0.035, 5), hole, {0, 0.085, 0.112})});
  for (int e : {-1, 1}) g->add(mesh(sphereGeo(0.032, 10, 8), hole, {e * 0.044, 0.13, 0.098})); for (int i = -1; i <= 1; i++) g->add(box({0.006, 0.04, 0.008}, {i * 0.026, 0.03, 0.101}, hole)); g->pos = at; g->rot = euler(0, turn, 0); g->scl = vec3{1, 1, 1} * s; return g;
}
/** A dead, twisted tree: every limb is a bent tube that forks. */
void limb(N g, Mat bark, vec3 a, vec3 dir, double L, double r, int depth, rng& q) {
  vec3 side = normalize(vec3{q() - 0.5, (q() - 0.5) * 0.5, (q() - 0.5) * 0.7}), m = a + dir * (L * 0.5) + side * (L * 0.13), b = a + dir * L + vec3{0, -0.03 * L, 0};
  g->add(mesh(tubeGeo({a - dir * (r * 0.7), a + (m - a) * 0.5 + side * (L * 0.04), m, b}, r, depth > 2 ? 9 : 5, depth > 2 ? 12 : 6), bark)); g->add(mesh(coneGeo(r * 1.0, r * 5, 6), bark, b + dir * (r * 2.0), quat{})); if (depth <= 0) return;
  int n = 2 + (q() > 0.55); for (int i = 0; i < n; i++) { vec3 d = normalize(dir + vec3{(q() - 0.5) * 1.7, (q() - 0.32) * 1.0, (q() - 0.5) * 1.0}); limb(g, bark, a + (b - a) * (0.55 + 0.45 * q()), d, L * (0.58 + 0.2 * q()), r * 0.62, depth - 1, q); }
}
N bare(vec3 at, double h, double seed, int depth = 2) { N g = group(); rng q(seed * 97 + 5); Mat bark = surf("#4d4146", {.pattern = Pat::None, .rough = 1, .bump = 0.25, .bumpScale = 16}); limb(g, bark, at, normalize(vec3{(q() - 0.5) * 0.3, 1, 0}), h * 0.5, h * 0.045, depth, q); return g; }
/** The old tree: a fat hollow trunk, one long arm that reaches out to the right (Betaal hangs under KNOT), roots, hanging threads. */
const vec3 KNOT{1.05, 3.15, 0.15};
N oldTree(vec3 at) {
  N g = group(); rng q(12); Mat bark = surf("#5d4c4c", {.pattern = Pat::None, .rough = 1, .bump = 0.3, .bumpScale = 12}), dark = surf("#1c151b", {.pattern = Pat::None}), thread = surf("#6f5f52", {.pattern = Pat::None});
  g->add(mesh(tubeGeo({{-0.75, -0.2, 0}, {-0.7, 0.8, 0}, {-0.95, 1.8, 0}, {-0.7, 2.7, 0}, {-0.75, 3.6, 0}}, 0.40, 14, 26), bark)); for (int i = 0; i < 7; i++) { double a = i * 0.9 + 0.3; g->add(mesh(tubeGeo({{-0.75, 0.75, 0}, {-0.75 + std::cos(a) * 0.45, 0.28, std::sin(a) * 0.45}, {-0.75 + std::cos(a) * 1.05, -0.03, std::sin(a) * 1.0}}, 0.13, 8, 10), bark)); }
  g->add(mesh(tubeGeo({{-0.8, 2.6, 0}, {-0.2, 3.25, 0.05}, {0.5, 3.35, 0.12}, KNOT + vec3{0, 0.14, 0}, {1.75, 3.55, 0.1}, {2.3, 3.45, 0}}, 0.155, 11, 34), bark)); auto hole = mesh(sphereGeo(1, 14, 10), dark, {-0.72, 1.35, 0.34}); hole->scl = {0.15, 0.24, 0.1}; g->add(hole);
  limb(g, bark, {-0.75, 3.4, 0}, normalize(vec3{-0.8, 0.7, 0}), 1.7, 0.2, 3, q); limb(g, bark, {-0.7, 3.4, 0}, normalize(vec3{0.35, 1, -0.2}), 1.9, 0.21, 3, q); limb(g, bark, {1.7, 3.5, 0.1}, normalize(vec3{0.7, 0.7, 0}), 1.1, 0.10, 2, q); limb(g, bark, {0.3, 3.35, 0.1}, normalize(vec3{0.2, 1, 0.2}), 0.9, 0.08, 2, q);
  for (int i = 0; i < 11; i++) { double x = -0.3 + 0.23 * i; if (std::fabs(x - KNOT.x) < 0.45) continue; double y = 3.25, L = 0.4 + 1.2 * q(); g->add(mesh(tubeGeo({{x, y, 0.1}, {x + 0.03, y - L * 0.5, 0.1}, {x - 0.02, y - L, 0.12}}, 0.012, 5, 6), thread)); }
  g->pos = at; return g;
}
/** A small Indian temple tower with a lit door. */
N shikhara(vec3 at, double s, bool lit) {
  N g = group(); Mat stone = surf(lit ? "#a08a78" : "#d9b48a", {.pattern = Pat::Block, .w = 0.9, .h = 0.4}), gold = surf("#d9a63a"), door = lit ? flatPaint("#ff9a2e", 1.4) : flatPaint("#4a2c26"); g->add(box({4.6, 0.6, 4}, {0, 0.3, 0}, stone)); g->add(box({3.4, 2.6, 3}, {0, 1.9, 0}, stone)); g->add(box({3.9, 0.25, 3.5}, {0, 3.25, 0}, stone)); g->add(box({1.0, 1.7, 0.1}, {0, 1.45, 1.52}, door));
  for (int i = 0; i < 7; i++) { double k = 1 - std::pow(i / 7.0, 1.7) * 0.8; g->add(mesh(cylinderGeo(1.5 * k * 0.93, 1.62 * k, 0.5, 8), stone, {0, 3.6 + i * 0.52, 0})); g->add(mesh(cylinderGeo(1.72 * k, 1.72 * k, 0.09, 8), stone, {0, 3.4 + i * 0.52, 0})); }
  g->add(mesh(sphereGeo(0.42, 14, 10), gold, {0, 7.35, 0})); g->add(mesh(coneGeo(0.12, 0.8, 8), gold, {0, 7.95, 0})); g->pos = at; g->scl = vec3{1, 1, 1} * s; return g;
}
WorldP finish(WorldP w, N g, double farZ = -14) { w->add(bake(g)); w->nearShadow = {{0, 0.6, 0}, 12}; w->farShadow = {{0, 0, farZ}, 60, 220}; return w; }
/** The burning ground at midnight: bare trees, skulls, a pyre and a lit temple far behind. kind: 0 path, 1 old tree, 2 fire circle. */
WorldP cemetery(int kind, const std::string& time) {
  auto w = std::make_shared<World>(time == "dawn" ? "dawn" : "night"); w->sun({-0.45, 0.8, 0.55}); breathe(*w, {.place = "forest", .time = time == "dawn" ? "dawn" : "night", .strength = 0.75}); N g = group(); rng q(21); Mat grass = surf("#6f7f5e", {.pattern = Pat::Grass}), earth = surf("#9a8468", {.pattern = Pat::Dirt}), rock = surf("#8d8a96", {.pattern = Pat::Rock}), wood = surf("#5b4236", {.pattern = Pat::None});
  g->add(box({400, 0.4, 400}, {0, -0.2, 0}, grass)); if (kind == 0) g->add(box({120, 0.4, 3.2}, {0, -0.187, 0}, earth));
  for (int i = 0; i < 44; i++) { double s = 0.07 + 0.2 * q() * q(), x = -11 + 22 * q(), z = q() < 0.25 ? 1.0 + q() : -1.9 - 9 * q(); auto m = mesh(sphereGeo(1, 8, 6), rock, {x, s * 0.2, z}); m->scl = {s * 1.4, s * 0.85, s}; m->rot = euler(0, q() * 6, 0); g->add(m); }
  for (int i = 0; i < 16; i++) { double a = -1.15 + 2.3 * i / 15.0, d = 9 + 11 * q(); g->add(bare({std::sin(a) * d, 0, -std::cos(a) * d}, 4.6 + 3.5 * q(), i + 3, 2)); }
  for (auto& p : std::vector<vec3>{{-2.6, 0, -2.1}, {2.3, 0, -2.0}, {5.2, 0, -2.6}, {-6.2, 0, -2.4}, {0.4, 0, -3.4}}) g->add(skull(p, q() * 1.4 - 0.7, 1.15)); g->add(shikhara({6.5, 0, -19}, 1.15, true));
  if (kind == 1) g->add(oldTree({0, 0, -0.35}));
  if (kind == 2) {   // the yogi's ring: red ash, white lines, skulls with lamps
    g->add(mesh(cylinderGeo(3.1, 3.1, 0.03, 48), surf("#7a2430", {.pattern = Pat::Dirt}), {0, 0.012, -0.6})); Mat line_ = flatPaint("#f3e9d6"); for (double r : {3.0, 2.5}) g->add(mesh(torusGeo(r, 0.028, 6, 64), line_, {0, 0.03, -0.6}, euler(PI / 2, 0, 0)));
    for (int i = 0; i < 6; i++) { double a = i * PI / 3 + 0.26, b = a + 2 * PI / 3; g->add(bar({std::cos(a) * 2.5, 0.03, -0.6 + std::sin(a) * 2.5}, {std::cos(b) * 2.5, 0.03, -0.6 + std::sin(b) * 2.5}, 0.03, line_)); } for (int i = 0; i < 9; i++) { double a = PI + PI * i / 8.0; g->add(skull({std::cos(a) * 2.95, 0.02, -0.6 + std::sin(a) * 2.95}, -std::cos(a) * 0.9, 1.3)); }
    for (int i = 0; i < 9; i++) { double a = i * 0.7; g->add(bar({-0.5 + 0.12 * i, 0.10 + 0.05 * (i % 3), -1.5 + 0.35 * std::sin(a)}, {0.45 - 0.09 * i, 0.12 + 0.06 * (i % 2), -1.1 + 0.3 * std::cos(a)}, 0.13, wood, true)); } flame(*w, {0, 0.2, -1.3}, 1.75, 2); lamp(*w, {0, 1.3, -0.5}, "#ff8a35", 3.4, 8);
  }
  const vec3 P{-5.6, 0, -8.5}; for (int i = 0; i < 4; i++) for (int k = 0; k < 4; k++) g->add(i % 2 ? bar(P + vec3{-0.7, 0.14 + i * 0.2, -0.45 + k * 0.3}, P + vec3{0.7, 0.14 + i * 0.2, -0.45 + k * 0.3}, 0.17, wood, true) : bar(P + vec3{-0.45 + k * 0.3, 0.14 + i * 0.2, -0.7}, P + vec3{-0.45 + k * 0.3, 0.14 + i * 0.2, 0.7}, 0.17, wood, true)); flame(*w, P + vec3{0, 0.75, 0}, 1.5, 1);
  lamp(*w, P + vec3{0, 1.8, 1}, "#ff8a35", 5, 9); lamp(*w, {6.5, 2, -15.5}, "#ff9a45", 4, 7); lamp(*w, {kind == 1 ? -0.4 : 0.6, 2.2, 2.4}, "#ffb46a", kind == 1 ? 1.8 : 1.6, 6, false); return finish(w, g, -10);
}
/** The pavilion of the palace, open to the garden. */
WorldP palace(const std::string& time) {
  const bool night = time == "night"; auto w = std::make_shared<World>(night ? "night" : "golden"); if (!night) { w->look.sun.k *= 0.34; w->look.bounce.k *= 0.7; } w->sun({-0.55, 0.62, 0.65}); breathe(*w, {.place = "field", .time = night ? "night" : "day", .strength = 0.6}); N g = group(); rng q(8);
  Mat marble = surf("#f1dfc0", {.pattern = Pat::Paving, .w = 0.9, .h = 0.9}), wall_ = surf("#e8b98a"), trim = surf("#fbe9c8"), gold = surf("#eeb32f", {.rough = 0.45}), red = surf("#b3203a"), teal = surf("#1f8f8a"), grass = surf("#7f9c3c", {.pattern = Pat::Grass}), water = surf("#58b4d6", {.pattern = Pat::None, .rough = 0.3, .env = 0.3});
  g->add(box({300, 0.4, 300}, {0, -0.35, -30}, grass)); g->add(box({14, 0.3, 9}, {0, -0.15, 0}, marble)); g->add(box({2.2, 0.02, 9}, {0, 0.012, 0}, red)); for (int s : {-1, 1}) g->add(box({0.09, 0.024, 9}, {s * 1.0, 0.013, 0}, gold)); g->add(box({2.4, 0.06, 26}, {0, -0.13, -19}, water)); for (int s : {-1, 1}) g->add(box({0.35, 0.16, 26}, {s * 1.35, -0.1, -19}, trim));
  for (int k = -2; k <= 2; k++) {   // a row of scalloped arches
    const double cx = k * 2.7, R = 1.02, y0 = 2.35; Shape a; a.p = {{cx + R, 0}, {cx + 1.351, 0}, {cx + 1.351, 5.2}, {cx - 1.351, 5.2}, {cx - 1.351, 0}, {cx - R, 0}, {cx - R, y0 - 0.01}}; for (int i = 0; i <= 56; i++) { double u = i / 56.0, t = PI * (1 - u), r = R - 0.09 * std::fabs(std::sin(u * PI * 7)), tall = 1 + 0.32 * std::pow(std::sin(t), 6); a.p.push_back({cx + std::cos(t) * r, y0 + std::sin(t) * r * tall}); }
    g->add(mesh(extrudeGeo(a, {.depth = 0.35}), wall_, {0, 0, -3.6}));
    for (int s : {-1, 1}) { double x = cx + s * 1.35; if (s < 0 && k > -2) continue; g->add(mesh(latheGeo({{0.30, 0}, {0.30, 0.16}, {0.22, 0.24}, {0.19, 0.5}, {0.16, 1.6}, {0.15, 2.2}, {0.25, 2.4}, {0.30, 2.52}, {0.0, 2.52}}, 18), trim, {x, 0, -3.0})); for (double y : {0.52, 2.2}) g->add(mesh(torusGeo(0.18, 0.035, 8, 24), gold, {x, y, -3.0}, euler(PI / 2, 0, 0))); }
    g->add(box({2.7, 0.12, 0.08}, {cx, 4.35, -3.2}, gold)); for (int i = 0; i < 5; i++) g->add(mesh(sphereGeo(0.09, 10, 8), i % 2 ? teal : red, {cx - 1.08 + i * 0.54, 4.62, -3.22}));
  }
  for (int s : {-1, 1}) for (int i = 0; i < 3; i++) { double x = s * (2.05 + i * 0.12); g->add(mesh(tubeGeo({{x, 5.0, -2.75}, {x + s * 0.10, 3.4, -2.72}, {x + s * (0.45 - i * 0.05), 1.9, -2.72}, {x + s * 0.42, 0.1, -2.72}}, 0.13 - i * 0.015, 8, 18), i == 1 ? gold : red)); }
  auto seat = group({box({1.1, 0.5, 0.8}, {0, 0.25, 0}, gold, {.r = 0.05}), box({0.95, 0.16, 0.7}, {0, 0.56, 0.04}, red, {.r = 0.07}), box({1.1, 1.5, 0.14}, {0, 1.2, -0.38}, gold, {.r = 0.06}), box({0.8, 1.1, 0.1}, {0, 1.2, -0.31}, red, {.r = 0.05}), mesh(sphereGeo(0.12, 14, 10), gold, {-0.5, 2.0, -0.38}), mesh(sphereGeo(0.12, 14, 10), gold, {0.5, 2.0, -0.38}), mesh(sphereGeo(0.16, 14, 10), teal, {0, 2.05, -0.38})}); seat->pos = {-0.75, 0, -1.7}; g->add(seat);
  for (int s : {-1, 1}) for (int i = 0; i < 5; i++) g->add(tree({s * (3.0 + 2.0 * q()), -0.15, -8.0 - 5 * i}, {.h = 4.2 + 1.8 * q(), .seed = i * 2 + s + 3., .detail = 0.5})); g->add(shikhara({0.5, -0.15, -44}, 2.0, night)); if (night) lamp(*w, {-0.6, 2.4, 2.6}, "#ffb870", 1.9, 8, false); return finish(w, g);
}
WorldP outdoors(const std::string& time, const std::string& kind) {
  const bool night = time == "night" || time == "fire"; auto w = std::make_shared<World>(night ? "night" : time == "dusk" ? "dusk" : time == "dawn" ? "dawn" : time == "storm" ? "storm" : "country"); if (time == "dusk") w->look.sun.k *= 0.75; w->sun({-0.5, 0.75, 0.6}); breathe(*w, {.place = "field", .time = night ? "night" : time == "storm" ? "" : time, .weather = time == "storm" ? "rain" : "clear", .strength = 0.7});
  Place p; p.w = w; p.q = rng(kind.size() + 3); auto& q = p.q; Mat grass = surf("#83a03c", {.pattern = Pat::Grass}), earth = surf("#c39a68", {.pattern = Pat::Dirt}), mud = surf("#c98f5c"), mud2 = surf("#dba873"), straw = surf("#d6b35a", {.pattern = Pat::Planks, .w = 3, .h = 0.09}), dark = surf("#3a2620"), white = flatPaint("#f6ead2"), stone = surf("#cfa77c", {.pattern = Pat::Block, .w = 1.2, .h = 0.4});
  p.add(box({500, 0.4, 500}, {0, -0.2, 0}, grass));
  if (kind == "gaon") {
    p.add(box({5.4, 0.42, 50}, {0, -0.195, -18}, earth)); int i = 0; for (auto& h : std::vector<vec3>{{-3.7, 0, -5.5}, {3.8, 0, -7}, {-4.6, 0, -12}, {4.7, 0, -14}, {-5.2, 0, -20}}) { Mat m = i++ % 2 ? mud2 : mud; p.add(mesh(cylinderGeo(1.35, 1.4, 1.7, 20), m, h + vec3{0, 0.85, 0})); p.add(mesh(coneGeo(2.0, 1.5, 20), straw, h + vec3{0, 2.35, 0})); double s = h.x < 0 ? 1 : -1; p.add(box({0.7, 1.2, 0.1}, h + vec3{s * 0.35, 0.6, 1.36}, dark, {.rot = {0, s * 0.26, 0}})); p.add(mesh(cylinderGeo(1.415, 1.42, 0.10, 20), white, h + vec3{0, 0.35, 0})); }
    p.add(shikhara({1.6, 0, -30}, 1.0, night)); p.trees({{-8, 0, -15}, {9, 0, -18}, {-2.6, 0, -34}, {7, 0, -30}}, 5.5); p.hills("#8fa95a", -70, 10);
  } else if (kind == "nadi") {
    p.add(box({500, 0.05, 26}, {0, 0.03, -17}, surf(night ? "#2f5a86" : "#4aa3c4", {.pattern = Pat::None, .rough = 0.35, .env = 0.25}))); for (int k = 0; k < 4; k++) p.add(box({30, 0.5, 0.9}, {0, 0.02 - k * 0.11, -2.0 - k * 0.8}, stone)); p.add(box({30, 0.44, 5}, {0, -0.19, 0.4}, stone)); p.add(shikhara({-5.2, 0, -5.2}, 0.62, night)); p.add(shikhara({6.2, 0, -31}, 0.9, night)); p.add(shikhara({1.4, 0, -33}, 0.7, night));
    p.trees({{-9, 0, -32}, {10, 0, -33}, {-3, 0, -34}, {4.2, 0, -34}}, 5); p.hills("#8fa95a", -75, 10); for (int k = 0; k < 7; k++) { double x = (k - 3) * 1.1 + 0.3 * q(); p.add(mesh(sphereGeo(0.09, 10, 6), flatPaint("#e8862e", night ? 1.2 : 0.2), {x, 0.08, -5.6 - 2.4 * q()})); }
  } else {   // vindhya: bare rock, a cave
    Mat rk = surf("#8a7468", {.pattern = Pat::Rock}), rk2 = surf("#6f5d58", {.pattern = Pat::Rock}); p.add(box({500, 0.42, 60}, {0, -0.19, -22}, earth)); for (int s : {-1, 1}) for (int i = 0; i < 6; i++) { auto r = mesh(sphereGeo(1, 9, 7), i % 2 ? rk : rk2, {s * (3.6 + 1.6 * q() + i * 0.5), 0.8, -3.0 - i * 2.6}); r->scl = {1.5 + q(), 1.8 + 1.8 * q(), 1.5}; r->rot = euler(0, q() * 6, 0); p.add(r); }
    auto cave = mesh(sphereGeo(1, 14, 10), rk2, {0, 1.2, -16}); cave->scl = {6.5, 6.2, 4}; p.add(cave); auto hole = mesh(sphereGeo(1, 18, 12), flatPaint("#1c1218"), {0, 1.2, -12.9}); hole->scl = {1.9, 2.3, 1.2}; p.add(hole); for (int i = 0; i < 6; i++) p.add(bare({(i % 2 ? 1 : -1) * (3.0 + 3 * q()), 0, -5.0 - i * 2}, 4 + 2 * q(), i + 2., 2)); for (int s : {-1, 1}) p.add(skull({s * 1.7, 0, -2.4}, -s * 0.5, 1.5)); p.hills("#8a7a68", -60, 16);
  }
  if (night) { lamp(*w, {-0.6, 2.4, 2.6}, "#ffb870", 1.7, 7, false); w->lamps.push_back({{3.2, 2.2, -4.5}, hex("#ff9a45"), 1.6, 8}); } return finish(w, p.g, -16);
}
/** nullptr = not one of ours. */
WorldP place(const std::string& name, const std::string& time) { if (name == "shamshan") return cemetery(0, time); if (name == "shamtree") return cemetery(1, time); if (name == "chakra") return cemetery(2, time); if (name == "mahal") return palace(time); if (name == "gaon" || name == "nadi" || name == "vindhya") return outdoors(time, name); return nullptr; }
}  // namespace vb
