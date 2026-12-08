// A wave tank: the 2D scalar wave equation  u_tt = v(x)² ∇²u + s  on the GPU, with two spatial schemes side by side.
//
// Leapfrog in time:  u⁺ = 2u − u⁻ + (v dt/dx)² (L u + s),  with L the Laplacian stencil on the unit grid:
//   2nd order: the five-point stencil,  8th order: nine points on each axis (coefficients below).
// Both use the Courant number v·dt/dx = 0.5 in water, stable for both (the 8th-order limit in 2D is about 0.55).
// Fitted: 49 points (radius 3) whose weights depend on the Courant number and are fitted to the exact time-stepping
//   symbol −4 sin²(C|ξ|/2) (tools/fit_stencil.py), so they cancel the time step's dispersion too, and stay stable at
//   C = 1.5 in water: three times the time step. A coupling between two cells uses the weights of the faster one,
//   scaled by the row's own C², which keeps the eigenvalues real and in range at a jump in speed (the study is in
//   ~/Projects/OptFD/study). Known cost: reflections from an edge come out 20 to 50% too strong.
// Pulses are timed in physical time (cells travelled in water), so runs with different time steps stay in step.
// The edges are a sponge layer that damps outgoing waves; walls hold the water still (u = 0, a hard reflection).

import { FIT_MAX, FIT_STEPS, FIT_FAMILIES, FIT_WEIGHTS } from "./weights.js?v=2026-12-08a";

const MAX_SOURCES = 16;
const ORDER = { "2": 2, "8": 8, "fit": 3 };
const NAME = { "2": "2nd order", "8": "8th order", "fit": "fitted" };
// Each choice is one or two runs (left, right): a scheme and the Courant number in water.
const SCHEMES = {
  "2|8": [["2", 0.5], ["8", 0.5]],
  "8|fit": [["8", 0.5], ["fit", 0.5]],
  "8|fit3": [["8", 0.5], ["fit", 1.5]],
  "8": [["8", 0.5]],
  "2": [["2", 0.5]],
  "fit3": [["fit", 1.5]],
};
// The fitted stencil's couplings, unrolled: each offset and its mirror, with its family's weight.
const FIT_CODE = FIT_FAMILIES.map((family, f) =>
  family.map(([a, b]) => `    lap += pair(p, ivec2(${a}, ${b}), ${f}, c, u);`).join("\n")).join("\n");
const VERTEX = `#version 300 es
const vec2 P[3] = vec2[3](vec2(-1.0, -1.0), vec2(3.0, -1.0), vec2(-1.0, 3.0));
out vec2 uv;
void main() { vec2 p = P[gl_VertexID]; uv = 0.5 * (p + 1.0); gl_Position = vec4(p, 0.0, 1.0); }`;

