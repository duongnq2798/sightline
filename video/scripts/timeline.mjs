// Build src/timeline.json from the generated voice-over: each scene's length follows its clip, and each word's
// start and end (from ElevenLabs' character alignment) drive the captions and the on-screen beats.
import { execFileSync } from 'node:child_process'
import { readFileSync, writeFileSync } from 'node:fs'

const FPS = 30
const LEAD = 0.35 // seconds of picture before the voice starts in each scene
const GAP = 0.45 // seconds after the voice ends before the next scene
const TAIL = 3.2 // the last scene holds the closing card
const root = new URL('..', import.meta.url)
const narration = JSON.parse(readFileSync(new URL('narration.json', root), 'utf8'))

const words = (al, text) => {
  // Split the spoken characters into words; captions show the written text, so names the voice needed
  // respelled ("say") are mapped back word by word.
  const out = []
  let cur = null
  al.characters.forEach((c, i) => {
    if (/\s/.test(c)) { if (cur) out.push(cur); cur = null; return }
    if (!cur) cur = { w: '', s: al.character_start_times_seconds[i], e: 0 }
    cur.w += c
    cur.e = al.character_end_times_seconds[i]
  })
  if (cur) out.push(cur)
  const written = text.split(/\s+/)
  if (written.length === out.length) out.forEach((w, i) => { w.w = written[i] })
  return out
}

let from = 0
const scenes = narration.scenes.map((s, idx) => {
  const file = `audio/vo_${s.id}.mp3`
  const dur = Number(execFileSync('ffprobe', ['-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0',
    new URL(`public/${file}`, root).pathname.slice(1)]).toString().trim())
  const al = JSON.parse(readFileSync(new URL(`public/audio/vo_${s.id}.json`, root), 'utf8')).alignment
  const last = idx === narration.scenes.length - 1
  const len = Math.round((LEAD + dur + (last ? TAIL : GAP)) * FPS)
  const scene = { id: s.id, from, durationInFrames: len, vo: file, voFrom: Math.round(LEAD * FPS), voSeconds: dur,
                  words: words(al, s.text) }
  from += len
  return scene
})
writeFileSync(new URL('src/timeline.json', root), JSON.stringify({ fps: FPS, lead: LEAD, durationInFrames: from, scenes }, null, 1))
console.log('total', (from / FPS).toFixed(2), 's,', scenes.length, 'scenes')
