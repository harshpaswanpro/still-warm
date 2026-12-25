// The same model as src/bed/model.py. tests/test_bed.py checks that both give the same numbers.
export const WAYS = ['together', 'one', 'chain']
const STEP = 60, { exp, imul } = Math
const rng = s => () => { s = s + 0x6D2B79F5 >>> 0; let t = imul(s ^ s >>> 15, s | 1); t = (t ^ t + imul(t ^ t >>> 7, t | 61)) >>> 0; return ((t ^ t >>> 14) >>> 0) / 4294967296 }
const days = c => { const u = rng(4021); return Array.from({ length: c.days }, () => [1 + c.kiln_spread * (2 * u() - 1), c.batches.map(() => 1 + c.batch_spread * (2 * u() - 1))]) }
const full = c => c.charge_mw * 1e6 / (c.gas - c.back)
export function fanKw(c) {
  const t = (c.gas + c.back) / 2 + 273, rho = 101325 / (287 * t), mu = 2.9e-5, flow = full(c) / 1040 / rho, v = flow / (Math.PI / 4 * c.wide ** 2), e = c.empty, d = c.pebble
  return (150 * mu * (1 - e) ** 2 * v / (e ** 3 * d ** 2) + 1.75 * rho * v ** 2 * (1 - e) / (e ** 3 * d)) * c.tall * flow / c.fan_efficiency / 1000
}
function blow(c, bed, air, w, up) {
  const n = c.cells, pull = 1 - exp(-c.ntu * (w / full(c)) ** -.4 / n), k = w * STEP / (c.mass * c.heat / n)
  for (let j = 0; j < n; j++) { const i = up ? j : n - 1 - j, d = (air - bed[i]) * pull; air -= d; bed[i] += d * k }
  return air
}
const load = (c, h, f) => c.batches.reduce((a, [s, long, mw], i) => a + ((h - s + 24) % 24 < long ? 1e6 * mw * f[i] : 0), 0)
// show: a day to record every ten minutes for the 3D view
export function run(c, way, show = -1) {
  const n = c.modules, all = Array.from({ length: n }, (_, i) => i), beds = all.map(() => new Float64Array(c.cells).fill(c.back)), cap = n * c.mass * c.heat * (c.gas - c.back), out = { want: 0, gave: 0, took: 0, fan: 0, left: 0 }, film = [], fan = fanKw(c) * 1000 * STEP, F = full(c), last = c.cells - 1, wide = way === 'chain' ? 2 : 1
  let fill = 0, use = 0
  days(c).forEach(([kiln, f], d) => {
    if (show >= 0 && d > show) return
    const keep = d > 1 ? 1 : 0
    for (let t = 0; t < 1440; t++) {
      const h = (8 + t / 60) % 24, q = load(c, h, f); let line = [], mode = '', gave = 0, end = c.back; if (!t) fill = 0
      if (h >= c.kiln[0] && h < c.kiln[1]) {
        const w = F * kiln; use = 0
        if (way === 'together') { if (fill < n) { end = 0; for (const b of beds) end += blow(c, b, c.gas, w / n, false) / n; out.took += keep * w * (c.gas - end) * STEP; out.fan += keep * fan * n * (1 / n) ** 2.75; line = all; mode = 'charge'; if (end > c.stop) fill = n } }
        else if (fill < n) { line = all.slice(fill, fill + wide); const mid = blow(c, beds[line[0]], c.gas, w, false); end = line.length > 1 ? blow(c, beds[line[1]], mid, w, false) : mid; mode = 'charge'; out.took += keep * w * (c.gas - end) * STEP; out.fan += keep * fan * line.length; if (mid > (line.length > 1 ? c.gas - 25 : c.stop)) fill++ }
      }
      if (q > 0) {
        while (use < n) {
          const l = all.slice(use, use + wide), top = way !== 'together' ? beds[l.at(-1)][last] : beds.reduce((a, b) => a + b[last], 0) / n
          if (top < c.need) { use = way === 'together' || way === 'chain' && use + 1 < n && l.length === 1 ? n : use + 1; continue }
          const w = Math.min(F * 1.6, q / (top - c.back))
          if (way === 'together') { end = 0; for (const b of beds) end += blow(c, b, c.back, w / n, true); end /= n; out.fan += keep * fan * n * (w / n / F) ** 2.75; line = all }
          else { const first = blow(c, beds[l[0]], c.back, w, true); end = l.length > 1 ? blow(c, beds[l[1]], first, w, true) : first; out.fan += keep * fan * l.length * (w / F) ** 2.75; line = l; if (l.length > 1 && first < c.back + 25) use++ }
          gave = Math.min(q, w * (end - c.back)); mode = 'steam'; break
        }
        out.want += keep * q * STEP; out.gave += keep * gave * STEP
      }
      if (t % 60 === 0) for (const b of beds) for (let i = 0; i <= last; i++) b[i] -= (b[i] - c.back) * c.leak
      if (d === show && t % 10 === 0) film.push({ beds: beds.map(b => Float32Array.from(b)), line, mode, q: q / 1e6, gave: gave / 1e6, end, h })
    }
    if (d > 1) { let s = 0; for (const b of beds) for (const x of b) s += x - c.back; out.left += s * c.mass * c.heat / c.cells / cap }
  })
  if (show >= 0) return film
  const k = c.days - 2, mwh = 3.6e9 * k
  return { share: 100 * out.gave / out.want, want: out.want / mwh, gave: out.gave / mwh, boiler: (out.want - out.gave) / mwh, took: out.took / mwh, fan: out.fan / 3.6e6 / k, left: 100 * out.left / k, label: cap / 3.6e9 }
}
