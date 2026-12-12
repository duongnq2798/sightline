// The app's own tokens (web/src/styles.css), so the video and the product read as one thing.
import { loadFont as loadBarlow } from '@remotion/google-fonts/BarlowCondensed'
import { loadFont as loadInter } from '@remotion/google-fonts/Inter'
import { loadFont as loadMono } from '@remotion/google-fonts/JetBrainsMono'

export const fonts = {
  proclaim: loadBarlow('normal', { weights: ['500', '600', '700'], subsets: ['latin'] }).fontFamily,
  ui: loadInter('normal', { weights: ['400', '500', '600'], subsets: ['latin'] }).fontFamily,
  ledger: loadMono('normal', { weights: ['400', '500'], subsets: ['latin'] }).fontFamily,
}

export const c = {
  bg: '#09090b',
  surface: '#111113',
  surface2: '#17171a',
  line: '#26262b',
  lineStrong: '#6e6e76',
  ink: '#f1f1ec',
  ink2: '#c8c8c1',
  muted: '#9b9b93',
  accent: '#c6f24a',
  accentInk: '#10140a',
  accentSoft: 'rgba(198, 242, 74, .10)',
  accentMid: 'rgba(198, 242, 74, .30)',
  atk: '#ec8b3c',
  def: '#2fb4be',
}

export const ease = [0.16, 1, 0.3, 1] as const
export const easeInOut = [0.65, 0, 0.35, 1] as const