const STEP = `#version 300 es
precision highp float; precision highp int; precision highp sampler2D;
uniform sampler2D state;     // r: u now, g: u one step ago
uniform sampler2D material;  // r: speed (1 = water, 0.5 = slow glass), g: wall
uniform float courant;       // in water
uniform int order;           // 2, 8, or 3 for the fitted stencil
uniform sampler2D fit;       // r: fitted weight / C² of family y at C = x * ${FIT_MAX} / ${FIT_STEPS}
uniform vec2 sponge;         // width in cells, strength
uniform int count;
uniform vec4 sources[${MAX_SOURCES}];  // x, y (cells), amplitude now, kind (0 point, 1 horizontal line at y)
out vec4 result;
ivec2 size;
float U(ivec2 p) { return texelFetch(state, clamp(p, ivec2(0), size - 1), 0).r; }
float C(ivec2 p) { return courant * texelFetch(material, clamp(p, ivec2(0), size - 1), 0).r; }
float weight(int f, float c) {
  float x = clamp(c / ${FIT_MAX}, 0.0, 1.0) * ${FIT_STEPS}.0;
  int i = min(int(x), ${FIT_STEPS - 1});
  return mix(texelFetch(fit, ivec2(i, f), 0).r, texelFetch(fit, ivec2(i + 1, f), 0).r, x - float(i));
}
// The coupling with p + o and p − o, each with the weights of the faster of the two cells.
float pair(ivec2 p, ivec2 o, int f, float c, float u) {
  return weight(f, max(c, C(p + o))) * (U(p + o) - u) + weight(f, max(c, C(p - o))) * (U(p - o) - u);
}
void main() {
  size = textureSize(state, 0);
  ivec2 p = ivec2(gl_FragCoord.xy);
  vec2 s = texelFetch(state, p, 0).rg;
  vec2 m = texelFetch(material, p, 0).rg;
  if (m.g > 0.5) { result = vec4(0.0); return; }
  float u = s.r, lap, c = courant * m.r;
  if (order == 2) {
    lap = U(p + ivec2(1, 0)) + U(p - ivec2(1, 0)) + U(p + ivec2(0, 1)) + U(p - ivec2(0, 1)) - 4.0 * u;
  } else if (order == 3) {
    lap = 0.0;
${FIT_CODE}
  } else {
    const float c[5] = float[5](-205.0 / 72.0, 8.0 / 5.0, -1.0 / 5.0, 8.0 / 315.0, -1.0 / 560.0);
    lap = 2.0 * c[0] * u;
    for (int k = 1; k <= 4; k++)
      lap += c[k] * (U(p + ivec2(k, 0)) + U(p - ivec2(k, 0)) + U(p + ivec2(0, k)) + U(p - ivec2(0, k)));
  }
  vec2 q = vec2(p) + 0.5;
  float src = 0.0;
  for (int i = 0; i < ${MAX_SOURCES}; i++) {
    if (i >= count) break;
    vec4 o = sources[i];
    vec2 d = o.w > 0.5 ? vec2(0.0, q.y - o.y) : q - o.xy;
    src += o.z * exp(-dot(d, d) / 2.25);
  }
  float edge = min(min(q.x, float(size.x) - q.x), min(q.y, float(size.y) - q.y));
  float sigma = edge < sponge.x ? sponge.y * pow((sponge.x - edge) / sponge.x, 2.0) : 0.0;
  float v2 = c * c;
  float next = (2.0 * u - (1.0 - sigma) * s.g + v2 * (lap + src)) / (1.0 + sigma);
  // The safety net: whatever is painted, nothing can grow without bound. Waves stay far below the limit, so this
  // never touches them; an unstable mode (none found, but not proven impossible) would saturate, not overflow.
  if (isnan(next) || isinf(next)) next = 0.0;
  next = clamp(next, -100.0, 100.0);
  result = vec4(next, u, 0.0, 1.0);
}`;

// The seismic colour scale: blue for negative, white for zero, red for positive; slow glass shaded, walls dark.
const DISPLAY = `#version 300 es
precision highp float; precision highp sampler2D;
uniform sampler2D left; uniform sampler2D right; uniform sampler2D material;
uniform bool split; uniform float gain; uniform vec2 pixel;
in vec2 uv;
out vec4 colour;
float bilinear(sampler2D t, vec2 g) {
  ivec2 size = textureSize(t, 0), i = ivec2(floor(g));
  vec2 f = fract(g);
  float a = texelFetch(t, clamp(i, ivec2(0), size - 1), 0).r;
  float b = texelFetch(t, clamp(i + ivec2(1, 0), ivec2(0), size - 1), 0).r;
  float c = texelFetch(t, clamp(i + ivec2(0, 1), ivec2(0), size - 1), 0).r;
  float d = texelFetch(t, clamp(i + ivec2(1, 1), ivec2(0), size - 1), 0).r;
  return mix(mix(a, b, f.x), mix(c, d, f.x), f.y);
}
void main() {
  vec2 size = vec2(textureSize(left, 0));
  vec2 g = uv * size - 0.5;
  float u = split && uv.x > 0.5 ? bilinear(right, g) : bilinear(left, g);
  float w = tanh(gain * u);
  vec3 c = w > 0.0 ? mix(vec3(1.0), vec3(0.75, 0.08, 0.1), w) : mix(vec3(1.0), vec3(0.08, 0.2, 0.7), -w);
  vec2 m = texelFetch(material, ivec2(clamp(uv * size, vec2(0.0), size - 1.0)), 0).rg;
  c *= mix(0.78, 1.0, clamp((m.r - 0.5) * 2.0, 0.0, 1.0));  // slow glass is shaded
  if (m.g > 0.5) c = vec3(0.16, 0.18, 0.22);
  if (split && abs(uv.x - 0.5) < pixel.x) c = vec3(0.1);
  colour = vec4(c, 1.0);
}`;

