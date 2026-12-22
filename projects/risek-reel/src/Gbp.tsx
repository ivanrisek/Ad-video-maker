// Google Business Profile images: 16:9 cover photos (real team / technician photos + logo) and a square logo.
// Text is kept minimal on purpose: Google prefers real photos and may not use heavily branded covers.
import React from 'react';
import { AbsoluteFill, Img, staticFile } from 'remotion';

const BLACK = '"Inter Display", "Helvetica Neue", Inter, Arial, sans-serif';

export const GbpCover: React.FC<{ photo: 'team' | 'desk' }> = ({ photo }) => (
  <AbsoluteFill style={{ background: '#070a14' }}>
    <Img src={staticFile(`img/gbp/${photo}.png`)} style={{ width: 1920, height: 1080, objectFit: 'cover', filter: 'contrast(1.05) saturate(1.08)' }} />
    {/* top shade so the logo reads over the server racks */}
    <AbsoluteFill style={{ background: 'linear-gradient(180deg, rgba(7,10,20,0.88) 0%, rgba(7,10,20,0.55) 22%, rgba(7,10,20,0) 42%)' }} />
    <AbsoluteFill style={{ background: 'radial-gradient(ellipse 85% 80% at 50% 55%, rgba(7,10,20,0) 60%, rgba(7,10,20,0.45) 100%)' }} />
    <div style={{ position: 'absolute', left: 0, right: 0, top: 30, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 12 }}>
      <Img src={staticFile('img/led/risek.png')} style={{ height: 128, filter: 'drop-shadow(0 0 24px rgba(120,175,255,0.35)) drop-shadow(0 6px 18px rgba(0,0,0,0.8))' }} />
      <div style={{ fontFamily: BLACK, fontWeight: 700, fontSize: 36, letterSpacing: '0.02em', color: '#e6e9ee', textShadow: '0 2px 14px rgba(0,0,0,0.85)' }}>
        IT podrška · Aplikacije i web · Infrastruktura
      </div>
    </div>
  </AbsoluteFill>
);

export const GbpLogo: React.FC = () => (
  <AbsoluteFill style={{ background: 'radial-gradient(circle at 50% 42%, #142048 0%, #070a14 72%)', alignItems: 'center', justifyContent: 'center' }}>
    <Img src={staticFile('img/led/risek.png')} style={{ width: 520, filter: 'drop-shadow(0 0 30px rgba(120,175,255,0.35))' }} /* fits inside Google's circular crop */ />
  </AbsoluteFill>
);
