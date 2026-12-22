import React from 'react';
import { Composition } from 'remotion';
import { RisekReel } from './Reel';
import { FPS, TOTAL } from './timeline';
import { RisekReelCut, CUT_TOTAL } from './CutReel';
import { RisekLed, LED_TOTAL, LED_W, LED_H } from './Led';
import { RisekLedV1 } from './LedV1';
import { GbpCover, GbpLogo } from './Gbp';

export const RemotionRoot: React.FC = () => (
  <>
  <Composition
    id="RisekReel"
    component={RisekReel}
    durationInFrames={TOTAL}
    fps={FPS}
    width={1080}
    height={1920}
    defaultProps={{ bgm: true }}
  />
  <Composition
    id="RisekReelCut"
    component={RisekReelCut}
    durationInFrames={CUT_TOTAL}
    fps={FPS}
    width={1080}
    height={1920}
    defaultProps={{ bgm: true }}
  />
  <Composition id="RisekLed" component={RisekLed} durationInFrames={LED_TOTAL} fps={FPS} width={LED_W} height={LED_H} />
  <Composition id="RisekLedV1" component={RisekLedV1} durationInFrames={LED_TOTAL} fps={FPS} width={LED_W} height={LED_H} />
  <Composition id="GbpCoverTeam" component={GbpCover} durationInFrames={1} fps={FPS} width={1920} height={1080} defaultProps={{ photo: 'team' as const }} />
  <Composition id="GbpCoverDesk" component={GbpCover} durationInFrames={1} fps={FPS} width={1920} height={1080} defaultProps={{ photo: 'desk' as const }} />
  <Composition id="GbpLogo" component={GbpLogo} durationInFrames={1} fps={FPS} width={720} height={720} />
  </>
);
