import React from 'react';
import {
  AbsoluteFill, Audio, Img, Sequence, continueRender, delayRender, interpolate,
  staticFile, useCurrentFrame,
} from 'remotion';
import { EASE, Grain, Vignette, bezier, ramp, mix, velocity, SpeedBlur } from './Polish';

// Beat frames (30fps) from librosa beat_track on house-vibez.mp3, offset 16.07s.
export const B = [0, 15, 29, 45, 59, 74, 88, 103, 118, 133, 148, 162, 178, 192, 207, 222, 236, 251, 265, 281,
  295, 310, 325, 339, 355, 369, 384, 398, 414, 428, 442, 455, 468, 480, 495, 509];
export const REEL_DURATION = 510;

const C = {
  brown: '#3E2723', deep: '#1f1210', gold: '#D4AF37', goldHi: '#F0CF63', cream: '#F5F1E8', sand: '#E5DCCB',
};
const FONT = '"Cairo", "Noto Naskh Arabic", sans-serif';
const clamp = (x: number, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const inQuad = (t: number) => t * t;
const outCubic = (t: number) => 1 - Math.pow(1 - t, 3);
const inOutCubic = (t: number) => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2);
const hash = (n: number) => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };

// ───────── font loading ─────────
const useCairo = () => {
  const [handle] = React.useState(() => delayRender('cairo'));
  React.useEffect(() => {
    const f = new FontFace('Cairo', `url(${staticFile('Cairo.ttf')})`, { weight: '200 1000' });
    f.load().then((ff) => { (document as any).fonts.add(ff); continueRender(handle); })
      .catch(() => continueRender(handle));
  }, [handle]);
};

// ───────── shared stage ─────────
const Stage: React.FC<{ dim?: number }> = ({ dim = 0 }) => (
  <AbsoluteFill>
    <AbsoluteFill style={{ background: `radial-gradient(ellipse 90% 60% at 50% 38%, #5a3a30 0%, ${C.brown} 45%, ${C.deep} 100%)` }} />
    <AbsoluteFill style={{ background: `radial-gradient(ellipse 60% 30% at 50% 22%, rgba(240,207,99,0.10), rgba(240,207,99,0) 70%)` }} />
    <AbsoluteFill style={{ background: '#000', opacity: dim }} />
    <Vignette strength={0.55} inner={0.45} color="#120a08" />
  </AbsoluteFill>
);

// score-slam (slam-entrance-moves B): hover in front of lens, ease-in(quad) drop, spring settle.
const slam = (f: number, land: number) => {
  const hoverStart = land - 12;
  if (f < land - 6) {
    const a = ramp(f, hoverStart, 6, EASE.out);
    return { s: mix(2.75, 2.6, a), blur: 10, op: 0.55 * a };
  }
  if (f < land) {
    const t = inQuad(clamp((f - (land - 6)) / 6));
    return { s: mix(2.6, 0.965, t), blur: mix(10, 0, t), op: mix(0.55, 1, t) };
  }
  const k = f - land;
  return { s: 1 - 0.035 * Math.exp(-k / 4) * Math.cos(k * 0.9), blur: 0, op: 1 };
};

const ImpactRing: React.FC<{ f: number; at: number; x?: number; y: number; max?: number }> = ({ f, at, x = 540, y, max = 1500 }) => {
  const k = f - at;
  if (k < 0 || k > 22) return null;
  const grow = outCubic(clamp(k / 16));
  const fade = 1 - clamp(k / 22);
  const d = mix(120, max, grow);
  const w = mix(9, 1.5, grow);
  return (
    <div style={{
      position: 'absolute', left: x - d / 2, top: y - d / 2, width: d, height: d, borderRadius: '50%',
      border: `${w}px solid rgba(255,248,225,${0.95 * fade})`,
      boxShadow: `0 0 40px 10px rgba(212,175,55,${0.55 * fade}), inset 0 0 30px 6px rgba(212,175,55,${0.35 * fade})`,
    }} />
  );
};

