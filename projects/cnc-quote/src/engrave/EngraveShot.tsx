// Opening shot: a CNC spindle engraves "POWERED BY" + the RISEK Technology logo into a black anodised plate.
// Path traced in Blender (blender/engrave.py): two macros, then the tool finishes TECHNOLOGY and lifts away.
// The rendered plates live in public/engrave/{tall,wide}/NNNN.jpg; frames after 125 are a slow push on the last one.
import React from 'react';
import { AbsoluteFill, Img, staticFile, useCurrentFrame, useVideoConfig } from 'remotion';
import { EASE, Grain, Vignette, ramp } from '../lib/Polish';

export const ENG_DURATION = 145; // 10 beats at 124 BPM; cuts on beats 3 and 6
export const ENG_CUTS = [44, 87];
export const ENG_CUT_END = 100;
const LAST = 125;

export const EngraveShot: React.FC = () => {
  const f = useCurrentFrame();
  const { width, height } = useVideoConfig();
  const n = Math.min(f, LAST);
  const push = 1 + 0.018 * ramp(f, LAST - 1, 40, EASE.smooth);
  return (
    <AbsoluteFill style={{ background: '#05070a' }}>
      <Img src={staticFile(`engrave/${height > width ? 'tall' : 'wide'}/${String(n).padStart(4, '0')}.jpg`)} style={{ width: '100%', height: '100%', objectFit: 'cover', transform: `scale(${push})`, filter: 'contrast(1.06) saturate(0.92)' }} />
      <Vignette strength={0.35} color="#020406" inner={0.55} />
      <Grain opacity={0.07} blend="soft-light" />
    </AbsoluteFill>
  );
};
