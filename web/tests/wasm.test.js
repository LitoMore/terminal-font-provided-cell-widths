import { readFileSync, readdirSync } from 'node:fs'
import { test } from 'node:test'
import assert from 'node:assert/strict'

const read = (p) => readFileSync(new URL(p, import.meta.url))
const data = JSON.parse(read('../site/generated/demo.json'))
const { instance } = await WebAssembly.instantiate(
  read('../site/generated/terminal-font-provided-cell-widths.wasm'),
  { canvas: { draw() {} } },
)
const w = instance.exports
test('All eight Code 7 glyphs use one to seven half-em steps', () => {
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
  for (const [name, cp] of Object.entries(data.code)) {
    assert.ok(w.code_outline(cp), name)
    assert.equal(w.metric(4), 1114)
    assert.equal(w.metric(5), -283)
    assert.ok(
      Math.abs(w.metric(2) + w.metric(3) - (w.metric(4) + w.metric(5))) <= 1,
    )
    assert.equal(w.metric(7) / (w.metric(6) / 2), columns[name])
    assert.ok(w.metric(1) - w.metric(0) <= w.metric(7))
  }
  assert.deepEqual(Object.keys(data), ['code'])
  assert.equal(data.code.AMG, 0xea7a)
  assert.equal(data.code.GitHub, 0xee68)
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
  assert.deepEqual(functions.sort(), ['code_outline', 'metric'])
  const files = readdirSync(
    new URL('../../build/pages/assets/', import.meta.url),
  )
  assert.ok(!files.some((file) => file.endsWith('.mp3')))
})
