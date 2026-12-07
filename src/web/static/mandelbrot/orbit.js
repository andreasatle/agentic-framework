// The arithmetic behind deep zooms, kept apart from WebGL so it can be tested in Node.
//
// A GPU computes in 32-bit floats: about 7 digits, enough for a zoom of 10^4. Perturbation goes much deeper.
// One point, the reference (the centre of the screen), is iterated on the CPU in 64-bit floats. Every pixel then
// iterates only its small difference from that orbit, and a small difference is safe in 32 bits.
//
//   z = Z + dz,   z' = z² + c   gives   dz' = 2·Z·dz + dz² + dc
//
// When the pixel's own z becomes smaller than dz, or the reference orbit ends, the pixel restarts from the
// reference's first point ("rebasing", Zhuoran 2021), which keeps the 32-bit differences accurate.

export const BAILOUT = 256;  // a large escape radius makes the smooth count smooth
export const ORBIT_WIDTH = 4096;  // the orbit is stored as a texture this many points wide
export const MAX_ITERATIONS = 100000;

export class ReferenceOrbit {
  /** Points Z_0 … Z_n of z → z² + c from z0, in 64-bit floats, until it escapes or maxIter is reached.
   *  For the Mandelbrot set z0 = 0 and c is the centre; for a Julia set z0 is the centre and c is fixed. */
  static compute(z0x, z0y, cx, cy, maxIter) {
    const points = [z0x, z0y];
    let x = z0x, y = z0y;
    for (let n = 0; n < maxIter; n++) {
      const xn = x * x - y * y + cx;
      y = 2 * x * y + cy;
      x = xn;
      points.push(x, y);
      if (x * x + y * y > BAILOUT * BAILOUT) break;
    }
    return new Float32Array(points);
  }

  /** Whether the orbit escaped before maxIter (otherwise it has maxIter + 1 points). */
  static escaped(orbit, maxIter) {
    return orbit.length / 2 <= maxIter;
  }

  /** The orbit padded to whole texture rows (two floats a point), and how many rows. */
  static texture(orbit) {
    const count = orbit.length / 2;
    const rows = Math.ceil(count / ORBIT_WIDTH);
    const data = new Float32Array(rows * ORBIT_WIDTH * 2);
    data.set(orbit);
    return { data, rows, count };
  }
}

export class Escape {
  /** The smooth escape count from the iteration n where |z|² = r2 passed the bailout. */
  static smooth(n, r2) {
    return Math.max(0, n + 1 - Math.log2(0.5 * Math.log(r2)));
  }

  /** The escape count of one point by plain 64-bit iteration, or -1 if it stays: the yardstick. */
  static direct(z0x, z0y, cx, cy, maxIter) {
    let x = z0x, y = z0y;
    for (let n = 0; n < maxIter; n++) {
      const xn = x * x - y * y + cx;
      y = 2 * x * y + cy;
      x = xn;
      const r2 = x * x + y * y;
      if (r2 > BAILOUT * BAILOUT) return Escape.smooth(n, r2);
    }
    return -1;
  }

  /** The same count by perturbation in 32-bit floats, step for step what the shader does.
   *  dcx, dcy: the point's offset from the reference; julia: whether the offset is in z0 rather than c. */
  static perturbed(orbit, dcx, dcy, julia, maxIter) {
    const f = Math.fround;
    const count = orbit.length / 2;
    let dx = julia ? f(dcx) : 0, dy = julia ? f(dcy) : 0;
    const ax = julia ? 0 : f(dcx), ay = julia ? 0 : f(dcy);
    let m = 0;
    for (let n = 0; n < maxIter; n++) {
      const zx = orbit[2 * m], zy = orbit[2 * m + 1];
      // dz ← 2·Z·dz + dz² + dc
      const nx = f(f(2 * f(f(zx * dx) - f(zy * dy))) + f(f(dx * dx) - f(dy * dy)) + ax);
      const ny = f(f(2 * f(f(zx * dy) + f(zy * dx))) + f(2 * f(dx * dy)) + ay);
      dx = nx; dy = ny;
      m++;
      const x = f(orbit[2 * m] + dx), y = f(orbit[2 * m + 1] + dy);
      const r2 = f(f(x * x) + f(y * y));
      if (r2 > BAILOUT * BAILOUT) return Escape.smooth(n, r2);
      if (r2 < f(f(dx * dx) + f(dy * dy)) || m >= count - 1) {  // rebase onto the reference's start
        dx = f(x - orbit[0]); dy = f(y - orbit[1]); m = 0;
      }
    }
    return -1;
  }
}

export class View {
  /** Where the camera is: the centre of the screen and the size of one CSS pixel in the complex plane. */
  constructor(cx, cy, scale) {
    this.cx = cx; this.cy = cy; this.scale = scale;
  }

  /** The deepest a 64-bit centre allows: a pixel must stay wider than a few units in the centre's last digit. */
  minScale() {
    return 8e-16 * Math.max(1, Math.abs(this.cx), Math.abs(this.cy));
  }

  /** Iterations enough for the detail here: more as one zooms in, and well past the reference orbit's own
   *  escape, since the pixels around it escape at about the same count (orbitLength: its points, if it escaped). */
  iterations(home, detail, orbitLength = 0) {
    const depth = Math.max(0, Math.log2(home / this.scale));
    const needed = Math.max(150 + 45 * depth, 1.6 * orbitLength);
    return Math.min(MAX_ITERATIONS, Math.round(detail * needed));
  }

  /** The view zoomed by factor about the screen point (x, y), measured from the centre in CSS pixels, y down. */
  zoomed(factor, x, y) {
    const scale = Math.max(this.minScale(), this.scale / factor);
    const px = this.cx + x * this.scale, py = this.cy - y * this.scale;  // the point under the finger stays put
    return new View(px - x * scale, py + y * scale, scale);
  }

  panned(dx, dy) {
    return new View(this.cx - dx * this.scale, this.cy + dy * this.scale, this.scale);
  }
}
