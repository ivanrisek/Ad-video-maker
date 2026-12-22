// Instagram Reel (9:16, 1080×1920), composed natively for the phone: the app's own phone layout in its dark theme,
// full width at 2.5x. CNC engraving → "Koliko košta ovaj dio?" → live calculation → the price → the printed quote
// (price circled) → every page → sign-off. Everything on the 124 BPM grid; the music drop lands on the calculation.
// Safe zone: headlines from y 190, nothing essential below y 1500 or right of x 960 in the lower half.
import React from 'react';
import { AbsoluteFill, Img, Sequence, interpolate, staticFile, useCurrentFrame } from 'remotion';
import { Audio } from '@remotion/media';
import { Circle } from '@remotion/rough-notation';
import { C, FONT, Logo, WORDMARK, rgba, useFonts, wdth } from '../lib/Brand';
import { EASE, Grain, SpeedBlur, mix, ramp, velocity } from '../lib/Polish';
import { LightLeakOverlay } from '../fx/LightLeak';
import { EngraveShot, ENG_DURATION } from '../engrave/EngraveShot';
import { Box, Focus, TypeReveal, camPath, pressAt } from '../wt/ui';
import { sfx } from '../wt/Walkthrough';
import M from '../mobile.json';
import W from '../walkthrough.json';

