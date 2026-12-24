// One program for every history film: it plays film.txt (written by studio/history/compile.py from the story and the recorded voice). HK_FILM = path of film.txt, HK_CAST = the costumes, HK_PICS = folder of picture props (<name>.rgba).
//   S name from to place time seed  px py pz  lx ly lz  fov creep    a shot; what follows belongs to it, times count from its start
//   A name x y z h                                                   somebody (index = order inside the shot)
//   K who t dur ease key=value ...                                   acting: face pose gaze=x,y yaw tilt lean pop sweat shake gripL=x,y,z gripR=.. at=x,y,z walk=1 talk
//   O who t dur dx dy spin                                           lifts, moves or turns (degrees) the whole figure;   V who t 0|1   shows or hides him
//   P pic w h gx gy x y z flip shadow                                a picture prop; its grip point (0..1) stands at x y z
//   M t dur kind value...                                            what the last prop does: pop drop rise in to out bob shake sway spin roll show hide scale
//   F kind t x y z size                                              star flash shake dark poof fire torch light
//   W from to text                                                   caption (film time)
#include "history_sets.h"
#include <cstring>
namespace {
using Ws = std::vector<std::string>;
struct Rec { char k; Ws a; double n(size_t i, double d = 0) const { return i < a.size() ? std::stod(a[i]) : d; } };
struct ShotRec { std::string name, place, time; double from, to, seed; vec3 p, l; double fov, creep; std::vector<Rec> r; };
std::string env(const char* n) { const char* s = getenv(n); if (!s) throw std::runtime_error(std::string("set ") + n); return s; }
std::vector<double> nums(const std::string& s) { std::vector<double> o; std::stringstream q(s); std::string x; while (std::getline(q, x, ',')) o.push_back(std::stod(x)); return o; }
vec3 v3(const std::string& s) { auto n = nums(s); return {n.at(0), n.at(1), n.at(2)}; }

const char* tint(const std::string& t) { return t == "night" ? "#a9b2dc" : t == "fire" ? "#e2b491" : t == "dusk" ? "#ffe0c4" : t == "dawn" ? "#ffe9dc" : t == "storm" ? "#bcc6d6" : "#ffffff"; }
Tex picture(const std::string& name) {
  static std::map<std::string, Tex> all; if (all.count(name)) return all[name];
  std::ifstream f(env("HK_PICS") + "/" + name + ".rgba", std::ios::binary); if (!f) throw std::runtime_error("no picture called " + name); int32_t d[2]; f.read((char*)d, 8); auto px = std::make_shared<std::vector<uint8_t>>((size_t)d[0] * d[1] * 4); f.read((char*)px->data(), px->size());
  return all[name] = tex(d[0], d[1], [px](Canvas& c) { std::memcpy(c.px.data(), px->data(), px->size()); });   // premultiplied, first row = top
}
Tex softSpot() { static Tex t = tex(128, 128, [](Canvas& c) { Gradient g = c.createRadialGradient(64, 64, 4, 64, 64, 62); g.addColorStop(0, "rgba(38,20,40,.55)").addColorStop(0.6, "rgba(38,20,40,.32)").addColorStop(1, "rgba(38,20,40,0)"); c.fillStyle(Paint(g)); c.fillRect(0, 0, 128, 128); }); return t; }
double back(double u) { u = clamp(u); double s = 1.9, q = u - 1; return q * q * ((s + 1) * q + s) + 1; }

struct Act { double t, dur; std::string kind; std::vector<double> v; };
void addProp(World& w, const Rec& r, std::vector<Act> acts, const std::string& time) {
  const double W = r.n(1), H = r.n(2), gx = r.n(3), gy = r.n(4); const vec3 at{r.n(5), r.n(6), r.n(7)}; const bool flip = r.n(8) > 0, shadow = r.n(9) > 0;
  auto turn = group(), all = group({turn}); turn->dynamic = all->dynamic = true; auto card = mesh(planeGeo(W, H), surf(tint(time), {.pattern = Pat::None, .side = Side::Double, .map = picture(r.a[0]), .local = true, .blend = Blend::Alpha, .depthWrite = false, .unlit = true, .fog = false, .key = r.a[0] + time}), {(flip ? -1 : 1) * W * (0.5 - gx), H * (gy - 0.5), 0});
  if (flip) card->scl = {-1, 1, 1}; card->cast = card->receive = false; card->order = 8; card->dynamic = true; turn->add(card); w.add(all); N spot;
  if (shadow) { spot = mesh(planeGeo(W * 1.05, W * 0.42), surf("#ffffff", {.pattern = Pat::None, .map = softSpot(), .blend = Blend::Alpha, .depthWrite = false, .unlit = true, .fog = false, .key = "spot"}), {0, 0, 0}, euler(-PI / 2, 0, 0)); spot->cast = spot->receive = false; spot->order = 2; spot->dynamic = true; w.add(spot); }
  bool hidden = false; for (auto& a : acts) if (a.kind == "pop" || a.kind == "drop" || a.kind == "rise" || a.kind == "in" || a.kind == "show") hidden = true;
  w.tick([=](double t, World&) {
    vec3 p = at; double s = 1, sx = 1, sy = 1, rot = 0; bool on = !hidden;
    for (auto& a : acts) { const double u = t - a.t, k = clamp(u / std::max(1e-3, a.dur)); auto v = [&](size_t i, double d) { return i < a.v.size() ? a.v[i] : d; };
      if (a.kind == "bob") { p.y += v(0, 0.04) * std::sin(t * 3.1 + at.x * 3); rot += 0.03 * std::sin(t * 2.3); continue; } if (a.kind == "sway") { rot += v(0, 0.09) * std::sin(t * 2.6 + at.x); continue; } if (a.kind == "beat") { s *= 1 + 0.07 * std::sin(t * 9); continue; }
      if (u < 0) continue;
      if (a.kind == "show") on = true; else if (a.kind == "hide") on = false;
      else if (a.kind == "pop") { on = true; s *= std::max(0.001, back(k)); }
      else if (a.kind == "drop") { on = true; const double f = 0.36; if (u < f) p.y += 3.6 * (1 - (u / f) * (u / f)); else { double q = std::exp(-8 * (u - f)) * std::cos(26 * (u - f)); sy *= 1 - 0.20 * q; sx *= 1 + 0.12 * q; } }
      else if (a.kind == "rise") { on = true; p.y -= H * 1.1 * (1 - ease(k, "out")); }
      else if (a.kind == "in") { on = true; p = p + vec3{v(0, 3), v(1, 0), 0} * (1 - ease(k, "out")); }
      else if (a.kind == "to" || a.kind == "out") { p = p + vec3{v(0, 3), v(1, 0), 0} * ease(k, a.kind == "out" ? "in" : "inOut"); if (a.kind == "out" && k >= 1) on = false; }
      else if (a.kind == "throw") { p = p + vec3{v(0, 1) * k, v(1, 0) * k + 4 * v(2, 0.7) * k * (1 - k), 0}; rot -= 9 * k * (v(0, 1) > 0 ? 1 : -1); }
      else if (a.kind == "shake") { const double q = k < 1 ? std::sin(PI * k) : 0; rot += 0.09 * q * std::sin(t * 46); p.x += 0.02 * q * std::sin(t * 61); }
      else if (a.kind == "spin") rot -= v(0, 1) * 2 * PI * ease(k, "inOut"); else if (a.kind == "tip") rot -= v(0, 1.5) * (k < 1 ? k * k : 1); else if (a.kind == "scale") s *= lerp(1, v(0, 1.4), ease(k, "inOut"));
      else throw std::runtime_error("props cannot " + a.kind); }
    all->visible = on; all->pos = p; all->scl = {s * sx, s * sy, s}; turn->rot = euler(0, 0, rot); if (spot) { spot->visible = on; double q = clamp(1 - (p.y - at.y) * 0.4, 0.1, 1); spot->pos = {p.x + (flip ? -1 : 1) * W * (0.5 - gx), at.y + 0.02, p.z - 0.02}; spot->scl = vec3{1, 1, 1} * (q * s); }
  });
}
void puff(World& w, vec3 at, double t0, double size) { Mat m = surf("#fbf4e6", {.pattern = Pat::None, .local = true}); rng q(at.x * 31 + t0 * 7 + 4); for (int i = 0; i < 11; i++) { auto n = mesh(sphereGeo(0.17 * size, 12, 9), m); n->dynamic = true; n->cast = false; w.add(n); double a = i * 2.4, r = 0.35 + 0.35 * q(), up = q(); w.tick([=](double t, World&) { double u = (t - t0) / 0.75; n->visible = u > 0 && u < 1; double k = 1 - (1 - u) * (1 - u); n->pos = at + vec3{std::cos(a) * r * k, 0.15 + (0.9 * up + 0.25) * k, std::sin(a) * r * 0.4 * k + 0.25} * size; n->scl = vec3{1, 1, 1} * std::max(0.01, (0.5 + 1.1 * k) * (1 - u * u * u)); }); } }

WorldP play(const ShotRec& S) {
  auto w = makePlace(S.place, S.time, S.seed); std::vector<std::shared_ptr<Actor>> who; std::vector<N> stand; struct Lift { double t, dur, x, y, spin; }; std::vector<std::shared_ptr<std::vector<Lift>>> lifts; std::vector<std::pair<double, double>> shakes;
  for (size_t i = 0; i < S.r.size(); i++) { const Rec& r = S.r[i];
    if (r.k == 'A') { auto L = std::make_shared<std::vector<Lift>>(); auto spin = [L](double t) { double s = 0; for (auto& q : *L) s = lerp(s, q.spin, ease(clamp((t - q.t) / std::max(1e-3, q.dur)), "inOut")); return s; }; bool turns = false; int me = (int)who.size(); for (auto& q : S.r) if (q.k == 'O' && (int)q.n(0) == me) { L->push_back({q.n(1), q.n(2), q.n(3), q.n(4), q.n(5)}); if (q.n(5)) turns = true; }
      ActorOpt o{.at = {r.n(1), r.n(2), r.n(3)}, .turn = 0.9, .h = r.n(4, 1), .groundShadow = L->empty()}; if (turns) o.spin = spin; auto a = w->keep(std::make_shared<Actor>(r.a[0], o)); auto g = group({a->node}); g->dynamic = true; w->add(g); who.push_back(a); stand.push_back(g); lifts.push_back(L);
      if (!L->empty()) w->tick([=](double t, World&) { double x = 0, y = 0; for (auto& q : *L) { double k = ease(clamp((t - q.t) / std::max(1e-3, q.dur)), "inOut"); x = lerp(x, q.x, k); y = lerp(y, q.y, k); } g->pos = {x, y, 0}; }); }
    else if (r.k == 'K') { Key k{.t = r.n(1), .dur = r.n(2), .ease = r.a[3]}; for (size_t j = 4; j < r.a.size(); j++) { auto e = r.a[j].find('='); std::string n = r.a[j].substr(0, e), v = r.a[j].substr(e + 1);
        if (n == "face") k.face = v; else if (n == "pose") k.pose = v; else if (n == "gaze") { auto q = nums(v); k.gaze = vec2{q[0], q[1]}; } else if (n == "yaw") k.yaw = std::stod(v); else if (n == "pitch") k.pitch = std::stod(v); else if (n == "tilt") k.tilt = std::stod(v); else if (n == "lean") k.lean = std::stod(v); else if (n == "pop") k.pop = std::stod(v); else if (n == "sweat") k.sweat = std::stod(v); else if (n == "shake") k.shake = std::stod(v);
        else if (n == "gripL") k.gripL = v3(v); else if (n == "gripR") k.gripR = v3(v); else if (n == "at") k.at = v3(v); else if (n == "walk") k.walk = 1; else if (n == "talk") k.talk = v; else if (n == "eyes") k.eyes = v; else if (n == "mouth") k.mouth = v; else throw std::runtime_error("no key called " + n); }
      who.at((size_t)r.n(0))->key(k); }
    else if (r.k == 'V') { auto g = stand.at((size_t)r.n(0)); const double t0 = r.n(1); const bool on = r.n(2) > 0; if (on && t0 > 0) g->visible = false; bool first = true; for (size_t j = 0; j < i; j++) if (S.r[j].k == 'V' && S.r[j].n(0) == r.n(0)) first = false; w->tick([=](double t, World&) { if (t >= t0) g->visible = on; else if (first) g->visible = !on; }); }
    else if (r.k == 'P') { std::vector<Act> acts; for (size_t j = i + 1; j < S.r.size() && S.r[j].k == 'M'; j++) { Act a{S.r[j].n(0), S.r[j].n(1), S.r[j].a[2], {}}; for (size_t q = 3; q < S.r[j].a.size(); q++) a.v.push_back(S.r[j].n(q)); acts.push_back(a); } addProp(*w, r, acts, S.time); }
    else if (r.k == 'F') { const std::string& k = r.a[0]; const double t0 = r.n(1), size = r.n(5, 1); const vec3 at{r.n(2), r.n(3), r.n(4)};
      if (k == "star") { auto s = w->keep(std::make_shared<Star>(8, true, "#fff4d8")); w->add(s->node); w->lateTick([=](double t, World& q) { double u = t - t0; s->show(u < 0 || u > 0.9 ? 0 : std::exp(-3.5 * u), at, 0.9 * size, q, u); }); }
      else if (k == "flash") w->tick([=](double t, World& q) { double u = t - t0; if (u >= 0 && u < 0.6) q.flash = std::max(q.flash, 0.8 * std::exp(-9 * u) + (u > 0.16 ? 0.5 * std::exp(-14 * (u - 0.16)) : 0)); });
      else if (k == "shake") shakes.push_back({t0, size}); else if (k == "dark") w->tick([=](double t, World& q) { q.fade = std::min(q.fade, 1 - 0.55 * size * soft(t, t0, 0.5)); });
      else if (k == "poof") puff(*w, at, t0, size); else if (k == "fire") { flame(*w, at, size, at.x + 1); lamp(*w, at + vec3{0, 0.8 * size, 0.6}, "#ff9a45", 2.4, 6); } else if (k == "light") lamp(*w, at, "#ffcf90", size, 6, false); else throw std::runtime_error("no effect called " + k); } }
  w->ticks.insert(w->ticks.begin(), [](double, World& q) { q.flash = 0; q.fade = 1; }); for (auto& a : who) a->live(*w);
  auto path = cameraPath({{.t = 0, .p = S.p, .look = S.l, .fov = S.fov, .creep = S.creep}}); w->camera = [=](double t, Camera& c) { path(t, c); for (auto& s : shakes) { double u = t - s.first; if (u > 0 && u < 1.2) { double k = 0.055 * s.second * std::exp(-4 * u); c.pos.x += k * std::sin(u * 71); c.pos.y += k * std::sin(u * 57 + 1); } } }; return w;
}
}  // namespace

