import { readFileSync, readdirSync } from 'node:fs'
import { test } from 'node:test'
import assert from 'node:assert/strict'
import { codeGrid, iconCode, readSifm } from '../site/sifm.js'

const read = (p) => readFileSync(new URL(p, import.meta.url))
const data = JSON.parse(read('../site/generated/demo.json'))
const { instance } = await WebAssembly.instantiate(
  read('../site/generated/terminal-font-provided-cell-widths.wasm'),
  { canvas: { draw() {} } },
)
const w = instance.exports
test('The embedded SIFM record describes the eight-icon subset', () => {
  assert.deepEqual(readSifm(w), {
    schemaVersion: 1,
    version: '16.41.0',
    variant: 'code',
    iconCount: 8,
    unicodeStart: 'U+EA76',
    unicodeEnd: 'U+EE86',
    icons: {
      amd: 'U+EA76',
      amg: 'U+EA7A',
      android: 'U+EA81',
      arduino: 'U+EADB',
      audi: 'U+EAFD',
      bluetooth: 'U+EB77',
      github: 'U+EE68',
      go: 'U+EE86',
    },
    unitsPerEm: 1200,
    cellWidth: 600,
    maxCells: 7,
  })
})

test('Look up slugs even when the font has no glyph names', () => {
  const record = readSifm(w)
  assert.equal(iconCode(record, 'github'), 0xee68)
  assert.equal(iconCode({ icons: { github: 'U+100000' } }, 'github'), 0x100000)
  assert.equal(iconCode(undefined, 0xee68), 0xee68)
  assert.throws(() => iconCode(record, 'gitcode'), /SIFM/)
  assert.throws(() => iconCode(record, 0xee68), /SIFM/)
  for (const code of ['EE68', 'U+EE68x', 'U+D800', 'U+110000'])
    assert.throws(() => iconCode({ icons: { github: code } }, 'github'))
})

test('Missing and damaged records are distinct', () => {
  const memory = {
    buffer: w.memory.buffer.slice(w.meta_ptr(), w.meta_ptr() + w.meta_len()),
  }
  const copy = {
    memory,
    meta_ptr: () => 0,
    meta_len: () => memory.buffer.byteLength,
  }
  const view = new DataView(memory.buffer)
  view.setUint32(16, 0x54455354) // TEST
  assert.equal(readSifm(copy), undefined)
  view.setUint32(16, 0x5349464d) // SIFM
  view.setUint32(24, memory.buffer.byteLength)
  assert.throws(() => readSifm(copy), /Invalid SIFM/)
})

test('Only legacy Code 7 falls back to half an em', () => {
  const record = readSifm(w)
  assert.equal(codeGrid(undefined, 1200).cellWidth, 600)
  assert.equal(codeGrid({ ...record, cellWidth: 500 }, 1200).cellWidth, 500)
  for (const invalid of [
    null,
    { ...record, schemaVersion: 2 },
    { ...record, cellWidth: 0 },
    { ...record, unitsPerEm: 2048 },
    { ...record, maxCells: 8 },
  ])
    assert.throws(() => codeGrid(invalid, 1200), /SIFM/)
})

test('All eight glyphs use one to seven cells from the font', () => {
  const record = readSifm(w)
  const columns = {
    Bluetooth: 1,
    GitHub: 2,
    Android: 3,
    Arduino: 4,
    Go: 5,
    Audi: 6,
    AMD: 7,
    AMG: 7,
  }
  assert.deepEqual(Object.keys(data.code), Object.keys(columns))
  for (const [name, slug] of Object.entries(data.code)) {
    const cp = iconCode(record, slug)
    assert.ok(w.code_outline(cp), name)
    assert.equal(w.metric(4), 1114)
    assert.equal(w.metric(5), -283)
    assert.ok(
      Math.abs(w.metric(2) + w.metric(3) - (w.metric(4) + w.metric(5))) <= 1,
    )
    const { cellWidth } = codeGrid(record, w.metric(6))
    assert.equal(w.metric(7) / cellWidth, columns[name])
    assert.ok(w.metric(1) - w.metric(0) <= w.metric(7))
  }
  assert.deepEqual(Object.keys(data), ['code'])
  assert.equal(data.code.AMG, 'amg')
  assert.equal(data.code.GitHub, 'github')
  assert.equal(w.code_outline(0x20), 0)
})
test('Pages assets are hashed and linked relative to index.html', () => {
  const files = readdirSync(
    new URL('../../build/pages/assets/', import.meta.url),
  )
  const html = read('../../build/pages/index.html').toString()
  for (const ext of ['js', 'css', 'json', 'wasm', 'txt']) {
    const file = files.find((f) => f.endsWith('.' + ext))
    assert.match(file, /^[\w-]+-[\w-]{8,}\.\w+$/)
    if (['css', 'js'].includes(ext))
      assert.ok(html.includes('./assets/' + file))
  }
  assert.ok(!html.includes('="/assets/'))
})

