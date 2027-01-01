// Pure time sampling plus a Canvas 2D painter. No renderer, font files or project data required.
const clamp = x => Math.max(0, Math.min(1, x));
const number = n => typeof n === "string"
  ? n : Math.round(n).toString().replace(/\B(?=(\d{3})+(?!\d))/g, ",");
const exponential = (start, rate) => x => start * Math.exp(x * rate);

// Each value curve uses time since the cut, including the lead-in before it appears.
// start, exclusive end, local in, value curve, font size, style
const shots = [
  [1856, 1916,  6, exponential(620, .0256), 104],
  [1916, 1979, -9, exponential(2900, .036), 104],
  [1979, 2023, -9, exponential(28500, .03), 104],
  [2023, 2059, -9, exponential(107000, .14), 104],
  [2059, 2205, 16, exponential(17000000, .0252), 92],
  [2205, 2239, -9, x => 670616629 * (1 + x * .6), 78, {unit: "", fadeOut: 8}],
  [2205, 2267, 36, () => "∞", 170, {unit: "", y: .175, fadeIn: 0}],
  [2301, 2391, 14, () => "∞", 110, {dark: true, fadeIn: 8, fadeOut: 8}],
  [2635, 2761, 76, () => "0", 120, {unitY: .190, fadeIn: 8, fadeOut: 8}]
];

function sample(value, elapsed, left, size, opts, fadeIn, fadeOut) {
  const opacity = (fadeIn ? clamp(elapsed / fadeIn) : 1) *
                  (fadeOut ? clamp(left / fadeOut) : 1);
  return {text: number(value), unit: opts.unit ?? "MPH", opacity, size,
          y: opts.y ?? .150, unitY: opts.unitY ?? .186, dark: opts.dark ?? false};
}

/** Exact frame clock of the delivered reel. Pass a zero-based frame at 24 fps. */
export function sampleV10(frame24) {
  if (!Number.isFinite(frame24)) throw new TypeError("Expected a finite V10 frame");
  const f = Math.floor(frame24 + 1e-8);
  for (const [start, end, enter, curve, size, style = {}] of shots) {
    if (f < start || f < start + enter || f >= end) continue;
    // The original batch recorder sampled 0.0001 frame into each exposure.
    // Omitting this changes the visible digits during exponential acceleration.
    const x = f + .0001 - start;
    return sample(curve(x), x - enter, end - start - x, size, style,
                  style.fadeIn ?? 3, style.fadeOut ?? 0);
  }
  return null;
}

/** Sample [seconds, value, outgoing interpolation] keys. Last time is exclusive. */
export function sampleCurve(seconds, keys, options = {}) {
  if (!Number.isFinite(seconds) || !Array.isArray(keys) || keys.length < 2)
    throw new TypeError("Supply a finite time and at least two keyframes");
  let last = -Infinity;
  for (const key of keys) {
    if (!Array.isArray(key)) throw new TypeError("Expected [seconds, value, interpolation]");
    const [time, value, mode = "linear"] = key;
    if (!Number.isFinite(time) || time <= last)
      throw new RangeError("Key times must be finite and strictly increasing");
    if (!(Number.isFinite(value) || (typeof value === "string" && value.length)))
      throw new TypeError("Use a finite number or nonempty text for each value");
    if (!["linear", "smooth", "exp", "hold"].includes(mode))
      throw new RangeError("Use linear, smooth, exp or hold");
    last = time;
  }
  const {fadeIn = 3/24, fadeOut = 8/24, size = 104} = options;
  if (![fadeIn, fadeOut, size].every(Number.isFinite) || fadeIn < 0 || fadeOut < 0 || size <= 0)
    throw new RangeError("Require nonnegative fades and positive type size");
  const start = keys[0][0];
  if (seconds < start || seconds >= last) return null;
  const i = keys.findIndex(([time]) => time > seconds);
  const [a, v, mode = "linear"] = keys[i - 1], [b, target] = keys[i];
  let value = v;
  if (mode !== "hold" && typeof v === "number" && typeof target === "number") {
    const u = (seconds - a) / (b - a);
    if (mode === "exp") {
      if (v <= 0 || target <= 0) throw new RangeError("Exponential endpoints must be positive");
      value = Math.exp(Math.log(v) * (1-u) + Math.log(target) * u);
    } else {
      const k = mode === "smooth" ? u * u * (3 - 2 * u) : u;
      value = (1-k) * v + k * target;
    }
  }
  return sample(value, seconds - start, last - seconds, size, options, fadeIn, fadeOut);
}

/** Overlay on the existing picture. The caller owns clearing or redrawing the canvas. */
export function drawCounter(ctx, state, {
  font = "Segoe UI Light, Segoe UI, Arial", x = .5, maxWidth = null
} = {}) {
  if (!state || state.opacity <= 0) return;
  const {width, height} = ctx.canvas;
  if (!(width > 0 && height > 0)) return;
  if (maxWidth !== null && !(maxWidth > 0 && maxWidth <= 1))
    throw new RangeError("maxWidth should be a fraction of canvas width in (0, 1]");
  // 1080 is the design HEIGHT, even for the portrait master.
  const scale = height / 1080, w = width / scale;
  ctx.save();
  try {
    ctx.setTransform(scale, 0, 0, scale, 0, 0);
    ctx.globalCompositeOperation = "source-over";
    ctx.globalAlpha = state.opacity;
    ctx.textAlign = "center";
    ctx.textBaseline = "alphabetic";
    ctx.fillStyle = state.dark ? "#15171f" : "#fff";
    ctx.shadowColor = state.dark ? "transparent" : "rgba(60,220,255,.9)";
    ctx.shadowOffsetX = ctx.shadowOffsetY = 0;
    ctx.shadowBlur = 26 * scale;
    function line(text, y, size, weight, spacing) {
      ctx.font = weight + " " + size + "px " + font;
      ctx.letterSpacing = spacing + "px";
      if (maxWidth === null) ctx.fillText(text, x * w, y * 1080);
      else ctx.fillText(text, x * w, y * 1080, maxWidth * w);
    }
    line(state.text, state.y, state.size, 300, 2);
    if (state.unit) line(state.unit, state.unitY, 34, 400, 16);
  } finally {
    ctx.restore();
  }
}
