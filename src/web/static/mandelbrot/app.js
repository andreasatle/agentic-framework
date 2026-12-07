// The explorer: a WebGL shader draws the set (the GPU, like the 2024 Metal version), the CPU computes one
// reference orbit per view (orbit.js), and pointer events give drag, pinch, wheel and tap-to-zoom.
import { BAILOUT, MAX_ITERATIONS, ORBIT_WIDTH, ReferenceOrbit, View } from "./orbit.js?v=2026-12-07c";

const VERTEX = `#version 300 es
const vec2 P[3] = vec2[3](vec2(-1.0, -1.0), vec2(3.0, -1.0), vec2(-1.0, 3.0));
out vec2 uv;
void main() { vec2 p = P[gl_VertexID]; uv = 0.5 * (p + 1.0); gl_Position = vec4(p, 0.0, 1.0); }`;

// Every pixel iterates its difference dz from the reference orbit Z (see orbit.js), in 32-bit floats.
const FRACTAL = `#version 300 es
precision highp float; precision highp int; precision highp sampler2D;
uniform sampler2D orbit;
uniform int orbitLength;
uniform int maxIter;
uniform vec2 resolution;
uniform float scale;
uniform bool julia;
uniform sampler2D palette;
uniform float period;
out vec4 colour;
vec2 Z(int m) { return texelFetch(orbit, ivec2(m % ${ORBIT_WIDTH}, m / ${ORBIT_WIDTH}), 0).rg; }
void main() {
  vec2 dc = (gl_FragCoord.xy - 0.5 * resolution) * scale;
  vec2 dz = julia ? dc : vec2(0.0);
  vec2 add = julia ? vec2(0.0) : dc;
  vec2 start = Z(0);
  int m = 0;
  for (int n = 0; n < 100000; n++) {
    if (n >= maxIter) break;
    vec2 r = Z(m);
    dz = 2.0 * vec2(r.x * dz.x - r.y * dz.y, r.x * dz.y + r.y * dz.x)
       + vec2(dz.x * dz.x - dz.y * dz.y, 2.0 * dz.x * dz.y) + add;
    m++;
    vec2 z = Z(m) + dz;
    float r2 = dot(z, z);
    if (r2 > ${BAILOUT * BAILOUT}.0) {
      float mu = max(0.0, float(n) + 1.0 - log2(0.5 * log(r2)));  // the smooth escape count
      colour = texture(palette, vec2(fract(sqrt(mu) * period), 0.5));
      return;
    }
    if (r2 < dot(dz, dz) || m >= orbitLength - 1) { dz = z - start; m = 0; }  // rebase
  }
  colour = vec4(0.0, 0.0, 0.0, 1.0);
}`;

const BLIT = `#version 300 es
precision highp float;
uniform sampler2D image;
uniform vec2 extent;
in vec2 uv;
out vec4 colour;
void main() { colour = texture(image, uv * extent); }`;

// Colour stops (position, r, g, b), repeating. Grey is what the 2022 and 2024 versions drew.
const PALETTES = {
  Ocean: [[0, 0, 7, 100], [0.16, 32, 107, 203], [0.42, 237, 255, 255], [0.64, 255, 170, 0], [0.86, 0, 2, 0]],
  Fire: [[0, 30, 0, 5], [0.3, 180, 30, 0], [0.55, 255, 150, 0], [0.7, 255, 240, 170], [0.85, 130, 40, 0]],
  Ice: [[0, 2, 10, 30], [0.3, 20, 80, 160], [0.55, 150, 220, 255], [0.7, 255, 255, 255], [0.85, 60, 140, 200]],
  Grey: [[0, 0, 0, 0], [0.5, 255, 255, 255]],
};

/** The GPU was taken from the page (iOS does this, for example when coming back to a page): try again. */
class LostContext extends Error {}

