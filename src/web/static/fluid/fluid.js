// Ink in water: the incompressible Navier–Stokes equations on the GPU, after Jos Stam's "stable fluids" (1999).
//
// Each frame, on a grid of cells (velocity) and a finer grid of colour (dye):
//   1. vorticity confinement puts back the small swirls that the coarse grid smooths away,
//   2. the velocity is made divergence free: solve  ∇²p = ∇·u  (Jacobi sweeps), then  u ← u − ∇p,
//   3. velocity and dye are carried along the flow (semi-Lagrangian: look back along u, unconditionally stable),
//   4. fingers add velocity and dye where they move.
// Velocity is in grid cells per second; boundaries are walls (no flow through them).

const VERTEX = `#version 300 es
precision highp float;
const vec2 P[3] = vec2[3](vec2(-1.0, -1.0), vec2(3.0, -1.0), vec2(-1.0, 3.0));
uniform vec2 texel;
out vec2 uv; out vec2 L; out vec2 R; out vec2 T; out vec2 B;
void main() {
  vec2 p = P[gl_VertexID];
  uv = 0.5 * (p + 1.0);
  L = uv - vec2(texel.x, 0.0); R = uv + vec2(texel.x, 0.0);
  T = uv + vec2(0.0, texel.y); B = uv - vec2(0.0, texel.y);
  gl_Position = vec4(p, 0.0, 1.0);
}`;

const HEAD = `#version 300 es
precision highp float; precision highp sampler2D;
in vec2 uv; in vec2 L; in vec2 R; in vec2 T; in vec2 B;
out vec4 result;
`;

const SHADERS = {
  // Look back along the flow and take what was there; a little is lost each second.
  advect: `${HEAD}
uniform sampler2D velocity; uniform sampler2D source; uniform vec2 cell; uniform float dt; uniform float dissipation;
void main() {
  vec2 back = uv - dt * texture(velocity, uv).xy * cell;
  result = texture(source, back) / (1.0 + dissipation * dt);
}`,
  // ∇·u by backward differences, as if each cell's velocity sat on its right and top faces (a staggered grid):
  // with the forward-difference gradient below, div(grad p) is exactly the five-point Laplacian the sweeps
  // solve, so the divergence can be driven to zero. Walls: no flow through the outer faces.
  divergence: `${HEAD}
uniform sampler2D velocity;
void main() {
  vec2 c = texture(velocity, uv).xy;
  float r = R.x > 1.0 ? 0.0 : c.x, t = T.y > 1.0 ? 0.0 : c.y;
  float l = L.x < 0.0 ? 0.0 : texture(velocity, L).x, b = B.y < 0.0 ? 0.0 : texture(velocity, B).y;
  result = vec4(r - l + t - b, 0.0, 0.0, 1.0);
}`,
  // One Jacobi sweep of the Poisson equation ∇²p = ∇·u on the unit grid.
  pressure: `${HEAD}
uniform sampler2D pressure; uniform sampler2D divergence;
void main() {
  float l = texture(pressure, L).x, r = texture(pressure, R).x, b = texture(pressure, B).x, t = texture(pressure, T).x;
  result = vec4(0.25 * (l + r + b + t - texture(divergence, uv).x), 0.0, 0.0, 1.0);
}`,
  // u ← u − ∇p by forward differences (to the face the velocity sits on): what is left has no divergence.
  gradient: `${HEAD}
uniform sampler2D pressure; uniform sampler2D velocity;
void main() {
  float c = texture(pressure, uv).x, r = texture(pressure, R).x, t = texture(pressure, T).x;
  result = vec4(texture(velocity, uv).xy - vec2(r - c, t - c), 0.0, 1.0);
}`,
  curl: `${HEAD}
uniform sampler2D velocity;
void main() {
  float l = texture(velocity, L).y, r = texture(velocity, R).y, b = texture(velocity, B).x, t = texture(velocity, T).x;
  result = vec4(0.5 * (r - l - t + b), 0.0, 0.0, 1.0);
}`,
  // Push along the gradient of |curl|, sideways to it: swirls tighten instead of smearing out.
  vorticity: `${HEAD}
uniform sampler2D velocity; uniform sampler2D curl; uniform float strength; uniform float dt; uniform float limit;
void main() {
  float l = texture(curl, L).x, r = texture(curl, R).x, b = texture(curl, B).x, t = texture(curl, T).x;
  float c = texture(curl, uv).x;
  vec2 n = 0.5 * vec2(abs(t) - abs(b), abs(r) - abs(l));
  vec2 force = strength * c * vec2(1.0, -1.0) * n / (length(n) + 1e-5);
  vec2 u = texture(velocity, uv).xy + dt * force;
  // A guard: 16-bit floats overflow at 65504, and a pile of fast pushes would get there. Cap the speed, and
  // reset anything not finite, so the flow can never blow up.
  if (any(isnan(u)) || any(isinf(u))) u = vec2(0.0);
  float speed = length(u);
  if (speed > limit) u *= limit / speed;
  result = vec4(u, 0.0, 1.0);
}`,
  // A soft round blob of velocity or colour where a finger is.
  splat: `${HEAD}
uniform sampler2D target; uniform vec2 point; uniform vec3 value; uniform float radius; uniform float aspect;
void main() {
  vec2 d = uv - point; d.x *= aspect;
  result = vec4(clamp(texture(target, uv).xyz + exp(-dot(d, d) / radius) * value, -4000.0, 4000.0), 1.0);
}`,
  scale: `${HEAD}
uniform sampler2D source; uniform float factor;
void main() { result = factor * texture(source, uv); }`,
  // The dye, lit from above as if it had depth, so the curls read as folds.
  display: `${HEAD}
uniform sampler2D dye; uniform float shading;
void main() {
  vec3 c = texture(dye, uv).rgb;
  float l = length(texture(dye, L).rgb), r = length(texture(dye, R).rgb);
  float b = length(texture(dye, B).rgb), t = length(texture(dye, T).rgb);
  vec3 n = normalize(vec3(l - r, b - t, 0.35));
  float light = mix(1.0, clamp(dot(n, normalize(vec3(-0.4, 0.5, 1.0))) * 1.15, 0.6, 1.25), shading);
  c = c * light;
  c = c / (1.0 + max(c.r, max(c.g, c.b)) * 0.25);  // soft highlights instead of clipping
  result = vec4(pow(c, vec3(1.0 / 2.2)), 1.0);
}`,
};