export const REEL = { w: 1080, h: 1920 };
const B = (30 * 60) / 124;
const bt = (n: number) => Math.round(n * B);
const AT = { engrave: 0, hook: 10, calc: 15, price: 35, pdf: 39, tour: 52, outro: 67, end: 78 }; // beats
const F = Object.fromEntries(Object.entries(AT).map(([k, v]) => [k, bt(v)])) as Record<keyof typeof AT, number>;
export const REEL_TOTAL = F.end;
const BGM_FROM = 467 - F.calc; // the track's drop (source frame 467) is heard on the calculation cut
const clamp = { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' } as const;
const ACC = C.dAcc;
const S7 = M.states.find((s) => s.name === 's7')!;
const PRICE_TXT = S7.priceText.replace('€', ' €');

const Stage: React.FC<{ children?: React.ReactNode; cy?: number }> = ({ children, cy = 42 }) => (
  <AbsoluteFill style={{ background: C.dPaper, fontFamily: FONT, color: C.barInk, overflow: 'hidden' }}>
    <AbsoluteFill style={{ background: `radial-gradient(ellipse 90% 45% at 50% ${cy}%, ${rgba(C.dykem, 0.34)} 0%, ${rgba(C.dykem, 0)} 72%)` }} />
    {children}
  </AbsoluteFill>
);

// two-line headline; lines rise from a mask. from = null → fully legible from frame 0
const Head: React.FC<{ text: string; f: number; from?: number | null; top?: number; size?: number; out?: number }> = ({ text, f, from = 0, top = 190, size = 116, out }) => (
  <div style={{ position: 'absolute', left: 60, right: 60, top, textAlign: 'center', fontSize: size, fontWeight: 760, ...wdth(74), lineHeight: 1.02, letterSpacing: '-0.01em', opacity: out == null ? 1 : 1 - ramp(f, out, 5, EASE.exit) }}>
    {text.split('\n').map((l, k) => {
      const p = from == null ? 1 : ramp(f, from + k * 3, 12, EASE.snappy);
      return (
        <div key={k} style={{ overflow: 'hidden', padding: '0.08em 0 0.16em', margin: '-0.08em 0 -0.16em' }}>
          <div style={{ transform: `translateY(${((1 - p) * 115).toFixed(1)}%)` }}>
            {l.split(/(\*[^*]+\*)/).map((s, i) => (s[0] === '*' ? <span key={i} style={{ color: ACC }}>{s.slice(1, -1)}</span> : s))}
          </div>
        </div>
      );
    })}
  </div>
);

// ───────── hook: the part as a workshop drawing ─────────
const Shaft: React.FC<{ f: number; y: number; s?: number }> = ({ f, y, s = 1 }) => {
  const d = (a: number, n = 14) => 1 - ramp(f, a, n, EASE.smooth);
  const line = { fill: 'none', stroke: '#dfe7ee', strokeWidth: 5, strokeLinejoin: 'round' as const, pathLength: 1, strokeDasharray: 1 };
  return (
    <svg viewBox="0 0 960 460" width={960} height={460} style={{ position: 'absolute', left: 60, top: y, transform: `scale(${s})`, overflow: 'visible' }}>
      <defs>
        <linearGradient id="st" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#3b4c5d" /><stop offset=".32" stopColor="#b9c6d2" /><stop offset=".5" stopColor="#7b8b9a" /><stop offset="1" stopColor="#18232e" /></linearGradient>
      </defs>
      <g opacity={mix(0.55, 1, ramp(f, 0, 14, EASE.out))}>
        <path d="M90 140 L102 128 H250 V88 H640 V128 H858 L870 140 V252 L858 264 H640 V304 H250 V264 H102 L90 252 Z" fill="url(#st)" opacity={0.85} />
      </g>
      <path {...line} strokeDashoffset={d(-6, 18)} d="M90 140 L102 128 H250 V88 H640 V128 H858 L870 140 V252 L858 264 H640 V304 H250 V264 H102 L90 252 Z" />
      <path {...line} strokeWidth={3} strokeDashoffset={d(4)} d="M250 128 V264 M640 128 V264 M102 128 V264 M858 128 V264" />
      <path d="M40 196 H920" stroke={C.cyan} strokeWidth={3} strokeDasharray="34 9 6 9" opacity={ramp(f, 4, 10)} />
      <g stroke={ACC} strokeWidth={3.5} fill="none" opacity={ramp(f, 10, 8)}>
        <path d="M470 84 L528 10 H660" /><path d="M462 88 l8 -20 l11 9 z" fill={ACC} />
      </g>
      <text x={538} y={-4} fill="#e6edf2" fontSize={52} fontWeight={700} fontFamily={FONT} opacity={ramp(f, 12, 8)}>Ø45</text>
    </svg>
  );
};
const Chips: React.FC<{ f: number; y: number; from: number }> = ({ f, y, from }) => (
  <div style={{ position: 'absolute', left: 0, right: 0, top: y, display: 'flex', justifyContent: 'center', gap: 20 }}>
    {[`Materijal ${M.calc.mat}`, `${M.calc.qty} kom`, 'tokareno'].map((t, i) => {
      const p = ramp(f, from + i * 3, 10, EASE.overshoot);
      return <div key={t} style={{ padding: '16px 32px', borderRadius: 999, fontSize: 40, fontWeight: 600, background: C.dSheet, boxShadow: `inset 0 0 0 2px ${rgba(ACC, 0.5)}`, opacity: Math.min(1, p), transform: `scale(${mix(0.8, 1, p)})` }}>{t}</div>;
    })}
  </div>
);
const Hook: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Stage cy={50}>
      <Head text={'Koliko košta\n*ovaj dio?*'} f={f} from={-8} top={330} size={176} />
      <AbsoluteFill style={{ transform: `scale(${1 + 0.03 * ramp(f, 0, 80, EASE.linear)})`, transformOrigin: '50% 48%' }}><Shaft f={f} y={762} /></AbsoluteFill>
      <Chips f={f} y={1172} from={12} />
      <div style={{ position: 'absolute', left: 0, right: 0, top: 1284, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 14, opacity: ramp(f, 18, 8), transform: `translateY(${(1 - ramp(f, 18, 12)) * 24}px)` }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 20, fontSize: 68, fontWeight: 720, ...wdth(80), lineHeight: 1 }}><Logo size={70} draw={1} /><span>CNC<span style={{ color: C.cyan }}>.</span>Quote</span></div>
        <div style={{ fontSize: 50, fontWeight: 600, color: '#dbe3ea' }}>Aplikacija za izradu CNC ponuda</div>
      </div>
    </Stage>
  );
};