class LostContext extends Error {}

class Gpu {
  constructor(canvas) {
    const gl = canvas.getContext("webgl2", { antialias: false, depth: false, alpha: false });
    if (!gl) throw new Error("This browser has no WebGL 2.");
    if (gl.isContextLost()) throw new LostContext("The graphics context is lost.");
    if (!gl.getExtension("EXT_color_buffer_float")) throw new Error("This GPU can't render to 32-bit float textures.");
    this.gl = gl;
    gl.bindVertexArray(gl.createVertexArray());
    gl.pixelStorei(gl.UNPACK_ALIGNMENT, 1);  // material rows are 2 bytes a cell: an odd width is not 4-byte aligned
    this.step = this.program(STEP);
    this.display = this.program(DISPLAY);
    this.fit = this.texture(FIT_STEPS + 1, FIT_FAMILIES.length, gl.R32F, gl.RED, gl.FLOAT, new Float32Array(FIT_WEIGHTS.flat()));
  }

  program(fragment) {
    const gl = this.gl, p = gl.createProgram();
    for (const [type, source] of [[gl.VERTEX_SHADER, VERTEX], [gl.FRAGMENT_SHADER, fragment]]) {
      const s = gl.createShader(type);
      gl.shaderSource(s, source); gl.compileShader(s);
      if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) {
        if (gl.isContextLost()) throw new LostContext("The graphics context is lost.");
        throw new Error(gl.getShaderInfoLog(s) || "A shader did not compile.");
      }
      gl.attachShader(p, s);
    }
    gl.linkProgram(p);
    if (!gl.getProgramParameter(p, gl.LINK_STATUS)) {
      if (gl.isContextLost()) throw new LostContext("The graphics context is lost.");
      throw new Error(gl.getProgramInfoLog(p) || "The shaders did not link.");
    }
    const u = {};
    for (let i = 0; i < gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS); i++) {
      const name = gl.getActiveUniform(p, i).name.replace(/\[0\]$/, "");
      u[name] = gl.getUniformLocation(p, name);
    }
    return { p, u };
  }

  texture(w, h, internal, format, type, data = null) {
    const gl = this.gl, t = gl.createTexture();
    gl.bindTexture(gl.TEXTURE_2D, t);
    for (const k of [gl.TEXTURE_MIN_FILTER, gl.TEXTURE_MAG_FILTER]) gl.texParameteri(gl.TEXTURE_2D, k, gl.NEAREST);
    for (const k of [gl.TEXTURE_WRAP_S, gl.TEXTURE_WRAP_T]) gl.texParameteri(gl.TEXTURE_2D, k, gl.CLAMP_TO_EDGE);
    gl.texImage2D(gl.TEXTURE_2D, 0, internal, w, h, 0, format, type, data);
    return t;
  }

  /** A pair of RG32F targets holding (u now, u before), stepped by ping-pong. */
  field(w, h) {
    const gl = this.gl, make = () => {
      const texture = this.texture(w, h, gl.RG32F, gl.RG, gl.FLOAT);
      const buffer = gl.createFramebuffer();
      gl.bindFramebuffer(gl.FRAMEBUFFER, buffer);
      gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, texture, 0);
      gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT);
      return { texture, buffer };
    };
    const f = { read: make(), write: make(), w, h };
    f.swap = () => { [f.read, f.write] = [f.write, f.read]; };
    return f;
  }
}

/** What the water is made of, kept on the CPU (painting is cheap there) and copied to the GPU when it changes. */
class Material {
  static WATER = 255;
  static SLOW = 128;  // half the speed: a lens of slow glass

  constructor(gpu, w, h) {
    this.gpu = gpu; this.w = w; this.h = h;
    this.data = new Uint8Array(w * h * 2);
    this.clear();
    const gl = gpu.gl;
    this.texture = gpu.texture(w, h, gl.RG8, gl.RG, gl.UNSIGNED_BYTE, this.data);
  }

  clear() {
    for (let i = 0; i < this.w * this.h; i++) { this.data[2 * i] = Material.WATER; this.data[2 * i + 1] = 0; }
    this.dirty = true;
  }

