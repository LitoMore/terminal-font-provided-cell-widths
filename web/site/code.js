const el = (id) => document.getElementById(id)

export function codeDemo({
  data,
  codeGlyph,
  paint,
  button,
  pressed,
  copy,
  label,
  rect,
}) {
  const controls = new Map()
  function draw(id, glyph, columns, color) {
    const canvas = el(id)
    const c = canvas.getContext('2d')
    // Menlo at 17 pt and 144 dpi gives a 21 × 40 px cell in the Kitty demo.
    const height = (100 * 40) / 21
    const y = (canvas.height - height) / 2
    c.clearRect(0, 0, canvas.width, canvas.height)
    for (let n = 0; n < 10; n++) {
      const inside = n > 0 && n <= columns
      rect(
        c,
        10 + n * 100,
        y,
        100,
        height,
        '#314356',
        inside ? '#143337' : '#0a131e',
      )
    }
    // Align both letters to the baseline of the full-size icon font.
    const scale = height / (glyph.asc - glyph.desc)
    const baseline = y + glyph.asc * scale
    const size = glyph.em * scale
    label(c, 'A', 60, baseline, size, '#e5eef7')
    label(c, 'B', 160 + columns * 100, baseline, size, '#e5eef7')
    const fraction = Math.min(1, columns / glyph.cols)
    paint(c, glyph, 110, y, columns * 100, height, color, fraction)
    canvas.setAttribute(
      'aria-label',
      'A, ' +
        glyph.code +
        ' in ' +
        columns +
        (columns === 1 ? ' cell, B in column ' : ' cells, B in column ') +
        (columns + 2),
    )
  }
  function show(name) {
    const g = codeGlyph(name)
    for (const [key, b] of controls) pressed(b, key === name)
    draw('code-fixed', g, 2, '#ffc68a')
    draw('code-sized', g, g.cols, '#65efdb')
    el('code-name').textContent = name
    el('code-point').textContent = g.code
    el('code-advance').textContent = g.advance + ' units'
    el('code-step').textContent = g.cellWidth + ' units'
    el('code-formula').textContent =
      g.advance +
      ' ÷ ' +
      g.cellWidth +
      ' = ' +
      g.cols +
      (g.cols === 1 ? ' cell' : ' cells')
    el('code-width').textContent = 'w=' + g.cols
    el('code-next').textContent = 'Column ' + (g.cols + 2)
    const char =
      g.cp <= 0xffff
        ? '\\u' + g.code.slice(2)
        : '\\U' + g.code.slice(2).padStart(8, '0')
    const command = "printf '\\033]66;w=" + g.cols + ';' + char + "\\a\\n'"
    el('code-command').textContent = command
    el('copy-command').onclick = () => copy(command)
    el('copy-code').onclick = () => copy(g.text)
  }
  for (const name of Object.keys(data.code)) {
    const b = button('code-icons', name, () => show(name))
    const tile = document.createElement('canvas')
    tile.width = 180
    tile.height = 86
    paint(tile.getContext('2d'), codeGlyph(name), 0, 3, 180, 80, '#c4ece9')
    b.prepend(tile)
    controls.set(name, b)
  }
  show('Go')
}
