import wasmURL from './generated/terminal-font-provided-cell-widths.wasm?url'
import manifestURL from './generated/demo.json?url'
import { codeGrid, iconCode, readSifm } from './sifm.js'

export async function load() {
  let current
  const commands = [
    ['moveTo', 2],
    ['lineTo', 2],
    ['quadraticCurveTo', 4],
    ['bezierCurveTo', 6],
    ['closePath', 0],
  ]
  function draw(op, ...args) {
    const [method, n] = commands[op]
    current[method](...args.slice(0, n))
  }
  async function request(url) {
    const r = await fetch(url)
    if (!r.ok) throw new Error('HTTP ' + r.status)
    return r
  }
  const [{ instance }, data] = await Promise.all([
    request(wasmURL)
      .then((r) => r.arrayBuffer())
      .then((b) => WebAssembly.instantiate(b, { canvas: { draw } })),
    request(manifestURL).then((r) => r.json()),
  ])
  const wasm = instance.exports,
    cache = new Map()
  const metadata = readSifm(wasm)
  function codeGlyph(name) {
    if (cache.has(name)) return cache.get(name)
    const cp = iconCode(metadata, data.code[name])
    current = new Path2D()
    if (!cp || !wasm.code_outline(cp)) throw new Error('Missing glyph ' + name)
    const [left, right, top, bottom, asc, desc, em, advance] = Array.from(
      { length: 8 },
      (_, i) => wasm.metric(i),
    )
    const ink = right - left
    const { cellWidth, maxCells } = codeGrid(metadata, em)
    const cols = advance / cellWidth
    if (!Number.isInteger(cols) || cols < 1 || cols > maxCells)
      throw new Error('Invalid Code 7 advance for ' + name)
    const g = {
      cp,
      path: current,
      left,
      right,
      top,
      bottom,
      asc,
      desc,
      em,
      advance,
      cellWidth,
      ink,
      cols,
      code: 'U+' + cp.toString(16).toUpperCase(),
      text: String.fromCodePoint(cp),
    }
    cache.set(name, g)
    return g
  }
  function paint(ctx, g, x, y, w, h, color, fraction = 1) {
    const scale = Math.min(w / g.ink, (h * fraction) / (g.asc - g.desc))
    ctx.save()
    ctx.translate(
      x + w / 2 - ((g.left + g.right) * scale) / 2,
      y + h / 2 + ((g.asc + g.desc) * scale) / 2,
    )
    ctx.scale(scale, -scale)
    ctx.fillStyle = color
    ctx.fill(g.path)
    ctx.restore()
  }
  return { data, codeGlyph, paint }
}