// shards (impact-burst-kit) — deterministic
const Shards: React.FC<{ f: number; at: number; y: number }> = ({ f, at, y }) => {
  const k = f - at;
  if (k < 0 || k > 26) return null;
  const p = outCubic(clamp(k / 20));
  const fade = 1 - clamp((k - 6) / 20);
  return (
    <>
      {Array.from({ length: 14 }).map((_, i) => {
        const ang = (i / 14) * Math.PI * 2 + hash(i) * 0.4;
        const dist = mix(0, 280 + hash(i + 9) * 300, p);
        const sz = 10 + hash(i + 3) * 16;
        return (
          <div key={i} style={{
            position: 'absolute', left: 540 + Math.cos(ang) * dist - sz / 2, top: y + Math.sin(ang) * dist - sz / 2,
            width: sz, height: sz * 0.6, background: i % 3 === 0 ? C.cream : C.gold, opacity: fade,
            transform: `rotate(${ang * 57 + k * 14}deg)`, clipPath: 'polygon(0 0,100% 30%,70% 100%)',
          }} />
        );
      })}
    </>
  );
};

const shakeAt = (f: number, ats: number[], amp = 18) => {
  let y = 0;
  for (const a of ats) {
    const k = f - a;
    if (k >= 0 && k < 6) y += amp * Math.exp(-k / 1.6) * (k % 2 === 0 ? 1 : -1);
  }
  return y;
};

// ───────── S1 hook ─────────
const Hook: React.FC = () => {
  const f = useCurrentFrame();
  const l1 = slam(f, B[1]);
  const l2 = slam(f, B[3]);
  const exit = ramp(f, 62, 12, EASE.exit);
  const sy = shakeAt(f, [B[1], B[3]]);
  const flash = (a: number) => (f >= a && f < a + 3 ? 0.28 * (1 - (f - a) / 3) : 0);
  const line = (txt: string, st: { s: number; blur: number; op: number }, y: number, color: string, size: number) => (
    <div style={{
      position: 'absolute', left: 0, right: 0, top: y, textAlign: 'center', direction: 'rtl',
      fontFamily: FONT, fontWeight: 900, fontSize: size, color, lineHeight: 1.15,
      transform: `scale(${st.s})`, filter: st.blur > 0.3 ? `blur(${st.blur}px)` : undefined, opacity: st.op,
      textShadow: '0 12px 40px rgba(0,0,0,0.45)',
    }}>{txt}</div>
  );
  return (
    <AbsoluteFill>
      <Stage />
      <AbsoluteFill style={{ transform: `translateY(${sy}px) scale(${1 + exit * 0.35})`, opacity: 1 - exit }}>
        <div style={{
          position: 'absolute', left: 0, right: 0, top: 560, textAlign: 'center', fontFamily: FONT, fontWeight: 700,
          fontSize: 40, letterSpacing: 2, color: C.sand, opacity: ramp(f, 0, 10, EASE.out) * 0.8, direction: 'rtl',
        }}>صاحب كافيه أو مطعم؟</div>
        <ImpactRing f={f} at={B[1]} y={780} />
        {line('لايكات كثير…', l1, 700, C.cream, 128)}
        <ImpactRing f={f} at={B[3]} y={990} />
        <Shards f={f} at={B[3]} y={990} />
        {line('وطلبات قليلة؟', l2, 905, C.goldHi, 150)}
      </AbsoluteFill>
      <AbsoluteFill style={{ background: '#fff6dc', opacity: flash(B[1]) + flash(B[3]) }} />
      <Grain opacity={0.08} />
    </AbsoluteFill>
  );
};