// ───────── the calculation on the app's phone layout ─────────
const K = 2.5, UI_TOP = 800, FOCUS_Y = 1150; // UI window top; screen y where the active field sits
const CL = { part: bt(1), drawing: bt(3), qty: bt(5), rod: bt(7), mat: bt(8), option: bt(10), dimD: bt(11), dimL: bt(12), machine: bt(14), cycle: bt(15) };
type Key = keyof typeof CL;
const PER = 2, cc = M.calc;
const endOf = (k: Key, n: number) => CL[k] + 3 + n * PER;
const CYC = endOf('cycle', cc.cycle.length) + 2;
const SWAP: [string, number][] = [['s1', 0], ['s2', endOf('drawing', cc.drawing.length) + 2], ['s3', endOf('qty', cc.qty.length) + 2], ['s4', CL.rod + 3], ['s5open', CL.mat + 2], ['s5', CL.option + 3], ['s6', endOf('dimL', cc.L.length) + 2], ['s7', CL.machine + 3]];
const at = (n: string) => SWAP.find(([k]) => k === n)![1];
const PRICES: [string, number][] = [['s0', -99], ['s3', at('s3')], ['s4', at('s4')], ['s5', at('s5')], ['s6', at('s6')], ['s7', CYC]];
const ctr = (b: Box, dx = 0.5) => ({ x: b.x + b.w * dx, y: b.y + b.h / 2 });
const T: Record<Key, { x: number; y: number }> = {
  part: ctr(S7.part, 0.45), drawing: ctr(S7.drawing!, 0.65), qty: ctr(S7.qty), rod: ctr(S7.rodTab!), mat: ctr(S7.mat, 0.45), option: ctr(M.matOpen.options[0], 0.3),
  dimD: ctr(S7.dimD!, 0.65), dimL: ctr(S7.dimL!, 0.65), machine: ctr(S7.machine), cycle: ctr(S7.cycle!, 0.65),
};
const ORDER = Object.keys(CL) as Key[];
const SCROLL = [{ f: 0, y: 700 }, { f: bt(1) - 2, y: 905 }, { f: CL.rod - 16, y: 905 }, { f: CL.rod - 3, y: 1375 }, { f: CL.option - 14, y: 1375 }, { f: CL.option - 3, y: 1480 }, { f: CL.option + 5, y: 1480 }, { f: CL.dimD - 1, y: 1690 },
  { f: CL.machine - 16, y: 1690 }, { f: CL.machine - 3, y: 1985 }, { f: 999, y: 1985 }].map((k) => ({ ...k, x: 0, s: 1 }));
const scrollAt = (f: number) => camPath(SCROLL, f, EASE.smooth).y;
const STEPS: [number, string][] = [[0, 'Upišite dio.\nCijena se računa *odmah.*'], [CL.rod - 8, 'Materijal\niz *današnjeg* cjenika.'], [CL.dimD - 8, 'Dimenzije\n*sirovca.*'], [CL.machine - 10, 'Stroj i\n*vrijeme* obrade.']];

const PriceCard: React.FC<{ f: number; w: number }> = ({ f, w }) => {
  const i = PRICES.filter(([, a]) => f >= a).length - 1, [n, a] = PRICES[i], prev = PRICES[Math.max(0, i - 1)][0];
  const pulse = i > 0 ? 1 - ramp(f, a, 16, EASE.out) : 0, k = w / 396;
  const img = { position: 'absolute' as const, left: 0, top: 0, width: w, height: 224 * k };
  return (
    <div style={{ position: 'absolute', left: (1080 - w) / 2, top: 452, width: w, height: 163 * k, borderRadius: 22, overflow: 'hidden', transform: `scale(${1 + 0.035 * pulse})`,
      boxShadow: `0 0 0 ${2 + 4 * pulse}px ${rgba(C.cyan, 0.3 + 0.7 * pulse)}, 0 0 ${70 * pulse}px ${rgba(C.cyan, 0.5 * pulse)}, 0 26px 60px rgba(0,0,0,0.6)` }}>
      <Img src={staticFile(`textures/mob/price-${prev}.png`)} style={img} />
      <Img src={staticFile(`textures/mob/price-${n}.png`)} style={{ ...img, opacity: i > 0 ? Math.min(1, (f - a + 1) / 3) : 1 }} />
    </div>
  );
};