/** The GPU's flow fields cannot start: no WebGL 2, or no floating-point render targets. */
class Unsupported extends Error {}

/** The GPU was taken from the page (iOS does this, for example when coming back to a page): try again. */
class LostContext extends Error {}

class Gpu {
  constructor(canvas) {
    const gl = canvas.getContext("webgl2", { antialias: false, depth: false, alpha: false, preserveDrawingBuffer: false });
    if (!gl) throw new Unsupported("This browser has no WebGL 2.");
    if (gl.isContextLost()) throw new LostContext("The graphics context is lost.");
    if (!gl.getExtension("EXT_color_buffer_float") && !gl.getExtension("EXT_color_buffer_half_float")) {
      throw new Unsupported("This GPU can't render to floating-point textures.");
    }
    gl.getExtension("OES_texture_float_linear");
    this.gl = gl;
    gl.bindVertexArray(gl.createVertexArray());
    this.programs = {};
    for (const [name, source] of Object.entries(SHADERS)) this.programs[name] = this.program(source);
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
    const uniforms = {};
    for (let i = 0; i < gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS); i++) {
      const name = gl.getActiveUniform(p, i).name;
      uniforms[name] = gl.getUniformLocation(p, name);
    }
    return { p, u: uniforms };
  }

  /** A floating-point render target: internal format and channels, e.g. RG16F with RG. */
  target(w, h, internal, format) {
    const gl = this.gl, texture = gl.createTexture();
    gl.bindTexture(gl.TEXTURE_2D, texture);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
    gl.texImage2D(gl.TEXTURE_2D, 0, internal, w, h, 0, format, gl.HALF_FLOAT, null);
    const buffer = gl.createFramebuffer();
    gl.bindFramebuffer(gl.FRAMEBUFFER, buffer);
    gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, texture, 0);
    gl.clearColor(0, 0, 0, 1); gl.clear(gl.COLOR_BUFFER_BIT);
    return { texture, buffer, w, h };
  }

  /** Two targets of the same kind: read one, write the other, then swap. */
  pair(w, h, internal, format) {
    const pair = { read: this.target(w, h, internal, format), write: this.target(w, h, internal, format), w, h };
    pair.swap = () => { [pair.read, pair.write] = [pair.write, pair.read]; };
    return pair;
  }

  /** Run a program over all of `into` (null: the screen); textures are bound in the order given. */
  run(name, into, uniforms, size) {
    const gl = this.gl, { p, u } = this.programs[name];
    gl.useProgram(p);
    let unit = 0;
    for (const [key, value] of Object.entries(uniforms)) {
      if (!(key in u)) continue;
      if (value && value.texture) {
        gl.activeTexture(gl.TEXTURE0 + unit); gl.bindTexture(gl.TEXTURE_2D, value.texture);
        gl.uniform1i(u[key], unit++);
      } else if (Array.isArray(value)) {
        [, , gl.uniform2fv.bind(gl), gl.uniform3fv.bind(gl)][value.length](u[key], value);
      } else gl.uniform1f(u[key], value);
    }
    const [w, h] = into ? [into.w, into.h] : size;
    gl.uniform2f(u.texel, 1 / w, 1 / h);
    gl.bindFramebuffer(gl.FRAMEBUFFER, into ? into.buffer : null);
    gl.viewport(0, 0, w, h);
    gl.drawArrays(gl.TRIANGLES, 0, 3);
  }
}