// ───────── S2 magician card flourish ─────────
const CARD_W = 700, CARD_H = 1050, CARD_Y = 140;
const Card: React.FC = () => {
  const f = useCurrentFrame(); // local; flash 0–9, flight 9–29, land 29 (= B7)
  const LAND = B[7] - B[5];
  const TAKEOFF = 9;
  // star flash
  const fl = f < 10 ? (f < 2.5 ? f / 2.5 : f < 5 ? 1 - 0.15 * Math.sin((f - 2.5) * 2.5) : 1 - (f - 5) / 5) : 0;
  const beamRot = -38 + 90 * inOutCubic(clamp(f / 9));
  // flight progress: slow-in then burst then decel
  const raw = clamp((f - TAKEOFF) / (LAND - TAKEOFF));
  const path = raw < 0.14 ? (raw / 0.14) * 0.06 : 0.06 + 0.94 * outCubic((raw - 0.14) / 0.86);
  const z = mix(14000, 0, path);
  const F = 1500;
  const scale = F / (F + z);
  const flying = f >= TAKEOFF && f < LAND;
  const turns = 5;
  const spinP = raw < 0.4 ? raw / 0.4 * 0.55 : 0.55 + 0.45 * (1 - Math.pow(1 - (raw - 0.4) / 0.6, 2.4));
  const rotY = f >= LAND ? 0 : 360 * turns * (1 - spinP) * -1;
  const arcX = Math.sin(Math.PI * path) * 260;
  const arcY = -Math.sin(Math.PI * path) * 220;
  const visible = f >= TAKEOFF;
  const posX = (fr: number) => {
    const r = clamp((fr - TAKEOFF) / (LAND - TAKEOFF));
    const p = r < 0.14 ? (r / 0.14) * 0.06 : 0.06 + 0.94 * outCubic((r - 0.14) / 0.86);
    return Math.sin(Math.PI * p) * 260;
  };
  const vx = flying ? velocity(posX, f) : 0;
  // landing pulse + sheen + light
  const k = f - LAND;
  const pulse = k >= 0 && k < 22 ? k / 22 : -1;
  const sheen = clamp((f - (LAND + 8)) / 16);
  const light = ramp(f, LAND - 2, 10, EASE.out);
  const cap1 = B[8] - B[5], cap2 = B[9] - B[5];
  const capIn = (at: number) => ramp(f, at, 12, EASE.snappy);
  return (
    <AbsoluteFill>
      <Stage dim={0.55 * (1 - light)} />
      {/* backlight */}
      <div style={{
        position: 'absolute', left: 540 - 600, top: CARD_Y + CARD_H / 2 - 600, width: 1200, height: 1200, borderRadius: '50%',
        background: 'radial-gradient(circle, rgba(240,207,99,0.30), rgba(240,207,99,0) 65%)', opacity: light,
      }} />
      {/* star flash */}
      {fl > 0 && (
        <div style={{ position: 'absolute', left: 540, top: CARD_Y + CARD_H / 2, opacity: fl }}>
          {[0, 90].map((r) => (
            <div key={r} style={{ position: 'absolute', transform: `rotate(${beamRot + r}deg)` }}>
              <div style={{ position: 'absolute', left: -420, top: -18, width: 840, height: 36, borderRadius: 18, background: 'linear-gradient(90deg, rgba(212,175,55,0), rgba(240,207,99,0.55), rgba(212,175,55,0))', filter: 'blur(10px)' }} />
              <div style={{ position: 'absolute', left: -420, top: -4, width: 840, height: 8, borderRadius: 4, background: 'linear-gradient(90deg, rgba(212,175,55,0), #F0CF63 30%, #fff 50%, #F0CF63 70%, rgba(212,175,55,0))' }} />
            </div>
          ))}
          <div style={{ position: 'absolute', left: -70, top: -70, width: 140, height: 140, borderRadius: '50%', background: 'radial-gradient(circle, rgba(255,240,190,0.95), rgba(212,175,55,0.4) 40%, rgba(212,175,55,0) 70%)' }} />
        </div>
      )}
      {/* card */}
      {visible && (
        <SpeedBlur vx={vx} amount={0.35} max={24}>
          <div style={{
            position: 'absolute', left: 540 - CARD_W / 2, top: CARD_Y, width: CARD_W, height: CARD_H,
            transform: `translate(${arcX}px, ${arcY}px) perspective(2400px) scale(${scale}) rotateY(${rotY}deg) rotateZ(${f >= LAND ? 0 : (1 - path) * 12}deg)`,
            transformStyle: 'preserve-3d',
          }}>
            <div style={{
              position: 'absolute', inset: 0, borderRadius: 34, overflow: 'hidden', backfaceVisibility: 'hidden',
              boxShadow: flying ? '0 0 60px 12px rgba(240,207,99,0.55)' : '0 50px 120px rgba(0,0,0,0.55), 0 12px 30px rgba(0,0,0,0.35)',
            }}>
              <Img src={staticFile('img/poster.jpg')} style={{ width: '100%', height: '100%', objectFit: 'cover' }} />
              {sheen > 0 && sheen < 1 && (
                <div style={{
                  position: 'absolute', top: -200, bottom: -200, width: 260, left: mix(-400, CARD_W + 200, EASE.smooth(sheen)),
                  background: 'linear-gradient(90deg, rgba(255,255,255,0), rgba(255,247,220,0.55), rgba(255,255,255,0))',
                  transform: 'rotate(18deg)', mixBlendMode: 'screen',
                }} />
              )}
            </div>
            <div style={{
              position: 'absolute', inset: 0, borderRadius: 34, backfaceVisibility: 'hidden', transform: 'rotateY(180deg)',
              background: `linear-gradient(160deg, #5a3a30, ${C.brown})`, border: `3px solid ${C.gold}`,
              display: 'flex', alignItems: 'center', justifyContent: 'center',
            }}>
              <Img src={staticFile('img/logo.png')} style={{ width: '78%' }} />
            </div>
          </div>
        </SpeedBlur>
      )}
      {pulse >= 0 && (
        <div style={{
          position: 'absolute', left: 540 - CARD_W / 2, top: CARD_Y, width: CARD_W, height: CARD_H, borderRadius: 34,
          border: `${mix(6, 1, pulse)}px solid rgba(240,207,99,${1 - pulse})`, transform: `scale(${1 + pulse * 0.18})`,
          boxShadow: `0 0 50px rgba(240,207,99,${0.6 * (1 - pulse)})`,
        }} />
      )}
      {/* caption */}
      <div style={{ position: 'absolute', left: 0, right: 0, top: CARD_Y + CARD_H + 70, textAlign: 'center', direction: 'rtl', fontFamily: FONT }}>
        <div style={{ fontWeight: 900, fontSize: 92, color: C.goldHi, opacity: capIn(cap1), transform: `translateY(${(1 - capIn(cap1)) * 40}px)` }}>
          30 تصميم + كابشن
        </div>
        <div style={{ fontWeight: 600, fontSize: 52, color: C.cream, marginTop: 6, opacity: capIn(cap2), transform: `translateY(${(1 - capIn(cap2)) * 30}px)` }}>
          كل شهر، جاهزة للنشر
        </div>
      </div>
      <Grain opacity={0.08} />
    </AbsoluteFill>
  );
};

