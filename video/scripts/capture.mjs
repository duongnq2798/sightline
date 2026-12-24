// Drive the real Sightline app (http://127.0.0.1:8765, real store) and capture every shot the video uses.
// Screenshots are taken at 1440x900 CSS px with deviceScaleFactor 2, so zooms stay sharp. For each shot the
// bounding boxes of the elements the video points at are saved to public/captures/manifest.json (CSS px).
// The captures show numbers derived from GRID data, so public/captures/ is git-ignored and never committed.
import { chromium } from 'playwright-core'
import { execFileSync } from 'node:child_process'
import { mkdirSync, writeFileSync } from 'node:fs'
import { fileURLToPath } from 'node:url'

const OUT = new URL('../public/captures/', import.meta.url)
mkdirSync(OUT, { recursive: true })
const APP = process.env.SIGHTLINE_URL ?? 'http://127.0.0.1:8765/'
const manifest = { viewport: { width: 1440, height: 900 }, scale: 2, shots: {} }

const browser = await chromium.launch({ channel: 'msedge', headless: true })
const ctx = await browser.newContext({ viewport: { width: 1440, height: 900 }, deviceScaleFactor: 2, colorScheme: 'dark' })
const page = await ctx.newPage()

const box = async (loc) => {
  const b = await loc.first().boundingBox()
  return b ? [Math.round(b.x), Math.round(b.y), Math.round(b.width), Math.round(b.height)] : null
}
const settle = async (ms = 600) => {
  await page.waitForLoadState('networkidle')
  await page.waitForFunction(() => !document.querySelector('.computing, .skeleton'))  // no floor plan still loading
  await page.waitForTimeout(ms)
}
const shot = async (id, boxes = {}, { jpeg = false } = {}) => {
  const file = `${id}.${jpeg ? 'jpg' : 'png'}`
  await page.screenshot({ path: fileURLToPath(new URL(file, OUT)), type: jpeg ? 'jpeg' : 'png', quality: jpeg ? 92 : undefined })
  const b = {}
  for (const [k, loc] of Object.entries(boxes)) b[k] = await box(loc)
  manifest.shots[id] = { file: `captures/${file}`, boxes: b }
  console.log('shot', id, Object.keys(b).join(','))
}
const card = (title) => page.locator('button.finding', { hasText: title })
const aside = page.locator('aside.col .col-scroll')

await page.goto(APP)
await page.waitForSelector('button.finding')
await settle(1200)
await shot('nrg_lotus', { proofline: page.locator('.proofline'), board: page.locator('section.col').first(), map: page.locator('.map-frame') })

// What it can't see
await page.getByText("What it can't see").first().click()
await page.waitForSelector('[role=dialog]')
await page.waitForTimeout(400)
await shot('limits', { dialog: page.locator('[role=dialog]') })
await page.getByRole('button', { name: 'Close', exact: true }).click()

// NRG on Haven
const havenChip = page.locator('button.chip.map', { hasText: /haven/i })
const chipBox = await box(havenChip)
await havenChip.click()
await settle(1200)
await card('Toxic Screen lineup at A Sewer').click()
await page.waitForTimeout(500)
manifest.havenChip = chipBox
await shot('haven', {
  topCard: card('Toxic Screen lineup at A Sewer'),
  statement: page.locator('aside .statement'),
  context: page.locator('aside .panel:not(.league-summary) p.muted').first(),
  counter: page.locator('aside .counter').first(),
  kv: page.locator('aside dl.kv'),
  map: page.locator('.map-frame'),
  chip: havenChip,
  summary: page.locator('.league-summary'),
})

// Evidence list, then one round's replay
// The first round 100 px below the panel's top edge, so it is on screen when the cursor clicks it.
await aside.evaluate((el) => { el.scrollTop += el.querySelector('ul.rounds').getBoundingClientRect().top - el.getBoundingClientRect().top - 100 })
await page.waitForTimeout(400)
const firstRound = page.locator('aside ul.rounds button, aside ul.rounds li').first()
await shot('haven_rounds', { rounds: page.locator('aside ul.rounds'), firstRound })
await firstRound.click()
await page.waitForSelector('[role=dialog] input[type=range]')
await page.waitForTimeout(800)
const range = page.locator('[role=dialog] input[type=range]')
const [lo, hi] = await range.evaluate((el) => [Number(el.min), Number(el.max)])
manifest.replay = { lo, hi, frames: [] }
const setT = (t) => range.evaluate((el, v) => {
  const set = Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value').set
  set.call(el, String(v)); el.dispatchEvent(new Event('input', { bubbles: true }))
}, t)
const N = 48
for (let i = 0; i < N; i++) {
  const t0 = Math.max(lo, -42), t1 = Math.min(hi, 6)  // the buy phase into the first seconds of the round
  const t = t0 + (t1 - t0) * (i / (N - 1))
  await setT(Math.round(t * 2) / 2)
  await page.waitForTimeout(60)
  const id = `replay_${String(i).padStart(2, '0')}`
  await shot(id, i === 0 ? { dialog: page.locator('[role=dialog]'), scrub: page.locator('.scrub') } : {}, { jpeg: true })
  manifest.replay.frames.push(manifest.shots[id].file)
}
await page.getByRole('button', { name: 'Close round replay' }).click()
await page.waitForTimeout(300)

