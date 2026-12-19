import React from 'react';
import {
  AbsoluteFill, Audio, Img, Sequence, continueRender, delayRender, interpolate,
  staticFile, useCurrentFrame,
} from 'remotion';
import { EASE, Grain, Vignette, bezier, ramp, mix, velocity, SpeedBlur } from './Polish';

// Beat frames (30fps) from librosa beat_track on tonight-hiphop.mp3, offset 22.07s (~105 BPM).
export const B = [0, 17, 35, 52, 69, 86, 104, 121, 137, 155, 171, 189, 205, 223, 240, 257, 274, 292, 309, 326,
  343, 360, 378, 394, 412, 428, 446, 463, 480, 497, 515];
export const REEL_DURATION = 480;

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
  const exit = ramp(f, 59, 10, EASE.exit);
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
        }}>صباحك يحتاج فنجان؟</div>
        <ImpactRing f={f} at={B[1]} y={780} />
        {line('قهوتك اليوم…', l1, 700, C.cream, 128)}
        <ImpactRing f={f} at={B[3]} y={990} />
        <Shards f={f} at={B[3]} y={990} />
        {line('تصنع يومك', l2, 905, C.goldHi, 160)}
      </AbsoluteFill>
      <AbsoluteFill style={{ background: '#fff6dc', opacity: flash(B[1]) + flash(B[3]) }} />
      <Grain opacity={0.08} />
    </AbsoluteFill>
  );
};

// ───────── S2 magician card flourish ─────────
const CARD_W = 620, CARD_H = 1102, CARD_Y = 130;
const Card: React.FC = () => {
  const f = useCurrentFrame(); // local; flash 0–9, flight 9–29, land 29 (= B7)
  const LAND = B[6] - B[4];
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
  const cap1 = B[7] - B[4], cap2 = B[8] - B[4];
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
              <Img src={staticFile('img/cup.jpg')} style={{ width: '100%', height: '100%', objectFit: 'cover' }} />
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
              <div style={{ fontFamily: FONT, fontWeight: 800, fontSize: 64, color: C.goldHi, letterSpacing: 6, textAlign: 'center', lineHeight: 1.1 }}>GOOD<br />COFFEE</div>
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
          أكثر من مجرد قهوة
        </div>
        <div style={{ fontWeight: 600, fontSize: 52, color: C.cream, marginTop: 6, opacity: capIn(cap2), transform: `translateY(${(1 - capIn(cap2)) * 30}px)` }}>
          إنها لحظة سعادة
        </div>
      </div>
      <Grain opacity={0.08} />
    </AbsoluteFill>
  );
};