class Renderer {
  constructor(canvas) {
    const gl = canvas.getContext("webgl2", { antialias: false, depth: false, alpha: false });
    if (!gl) throw new Error("This browser has no WebGL 2.");
    if (gl.isContextLost()) throw new LostContext("The graphics context is lost.");
    this.gl = gl;
    this.fractal = Renderer.program(gl, FRACTAL);
    this.blit = Renderer.program(gl, BLIT);
    gl.bindVertexArray(gl.createVertexArray());
    this.orbit = Renderer.texture(gl, gl.NEAREST, gl.CLAMP_TO_EDGE);
    this.palette = Renderer.texture(gl, gl.LINEAR, gl.REPEAT);
    this.full = { texture: Renderer.texture(gl, gl.LINEAR, gl.CLAMP_TO_EDGE), w: 0, h: 0 };
    this.preview = { texture: Renderer.texture(gl, gl.LINEAR, gl.CLAMP_TO_EDGE), w: 0, h: 0 };
    for (const t of [this.full, this.preview]) t.buffer = gl.createFramebuffer();
  }

  static program(gl, fragment) {
    const p = gl.createProgram();
    for (const [type, source] of [[gl.VERTEX_SHADER, VERTEX], [gl.FRAGMENT_SHADER, fragment]]) {
      const s = gl.createShader(type);
      gl.shaderSource(s, source); gl.compileShader(s);
      if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) {
        if (gl.isContextLost()) throw new LostContext("The graphics context is lost.");
        throw new Error(gl.getShaderInfoLog(s) || "The shader did not compile.");
      }
      gl.attachShader(p, s);
    }
    gl.linkProgram(p);
    if (!gl.getProgramParameter(p, gl.LINK_STATUS)) {
      if (gl.isContextLost()) throw new LostContext("The graphics context is lost.");
      throw new Error(gl.getProgramInfoLog(p) || "The shaders did not link.");
    }
    const uniforms = {};
    for (let i = 0; i < gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS); i++) {
      const name = gl.getActiveUniform(p, i).name;
      uniforms[name] = gl.getUniformLocation(p, name);
    }
    return { p, u: uniforms };
  }

  static texture(gl, filter, wrap) {
    const t = gl.createTexture();
    gl.bindTexture(gl.TEXTURE_2D, t);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, filter);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, filter);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, wrap);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, wrap);
    return t;
  }

  /** Mark the end of a batch of GPU work; busy() is true until the GPU has finished it. */
  mark() {
    const gl = this.gl;
    this.sync = gl.fenceSync(gl.SYNC_GPU_COMMANDS_COMPLETE, 0);
    gl.flush();
    this.sent = performance.now();
  }

  /** Whether the GPU is still on the last batch; when it has finished, `took` is how long it took (ms). */
  busy() {
    if (!this.sync) return false;
    const gl = this.gl;
    if (gl.getSyncParameter(this.sync, gl.SYNC_STATUS) !== gl.SIGNALED) return true;
    gl.deleteSync(this.sync);
    this.sync = null;
    this.took = performance.now() - this.sent;
    return false;
  }

  /** Make a render target w × h pixels (only when its size changes). */
  size(target, w, h) {
    if (target.w === w && target.h === h) return;
    const gl = this.gl;
    gl.bindTexture(gl.TEXTURE_2D, target.texture);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, w, h, 0, gl.RGBA, gl.UNSIGNED_BYTE, null);
    gl.bindFramebuffer(gl.FRAMEBUFFER, target.buffer);
    gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, target.texture, 0);
    target.w = w; target.h = h;
  }

  setOrbit(orbit) {
    const gl = this.gl, { data, rows, count } = ReferenceOrbit.texture(orbit);
    gl.bindTexture(gl.TEXTURE_2D, this.orbit);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RG32F, ORBIT_WIDTH, rows, 0, gl.RG, gl.FLOAT, data);
    this.orbitLength = count;
  }

  setPalette(stops) {
    const data = new Uint8Array(256 * 4);
    const all = [...stops, [1, ...stops[0].slice(1)]];  // wrap around to the first colour
    for (let i = 0; i < 256; i++) {
      const t = i / 256, k = all.findIndex(s => s[0] > t) - 1, [a, b] = [all[k], all[k + 1]];
      const w = (t - a[0]) / (b[0] - a[0]);
      for (let c = 1; c <= 3; c++) data[4 * i + c - 1] = Math.round(a[c] + (b[c] - a[c]) * w);
      data[4 * i + 3] = 255;
    }
    const gl = this.gl;
    gl.bindTexture(gl.TEXTURE_2D, this.palette);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, 256, 1, 0, gl.RGBA, gl.UNSIGNED_BYTE, data);
  }

  /** Draw rows [y0, y1) of the target; it shows the plane at `scale` per pixel, `factor` times coarser than
   *  the screen (resolution is the screen's size in the target's pixels, so both are centred alike). */
  draw(target, factor, scale, y0, y1, p) {
    const gl = this.gl, { u } = this.fractal;
    gl.useProgram(this.fractal.p);
    gl.bindFramebuffer(gl.FRAMEBUFFER, target.buffer);
    gl.viewport(0, 0, target.w, target.h);
    gl.enable(gl.SCISSOR_TEST); gl.scissor(0, y0, target.w, y1 - y0);
    gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, this.orbit);
    gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, this.palette);
    gl.uniform1i(u.orbit, 0); gl.uniform1i(u.palette, 1);
    gl.uniform1i(u.orbitLength, this.orbitLength); gl.uniform1i(u.maxIter, p.maxIter);
    gl.uniform2f(u.resolution, p.width / factor, p.height / factor);
    gl.uniform1f(u.scale, scale * factor); gl.uniform1i(u.julia, p.julia ? 1 : 0);
    gl.uniform1f(u.period, p.period);
    gl.drawArrays(gl.TRIANGLES, 0, 3);
    gl.disable(gl.SCISSOR_TEST);
  }

  /** Put the coarse preview on screen, then the finished rows (from the top) of the full image over it. */
  show(width, height, factor, done) {
    const gl = this.gl, { u } = this.blit;
    gl.useProgram(this.blit.p);
    gl.bindFramebuffer(gl.FRAMEBUFFER, null);
    gl.viewport(0, 0, width, height);
    gl.activeTexture(gl.TEXTURE0); gl.uniform1i(u.image, 0);
    if (factor > 1 && done < height) {
      gl.bindTexture(gl.TEXTURE_2D, this.preview.texture);
      gl.uniform2f(u.extent, width / factor / this.preview.w, height / factor / this.preview.h);
      gl.drawArrays(gl.TRIANGLES, 0, 3);
    }
    if (done > 0) {
      gl.enable(gl.SCISSOR_TEST); gl.scissor(0, height - done, width, done);
      gl.bindTexture(gl.TEXTURE_2D, this.full.texture);
      gl.uniform2f(u.extent, 1, 1);
      gl.drawArrays(gl.TRIANGLES, 0, 3);
      gl.disable(gl.SCISSOR_TEST);
    }
  }
}