  /** Paint a disc (in cells) with a speed and wall flag. */
  disc(cx, cy, r, speed, wall) {
    for (let y = Math.max(0, Math.floor(cy - r)); y <= Math.min(this.h - 1, Math.ceil(cy + r)); y++) {
      for (let x = Math.max(0, Math.floor(cx - r)); x <= Math.min(this.w - 1, Math.ceil(cx + r)); x++) {
        if ((x + 0.5 - cx) ** 2 + (y + 0.5 - cy) ** 2 > r * r) continue;
        this.data[2 * (y * this.w + x)] = speed;
        this.data[2 * (y * this.w + x) + 1] = wall ? 255 : 0;
      }
    }
    this.dirty = true;
  }

  rect(x0, y0, x1, y1, speed, wall) {
    for (let y = Math.max(0, Math.round(y0)); y < Math.min(this.h, Math.round(y1)); y++) {
      for (let x = Math.max(0, Math.round(x0)); x < Math.min(this.w, Math.round(x1)); x++) {
        this.data[2 * (y * this.w + x)] = speed;
        this.data[2 * (y * this.w + x) + 1] = wall ? 255 : 0;
      }
    }
    this.dirty = true;
  }

  upload() {
    if (!this.dirty) return;
    const gl = this.gpu.gl;
    gl.bindTexture(gl.TEXTURE_2D, this.texture);
    gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, 0, this.w, this.h, gl.RG, gl.UNSIGNED_BYTE, this.data);
    this.dirty = false;
  }
}

/** Pulses in time: a Ricker wavelet with a given number of grid points per wavelength (in water).
 *  Time is measured in cells travelled in water, so it means the same for every time step. */
class Pulse {
  constructor(x, y, start, pointsPerWavelength, kind = 0, strength = 1) {
    this.x = x; this.y = y; this.start = start; this.kind = kind; this.strength = strength;
    this.f = 1 / pointsPerWavelength;  // cycles per unit of time
    this.t0 = 1.2 / this.f;
  }

  amplitude(time) {
    const a = Math.PI * this.f * (time - this.start - this.t0);
    return this.strength * (1 - 2 * a * a) * Math.exp(-a * a);
  }

  done(time) { return time - this.start > 2.4 * this.t0; }
}

/** One simulation: a field, its scheme, and its Courant number in water. */
class Run {
  constructor(gpu, w, h) { this.field = gpu.field(w, h); this.scheme = "8"; this.courant = 0.5; this.step = 0; }
  get time() { return this.step * this.courant; }
}

class Tank {
  constructor(gpu, w, h) {
    this.gpu = gpu; this.w = w; this.h = h;
    this.material = new Material(gpu, w, h);
    this.pair = [new Run(gpu, w, h), new Run(gpu, w, h)];
    this.runs = this.pair;
    this.pulses = [];
    this.time = 0;
  }

  /** Choose the schemes: one run, or two shown side by side. */
  use(choice) {
    this.runs = SCHEMES[choice].map(([scheme, courant], i) => Object.assign(this.pair[i], { scheme, courant }));
    this.reset();
  }