// ───────── S3 beat-cut flashes ─────────
type Shot = { img: string; w: number; h: number; label: string; n: string; browser?: boolean };
const SHOTS: Shot[] = [
  { img: 'img/burger.jpg', w: 700, h: 1244, label: 'ريلز تجيب زبائن', n: '١' },
  { img: 'img/landing.jpg', w: 1010, h: 606, label: 'صفحة هبوط للمنيو والطلب', n: '٢', browser: true },
  { img: 'img/poster.jpg', w: 760, h: 1140, label: 'بوسترات للطباعة', n: '٣' },
];
const Cuts: React.FC = () => {
  const f = useCurrentFrame();
  const cuts = [0, B[15] - B[13], B[17] - B[13]];
  let idx = 0;
  for (let i = 0; i < cuts.length; i++) if (f >= cuts[i]) idx = i;
  const s = SHOTS[idx];
  const k = f - cuts[idx];
  const flash = k < 4 ? 0.95 * (1 - outCubic(k / 4)) : 0;
  const recoil = 1 + 0.03 * (1 - EASE.out(clamp(k / 6)));
  const sink = -16 * (1 - EASE.out(clamp(k / 6)));
  const push = 1 + 0.035 * clamp(k / 60);
  const jx = k < 2 ? (hash(f) - 0.5) * 4 : 0;
  const lab = ramp(k, 2, 10, EASE.snappy);
  const top = 960 - s.h / 2 + 70;
  return (
    <AbsoluteFill>
      <Stage />
      <AbsoluteFill style={{ transform: `translate(${jx}px, ${sink}px) scale(${recoil * push})` }}>
        <div style={{
          position: 'absolute', left: 540 - s.w / 2, top, width: s.w, height: s.h + (s.browser ? 52 : 0), borderRadius: 30, overflow: 'hidden',
          boxShadow: '0 50px 120px rgba(0,0,0,0.55), 0 0 0 2px rgba(212,175,55,0.35)', background: '#111',
        }}>
          {s.browser && (
            <div style={{ height: 52, background: '#2b1c18', display: 'flex', alignItems: 'center', gap: 10, padding: '0 22px' }}>
              {['#e0655a', '#e3b341', '#5fbf6a'].map((c) => <div key={c} style={{ width: 16, height: 16, borderRadius: 8, background: c }} />)}
              <div style={{ marginLeft: 20, flex: 1, height: 28, borderRadius: 14, background: '#3e2a24', color: C.sand, fontSize: 18, fontFamily: 'sans-serif', display: 'flex', alignItems: 'center', paddingLeft: 16 }}>kzamstudio.com</div>
            </div>
          )}
          <Img src={staticFile(s.img)} style={{ width: s.w, height: s.h, objectFit: 'cover', display: 'block' }} />
        </div>
        <div style={{
          position: 'absolute', left: 0, right: 0, top: top - 150, display: 'flex', justifyContent: 'center',
          opacity: lab, transform: `translateY(${(1 - lab) * -30}px)`,
        }}>
          <div style={{
            direction: 'rtl', fontFamily: FONT, fontWeight: 900, fontSize: 62, color: C.deep, background: C.goldHi,
            padding: '8px 38px 14px', borderRadius: 999, display: 'flex', alignItems: 'center', gap: 22,
            boxShadow: '0 16px 40px rgba(0,0,0,0.4)',
          }}>
            <span style={{ background: C.deep, color: C.goldHi, borderRadius: 999, width: 70, height: 70, display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: 46 }}>{s.n}</span>
            {s.label}
          </div>
        </div>
      </AbsoluteFill>
      <AbsoluteFill style={{ background: '#fff', opacity: flash }} />
      <Grain opacity={0.08} />
    </AbsoluteFill>
  );
};