const MIN_BUDGET = 2e6, MAX_BUDGET = 3e10;

class Explorer {
  constructor() {
    this.canvas = document.getElementById("plane");
    this.renderer = new Renderer(this.canvas);
    this.mode = "mandelbrot";
    this.julia = [0, 0];
    this.saved = null;  // the Mandelbrot view to go back to from a Julia set
    this.detail = 1;
    this.period = 0.18;
    this.budget = 3e7;  // worst-case iterations one batch of GPU work may cost; adapts to the GPU
    this.render = null;
    this.animation = null;
    this.lost = false;
    this.canvas.addEventListener("webglcontextlost", e => {
      e.preventDefault();
      this.lost = true;
      setTimeout(() => { if (this.lost) location.reload(); }, 2000);  // not given back: start afresh, same place
    });
    this.canvas.addEventListener("webglcontextrestored", () => this.restore());
    this.resize();
    this.load(location.hash);
    this.controls();
    new Gestures(this);
    window.addEventListener("resize", () => { this.resize(); this.invalidate(); });
    requestAnimationFrame(t => this.frame(t));
  }

  /** The GPU was taken away (on phones and tablets, when one draw ran too long): start again, with less
   *  work per draw. */
  restore() {
    try {
      this.renderer = new Renderer(this.canvas);
    } catch {
      location.reload();
      return;
    }
    this.renderer.setPalette(PALETTES[this.paletteName]);
    this.resize();
    this.budget = Math.max(MIN_BUDGET, this.budget / 8);
    this.lost = false;
    this.invalidate();
  }