const Calc: React.FC = () => {
  const f = useCurrentFrame();
  const st = SWAP.filter(([, a]) => f >= a).pop()![0];
  const PH = M.states[0].pageH, sy = scrollAt(f);
  const tex = (n: string) => `textures/mob/calc-${n}.png`;
  const ext = M.ext as Record<string, number[]>;
  const typed = (k: string, n: number) => ({ pad: ext[k][0] - 1, textW: ext[k][1] - ext[k][0] + 2, chars: n, pageW: 432, pageH: PH, f, per: PER });
  const toY = (y: number) => FOCUS_Y - UI_TOP + (y - sy) * K; // inside the window
  const foc = (k: Key, until: number) => (f >= CL[k] && f < until ? Math.min(1, (f - CL[k] + 1) / 3) : 0);
  let fp = { x: 330, y: 1000 };
  for (const k of ORDER) { const u = ramp(f, CL[k] - 12, 10, EASE.swift); fp = { x: mix(fp.x, T[k].x, u), y: mix(fp.y, T[k].y, u) }; }
  const press = pressAt(f, ORDER.map((k) => CL[k]));
  const nearClick = Math.max(...ORDER.map((k) => ramp(f, CL[k] - 12, 6, EASE.out) * (1 - ramp(f, CL[k] + 8, 8, EASE.out))));
  const step = STEPS.filter(([a]) => f >= a).length - 1;
  const L = M.matOpen.list;
  return (
    <Stage cy={30}>
      <Head key={step} text={STEPS[step][1]} f={f} from={STEPS[step][0]} top={186} size={92} out={step < STEPS.length - 1 ? STEPS[step + 1][0] - 5 : undefined} />
      <div style={{ position: 'absolute', left: 0, right: 0, top: UI_TOP - 0, bottom: 0, overflow: 'hidden', transform: `translateY(${(1 - ramp(f, 0, 16, EASE.snappy)) * 500}px)`, borderRadius: '44px 44px 0 0', boxShadow: `0 -2px 0 2px ${rgba(ACC, 0.35)}, 0 -30px 80px rgba(0,0,0,0.6)`, background: C.dPaper }}>
        <SpeedBlur vx={0} vy={velocity(scrollAt, f) * K} amount={0.12} max={14}>
          <div style={{ position: 'absolute', left: 0, top: 0, width: 432, height: PH, zoom: K, transform: `translateY(${(toY(0) / K).toFixed(3)}px)` }}>
            <Img src={staticFile(tex(st))} style={{ position: 'absolute', width: 432, height: 'auto' }} />
            {(st === 's2' || st === 's3') ? (() => { const b = st === 's2' ? { x: S7.qty.x - 48, w: 55 } : { x: S7.qty.x + S7.qty.w - 6, w: 54 }, y = S7.qty.y - 6; return (
              <div style={{ position: 'absolute', left: b.x, top: y, width: b.w, height: S7.qty.h + 12, overflow: 'hidden' }}><Img src={staticFile(tex('s1'))} style={{ position: 'absolute', left: -b.x, top: -y, width: 432, height: 'auto' }} /></div>
            ); })() : null}
            <TypeReveal src={tex('s2')} b={S7.part} start={CL.part + 3} {...typed('part', cc.part.length)} caret={f < CL.drawing} until={at('s2')} />
            <TypeReveal src={tex('s2')} b={S7.drawing!} start={CL.drawing + 3} {...typed('drawing', cc.drawing.length)} until={at('s2')} />
            <TypeReveal src={tex('s3')} b={S7.qty} start={CL.qty + 3} {...typed('qty', cc.qty.length)} clear={CL.qty + 1} until={at('s3')} />
            {st === 's5open' ? (
              <>
                <TypeReveal src={tex('s5open')} b={S7.mat} start={CL.mat + 3} {...typed('mat', cc.query.length)} clear={CL.mat + 2} />
                {f < CL.mat + 9 ? (
                  <div style={{ position: 'absolute', left: L.x - 4, top: L.y - 1, width: L.w + 8, height: L.h + 6, overflow: 'hidden' }}>
                    <Img src={staticFile(tex('s4'))} style={{ position: 'absolute', left: -(L.x - 4), top: -(L.y - 1), width: 432, height: 'auto' }} />
                  </div>
                ) : null}
              </>
            ) : null}
            <TypeReveal src={tex('s6')} b={S7.dimD!} start={CL.dimD + 3} {...typed('dimD', cc.D.length)} clear={CL.dimD + 1} caret={f < CL.dimL} until={at('s6')} />
            <TypeReveal src={tex('s6')} b={S7.dimL!} start={CL.dimL + 3} {...typed('dimL', cc.L.length)} clear={CL.dimL + 1} until={at('s6')} />
            {f >= at('s7') && f < CL.cycle + 1 ? (
              <div style={{ position: 'absolute', left: S7.cycle!.x + 2, top: S7.cycle!.y + 2, width: S7.cycle!.w - 4, height: S7.cycle!.h - 4, overflow: 'hidden' }}>
                <Img src={staticFile(tex('s6'))} style={{ position: 'absolute', left: -(S7.cycle!.x + 2), top: -(S7.cycle!.y + 2), width: 432, height: 'auto' }} />
              </div>
            ) : null}
            <TypeReveal src={tex('s7')} b={S7.cycle!} start={CL.cycle + 3} {...typed('cycle', cc.cycle.length)} clear={CL.cycle + 1} until={CYC + 8} />
            <Focus b={S7.part} on={foc('part', CL.drawing)} /><Focus b={S7.drawing!} on={foc('drawing', CL.qty)} /><Focus b={S7.qty} on={foc('qty', CL.rod - 8)} />
            <Focus b={S7.mat} on={foc('mat', CL.option + 2)} /><Focus b={S7.dimD!} on={foc('dimD', CL.dimL)} /><Focus b={S7.dimL!} on={foc('dimL', CL.machine - 8)} />
            <Focus b={S7.machine} on={foc('machine', CL.cycle)} /><Focus b={S7.cycle!} on={foc('cycle', 999)} />
          </div>
        </SpeedBlur>
        {/* fingertip */}
        <div style={{ position: 'absolute', left: fp.x * K - 46, top: toY(fp.y) - 46, width: 92, height: 92, borderRadius: '50%', opacity: nearClick * 0.9, transform: `scale(${1 - 0.22 * press})`,
          background: `radial-gradient(circle, ${rgba('#ffffff', 0.5)} 0%, ${rgba('#ffffff', 0.22)} 60%, ${rgba('#ffffff', 0.08)} 100%)`, boxShadow: `0 0 0 3px ${rgba('#ffffff', 0.75)}, 0 10px 30px rgba(0,0,0,0.5)` }} />
        {ORDER.map((k) => { const p = ramp(f, CL[k], 13, EASE.out); return f >= CL[k] && p < 1 ? <div key={k} style={{ position: 'absolute', left: T[k].x * K - 120 * p - 40, top: FOCUS_Y - UI_TOP + (T[k].y - scrollAt(f)) * K - 120 * p - 40, width: 240 * p + 80, height: 240 * p + 80, borderRadius: '50%', boxSizing: 'border-box', border: `4px solid ${ACC}`, opacity: 1 - p }} /> : null; })}
      </div>
      <PriceCard f={f} w={760} />
    </Stage>
  );
};