RK_SCENE(history) {
  std::ifstream f(env("HK_FILM")); if (!f) throw std::runtime_error("no film.txt"); std::vector<ShotRec> shots; Film film; std::vector<Word> caps; std::string line; int no = 0;
  while (std::getline(f, line)) { no++; if (line.empty() || line[0] == '#') continue; std::stringstream q(line.substr(1)); Ws a; std::string x; while (q >> x) a.push_back(x); Rec r{line[0], a};
    try { if (r.k == 'S') { ShotRec s{a.at(0), a.at(3), a.at(4), r.n(1), r.n(2), r.n(5), {r.n(6), r.n(7), r.n(8)}, {r.n(9), r.n(10), r.n(11)}, r.n(12), r.n(13), {}}; shots.push_back(s); } else if (r.k == 'W') { std::string t; for (size_t i = 2; i < a.size(); i++) t += (i > 2 ? " " : "") + a[i]; caps.push_back({t, r.n(0), r.n(1)}); } else shots.at(shots.size() - 1).r.push_back(r); } catch (const std::exception& e) { throw std::runtime_error("film.txt line " + std::to_string(no) + ": " + e.what() + ": " + line); } }
  std::vector<Shot> list; for (auto& s : shots) list.push_back({s.name, s.to - s.from, [s] { try { return play(s); } catch (const std::exception& e) { throw std::runtime_error("shot " + s.name + ": " + e.what()); } }}); film = joinShots(list); film.captions = caps; return film;
}
