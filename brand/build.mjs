// Render the organization assets locally. The profile serves only the finished files.
import assert from 'node:assert/strict'
import { createHash } from 'node:crypto'
import { readFileSync, writeFileSync } from 'node:fs'
import { createRequire } from 'node:module'
import { join } from 'node:path'

const require = createRequire(import.meta.url)
const { initWasm, Resvg } = require('@resvg/resvg-wasm')
await initWasm(readFileSync(require.resolve('@resvg/resvg-wasm/index_bg.wasm')))
const file = name => new URL(name, import.meta.url)
const check = process.argv[2] === '--check'
assert.ok(process.argv.length === (check ? 3 : 2), 'usage: node brand/build.mjs [--check]')
const source = readFileSync(file('logo.svg'), 'utf8')
const [, path] = source.match(/<path fill="#346BF1" fill-rule="evenodd" d="([^"]+)"\/>/) || []
assert.ok(path && source.includes('viewBox="0 0 525 525"'), 'expected the blue Local Studio cloud')
// Pin the geometry shared by the native app and the Local Studio site.
assert.equal(createHash('sha256').update(path).digest('hex'),
  '759c476c064f239be31465326ae0cf5ed41de974142330de26c0f087b9b96e37')
const mark = source.replace(' width="1000" height="1000"', '')
const outputs = new Map([
  ['mark.svg', mark],
  ['mark-mono.svg', mark.replace('#346BF1', 'currentColor')],
])

function render(svg, width, height, options = {}) {
  const drawing = new Resvg(svg, { fitTo: { mode: 'width', value: width }, ...options })
  const image = drawing.render()
  assert.equal(image.width, width)
  assert.equal(image.height, height)
  const result = { png: Buffer.from(image.asPng()), pixels: Buffer.from(image.pixels) }
  image.free()
  drawing.free()
  return result
}

for (const size of [16, 32, 120, 500, 1000]) {
  const { png, pixels } = render(source, size, size)
  const pixel = (x, y) => pixels.readUInt32BE(4 * (Math.floor(y * size) * size + Math.floor(x * size)))
  assert.equal(pixel(0, 0), 0)
  assert.equal(pixel(.5, .58), 0, 'the cloud must be transparent')
  assert.equal(pixel(.5, .12), 0x346bf1ff)
  if (size >= 32) {
    for (const [x, y] of [[.5, .35], [.31, .46], [.69, .46]]) {
      assert.ok((pixel(x, y) & 255) > 200, 'a leaf disappeared')
    }
  }
  if (size >= 500) outputs.set(`logo-${size}.png`, png)
}

const fonts = process.env.BRAND_FONT_DIR || '/System/Library/Fonts/Supplemental'
const fontBuffers = ['Arial.ttf', 'Arial Bold.ttf'].map(name => readFileSync(join(fonts, name)))
function card(name, title, lines, paper, ink) {
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="640">
  <rect width="1280" height="640" fill="${paper}"/>
  <path transform="translate(532 75) scale(0.412)" fill="#346BF1" fill-rule="evenodd" d="${path}"/>
  <g text-anchor="middle" font-family="Arial" fill="${ink}">
    <text x="640" y="412" font-size="96" letter-spacing="-4" font-weight="700">${title}</text>
    <text x="640" y="493" font-size="40" letter-spacing="-.7">${lines[0]}</text>
    <text x="640" y="542" font-size="40" letter-spacing="-.7">${lines[1]}</text>
  </g>
  </svg>`
  const { png, pixels } = render(svg, 1280, 640, { font: { fontBuffers } })
  for (const [start, end] of [[340, 430], [460, 503], [508, 555]]) {
    const band = pixels.subarray(4 * 1280 * start, 4 * 1280 * end)
    assert.ok(band.includes(Buffer.from(ink.slice(1) + 'ff', 'hex')), 'missing card text')
  }
  outputs.set(`social/${name}.png`, png)
}
card('students-of-local', 'Students of Local',
  ['Free, open source studio tools', 'that run on your own hardware'], '#FFFFFF', '#101010')
card('local-studio', 'Local Studio',
  ['Native Mac and Linux studio', 'for coding agents and local AI'], '#0A0A0A', '#FFFFFF')

for (const [name, data] of outputs) {
  if (check) assert.ok(readFileSync(file(name)).equals(Buffer.from(data)), `stale ${name}`)
  else writeFileSync(file(name), data)
  console.log(check ? 'checked' : 'wrote', name)
}