  reset() {
    const gl = this.gpu.gl;
    for (const r of this.pair) {
      for (const t of [r.field.read, r.field.write]) {
        gl.bindFramebuffer(gl.FRAMEBUFFER, t.buffer); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT);
      }
      r.step = 0;
    }
    this.time = 0;
    this.pulses = [];
  }

  add(pulse) {
    this.pulses.push(pulse);
    if (this.pulses.length > MAX_SOURCES) this.pulses.shift();
  }

  /** One time step of a run. */
  advance(run) {
    const gl = this.gpu.gl, { p, u } = this.gpu.step, field = run.field;
    gl.useProgram(p);
    gl.bindFramebuffer(gl.FRAMEBUFFER, field.write.buffer);
    gl.viewport(0, 0, this.w, this.h);
    gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, field.read.texture);
    gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, this.material.texture);
    gl.uniform1i(u.state, 0); gl.uniform1i(u.material, 1);
    gl.uniform1f(u.courant, run.courant);
    gl.uniform1i(u.order, ORDER[run.scheme]);
    gl.activeTexture(gl.TEXTURE2); gl.bindTexture(gl.TEXTURE_2D, this.gpu.fit);
    gl.uniform1i(u.fit, 2);
    gl.uniform2f(u.sponge, 40, 0.08 * run.courant / 0.5);  // the same damping per unit of time
    const data = new Float32Array(4 * MAX_SOURCES);
    this.pulses.forEach((s, i) => data.set([s.x, s.y, s.amplitude(run.time), s.kind], 4 * i));
    gl.uniform1i(u.count, this.pulses.length);
    gl.uniform4fv(u.sources, data);
    gl.drawArrays(gl.TRIANGLES, 0, 3);
    field.swap();
    run.step++;
  }

  /** Advance every run by the same physical time (cells travelled in water). */
  run(duration) {
    this.material.upload();
    this.time += duration;
    for (const r of this.runs) while (r.time + r.courant / 2 <= this.time) this.advance(r);
    const slowest = Math.min(...this.runs.map(r => r.time));
    this.pulses = this.pulses.filter(s => !s.done(slowest));
  }

  draw(width, height, gain) {
    const gl = this.gpu.gl, { p, u } = this.gpu.display, [left, right = left] = this.runs;
    gl.useProgram(p);
    gl.bindFramebuffer(gl.FRAMEBUFFER, null);
    gl.viewport(0, 0, width, height);
    gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, left.field.read.texture);
    gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, right.field.read.texture);
    gl.activeTexture(gl.TEXTURE2); gl.bindTexture(gl.TEXTURE_2D, this.material.texture);
    gl.uniform1i(u.left, 0); gl.uniform1i(u.right, 1); gl.uniform1i(u.material, 2);
    gl.uniform1i(u.split, this.runs.length > 1 ? 1 : 0);
    gl.uniform1f(u.gain, gain);
    gl.uniform2f(u.pixel, 1 / width, 1 / height);
    gl.drawArrays(gl.TRIANGLES, 0, 3);
  }
}

class App {
  constructor() {
    this.canvas = document.getElementById("tank");
    this.gpu = new Gpu(this.canvas);
    this.scheme = "2|8";
    this.tool = "waves";
    this.wavelength = 8;
    this.gain = 6;
    this.speed = 1.5;  // cells travelled in water per frame: about 90 a second at 60 frames a second
    this.resize();
    this.controls();
    this.pointer();
    window.addEventListener("resize", () => this.resize());
    this.canvas.addEventListener("webglcontextlost", e => {
      e.preventDefault(); this.lost = true; setTimeout(() => location.reload(), 1500);
    });
    this.tank.add(new Pulse(this.tank.w / 2, this.tank.h / 2, 0, this.wavelength));
    requestAnimationFrame(() => this.frame());
  }

  resize() {
    const box = this.canvas.getBoundingClientRect(), dpr = Math.min(window.devicePixelRatio || 1, 2);
    this.canvas.width = Math.round(box.width * dpr); this.canvas.height = Math.round(box.height * dpr);
    const short = 420, a = box.width / box.height;
    const [w, h] = a >= 1 ? [Math.round(short * a), short] : [short, Math.round(short / a)];
    if (!this.tank || this.tank.w !== w || this.tank.h !== h) { this.tank = new Tank(this.gpu, w, h); this.tank.use(this.scheme); }
  }

  /** A screen point as grid cells (y up). */
  cell(e) {
    const b = this.canvas.getBoundingClientRect();
    return [(e.clientX - b.left) / b.width * this.tank.w, (1 - (e.clientY - b.top) / b.height) * this.tank.h];
  }

  pointer() {
    let last = null;
    const act = (e, first) => {
      const [x, y] = this.cell(e), t = this.tank;
      if (this.tool === "waves") {
        if (first || Math.hypot(x - last[0], y - last[1]) > 2.5 * this.wavelength) {
          t.add(new Pulse(x, y, t.time, this.wavelength)); last = [x, y];
        }
        return;
      }
      const r = 7;
      if (this.tool === "slow") t.material.disc(x, y, r, Material.SLOW, false);
      if (this.tool === "wall") t.material.disc(x, y, r * 0.6, Material.WATER, true);
      if (this.tool === "erase") t.material.disc(x, y, r * 1.5, Material.WATER, false);
      last = [x, y];
    };
    this.canvas.addEventListener("pointerdown", e => { this.canvas.setPointerCapture(e.pointerId); this.down = true; act(e, true); });
    this.canvas.addEventListener("pointermove", e => { if (this.down) act(e, false); });
    const up = () => { this.down = false; };
    this.canvas.addEventListener("pointerup", up);
    this.canvas.addEventListener("pointercancel", up);
  }