test('Pages exposes a consistent share card before JavaScript runs', () => {
  const url = 'https://litomore.github.io/terminal-font-provided-cell-widths/'
  const head = read('../../build/pages/index.html')
    .toString()
    .split('</head>')[0]
  const meta = Object.fromEntries(
    [
      ...head.matchAll(
        /<meta\s+(?:name|property)="([^"]+)"\s+content="([^"]+)"/g,
      ),
    ].map(([, key, value]) => [key, value]),
  )
  const app = JSON.parse(
    head.match(/<script type="application\/ld\+json">([\s\S]*?)<\/script>/)[1],
  )
  assert.ok(head.includes('<link rel="canonical" href="' + url + '"'))
  assert.ok(
    read('../../build/pages/sitemap.xml').includes('<loc>' + url + '</loc>'),
  )
  assert.equal(app.url, url)
  assert.equal(app.name, head.match(/<title>(.+)<\/title>/)[1])
  assert.equal(app.image, url + 'social-preview.png')
  assert.equal(app.description, meta.description)
  assert.equal(meta['og:url'], url)
  assert.equal(meta['twitter:card'], 'summary_large_image')
  for (const prefix of ['og', 'twitter']) {
    assert.equal(meta[prefix + ':title'], app.name)
    assert.equal(meta[prefix + ':description'], app.description)
    assert.equal(meta[prefix + ':image'], app.image)
    assert.ok(meta[prefix + ':image:alt'])
  }
  const png = read('../../build/pages/social-preview.png')
  assert.deepEqual(png, read('../site/public/social-preview.png'))
  assert.equal(meta['og:image:width'], String(png.readUInt32BE(16)))
  assert.equal(meta['og:image:height'], String(png.readUInt32BE(20)))
})

test('The published notices include the code, parser and icon terms', () => {
  const assets = new URL('../../build/pages/assets/', import.meta.url)
  const file = readdirSync(assets).find((f) => /^notices-.*\.txt$/.test(f))
  assert.ok(file)
  const notices = readFileSync(new URL(file, assets), 'utf8')
  assert.ok(notices.includes('Simple Icons Code 7'))
  for (const path of [
    '../../LICENSE',
    '../ttf-parser-LICENSE.txt',
    '../../Resources/SimpleIcons-LICENSE.md',
    '../../Resources/DISCLAIMER.md',
  ]) {
    const text = read(path).toString().replaceAll('\r\n', '\n').trim()
    assert.ok(notices.includes(text), path)
  }
})

test('Only the Code 7 specimen ships in the playground', () => {
  const html = read('../../build/pages/index.html').toString()
  assert.deepEqual(
    [...html.matchAll(/<section id="([^"]+)"/g)].map((m) => m[1]),
    ['code'],
  )
  const functions = Object.keys(w).filter(
    (name) => typeof w[name] === 'function',
  )
  assert.deepEqual(functions.sort(), [
    'code_outline',
    'meta_len',
    'meta_ptr',
    'metric',
  ])
  const files = readdirSync(
    new URL('../../build/pages/assets/', import.meta.url),
  )
  assert.ok(!files.some((file) => file.endsWith('.mp3')))
})