// ───────── S3 beat-cut flashes: one poster, three tighter crops (beat-cut-moves A) ─────────
const CROPS = [
  { z: 1.0, fx: 0.5, fy: 0.5, label: 'حبوب مختارة بعناية', n: '١' },
  { z: 2.1, fx: 0.76, fy: 0.33, label: 'طعم غني ومتوازن', n: '٢' },
  { z: 2.1, fx: 0.76, fy: 0.75, label: 'تحسّن مزاجك من أول رشفة', n: '٣' },
];
const WIN_W = 760, WIN_H = 1140;
const Cuts: React.FC = () => {
  const f = useCurrentFrame();
  const cuts = [0, B[11] - B[10], B[12] - B[10]];
  let idx = 0;
  for (let i = 0; i < cuts.length; i++) if (f >= cuts[i]) idx = i;
  const c = CROPS[idx];
  const k = f - cuts[idx];
  const flash = k < 4 ? 0.95 * (1 - outCubic(k / 4)) : 0;
  const recoil = 1 + 0.03 * (1 - EASE.out(clamp(k / 6)));
  const sink = -16 * (1 - EASE.out(clamp(k / 6)));
  const push = idx === 2 ? 1 + 0.015 * clamp(k / 70) : 1;
  const jx = k < 2 ? (hash(f) - 0.5) * 4 : 0;
  const lab = ramp(k, 2, 10, EASE.snappy);
  const top = 960 - WIN_H / 2 + 80;
  // focus frame: 8f before the next flash, brackets close in from 1.3x and turn gold 3f before
  const next = idx < 2 ? cuts[idx + 1] : -1;
  const pre = next > 0 ? f - (next - 8) : -1;
  const z = c.z * push;
  const tx = (0.5 - c.fx) * WIN_W * z;
  const ty = (0.5 - c.fy) * WIN_H * z;
  return (
    <AbsoluteFill>
      <Stage />
      <AbsoluteFill style={{ transform: `translate(${jx}px, ${sink}px) scale(${recoil})` }}>
        <div style={{
          position: 'absolute', left: 540 - WIN_W / 2, top, width: WIN_W, height: WIN_H, borderRadius: 30, overflow: 'hidden',
          boxShadow: '0 50px 120px rgba(0,0,0,0.55), 0 0 0 2px rgba(212,175,55,0.35)', background: '#111',
        }}>
          <Img src={staticFile('img/poster.jpg')} style={{
            position: 'absolute', left: 0, top: 0, width: WIN_W, height: WIN_H, objectFit: 'cover',
            transform: `translate(${tx}px, ${ty}px) scale(${z})`, transformOrigin: '50% 50%',
          }} />
          {pre >= 0 && pre <= 8 && (() => {
            // brackets frame the next crop's area, as seen in the current crop's screen space
            const nx = CROPS[idx + 1];
            const p = EASE.snappy(clamp(pre / 5));
            const tw = WIN_W * (z / nx.z), th = WIN_H * (z / nx.z);
            const cx = WIN_W / 2 + (nx.fx - c.fx) * WIN_W * z, cy = WIN_H / 2 + (nx.fy - c.fy) * WIN_H * z;
            const s2 = mix(1.3, 1, p);
            const col = pre >= 5 ? C.goldHi : 'rgba(255,255,255,0.85)';
            const bw = tw * s2, bh = th * s2;
            const L = 46;
            const corner = (st: React.CSSProperties) => <div style={{ position: 'absolute', width: L, height: L, borderColor: col, borderStyle: 'solid', borderWidth: 0, ...st }} />;
            return (
              <div style={{ position: 'absolute', left: cx - bw / 2, top: cy - bh / 2, width: bw, height: bh }}>
                {corner({ left: 0, top: 0, borderLeftWidth: 5, borderTopWidth: 5 })}
                {corner({ right: 0, top: 0, borderRightWidth: 5, borderTopWidth: 5 })}
                {corner({ left: 0, bottom: 0, borderLeftWidth: 5, borderBottomWidth: 5 })}
                {corner({ right: 0, bottom: 0, borderRightWidth: 5, borderBottomWidth: 5 })}
              </div>
            );
          })()}
        </div>
        <div style={{
          position: 'absolute', left: 0, right: 0, top: top - 150, display: 'flex', justifyContent: 'center',
          opacity: lab, transform: `translateY(${(1 - lab) * -30}px)`,
        }}>
          <div style={{
            direction: 'rtl', fontFamily: FONT, fontWeight: 900, fontSize: 58, color: C.deep, background: C.goldHi,
            padding: '8px 36px 14px', borderRadius: 999, display: 'flex', alignItems: 'center', gap: 20,
            boxShadow: '0 16px 40px rgba(0,0,0,0.4)',
          }}>
            <span style={{ background: C.deep, color: C.goldHi, borderRadius: 999, width: 66, height: 66, display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: 44 }}>{c.n}</span>
            {c.label}
          </div>
        </div>
      </AbsoluteFill>
      <AbsoluteFill style={{ background: '#fff', opacity: flash }} />
      <Grain opacity={0.08} />
    </AbsoluteFill>
  );
};