/** The fluid's state on the GPU, and one time step. */
class Fluid {
  constructor(gpu, width, height, settings) {
    const gl = gpu.gl;
    this.gpu = gpu;
    this.settings = settings;
    const sim = Fluid.grid(width, height, settings.cells), dye = Fluid.grid(width, height, settings.dye);
    this.velocity = gpu.pair(sim[0], sim[1], gl.RG16F, gl.RG);
    this.pressure = gpu.pair(sim[0], sim[1], gl.R16F, gl.RED);
    this.divergence = gpu.target(sim[0], sim[1], gl.R16F, gl.RED);
    this.curl = gpu.target(sim[0], sim[1], gl.R16F, gl.RED);
    this.dye = gpu.pair(dye[0], dye[1], gl.RGBA16F, gl.RGBA);
    this.aspect = width / height;
  }

  /** Grid size with `n` cells on the short side, keeping the screen's shape. */
  static grid(width, height, n) {
    const a = width / height;
    return a >= 1 ? [Math.round(n * a), n] : [n, Math.round(n / a)];
  }

  step(dt) {
    const g = this.gpu, s = this.settings, v = this.velocity, cell = [1 / v.w, 1 / v.h];
    g.run("curl", this.curl, { velocity: v.read });
    g.run("vorticity", v.write, { velocity: v.read, curl: this.curl, strength: s.swirl, dt, limit: 2000 });
    v.swap();
    this.project();
    g.run("advect", v.write, { velocity: v.read, source: v.read, cell, dt, dissipation: s.drag });
    v.swap();
    g.run("advect", this.dye.write, { velocity: v.read, source: this.dye.read, cell, dt, dissipation: s.fade });
    this.dye.swap();
  }

  /** Make the velocity divergence free: Jacobi sweeps for the pressure, warm-started from the last frame's. */
  project() {
    const g = this.gpu, v = this.velocity, p = this.pressure;
    g.run("divergence", this.divergence, { velocity: v.read });
    g.run("scale", p.write, { source: p.read, factor: 0.8 });
    p.swap();
    for (let i = 0; i < this.settings.sweeps; i++) {
      g.run("pressure", p.write, { pressure: p.read, divergence: this.divergence });
      p.swap();
    }
    g.run("gradient", v.write, { pressure: p.read, velocity: v.read });
    v.swap();
  }

  /** Add a push (cells per second) and colour at a point (0…1, y up). */
  splat(x, y, dx, dy, colour, size = 1) {
    const g = this.gpu, radius = 0.0006 * size * this.settings.brush;
    g.run("splat", this.velocity.write, { target: this.velocity.read, point: [x, y], value: [dx, dy, 0], radius, aspect: this.aspect });
    this.velocity.swap();
    g.run("splat", this.dye.write, { target: this.dye.read, point: [x, y], value: colour, radius, aspect: this.aspect });
    this.dye.swap();
  }

  draw(width, height) {
    this.gpu.run("display", null, { dye: this.dye.read, shading: this.settings.shading }, [width, height]);
  }

  /** The largest |∇·u| over the grid, read back from the GPU: a check that the projection works. */
  maxDivergence() {
    const gl = this.gpu.gl, t = this.divergence;
    this.gpu.run("divergence", t, { velocity: this.velocity.read });
    const data = new Float32Array(t.w * t.h * 4);
    gl.bindFramebuffer(gl.FRAMEBUFFER, t.buffer);
    gl.readPixels(0, 0, t.w, t.h, gl.RGBA, gl.FLOAT, data);
    let max = 0;
    for (let i = 0; i < data.length; i += 4) max = Math.max(max, Math.abs(data[i]));
    return max;
  }
}

/** Every finger (or the mouse) on the canvas: where it is, how it moved, and its colour. */
class Fingers {
  constructor(canvas) {
    this.canvas = canvas;
    this.down = new Map();
    canvas.addEventListener("pointerdown", e => {
      canvas.setPointerCapture(e.pointerId);
      const [x, y] = this.at(e);
      this.down.set(e.pointerId, { x, y, dx: 0, dy: 0, moved: false, colour: Fingers.colour(), fresh: true });
    });
    canvas.addEventListener("pointermove", e => {
      const f = this.down.get(e.pointerId);
      if (!f) return;
      const [x, y] = this.at(e);
      f.dx += x - f.x; f.dy += y - f.y; f.x = x; f.y = y; f.moved = true;
    });
    const up = e => this.down.delete(e.pointerId);
    canvas.addEventListener("pointerup", up);
    canvas.addEventListener("pointercancel", up);
  }