// ───────── the answer ─────────
const Price: React.FC = () => {
  const f = useCurrentFrame();
  const p = ramp(f, 0, 9, EASE.overshoot);
  return (
    <Stage cy={48}>
      <Head text={'Evo *odgovora.*'} f={f} from={0} top={330} size={128} />
      <Shaft f={f + 40} y={480} s={0.6} />
      <div style={{ position: 'absolute', left: 0, right: 0, top: 900, textAlign: 'center', transform: `scale(${mix(1.5, 1, p)})`, opacity: Math.min(1, ramp(f, 0, 4, EASE.linear)) }}>
        <Circle color={C.cyan} strokeWidth={9} iterations={2} seed={7} padding={{ top: 14, right: 40, bottom: 18, left: 40 }} progress={ramp(f, 12, 14, EASE.swift)}>
          <span style={{ fontSize: 236, fontWeight: 760, ...wdth(74), lineHeight: 1, letterSpacing: '-0.02em', whiteSpace: 'nowrap' }}>{PRICE_TXT}</span>
        </Circle>
      </div>
      <div style={{ position: 'absolute', left: 0, right: 0, top: 1235, textAlign: 'center', fontSize: 58, fontWeight: 600, color: '#c3ced8', opacity: ramp(f, 8, 8) }}>po komadu, za {cc.qty} komada</div>
    </Stage>
  );
};

