// Synthesised milling sound (no samples): spindle whine + cutting noise, gated by the toolpath (tool down / up).
// node scripts/mill-sound.mjs out.wav
import fs from 'fs';
const G = JSON.parse(fs.readFileSync(new URL('../src/engrave/gates.json', import.meta.url))), CUT_END = 100, ENG_DURATION = 145;
// macro 2 and the wide shot are mixed a little differently, like separate camera takes
const take = (f) => (f < 44 ? [1, 1] : f < 87 ? [1.12, 1.15] : [0.94, 0.6]);
const SR = 48000, N = Math.round((SR * (ENG_DURATION + 8)) / 30), o = new Float32Array(N);
let r = 7; const rnd = () => ((r = (r * 48271) % 2147483647) / 2147483647) * 2 - 1;
let g = 0, lp = 0, bp1 = 0, bp2 = 0, ph = 0, sp = 1;
for (let i = 0; i < N; i++) {
  const f = (i / SR) * 30, down = f < CUT_END && G[Math.floor(f * 4)] ? 1 : 0;
  g += (down - g) * (down ? 0.0009 : 0.0005);
  sp = f < CUT_END ? 1 : Math.max(0, 1 - (f - CUT_END) / 34);
  const [tp, tl] = take(f), hz = 410 * tp * (0.35 + 0.65 * sp) * (1 - 0.05 * g) + 3 * Math.sin(i / 2900);
  ph += (2 * Math.PI * hz) / SR;
  const whine = Math.sin(ph) * 0.5 + Math.sin(ph * 2.003) * 0.28 + Math.sin(ph * 5.01) * 0.1;
  const n = rnd(); lp += (n - lp) * 0.32;
  const w = (2 * Math.PI * 2900) / SR; bp1 += w * (n - bp1 - bp2 * 1.0); bp2 += w * bp1; // resonant hiss
  const teeth = 0.65 + 0.35 * Math.sin(ph / 3);
  o[i] = Math.tanh((whine * 0.2 * sp ** 1.5 + g * teeth * (bp1 * 0.42 + lp * 0.22)) * 1.1) * tl * Math.min(1, i / 1500);
}
const b = Buffer.alloc(44 + N * 2); b.write('RIFF', 0); b.writeUInt32LE(36 + N * 2, 4); b.write('WAVEfmt ', 8); b.writeUInt32LE(16, 16); b.writeUInt16LE(1, 20); b.writeUInt16LE(1, 22);
b.writeUInt32LE(SR, 24); b.writeUInt32LE(SR * 2, 28); b.writeUInt16LE(2, 32); b.writeUInt16LE(16, 34); b.write('data', 36); b.writeUInt32LE(N * 2, 40);
o.forEach((v, i) => b.writeInt16LE(Math.max(-1, Math.min(1, v)) * 30000, 44 + i * 2)); fs.writeFileSync(process.argv[2], b);
