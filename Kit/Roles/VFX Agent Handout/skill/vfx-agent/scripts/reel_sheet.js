// Study a public reel inside its own page (built-in browser), nothing is downloaded.
// Paste into the page, then: await RS.sheet(from, step, cols, rows) -> take a screenshot (viewport 1500x1500).
// await RS.series() -> numbers per frame (brightness, change, two-tone share, colour), finds impact frames.
window.RS = {
	v: () => [...document.querySelectorAll('video')].sort((a, b) => b.getBoundingClientRect().width - a.getBoundingClientRect().width)[0],
	// no requestAnimationFrame here: it stands still while the browser pane is hidden
	seek: (v, t) => new Promise(r => { let d = 0; const f = () => { if (!d) { d = 1; setTimeout(r, 25) } }; v.addEventListener('seeked', f, { once: true }); v.currentTime = t; setTimeout(f, 1500) }),
	box: () => { let c = document.getElementById('__rs'); if (!c) { c = document.createElement('canvas'); c.id = '__rs'; c.style.cssText = 'position:fixed;left:0;top:0;z-index:2147483647;background:#000'; document.body.appendChild(c) } return c },
	// crop = [x, y, w, h] as shares of the picture (optional, to zoom in)
	// never two captures at once: they would move the same video
	async sheet(...a) { if (RS.__busy) return 'busy'; RS.__busy = 1; try { return await RS.draw(...a) } finally { RS.__busy = 0 } },
	async draw(from, step, cols, rows, crop, W, H) {
		const v = RS.v(); v.pause(); v.muted = true
		const c = RS.box(); c.width = W || 1500; c.height = H || 1500; c.style.width = c.width + 'px'; c.style.height = c.height + 'px'
		const x = c.getContext('2d'); x.fillStyle = '#000'; x.fillRect(0, 0, c.width, c.height)
		const [a, b, e, f] = crop || [0, 0, 1, 1], cw = c.width / cols, ch = c.height / rows; let n = 0
		for (let i = 0; i < cols * rows; i++) {
			const t = from + i * step; if (t > v.duration) break
			await RS.seek(v, t); const X = (i % cols) * cw, Y = Math.floor(i / cols) * ch
			// The player changes resolution while seeking. A source rectangle with the old size would show only a corner,
			// so the whole picture is drawn into a clipped cell.
			const R = v.videoWidth / v.videoHeight, s = Math.min((cw - 4) / (R * e), (ch - 4) / f), h = s, w = s * R
			x.save(); x.beginPath(); x.rect(X, Y, w * e, h * f); x.clip(); x.drawImage(v, X - a * w, Y - b * h, w, h); x.restore()
			x.fillStyle = 'rgba(0,0,0,.65)'; x.fillRect(X, Y, 62, 18); x.fillStyle = '#ff0'; x.font = 'bold 14px monospace'; x.fillText(v.currentTime.toFixed(3), X + 3, Y + 14); n++
		}
		return n + ' pictures ' + from + '..' + (from + (n - 1) * step).toFixed(3)
	},
	// frame length measured while playing
	async rate() { const v = RS.v(), ts = []; v.muted = true; await RS.seek(v, 0); await new Promise(r => { const cb = (n, m) => { ts.push(m.mediaTime); if (ts.length < 30) v.requestVideoFrameCallback(cb); else r() }; v.requestVideoFrameCallback(cb); v.play(); setTimeout(r, 4000) }); v.pause(); const d = ts.slice(1).map((t, i) => t - ts[i]).filter(x => x > 0).sort((a, b) => a - b); return d[d.length >> 1] },
	async series(from, to, dt) {
		const v = RS.v(), c = document.createElement('canvas'); c.width = 96; c.height = Math.round(96 * v.videoHeight / v.videoWidth); const x = c.getContext('2d', { willReadFrequently: true }); let old = null; const out = []
		for (let t = from; t < Math.min(to, v.duration); t += dt) {
			await RS.seek(v, t); x.drawImage(v, 0, 0, c.width, c.height); const p = x.getImageData(0, 0, c.width, c.height).data, g = new Float32Array(p.length / 4); let m = 0, bw = 0, sat = 0, ch = 0
			for (let i = 0; i < g.length; i++) { const r = p[4 * i], q = p[4 * i + 1], b = p[4 * i + 2]; g[i] = .3 * r + .59 * q + .11 * b; m += g[i]; if (g[i] < 25 || g[i] > 225) bw++; sat += Math.max(r, q, b) - Math.min(r, q, b); if (old) ch += Math.abs(g[i] - old[i]) }
			const n = g.length; out.push([+t.toFixed(3), Math.round(m / n), Math.round(ch / n), Math.round(100 * bw / n), Math.round(sat / n)]); old = g
		}
		return out
	},
	// size and place of the biggest patch of one colour (here the red hero box) per frame: "time x y height", shares of the picture
	async track(from, to, dt, is = (r, g, b) => r > 62 && g < r * .52 && b < r * .5) {
		const v = RS.v(), c = document.createElement('canvas'); v.pause(); c.width = 270; const x = c.getContext('2d', { willReadFrequently: true }), out = []
		for (let t = from; t < Math.min(to, v.duration); t += dt) {
			await RS.seek(v, t); const W = 270, H = c.height = Math.round(270 * v.videoHeight / v.videoWidth); x.drawImage(v, 0, 0, W, H)
			const p = x.getImageData(0, 0, W, H).data, m = new Uint8Array(W * H), st = []; let best = null
			for (let i = 0; i < W * H; i++) m[i] = is(p[4 * i], p[4 * i + 1], p[4 * i + 2]) ? 1 : 0
			for (let i = 0; i < W * H; i++) if (m[i] === 1) {
				let n = 0, x0 = W, x1 = 0, y0 = H, y1 = 0; st.push(i); m[i] = 2
				while (st.length) { const k = st.pop(), X = k % W, Y = k / W | 0; n++; x0 = Math.min(x0, X); x1 = Math.max(x1, X); y0 = Math.min(y0, Y); y1 = Math.max(y1, Y); for (const [q, w] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const A = X + q, B = Y + w; if (A >= 0 && A < W && B >= 0 && B < H && m[B * W + A] === 1) { m[B * W + A] = 2; st.push(B * W + A) } } }
				const w = x1 - x0 + 1, h = y1 - y0 + 1; if (n >= 5 && n / (w * h) > .45 && h / w > .6 && h / w < 4.5 && (!best || n > best.n)) best = { n, x: (x0 + x1) / 2 / W, y: (y0 + y1) / 2 / H, h: h / H }
			}
			out.push(best ? [t.toFixed(2), best.x.toFixed(2), best.y.toFixed(2), best.h.toFixed(3)].join(' ') : t.toFixed(2) + ' -')
		}
		return out.join('|')
	}
}
