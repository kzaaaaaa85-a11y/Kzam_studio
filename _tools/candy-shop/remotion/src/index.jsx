import React from 'react';
import {registerRoot, Composition, AbsoluteFill, Audio, Img, staticFile, useCurrentFrame, spring, interpolate, delayRender, continueRender} from 'remotion';
const FPS = 30, N = 330;
const h = delayRender('font');
const ff = new FontFace('Cairo', `url(${staticFile('Cairo.ttf')})`, {weight: '200 1000'});
ff.load().then(() => {document.fonts.add(ff); continueRender(h);});
const WORDS = [['لفّة', '#F2377F'], ['حوالين', '#7B4FD6'], ['الدكانة', '#12988D']];
const Title = () => {
  const f = useCurrentFrame();
  return <div dir="rtl" style={{position: 'absolute', top: 105, width: '100%', display: 'flex', justifyContent: 'center', gap: 20}}>
    {WORDS.map(([w, c], i) => {
      const a = spring({frame: f - 4 - i * 7, fps: FPS, config: {damping: 11, stiffness: 170, mass: .7}});
      const out = interpolate(f, [84 + i * 3, 94 + i * 3], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: t => t * t});
      return <span key={w} style={{fontFamily: 'Cairo', fontWeight: 900, fontSize: 98, lineHeight: 1.5, color: c,
        WebkitTextStroke: '17px #fff8f0', paintOrder: 'stroke fill', filter: 'drop-shadow(0 9px 0 rgba(90,60,130,.28))',
        transform: `translateY(${-out * 420}px) scale(${a}) rotate(${(1 - a) * (i - 1) * 25}deg)`}}>{w}</span>;
    })}
  </div>;
};
const Shop = () => {
  const f = useCurrentFrame();
  return <AbsoluteFill style={{background: '#FFD9E6'}}>
    <Img src={staticFile(`fr/${String(f + 1).padStart(4, '0')}.png`)} style={{width: '100%', height: '100%'}} />
    <Title />
    <Audio src={staticFile('music.wav')} volume={0.8} />
  </AbsoluteFill>;
};
registerRoot(() => <Composition id="CandyShop" component={Shop} durationInFrames={N} fps={FPS} width={1080} height={1920} />);