  home(mode = this.mode) {
    const w = this.cssW, h = this.cssH;
    return mode === "julia" ? new View(0, 0, Math.max(3.6 / w, 2.8 / h)) : new View(-0.65, 0, Math.max(3.4 / w, 2.6 / h));
  }

  resize() {
    const box = this.canvas.getBoundingClientRect();
    this.cssW = Math.max(1, box.width); this.cssH = Math.max(1, box.height);
    this.dpr = Math.min(window.devicePixelRatio || 1, 2, Math.sqrt(4.5e6 / (this.cssW * this.cssH)));
    this.canvas.width = Math.round(this.cssW * this.dpr);
    this.canvas.height = Math.round(this.cssH * this.dpr);
    this.renderer.size(this.renderer.full, this.canvas.width, this.canvas.height);
  }

  setView(view) {
    this.view = view;
    this.invalidate();
  }

  invalidate() { this.render = null; }

  /** Start drawing the current view: the reference orbit, then a coarse preview if the full image costs
   *  more than one frame; the full image follows in strips, a frame each. */
  start() {
    const W = this.canvas.width, H = this.canvas.height, v = this.view;
    const julia = this.mode === "julia";
    const full = julia
      ? ReferenceOrbit.compute(v.cx, v.cy, this.julia[0], this.julia[1], MAX_ITERATIONS)
      : ReferenceOrbit.compute(0, 0, v.cx, v.cy, MAX_ITERATIONS);
    const length = ReferenceOrbit.escaped(full, MAX_ITERATIONS) ? full.length / 2 : 0;
    const maxIter = v.iterations(this.home().scale, this.detail, length);
    this.renderer.setOrbit(full.subarray(0, 2 * (maxIter + 1)));
    const p = { maxIter, julia, width: W, height: H, period: this.period };
    let factor = 1;
    while (factor < 32 && (W * H * maxIter) / (factor * factor) > this.budget) factor *= 2;
    const scale = v.scale / this.dpr;
    if (factor > 1) {
      const r = this.renderer;
      r.size(r.preview, Math.ceil(W / factor), Math.ceil(H / factor));
      r.draw(r.preview, factor, scale, 0, r.preview.h, p);
      r.show(W, H, factor, 0);
      this.batch(r.preview.w * r.preview.h * maxIter);
    }
    this.render = { p, factor, scale, done: 0 };
    this.status(maxIter);
  }

  /** Send the GPU one batch, of this much worst-case work. */
  batch(work) {
    this.renderer.mark();
    this.work = work;
  }

  /** Fit the work per batch to what this GPU manages: aim for about 25 ms a batch. The time is only known to
   *  within a frame, so a fast batch just grows the budget. */
  adapt() {
    const took = this.renderer.took;
    if (!this.work || took === undefined) return;
    if (took > 40) this.budget = Math.max(MIN_BUDGET, this.budget * Math.max(0.25, 25 / took));
    else if (took < 20) this.budget = Math.min(MAX_BUDGET, this.budget * 1.5);
    this.work = 0;
  }

  frame(now) {
    requestAnimationFrame(t => this.frame(t));
    if (this.lost) return;
    if (this.animation) this.animation.step(now);
    if (this.renderer.busy()) return;  // never queue more work than the GPU has done: that is what freezes
    this.adapt();
    if (!this.render) { this.start(); return; }
    const r = this.render, W = this.canvas.width, H = this.canvas.height;
    if (r.done >= H) return;
    const rows = Math.max(1, Math.floor(this.budget / (W * r.p.maxIter)));
    const y1 = H - r.done, y0 = Math.max(0, y1 - rows);
    this.renderer.draw(this.renderer.full, 1, r.scale, y0, y1, r.p);
    r.done = H - y0;
    this.renderer.show(W, H, r.factor, r.done);
    this.batch(W * (y1 - y0) * r.p.maxIter);
    if (r.done >= H) this.save();
  }

