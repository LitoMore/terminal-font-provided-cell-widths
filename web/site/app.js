import { codeDemo } from './code.js'
import { load } from './font.js'
import noticesURL from './generated/notices.txt?url'

const $ = (id) => document.getElementById(id)
const text = (id, t) => ($(id).textContent = t)
const pressed = (el, on) => el.setAttribute('aria-pressed', String(on))
const mono = 'Menlo, Consolas, monospace'
function label(ctx, t, x, y, size, color, align = 'center') {
  ctx.fillStyle = color
  ctx.font = size + 'px ' + mono
  ctx.textAlign = align
  ctx.textBaseline = 'alphabetic'
  ctx.fillText(t, x, y)
}
function rect(c, x, y, w, h, stroke, fill, line = 1.5) {
  if (fill) {
    c.fillStyle = fill
    c.fillRect(x, y, w, h)
  }
  c.strokeStyle = stroke
  c.lineWidth = line
  c.strokeRect(x, y, w, h)
}
function button(parent, title, click) {
  const b = document.createElement('button')
  b.textContent = title
  b.onclick = click
  $(parent).append(b)
  return b
}
let timer
async function copy(value) {
  try {
    if (!navigator.clipboard) throw new Error('Clipboard unavailable')
    await navigator.clipboard.writeText(value)
    text(
      'toast',
      value.length === 1
        ? 'Character copied'
        : value.length + ' characters copied',
    )
    $('toast').hidden = false
    clearTimeout(timer)
    timer = setTimeout(() => ($('toast').hidden = true), 1800)
  } catch {
    window.prompt('Copy the selected Unicode text', value)
  }
}
function init(font) {
  codeDemo({ ...font, button, pressed, copy, label, rect })
  $('help').onclick = () => $('guide').showModal()
  $('licenses').onclick = async () => {
    $('credits').showModal()
    document.querySelector('#credits pre').textContent = await fetch(
      noticesURL,
    ).then((r) => r.text())
  }
  $('close').onclick = () => $('guide').close()
  $('dismiss').onclick = () => $('credits').close()
  $('app').hidden = false
  $('loading').hidden = true
}
load()
  .then(init)
  .catch((e) => {
    text(
      'loading',
      'The demo could not start. Reload this page or try a browser with WebAssembly enabled. ' +
        e.message,
    )
    console.error(e)
  })
