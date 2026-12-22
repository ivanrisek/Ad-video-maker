// Reel cover (1080×1920). Name and description sit inside y 240–1680, the 3:4 crop Instagram shows on the profile grid; the maker logo is below it (user request).
import React from 'react';
import { AbsoluteFill, Img, staticFile } from 'remotion';
import { C, FONT, Logo, rgba, useFonts, wdth } from '../lib/Brand';

export const Cover: React.FC = () => {
  useFonts();
  return (
    <AbsoluteFill style={{ background: C.dPaper, fontFamily: FONT, color: '#fff', overflow: 'hidden' }}>
      <Img src={staticFile('engrave/tall/0004.jpg')} style={{ position: 'absolute', left: 0, top: -130, width: 1080, height: 1920, filter: 'contrast(1.06) brightness(1.06)' }} />
      <AbsoluteFill style={{ background: `linear-gradient(${rgba(C.dPaper, 0.35)} 0%, ${rgba(C.dPaper, 0)} 16%, ${rgba(C.dPaper, 0)} 46%, ${rgba(C.dPaper, 0.9)} 60%, ${C.dPaper} 74%)` }} />
      <AbsoluteFill style={{ background: `radial-gradient(ellipse 85% 26% at 50% 70%, ${rgba(C.dykem, 0.42)} 0%, ${rgba(C.dykem, 0)} 74%)` }} />
      <div style={{ position: 'absolute', left: 0, right: 0, top: 1130, display: 'flex', flexDirection: 'column', alignItems: 'center' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 30, fontSize: 164, fontWeight: 760, ...wdth(76), lineHeight: 1, letterSpacing: '-0.01em' }}>
          <Logo size={152} /><span>CNC<span style={{ color: C.cyan }}>.</span>Quote</span>
        </div>
        <div style={{ marginTop: 52, fontSize: 84, fontWeight: 700, ...wdth(84), lineHeight: 1.12, textAlign: 'center' }}>Kalkulacije i ponude<br /><span style={{ color: C.dAcc }}>za CNC obradu</span></div>
      </div>
      <Img src={staticFile('brand/risek-technology-trim.png')} style={{ position: 'absolute', left: 540 - 175, top: 1735, width: 350, height: 'auto' }} />
    </AbsoluteFill>
  );
};