  status(maxIter) {
    const zoom = this.home().scale / this.view.scale;
    const deepest = this.view.scale <= this.view.minScale() * 1.0001;
    const z = zoom < 1e4 ? zoom.toPrecision(3).replace(/\.?0+$/, "") : zoom.toExponential(1).replace("e+", "×10^");
    document.getElementById("zoom").textContent = `zoom ${z}`;
    document.getElementById("iterations").textContent = `${maxIter.toLocaleString("en")} iterations`;
    document.getElementById("deepest").hidden = !deepest;
    document.getElementById("julia").textContent = this.mode === "julia" ? "Back to Mandelbrot" : "Julia set here";
    document.getElementById("cross").hidden = this.mode === "julia";
    const [jx, jy] = this.julia;
    document.getElementById("which").textContent = this.mode === "julia"
      ? `Julia set, c = ${jx.toFixed(5)} ${jy < 0 ? "−" : "+"} ${Math.abs(jy).toFixed(5)}i` : "Mandelbrot set";
  }

  /** The place goes in the address, so it can be bookmarked or sent. */
  save() {
    const v = this.view, j = this.mode === "julia" ? `&j=${this.julia.join(",")}` : "";
    const hash = `#x=${v.cx}&y=${v.cy}&s=${v.scale}${j}&p=${this.paletteName}&d=${this.detail}`;
    history.replaceState(null, "", hash);
  }

