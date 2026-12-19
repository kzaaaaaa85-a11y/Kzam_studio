import React from 'react';
import { Composition, registerRoot } from 'remotion';
import { Reel, REEL_DURATION } from './Reel';

const Root: React.FC = () =>
  React.createElement(Composition, {
    id: 'KzamReel', component: Reel as any, durationInFrames: REEL_DURATION, fps: 30, width: 1080, height: 1920,
    defaultProps: { bgm: true },
  });

registerRoot(Root);