// ───────── S4 menu (replaces the price shot) ─────────
const MENU = [
  { ar: 'إسبريسو', en: 'Espresso' },
  { ar: 'كابتشينو', en: 'Cappuccino' },
  { ar: 'آيس كوفي', en: 'Iced Coffee' },
];
const Menu: React.FC = () => {
  const f = useCurrentFrame();
  const ats = [B[17] - B[16], B[18] - B[16], B[19] - B[16]];
  const intro = ramp(f, 0, 12, EASE.snappy);
  const exit = ramp(f, 59, 10, EASE.exit);
  return (
    <AbsoluteFill>
      <Stage />
      <AbsoluteFill style={{ opacity: 1 - exit, transform: `scale(${1 + exit * 0.3})` }}>
        <div style={{ position: 'absolute', left: 0, right: 0, top: 520, textAlign: 'center', direction: 'rtl', fontFamily: FONT, fontWeight: 900, fontSize: 84, color: C.cream, opacity: intro, transform: `translateY(${(1 - intro) * 40}px)` }}>
          اختار فنجانك
        </div>
        {MENU.map((m, i) => {
          const a = ramp(f, ats[i] - 3, 12, EASE.overshoot);
          const k = f - ats[i];
          const glow = k >= 0 && k < 12 ? 1 - k / 12 : 0;
          return (
            <div key={i} style={{
              position: 'absolute', left: 140, right: 140, top: 700 + i * 190, height: 150, borderRadius: 75,
              background: 'linear-gradient(90deg, rgba(212,175,55,0.16), rgba(212,175,55,0.06))',
              border: `2px solid rgba(240,207,99,${0.5 + glow * 0.5})`, boxShadow: `0 0 ${glow * 50}px rgba(240,207,99,0.5)`,
              display: 'flex', alignItems: 'center', justifyContent: 'space-between', padding: '0 54px',
              opacity: clamp(a * 1.4), transform: `translateX(${(1 - a) * 140}px)`,
            }}>
              <span style={{ fontFamily: FONT, fontWeight: 600, fontSize: 40, color: C.sand, direction: 'ltr' }}>{m.en}</span>
              <span style={{ fontFamily: FONT, fontWeight: 900, fontSize: 70, color: C.goldHi, direction: 'rtl' }}>{m.ar}</span>
            </div>
          );
        })}
      </AbsoluteFill>
      <Grain opacity={0.08} />
    </AbsoluteFill>
  );
};

// ───────── S5 lockup: ring collapses into the Good Coffee cup mark ─────────
const CupMark: React.FC<{ size: number; f: number }> = ({ size, f }) => (
  <svg width={size} height={size} viewBox="0 0 200 200">
    {[70, 100, 130].map((x, i) => (
      <path key={i} d={`M${x} 70 C ${x - 14} 55, ${x + 14} 42, ${x} 24`} fill="none" stroke={C.goldHi} strokeWidth={7} strokeLinecap="round"
        opacity={0.55 + 0.45 * Math.sin(f / 7 + i * 1.7)} transform={`translate(0 ${Math.sin(f / 9 + i) * 3})`} />
    ))}
    <path d="M40 88 H160 V120 C160 152 136 172 100 172 C64 172 40 152 40 120 Z" fill={C.goldHi} />
    <path d="M160 100 C188 100 188 142 156 142" fill="none" stroke={C.goldHi} strokeWidth={12} strokeLinecap="round" />
    <rect x={28} y={178} width={144} height={9} rx={4.5} fill={C.goldHi} />
  </svg>
);
const Lockup: React.FC = () => {
  const f = useCurrentFrame();
  const LAND = B[22] - B[20];
  const wordAt = B[23] - B[20];
  const ctaAt = B[25] - B[20];
  const shrink = inOutCubic(clamp((f - 2) / (LAND - 2)));
  const brake = f >= LAND - 2 && f < LAND + 6 ? Math.sin(Math.PI * (f - (LAND - 2)) / 8) * 0.06 : 0;
  const ringScale = mix(5.4, 1, shrink) + brake;
  const heal = clamp((f - 8) / (LAND - 8));
  const swap = clamp((f - (LAND - 3)) / 6);
  const ringRot = (1 - shrink) * 220;
  const R = 170;
  const circ = 2 * Math.PI * R;
  const gap = mix(0.35, 0, heal) * circ;
  const rise = ramp(f, LAND + 12, 16, EASE.smooth);
  const markY = 760 - rise * 110;
  const sy = shakeAt(f, [LAND], 12);
  const word = 'GOOD COFFEE';
  const subIn = ramp(f, wordAt + word.length * 1.6 + 4, 12, EASE.out);
  const ctaIn = ramp(f, ctaAt, 12, EASE.out);
  const glow = 0.5 + 0.5 * Math.sin(f / 9);
  return (
    <AbsoluteFill>
      <Stage />
      <AbsoluteFill style={{ transform: `translateY(${sy}px)` }}>
        {swap < 1 && (
          <svg width={1080} height={1920} style={{ position: 'absolute', left: 0, top: 0, opacity: 1 - swap }}>
            <g transform={`translate(540 ${markY}) scale(${ringScale}) rotate(${ringRot})`}>
              <circle r={R} fill="none" stroke={C.goldHi} strokeWidth={12 / Math.max(1, ringScale * 0.6)} strokeDasharray={`${circ - gap} ${gap}`} strokeLinecap="round" style={{ filter: 'drop-shadow(0 0 18px rgba(240,207,99,0.8))' }} />
            </g>
          </svg>
        )}
        <ImpactRing f={f} at={LAND} y={markY} max={1600} />
        <div style={{ position: 'absolute', left: 540 - 150, top: markY - 150, width: 300, height: 300, opacity: swap, transform: `scale(${1 + brake})`, filter: `drop-shadow(0 0 ${18 + glow * 14}px rgba(212,175,55,0.4))` }}>
          <CupMark size={300} f={f} />
        </div>
        <div style={{ position: 'absolute', left: 0, right: 0, top: 880, display: 'flex', justifyContent: 'center', direction: 'ltr', fontFamily: FONT, fontWeight: 800, fontSize: 96, color: C.cream, letterSpacing: 8 }}>
          {word.split('').map((ch, i) => {
            const a = ramp(f, wordAt + i * 1.6, 8, EASE.out);
            return <span key={i} style={{ opacity: a, transform: `translateX(${(1 - a) * 10}px)`, display: 'inline-block', whiteSpace: 'pre' }}>{ch}</span>;
          })}
        </div>
        <div style={{ position: 'absolute', left: 0, right: 0, top: 1010, textAlign: 'center', fontFamily: FONT, fontWeight: 600, fontSize: 44, color: C.gold, letterSpacing: 10, opacity: subIn }}>
          BETTER MOOD
        </div>
        <div style={{ position: 'absolute', left: 0, right: 0, top: 1150, display: 'flex', justifyContent: 'center', opacity: ctaIn, transform: `translateY(${(1 - ctaIn) * 24}px)` }}>
          <div style={{ direction: 'rtl', fontFamily: FONT, fontWeight: 900, fontSize: 58, color: C.deep, background: C.goldHi, padding: '12px 48px 20px', borderRadius: 999, boxShadow: `0 0 ${30 + glow * 30}px rgba(240,207,99,0.45)` }}>
            فنجانك جاهز… مرّ علينا اليوم
          </div>
        </div>
      </AbsoluteFill>
      <Grain opacity={0.08} />
    </AbsoluteFill>
  );
};