  /** Position on the canvas, 0…1 with y up. */
  at(e) {
    const b = this.canvas.getBoundingClientRect();
    return [(e.clientX - b.left) / b.width, 1 - (e.clientY - b.top) / b.height];
  }

  /** A bright colour, as light energy (above 1 is fine; the display softens it). */
  static colour() {
    const h = Math.random() * 6, i = Math.floor(h), f = h - i;
    const rgb = [[1, f, 0], [1 - f, 1, 0], [0, 1, f], [0, 1 - f, 1], [f, 0, 1], [1, 0, 1 - f]][i];
    return rgb.map(c => 0.15 + c * 0.85);
  }
}

class App {
  constructor() {
    this.canvas = document.getElementById("fluid");
    this.gpu = new Gpu(this.canvas);
    this.settings = { cells: 160, dye: 1024, sweeps: 30, swirl: 25, drag: 0.2, fade: 0.5, brush: 1, shading: 1 };
    this.paused = false;
    this.last = performance.now();
    this.fingers = new Fingers(this.canvas);
    this.resize();
    this.controls();
    this.splash(5);
    window.addEventListener("resize", () => this.resize());
    this.canvas.addEventListener("webglcontextlost", e => {
      e.preventDefault();
      this.lost = true;
      setTimeout(() => location.reload(), 1500);  // start afresh; a fluid has nothing worth keeping
    });
    requestAnimationFrame(t => this.frame(t));
  }

  resize() {
    const box = this.canvas.getBoundingClientRect(), dpr = Math.min(window.devicePixelRatio || 1, 2);
    const w = Math.round(box.width * dpr), h = Math.round(box.height * dpr);
    if (w === this.canvas.width && h === this.canvas.height && this.fluid) return;
    this.canvas.width = w; this.canvas.height = h;
    this.settings.dye = Math.min(1024, Math.min(w, h));
    this.fluid = new Fluid(this.gpu, w, h, this.settings);
  }

  /** Some random pushes of colour, to start with or to liven things up. */
  splash(n) {
    for (let i = 0; i < n; i++) {
      const angle = Math.random() * Math.PI * 2, speed = 600 + Math.random() * 600;
      const colour = Fingers.colour().map(c => c * 1.5);
      this.fluid.splat(0.1 + 0.8 * Math.random(), 0.1 + 0.8 * Math.random(), Math.cos(angle) * speed, Math.sin(angle) * speed, colour, 1.5);
    }
  }

  frame(now) {
    requestAnimationFrame(t => this.frame(t));
    if (this.lost) return;
    const dt = Math.min((now - this.last) / 1000, 1 / 30);
    this.last = now;
    const f = this.fluid, cells = f.velocity;
    for (const finger of this.fingers.down.values()) {
      if (finger.fresh) {  // a touch without moving drops a little colour
        f.splat(finger.x, finger.y, 0, 0, finger.colour.map(c => c * 0.6), 1.5);
        finger.fresh = false;
      }
      if (!finger.moved) continue;
      const push = 1 / Math.max(dt, 1 / 120);  // canvas units moved this frame → cells per second
      f.splat(finger.x, finger.y, finger.dx * cells.w * push, finger.dy * cells.h * push, finger.colour, 1);
      finger.dx = 0; finger.dy = 0; finger.moved = false;
    }
    if (!this.paused) f.step(dt);
    f.draw(this.canvas.width, this.canvas.height);
  }

  controls() {
    const $ = id => document.getElementById(id);
    $("splash").onclick = () => this.splash(6);
    $("pause").onclick = () => { this.paused = !this.paused; $("pause").textContent = this.paused ? "Play" : "Pause"; };
    $("clear").onclick = () => { this.fluid = null; this.resize(); };
    for (const [id, key] of [["swirl", "swirl"], ["fade", "fade"]]) {
      const input = $(id);
      input.value = this.settings[key];
      input.oninput = () => { this.settings[key] = Number(input.value); };
    }
  }
}

/** Start; if the GPU isn't available yet, try again on a fresh canvas a moment later. */
function launch(attempt = 0) {
  try {
    window.fluid = new App();  // reachable from the console, for checks such as fluid.fluid.maxDivergence()
  } catch (error) {
    if (error instanceof LostContext && attempt < 5) {
      const old = document.getElementById("fluid");
      old.replaceWith(old.cloneNode());
      setTimeout(() => launch(attempt + 1), 300 * (attempt + 1));
      return;
    }
    document.getElementById("error").textContent = error instanceof LostContext
      ? "The graphics card isn't available to this page. Browsers can block it for a while after a page has " +
        "overloaded it; close this tab (or quit the browser), then open the page again."
      : `The simulation could not start: ${error.message}`;
    document.getElementById("error").hidden = false;
  }
}

launch();