  /** Scenes to start from. Waves run upwards, along the divider, so both halves show the same wavefront. */
  preset(name) {
    const t = this.tank, m = t.material, w = t.w, h = t.h, line = y => new Pulse(0, y, t.time, this.wavelength, 1, 0.5);
    t.reset(); m.clear();
    if (name === "lens") {
      m.disc(w / 2, h * 0.55, Math.min(w, h) * 0.3, Material.SLOW, false);
      t.add(line(h * 0.12));
    } else if (name === "slits") {
      const y = h * 0.4, gap = Math.max(4, this.wavelength * 0.8), apart = this.wavelength * 4;
      m.rect(0, y, w / 2 - apart / 2 - gap / 2, y + 4, Material.WATER, true);
      m.rect(w / 2 - apart / 2 + gap / 2, y, w / 2 + apart / 2 - gap / 2, y + 4, Material.WATER, true);
      m.rect(w / 2 + apart / 2 + gap / 2, y, w, y + 4, Material.WATER, true);
      for (let k = 0; k < 4; k++) {
        const p = line(h * 0.12);
        p.start += k * 3 * this.wavelength;
        t.add(p);
      }
    } else if (name === "pulse") {
      t.add(new Pulse(w / 2, h / 2, t.time, this.wavelength));
    }
  }

  controls() {
    const $ = id => document.getElementById(id);
    $("scheme").value = this.scheme;
    $("scheme").onchange = () => { this.scheme = $("scheme").value; this.tank.use(this.scheme); this.preset("pulse"); this.labels(); };
    for (const b of document.querySelectorAll("[data-tool]")) {
      b.onclick = () => {
        this.tool = b.dataset.tool;
        for (const o of document.querySelectorAll("[data-tool]")) o.classList.toggle("on", o === b);
      };
    }
    for (const b of document.querySelectorAll("[data-preset]")) b.onclick = () => this.preset(b.dataset.preset);
    $("clear").onclick = () => { this.tank.reset(); this.tank.material.clear(); };
    $("wavelength").value = this.wavelength;
    $("wavelength").oninput = () => { this.wavelength = Number($("wavelength").value); $("ppw").textContent = this.wavelength; };
    $("ppw").textContent = this.wavelength;
    $("gain").value = Math.log2(this.gain);
    $("gain").oninput = () => { this.gain = 2 ** Number($("gain").value); };
    this.labels();
  }

  labels() {
    const runs = SCHEMES[this.scheme], spans = document.querySelectorAll("#labels span");
    document.getElementById("labels").hidden = runs.length < 2;
    runs.forEach(([scheme, courant], i) => {
      if (spans[i]) spans[i].textContent = NAME[scheme] + (courant > 0.5 ? `, ${courant / 0.5}× the time step` : "");
    });
  }

  frame() {
    requestAnimationFrame(() => this.frame());
    if (this.lost) return;
    const gl = this.gpu.gl;
    if (this.sync) {  // never queue more work than the GPU has done
      if (gl.getSyncParameter(this.sync, gl.SYNC_STATUS) !== gl.SIGNALED) return;
      gl.deleteSync(this.sync);
    }
    this.tank.run(this.speed);
    this.tank.draw(this.canvas.width, this.canvas.height, this.gain);
    this.sync = gl.fenceSync(gl.SYNC_GPU_COMMANDS_COMPLETE, 0);
    gl.flush();
  }
}

function launch(attempt = 0) {
  try {
    window.tank = new App();
  } catch (error) {
    if (error instanceof LostContext && attempt < 5) {
      const old = document.getElementById("tank");
      old.replaceWith(old.cloneNode());
      setTimeout(() => launch(attempt + 1), 300 * (attempt + 1));
      return;
    }
    document.getElementById("error").textContent = error instanceof LostContext
      ? "The graphics card isn't available to this page. Close this tab (or quit the browser), then open the page again."
      : `The wave tank could not start: ${error.message}`;
    document.getElementById("error").hidden = false;
  }
}

launch();