  load(hash) {
    const q = new URLSearchParams(hash.replace(/^#/, ""));
    if (q.has("j")) { this.mode = "julia"; this.julia = q.get("j").split(",").map(Number); }
    this.paletteName = PALETTES[q.get("p")] ? q.get("p") : "Ocean";
    this.renderer.setPalette(PALETTES[this.paletteName]);
    this.detail = Number(q.get("d")) || 1;
    const [x, y, s] = ["x", "y", "s"].map(k => Number(q.get(k)));
    this.view = q.has("s") && s > 0 && Number.isFinite(x + y) ? new View(x, y, s) : this.home();
    if (this.mode === "julia") this.saved = this.home("mandelbrot");
  }

  controls() {
    const $ = id => document.getElementById(id);
    const middle = () => [0, 0];
    $("in").onclick = () => this.animate(2, ...middle());
    $("out").onclick = () => this.animate(0.5, ...middle());
    $("home").onclick = () => this.setView(this.home());
    $("julia").onclick = () => {
      if (this.mode === "mandelbrot") {
        this.saved = this.view; this.julia = [this.view.cx, this.view.cy]; this.mode = "julia";
        this.setView(this.home());
      } else {
        this.mode = "mandelbrot"; this.setView(this.saved || this.home());
      }
    };
    const palette = $("palette");
    palette.innerHTML = Object.keys(PALETTES).map(n => `<option>${n}</option>`).join("");
    palette.value = this.paletteName;
    palette.onchange = () => {
      this.paletteName = palette.value; this.renderer.setPalette(PALETTES[palette.value]); this.invalidate();
    };
    const detail = $("detail");
    detail.value = Math.log2(this.detail);
    detail.oninput = () => { this.detail = 2 ** Number(detail.value); this.invalidate(); };
    const bands = $("bands");
    bands.value = Math.log2(this.period);
    bands.oninput = () => { this.period = 2 ** Number(bands.value); this.invalidate(); };
    window.addEventListener("keydown", e => {
      if (e.target instanceof HTMLInputElement || e.target instanceof HTMLSelectElement) return;
      const step = 60, keys = {
        "+": () => this.animate(2, 0, 0), "=": () => this.animate(2, 0, 0), "-": () => this.animate(0.5, 0, 0),
        "0": () => this.setView(this.home()), ArrowLeft: () => this.setView(this.view.panned(step, 0)),
        ArrowRight: () => this.setView(this.view.panned(-step, 0)), ArrowUp: () => this.setView(this.view.panned(0, step)),
        ArrowDown: () => this.setView(this.view.panned(0, -step)),
      };
      if (keys[e.key]) { e.preventDefault(); keys[e.key](); }
    });
  }

  /** Zoom smoothly by factor about (x, y), in CSS pixels from the centre. */
  animate(factor, x, y) {
    const from = this.view, t0 = performance.now(), ms = 260;
    this.animation = {
      step: now => {
        const t = Math.min(1, (now - t0) / ms), e = 1 - (1 - t) ** 3;
        this.setView(from.zoomed(factor ** e, x, y));
        if (t >= 1) this.animation = null;
      },
    };
  }
}

// A press that doesn't move is a tap (zoom in there); one finger or the mouse pans; two fingers pinch.
class Gestures {
  constructor(app) {
    this.app = app;
    this.pointers = new Map();
    this.drag = null;
    this.pinch = null;
    const c = app.canvas;
    c.addEventListener("pointerdown", e => this.down(e));
    c.addEventListener("pointermove", e => this.move(e));
    c.addEventListener("pointerup", e => this.up(e));
    c.addEventListener("pointercancel", e => this.up(e));
    c.addEventListener("wheel", e => this.wheel(e), { passive: false });
    c.addEventListener("contextmenu", e => e.preventDefault());
  }

  /** Where the event is, in CSS pixels from the centre of the canvas, y down. */
  at(e) {
    const b = this.app.canvas.getBoundingClientRect();
    return [e.clientX - b.left - b.width / 2, e.clientY - b.top - b.height / 2];
  }

  down(e) {
    this.app.canvas.setPointerCapture(e.pointerId);
    this.app.animation = null;
    this.pointers.set(e.pointerId, this.at(e));
    if (this.pointers.size === 1) {
      const [x, y] = this.at(e);
      this.drag = { x, y, view: this.app.view, moved: false, out: e.button === 2 || e.shiftKey };
    } else if (this.pointers.size === 2) {
      const [[x1, y1], [x2, y2]] = [...this.pointers.values()];
      this.pinch = { d: Math.hypot(x2 - x1, y2 - y1), mx: (x1 + x2) / 2, my: (y1 + y2) / 2, view: this.app.view };
      if (this.drag) this.drag.moved = true;  // a pinch is never a tap
    }
  }

  move(e) {
    if (!this.pointers.has(e.pointerId)) return;
    this.pointers.set(e.pointerId, this.at(e));
    if (this.pinch && this.pointers.size >= 2) {
      const [[x1, y1], [x2, y2]] = [...this.pointers.values()];
      const p = this.pinch, k = Math.hypot(x2 - x1, y2 - y1) / p.d;
      this.app.setView(p.view.zoomed(k, p.mx, p.my).panned((x1 + x2) / 2 - p.mx, (y1 + y2) / 2 - p.my));
    } else if (this.drag) {
      const [x, y] = this.at(e), d = this.drag;
      if (Math.hypot(x - d.x, y - d.y) > 6) d.moved = true;
      if (d.moved) this.app.setView(d.view.panned(x - d.x, y - d.y));
    }
  }

  up(e) {
    if (!this.pointers.has(e.pointerId)) return;
    this.pointers.delete(e.pointerId);
    if (this.pointers.size < 2) this.pinch = null;
    if (this.pointers.size === 0) {
      const d = this.drag;
      if (d && !d.moved && e.type === "pointerup") this.app.animate(d.out ? 0.5 : 2, d.x, d.y);
      this.drag = null;
    }
  }

  wheel(e) {
    e.preventDefault();
    const [x, y] = this.at(e), app = this.app;
    const mouse = e.deltaMode === 1 || (e.deltaX === 0 && Math.abs(e.deltaY) >= 40 && Number.isInteger(e.deltaY));
    if (e.ctrlKey || mouse) app.setView(app.view.zoomed(Math.exp(-e.deltaY * (e.ctrlKey ? 0.01 : 0.002)), x, y));
    else app.setView(app.view.panned(-e.deltaX, -e.deltaY));  // two fingers on a trackpad
  }
}

/** Start; if the GPU isn't available yet, try again on a fresh canvas a moment later. */
function launch(attempt = 0) {
  try {
    new Explorer();
  } catch (error) {
    if (error instanceof LostContext && attempt < 5) {
      const old = document.getElementById("plane");
      old.replaceWith(old.cloneNode());
      setTimeout(() => launch(attempt + 1), 300 * (attempt + 1));
      return;
    }
    document.getElementById("error").textContent = error instanceof LostContext
      ? "The graphics card isn't available to this page. Browsers can block it for a while after a page has " +
        "overloaded it; close this tab (or quit the browser), then open the page again."
      : `The explorer could not start: ${error.message}`;
    document.getElementById("error").hidden = false;
  }
}

launch();