// ───────── S4 price (DigitRoll) ─────────
const Digit: React.FC<{ to: number; f: number; land: number; delay: number }> = ({ to, f, land, delay }) => {
  const st = land - 14 + delay;
  const p = clamp((f - st) / (14 - delay));
  const e = bezier(0.2, 0.9, 0.3, 1.08)(p);
  const total = 20 + to; // two full loops then target
  const pos = e * total;
  const H = 300;
  const blur = p > 0 && p < 0.85 ? (1 - p) * 8 : 0;
  return (
    <div style={{ height: H, overflow: 'hidden', display: 'inline-block' }}>
      <div style={{ transform: `translateY(${-(pos % 10) * H}px)`, filter: blur ? `blur(${blur}px)` : undefined }}>
        {Array.from({ length: 11 }).map((_, i) => (
          <div key={i} style={{ height: H, lineHeight: `${H}px` }}>{i % 10}</div>
        ))}
      </div>
    </div>
  );
};
const Price: React.FC = () => {
  const f = useCurrentFrame();
  const land = B[21] - B[20];
  const per = B[22] - B[20];
  const strike = B[23] - B[20];
  const intro = ramp(f, 0, 12, EASE.snappy);
  const exit = ramp(f, 64, 10, EASE.exit);
  const kk = f - land;
  const bump = kk >= 0 ? 1 + 0.06 * Math.exp(-kk / 4) * Math.cos(kk * 0.8) : 1;
  const perIn = ramp(f, per, 10, EASE.snappy);
  const stIn = ramp(f, strike, 10, EASE.out);
  const line = ramp(f, strike + 6, 8, EASE.snappy);
  return (
    <AbsoluteFill>
      <Stage />
      <AbsoluteFill style={{ opacity: 1 - exit, transform: `scale(${1 + exit * 0.3})` }}>
        <div style={{ position: 'absolute', left: 0, right: 0, top: 560, textAlign: 'center', direction: 'rtl', fontFamily: FONT, fontWeight: 700, fontSize: 64, color: C.cream, opacity: intro, transform: `translateY(${(1 - intro) * 40}px)` }}>
          باقة المحتوى الشهرية
        </div>
        <div style={{ position: 'absolute', left: 0, right: 0, top: 700, display: 'flex', justifyContent: 'center', alignItems: 'flex-start', fontFamily: FONT, fontWeight: 900, fontSize: 300, color: C.goldHi, direction: 'ltr', transform: `scale(${bump})`, textShadow: '0 20px 60px rgba(0,0,0,0.5)' }}>
          <span style={{ fontSize: 150, lineHeight: '230px', marginRight: 10 }}>$</span>
          <Digit to={4} f={f} land={land} delay={0} />
          <Digit to={9} f={f} land={land} delay={3} />
        </div>
        <div style={{ position: 'absolute', left: 0, right: 0, top: 1010, textAlign: 'center', direction: 'rtl', fontFamily: FONT, fontWeight: 800, fontSize: 80, color: C.cream, opacity: perIn, transform: `translateY(${(1 - perIn) * 30}px)` }}>
          في الشهر
        </div>
        <div style={{ position: 'absolute', left: 0, right: 0, top: 1170, display: 'flex', justifyContent: 'center', opacity: stIn }}>
          <div style={{ position: 'relative', direction: 'rtl', fontFamily: FONT, fontWeight: 600, fontSize: 50, color: C.sand }}>
            بدل 200$ لمصمم كل شهر
            <div style={{ position: 'absolute', left: 0, top: '55%', height: 6, borderRadius: 3, background: '#e0655a', width: `${line * 100}%`, marginLeft: 'auto' }} />
          </div>
        </div>
      </AbsoluteFill>
      <Grain opacity={0.08} />
    </AbsoluteFill>
  );
};