// ───────── the printed quote ─────────
// generates top to bottom on the whole sheet → pushes in to the price → pulls back to the finished document
const FULL = { x: 397, y: 713, s: 1.08 }; // whole A4 sheet: top edge at y 360, last text line above y 1480
const PDF_KEYS = [{ f: 0, ...FULL }, { f: 88, ...FULL }, { f: 106, x: 520, y: 551, s: 2.35 }, { f: 134, x: 520, y: 551, s: 2.4 }, { f: 154, ...FULL }, { f: 400, ...FULL }];
const GEN = [16, 64]; // frames in which the document writes itself
const Pdf: React.FC = () => {
  const f = useCurrentFrame();
  const cam = camPath(PDF_KEYS, f, EASE.smooth), P = W.pdf, up = ramp(f, 0, 16, EASE.snappy);
  const box = { x: 551, y: 488, w: 48, h: 18 }, tot = P.totLines[2];
  const gy = mix(100, 1040, ramp(f, GEN[0], GEN[1] - GEN[0], EASE.linear)), gen = f < GEN[1] + 6;
  const back = ramp(f, 134, 14, EASE.out);
  return (
    <Stage cy={50}>
      <div style={{ position: 'absolute', left: 0, top: 0, width: P.sheet.w, height: P.sheet.h, zoom: cam.s, transform: `translate(${(540 / cam.s - cam.x).toFixed(3)}px, ${((1130 + (1 - up) * 1500) / cam.s - cam.y).toFixed(3)}px)`, borderRadius: 6, background: '#fff', boxShadow: `0 0 90px ${rgba(ACC, 0.28)}, 0 40px 120px rgba(0,0,0,0.8)` }}>
        <Img src={staticFile('textures/mob/quote-pdf.png')} style={{ position: 'absolute', width: P.sheet.w, height: P.sheet.h, borderRadius: 6 }} />
        {gen ? (
          <>
            <div style={{ position: 'absolute', left: 0, right: 0, top: gy, bottom: 0, background: '#fff', borderRadius: '0 0 6px 6px' }} />
            <div style={{ position: 'absolute', left: 60, right: 60, top: gy - 46, height: 46, opacity: f >= GEN[0] ? 1 - ramp(f, GEN[1], 6) : 0, background: `linear-gradient(${rgba(C.dykem, 0)}, ${rgba(C.dykem, 0.16)})`, borderBottom: `2.5px solid ${C.dykem}` }} />
          </>
        ) : null}
        <div style={{ position: 'absolute', left: tot.x - 6, top: tot.y + 2, width: (tot.w + 12) * ramp(f, 118, 12, EASE.out), height: tot.h - 2, borderRadius: 5, background: rgba(C.dykem, 0.18), mixBlendMode: 'multiply' }} />
        <div style={{ position: 'absolute', left: box.x, top: box.y }}>
          <Circle color={C.dykem} strokeWidth={2.6} iterations={2} seed={11} padding={{ top: 7, right: 7, bottom: 9, left: 10 }} progress={ramp(f, 104, 12, EASE.swift)}><div style={{ width: box.w, height: box.h }} /></Circle>
        </div>
        <div style={{ position: 'absolute', left: box.x + box.w / 2, top: box.y + box.h + 18, transform: 'translateX(-50%)', opacity: ramp(f, 112, 7) * (1 - back), whiteSpace: 'nowrap', padding: '4px 11px', borderRadius: 99, background: C.dykem, color: '#fff', fontWeight: 650, fontSize: 14 }}>{PRICE_TXT} / kom · iz kalkulacije</div>
      </div>
      <div style={{ position: 'absolute', left: 0, right: 0, top: 0, height: 356, background: `linear-gradient(${C.dPaper} 90%, ${rgba(C.dPaper, 0)})` }} />
      <Head key={f < 136 ? 'a' : 'b'} text={f < 136 ? 'Gotova *ponuda.*' : 'Spremna *za kupca.*'} f={f} from={f < 136 ? 3 : 136} top={192} size={118} />
    </Stage>
  );
};

