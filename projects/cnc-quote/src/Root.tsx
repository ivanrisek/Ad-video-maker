import React from 'react';
import { Composition, Still } from 'remotion';
import { EngraveShot, ENG_DURATION } from './engrave/EngraveShot';
import { Reel, REEL, REEL_TOTAL } from './social/Reel';
import { Cover } from './social/Cover';
import { Main, TOTAL } from './Main';
import { Walkthrough, WT_TOTAL } from './wt/Walkthrough';

export const Root: React.FC = () => (
  <>
    <Composition id="CncPromo" component={Main} defaultProps={{ bgm: true }} durationInFrames={TOTAL} fps={30} width={1920} height={1080} />
    <Composition id="CncWalkthrough" component={Walkthrough} defaultProps={{ bgm: true }} durationInFrames={WT_TOTAL} fps={30} width={1920} height={1080} />
    <Composition id="CncReel" component={Reel} defaultProps={{ bgm: true }} durationInFrames={REEL_TOTAL} fps={30} width={REEL.w} height={REEL.h} />
    <Still id="ReelCover" component={Cover} width={1080} height={1920} />
  </>
);