// ───────── S5 logo lockup (logo-shrink-wordmark-lockup) ─────────
const Lockup: React.FC = () => {
  const f = useCurrentFrame();
  const LAND = B[27] - B[25];
  const urlAt = B[29] - B[25];
  const ctaAt = B[30] - B[25];
  const T = LAND + 14;
  const t = f / T; // land at ~0.67 of T
  const shrink = inOutCubic(clamp((f - 2) / (LAND - 2)));
  const brake = f >= LAND - 2 && f < LAND + 6 ? Math.sin(Math.PI * (f - (LAND - 2)) / 8) * 0.06 : 0;
  const ringScale = mix(5.4, 1, shrink) + brake;
  const heal = clamp((f - 8) / (LAND - 8));
  const swap = clamp((f - (LAND - 3)) / 6);
  const ringRot = (1 - shrink) * 220;
  const R = 300;
  const circ = 2 * Math.PI * R;
  const gap = mix(0.35, 0, heal) * circ;
  const rise = ramp(f, LAND + 16, 16, EASE.smooth);
  const logoY = 760 - rise * 120;
  const sy = shakeAt(f, [LAND], 12);
  const url = 'kzamstudio.com';
  const ctaIn = ramp(f, ctaAt, 12, EASE.out);
  const glow = 0.5 + 0.5 * Math.sin(f / 9);
  void t;
  return (
    <AbsoluteFill>
      <Stage />
      <AbsoluteFill style={{ transform: `translateY(${sy}px)` }}>
        {swap < 1 && (
          <svg width={1080} height={1920} style={{ position: 'absolute', left: 0, top: 0, opacity: 1 - swap }}>
            <g transform={`translate(540 ${logoY}) scale(${ringScale}) rotate(${ringRot})`}>
              <circle r={R} fill="none" stroke={C.goldHi} strokeWidth={14 / Math.max(1, ringScale * 0.6)} strokeDasharray={`${circ - gap} ${gap}`} strokeLinecap="round" style={{ filter: 'drop-shadow(0 0 18px rgba(240,207,99,0.8))' }} />
            </g>
          </svg>
        )}
        <ImpactRing f={f} at={LAND} y={logoY} max={1700} />
        <div style={{
          position: 'absolute', left: 540 - 330, top: logoY - 133, width: 660, height: 266,
          opacity: swap, transform: `scale(${1 + brake})`,
        }}>
          <Img src={staticFile('img/logo.png')} style={{ width: '100%', height: '100%', objectFit: 'contain', filter: `drop-shadow(0 0 ${20 + glow * 14}px rgba(212,175,55,0.35))` }} />
        </div>
        <div style={{ position: 'absolute', left: 0, right: 0, top: 870, display: 'flex', justifyContent: 'center', direction: 'ltr', fontFamily: FONT, fontWeight: 700, fontSize: 64, color: C.cream, letterSpacing: 2 }}>
          {url.split('').map((ch, i) => {
            const a = ramp(f, urlAt + i * 1.4, 8, EASE.out);
            return <span key={i} style={{ opacity: a, transform: `translateX(${(1 - a) * 10}px)`, display: 'inline-block' }}>{ch}</span>;
          })}
        </div>
        <div style={{ position: 'absolute', left: 0, right: 0, top: 1040, display: 'flex', justifyContent: 'center', opacity: ctaIn, transform: `translateY(${(1 - ctaIn) * 24}px)` }}>
          <div style={{ direction: 'rtl', fontFamily: FONT, fontWeight: 900, fontSize: 58, color: C.deep, background: C.goldHi, padding: '12px 48px 20px', borderRadius: 999, boxShadow: `0 0 ${30 + glow * 30}px rgba(240,207,99,0.45)` }}>
            جرّب أول سكربت مجاناً
          </div>
        </div>
      </AbsoluteFill>
      <Grain opacity={0.08} />
    </AbsoluteFill>
  );
};