// ───────── every page ─────────
type Pg = { name: string; head: string; src: string; w: number; x: number; y0: number; y1: number; k: number; bg: [string, string]; mark?: Box };
const PG: Pg[] = [
  { name: 'Ponude', head: 'Sve ponude,\njedan popis.', src: 'wt/page-ponude', w: 1920, x: 318, y0: 282, y1: 292, k: 2, bg: ['#1c2b3b', '#0a1118'], mark: W.pages.ponude.rows[0] },
  { name: 'Statistika', head: 'Koliko nudite.\nKoliko dobijete.', src: 'mob/tall-statistika', w: 432, x: 18, y0: 306, y1: 560, k: 2.5, bg: ['#3a57ec', '#1d32ab'] },
  { name: 'Klijenti', head: 'Svi kupci na\njednom mjestu.', src: 'wt/page-klijenti', w: 1920, x: 318, y0: 232, y1: 238, k: 2, bg: ['#25394c', '#0f1a25'], mark: W.pages.klijenti.rows[1] },
  { name: 'Materijali i cijene', head: 'Cijene metala,\nsvaki radni dan.', src: 'mob/tall-materijali', w: 432, x: 18, y0: 328, y1: 460, k: 2.5, bg: ['#3a57ec', '#1d32ab'] },
  { name: 'Postavke', head: 'Izgled birate\nsami.', src: 'mob/tall-postavke', w: 432, x: 30, y0: 322, y1: 560, k: 2.65, bg: ['#1c2b3b', '#0a1118'] },
];
const PB = 3 * B;
const pushY = (f: number) => PG.reduce((a, _, i) => (i ? a + ramp(f, i * PB - 5, 15, EASE.swift) * 1920 : 0), 0);
const Tour: React.FC = () => {
  const f = useCurrentFrame();
  const y = pushY(f);
  return (
    <AbsoluteFill style={{ background: C.dPaper, overflow: 'hidden', fontFamily: FONT, color: '#fff' }}>
      <SpeedBlur vx={0} vy={-velocity(pushY, f)} amount={0.09} max={26}>
        {PG.map((p, i) => {
          const top = i * 1920 - y;
          if (Math.abs(top) >= 1920) return null;
          const t0 = i * PB, sc = mix(p.y0, p.y1, ramp(f, t0 + 9, 26, EASE.smooth)), wash = ramp(f, t0 + 12, 12, EASE.out);
          return (
            <AbsoluteFill key={p.name} style={{ transform: `translateY(${top.toFixed(1)}px)`, background: `linear-gradient(172deg, ${p.bg[0]}, ${p.bg[1]})` }}>
              <div style={{ position: 'absolute', left: 0, right: 0, top: 200, textAlign: 'center', fontSize: 38, fontWeight: 650, letterSpacing: '0.12em', textTransform: 'uppercase', color: '#aebcff' }}>{`${i + 1}/5  ${p.name}`}</div>
              <Head text={p.head} f={f} from={t0 - (i ? 3 : 0)} top={268} size={132} />
              <div style={{ position: 'absolute', left: 40, top: 640, width: 1000, height: 1400, borderRadius: 30, overflow: 'hidden', background: C.dPaper, boxShadow: '0 0 0 2px rgba(255,255,255,0.16), 0 50px 110px rgba(0,0,0,0.55)' }}>
                <div style={{ position: 'absolute', left: 0, top: 0, width: p.w, zoom: p.k, transform: `translate(${-p.x}px, ${-sc}px)` }}>
                  <Img src={staticFile(`textures/${p.src}.png`)} style={{ position: 'absolute', left: 0, top: 0, width: p.w }} />
                  {p.mark ? <div style={{ position: 'absolute', left: p.mark.x, top: p.mark.y, width: p.mark.w * wash, height: p.mark.h, background: rgba(ACC, 0.2), boxShadow: `inset 5px 0 0 ${ACC}` }} /> : null}
                </div>
              </div>
            </AbsoluteFill>
          );
        })}
      </SpeedBlur>
    </AbsoluteFill>
  );
};

// ───────── sign-off ─────────
const Out: React.FC = () => {
  const f = useCurrentFrame();
  const p = ramp(f, 0, 12, EASE.overshoot);
  return (
    <Stage cy={44}>
      <AbsoluteFill style={{ opacity: 1 - ramp(f, F.end - F.outro - 9, 9, EASE.linear) }}>
        <div style={{ position: 'absolute', left: 390, top: 370, width: 300, height: 300, transform: `scale(${mix(1.5, 1, p)})`, opacity: Math.min(1, p) }}><Logo size={300} draw={ramp(f, 2, 14, EASE.smooth)} /></div>
        <div style={{ position: 'absolute', left: 0, right: 0, top: 725, display: 'flex', justifyContent: 'center', fontSize: 188, fontWeight: 700, ...wdth(80), lineHeight: 1 }}>
          {WORDMARK.map((ch, i) => { const t = ramp(f, 5 + i * 1.6, 9, EASE.snappy); return <span key={i} style={{ display: 'inline-block', opacity: t, transform: `translateY(${(1 - t) * 50}px)`, color: i === 3 ? C.cyan : undefined }}>{ch}</span>; })}
        </div>
        <div style={{ position: 'absolute', left: 400, top: 960, width: 280, height: 8, borderRadius: 4, background: ACC, transform: `scaleX(${ramp(f, 20, 12, EASE.swift)})` }} />
        <div style={{ position: 'absolute', left: 60, right: 60, top: 1005, textAlign: 'center', fontSize: 66, fontWeight: 600, lineHeight: 1.2, opacity: ramp(f, 24, 10), transform: `translateY(${(1 - ramp(f, 24, 12)) * 20}px)` }}>Aplikacija za kalkulacije<br />i ponude u CNC obradi</div>
        <div style={{ position: 'absolute', left: 0, right: 0, top: 1235, display: 'flex', justifyContent: 'center', opacity: Math.min(1, ramp(f, 46, 5)), transform: `scale(${mix(0.8, 1, ramp(f, 46, 12, EASE.overshoot))})` }}>
          <div style={{ padding: '26px 64px', borderRadius: 24, background: ACC, color: '#0a1230', fontSize: 66, fontWeight: 720 }}>Javite se za demo</div>
        </div>
        <div style={{ position: 'absolute', left: 0, right: 0, top: 1392, textAlign: 'center', fontSize: 52, fontWeight: 600, opacity: ramp(f, 54, 10) }}>risek-technology.com</div>
      </AbsoluteFill>
    </Stage>
  );
};