// ───────── audio cue sheet ─────────
const CUES: [number, string, number][] = [
  [B[1] - 1, 'impact', 0.9], [B[3] - 1, 'impact', 1], [59, 'whoosh', 0.7],
  [B[4], 'sparkle', 0.8], [B[4] + 8, 'whoosh', 0.8], [B[6] - 1, 'impact', 0.6], [B[6] + 8, 'sparkle', 0.5],
  [B[7], 'pop', 0.6], [B[8], 'pop', 0.6],
  [B[10], 'shutter', 1], [B[10], 'impact', 0.35], [B[11], 'shutter', 1], [B[11], 'impact', 0.35],
  [B[12], 'shutter', 1], [B[12], 'impact', 0.45], [B[16] - 10, 'whoosh', 0.7],
  [B[17], 'pop', 0.7], [B[18], 'pop', 0.7], [B[19], 'pop', 0.7], [B[20] - 10, 'whoosh', 0.6],
  [B[20] + 1, 'riser', 0.7], [B[22] - 1, 'impact', 1], [B[22] + 1, 'sparkle', 0.7], [B[25], 'pop', 0.6],
];

export const Reel: React.FC<{ bgm?: boolean }> = ({ bgm = true }) => {
  useCairo();
  return (
    <AbsoluteFill style={{ background: C.deep }}>
      <Sequence from={0} durationInFrames={B[4]}><Hook /></Sequence>
      <Sequence from={B[4]} durationInFrames={B[10] - B[4]}><Card /></Sequence>
      <Sequence from={B[10]} durationInFrames={B[16] - B[10]}><Cuts /></Sequence>
      <Sequence from={B[16]} durationInFrames={B[20] - B[16]}><Menu /></Sequence>
      <Sequence from={B[20]} durationInFrames={REEL_DURATION - B[20]}><Lockup /></Sequence>
      {bgm && <Audio src={staticFile('audio/bgm-cafe.mp3')} volume={(f) => interpolate(f, [0, 6, 440, 480], [0.4, 0.55, 0.55, 0], { extrapolateRight: 'clamp' })} />}
      {CUES.map(([at, name, vol], i) => (
        <Sequence key={i} from={Math.max(0, at)} durationInFrames={45}>
          <Audio src={staticFile(`audio/${name}.wav`)} volume={vol * 0.6} />
        </Sequence>
      ))}
    </AbsoluteFill>
  );
};