// ───────── audio cue sheet ─────────
const CUES: [number, string, number][] = [
  [B[1] - 1, 'impact', 0.9], [B[3] - 1, 'impact', 1], [62, 'whoosh', 0.7],
  [B[5], 'sparkle', 0.8], [B[5] + 8, 'whoosh', 0.8], [B[7] - 1, 'impact', 0.6], [B[7] + 8, 'sparkle', 0.5],
  [B[8], 'pop', 0.6], [B[9], 'pop', 0.6],
  [B[13], 'shutter', 1], [B[13], 'impact', 0.35], [B[15], 'shutter', 1], [B[15], 'impact', 0.35],
  [B[17], 'shutter', 1], [B[17], 'impact', 0.35], [284, 'whoosh', 0.7],
  [B[21] - 1, 'impact', 0.8], [B[22], 'pop', 0.6], [B[23] + 6, 'pop', 0.5], [360, 'whoosh', 0.6],
  [B[25] + 1, 'riser', 0.7], [B[27] - 1, 'impact', 1], [B[27] + 1, 'sparkle', 0.7], [B[30], 'pop', 0.6],
];

export const Reel: React.FC<{ bgm?: boolean }> = ({ bgm = true }) => {
  useCairo();
  return (
    <AbsoluteFill style={{ background: C.deep }}>
      <Sequence from={0} durationInFrames={B[5]}><Hook /></Sequence>
      <Sequence from={B[5]} durationInFrames={B[13] - B[5]}><Card /></Sequence>
      <Sequence from={B[13]} durationInFrames={B[20] - B[13]}><Cuts /></Sequence>
      <Sequence from={B[20]} durationInFrames={B[25] - B[20]}><Price /></Sequence>
      <Sequence from={B[25]} durationInFrames={REEL_DURATION - B[25]}><Lockup /></Sequence>
      {bgm && <Audio src={staticFile('audio/bgm.mp3')} volume={(f) => interpolate(f, [0, 6, 470, 510], [0.4, 0.55, 0.55, 0], { extrapolateRight: 'clamp' })} />}
      {CUES.map(([at, name, vol], i) => (
        <Sequence key={i} from={Math.max(0, at)} durationInFrames={45}>
          <Audio src={staticFile(`audio/${name}.wav`)} volume={vol * 0.6} />
        </Sequence>
      ))}
    </AbsoluteFill>
  );
};