const SFX = [
  { from: 0, src: 'mill.mp3', volume: 0.5, dur: ENG_DURATION + 6, note: 'milling' },
  sfx(44, 'whoosh-fast.mp3', 0.16, 'cut to macro 2'), sfx(87, 'whoosh-fast.mp3', 0.18, 'cut to the plate'), sfx(104, 'whoosh-big.mp3', 0.26, 'tool lifts'), sfx(F.hook + 2, 'transition-soft.mp3', 0.35, 'question'), sfx(F.calc, 'whoosh-fast.mp3', 0.35, 'calculator in'),
  ...ORDER.map((k, i) => sfx(F.calc + CL[k], i % 2 ? 'switch-click-quick.mp3' : 'click-camera.mp3', i % 2 ? 0.3 : 0.42, `tap ${k}`)),
  ...([['part', 11], ['drawing', 9], ['qty', 2], ['mat', 3], ['dimD', 2], ['dimL', 3], ['cycle', 2]] as [Key, number][]).map(([k, n]) => sfx(F.calc + CL[k] + 3, 'keyboard.mp3', 0.28, `type ${k}`, n * PER + 2)),
  sfx(F.price, 'impact-deep-whoosh.mp3', 0.42, 'the price'), sfx(F.price + 14, 'sparkle-touch.mp3', 0.35, 'circle', 40),
  sfx(F.pdf + 4, 'transition-soft.mp3', 0.36, 'sheet'), sfx(F.pdf + GEN[0], 'keyboard.mp3', 0.26, 'document writes itself', GEN[1] - GEN[0]), sfx(F.pdf + GEN[1], 'sparkle-touch.mp3', 0.3, 'document done', 36),
  sfx(F.pdf + 98, 'swoosh-quick.mp3', 0.3, 'push to the price'), sfx(F.pdf + 144, 'swoosh-quick.mp3', 0.26, 'back to the whole quote'),
  ...[0, 1, 2, 3, 4].map((i) => sfx(F.tour + Math.round(i * PB), 'swoosh-quick.mp3', 0.32, `page ${i + 1}`)),
  sfx(F.outro, 'riser-cine.mp3', 0.3, 'riser', 24), sfx(F.outro + 2, 'impact-deep-whoosh.mp3', 0.4, 'logo'), sfx(F.outro + 26, 'sparkle-touch.mp3', 0.34, 'tagline', 50), sfx(F.outro + 46, 'click-camera.mp3', 0.4, 'call to action'),
];
const LEAKS = [F.hook, F.price, F.outro];

export const Reel: React.FC<{ bgm?: boolean }> = ({ bgm = true }) => {
  useFonts();
  const shot = (a: keyof typeof AT, b: keyof typeof AT, el: React.ReactNode) => <Sequence name={a} from={F[a]} durationInFrames={F[b] - F[a]}>{el}</Sequence>;
  return (
    <AbsoluteFill style={{ background: C.dPaper }}>
      {bgm ? <Audio src={staticFile('audio/bgm-tech-house.mp3')} trimBefore={BGM_FROM} volume={(f) => 0.34 * Math.min(1, f / 20) * Math.min(1, Math.max(0, (REEL_TOTAL - f) / 30)) * interpolate(f, [CUTDUCK, F.hook + 6], [0.6, 1], clamp)} /> : null}
      {SFX.map((s, i) => <Sequence key={i} from={s.from} durationInFrames={s.dur ?? 90}><Audio src={staticFile(`audio/${s.src}`)} volume={s.volume} /></Sequence>)}
      {shot('engrave', 'hook', <EngraveShot />)}
      {shot('hook', 'calc', <Hook />)}
      {shot('calc', 'price', <Calc />)}
      {shot('price', 'pdf', <Price />)}
      {shot('pdf', 'tour', <Pdf />)}
      {shot('tour', 'outro', <Tour />)}
      {shot('outro', 'end', <Out />)}
      {LEAKS.map((c, i) => <Sequence key={c} from={c - 10} durationInFrames={20}><LightLeakOverlay seed={i + 3} /></Sequence>)}
      <Grain opacity={0.045} blend="soft-light" />
    </AbsoluteFill>
  );
};
const CUTDUCK = 110;