// Counter and pin
await aside.evaluate((el) => { el.scrollTop = 0 })
await page.waitForTimeout(300)
const pin = page.locator('button.pin').first()
await shot('haven_counter', { counter: page.locator('aside .counter').first(), context: page.locator('aside .panel:not(.league-summary) p.muted').first(), pin })
await pin.click()
await page.waitForTimeout(400)
await shot('haven_pinned', { pin, counter: page.locator('aside .counter').first() })

// Other views of NRG Haven, for b-roll
for (const [tab, id] of [['Utility', 'haven_utility'], ['Operator', 'haven_operator'], ['Attack', 'haven_attack']]) {
  await page.getByRole('tab', { name: tab }).click()
  await settle(900)
  await shot(id, { tab: page.getByRole('tab', { name: tab }) })
}
await page.getByRole('tab', { name: 'Tendencies' }).click()
await settle(600)

// NRG on Ascent: the Operator-position finding
const ascentChip = page.locator('button.chip.map', { hasText: /ascent/i })
manifest.ascentChip = await box(ascentChip)
await ascentChip.click()
await settle(1200)
const opCard = card('Operator plays further forward')
await opCard.click()
await page.waitForTimeout(500)
await shot('ascent_op', { card: opCard, statement: page.locator('aside .statement'), counter: page.locator('aside .counter').first(), kv: page.locator('aside dl.kv') })
await page.locator('button.pin').first().click()
await page.waitForTimeout(300)
await shot('ascent_pinned')

// Match sheet with the two NRG pins
await page.getByRole('tab', { name: 'Match sheet' }).click()
await settle(900)
await shot('matchsheet', { tab: page.getByRole('tab', { name: 'Match sheet' }), main: page.locator('main'), print: page.getByRole('button', { name: 'Print' }) })
// The same sheet as the browser prints it on A4: the video shows this page. Needs Python with PyMuPDF.
const pdf = fileURLToPath(new URL('sheet_print.pdf', OUT))
await page.pdf({ path: pdf, format: 'A4', preferCSSPageSize: true })
const pages = Number(execFileSync('python', ['-c', `import fitz, sys
d = fitz.open(sys.argv[1]); d[0].get_pixmap(dpi=220).save(sys.argv[2]); print(len(d))`, pdf, fileURLToPath(new URL('sheet_print.png', OUT))], { encoding: 'utf8' }))
if (pages !== 1) throw new Error(`the match sheet printed on ${pages} pages, the video says one`)
manifest.sheetPrint = 'captures/sheet_print.png'
console.log('match sheet printed on one A4 page')
await page.getByRole('tab', { name: 'Tendencies' }).click()
await settle(600)

// Cloud9 self-scout on Lotus
await page.locator('button.picker-btn').click()
await page.waitForTimeout(400)
await shot('picker', { pop: page.locator('.picker-pop'), cloud9: page.getByRole('option', { name: /^Cloud9\b(?! GC)/ }) })
await page.getByRole('option', { name: /^Cloud9\b(?! GC)/ }).first().click()
await settle(400)
const lotusChip = page.locator('button.chip.map', { hasText: /lotus/i })
await lotusChip.click()
await settle(1400)
const shear = card('Shear at attacker spawn')
await shear.click()
await page.waitForTimeout(500)
await shot('c9_lotus', { card: shear, statement: page.locator('aside .statement'), note: page.locator('aside .counter').first(), kv: page.locator('aside dl.kv'), map: page.locator('.map-frame'), picker: page.locator('button.picker-btn'), summary: page.locator('.league-summary') })

// The self-scout note scrolled fully into view
await aside.evaluate((el) => { el.scrollTop += el.querySelector('.counter').getBoundingClientRect().bottom - el.getBoundingClientRect().bottom + 40 })
await page.waitForTimeout(300)
await shot('c9_note', { note: page.locator('aside .counter').first() })
await aside.evaluate((el) => { el.scrollTop = 0 })
await page.waitForTimeout(300)

// Recency: Last 10
const last10 = page.getByRole('button', { name: 'Last 10' })
manifest.last10 = await box(last10)
await last10.click()
await settle(1400)
await shot('c9_last10', { last10, proofline: page.locator('.proofline') })

writeFileSync(new URL('manifest.json', OUT), JSON.stringify(manifest, null, 2))
await browser.close()
console.log('done', Object.keys(manifest.shots).length, 'shots')
