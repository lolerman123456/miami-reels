// The one clock everything shares: the physics, the camera and the drawings all read these.
export const FPS = 30, DUR = 10.46, TB = 3.3, TI = 6.55, V0 = 29, DEC = 5.5, LZ = 1.95;        // brakes, impact, 65 mph in m/s; the hit happens at x = 0, 214 ft after the brakes
const V1 = V0 - DEC * (TI - TB), D1 = V0 * (TI - TB) - .5 * DEC * (TI - TB) ** 2, H = 20, HT = .22, V2 = V1 - H * HT, D3 = 5, XH = V1 * HT - .5 * H * HT * HT;
export const STOP = TI + HT + V2 / D3;
export const front = t => { if (t < TB) return -D1 - V0 * (TB - t); if (t < TI) return -D1 + V0 * (t - TB) - .5 * DEC * (t - TB) ** 2; const u = t - TI; if (u < HT) return V1 * u - .5 * H * u * u; const w = Math.min(u - HT, V2 / D3); return XH + V2 * w - .5 * D3 * w * w; };
export const speed = t => (front(t + .01) - front(t - .01)) / .02;
const bump = (t, a, d, k) => t < a ? 0 : Math.exp(-(t - a) * d) * Math.sin((t - a) * k);
export const pitch = t => -.016 * Math.max(0, Math.min(1, (t - TB) / .25)) * (t < STOP ? 1 : Math.exp(-(t - STOP) * 3)) + .5 * bump(t, STOP, 3.5, 11) * .03 - .11 * bump(t, TI, 3.2, 5.2);     // nose dive when braking, tail kick on the hit
export const wheel = t => { const b = Math.min(t, TB + .25); return -(front(b)) / .54 - Math.max(0, front(Math.max(t, TB + .25)) - front(TB + .25)) * .25; };
// real time -> story time: slow motion through the hit
const N = 1200, tab = new Float64Array(N + 1), sm = (a, b, x) => { x = Math.min(1, Math.max(0, (x - a) / (b - a))); return x * x * (3 - 2 * x); };
export const rate = t => 1 - .78 * sm(6.58, 6.68, t) * (1 - sm(7.0, 7.25, t)) - .68 * sm(7.5, 7.75, t) * (1 - sm(8.3, 8.6, t)); for (let i = 1; i <= N; i++) tab[i] = tab[i - 1] + rate((i - .5) * 12 / N) * 12 / N;
export const story = t => { const x = Math.max(0, t) / 12 * N, i = Math.min(N - 1, Math.floor(x)); return tab[i] + (tab[i + 1] - tab[i]) * (x - i); };
export const NO = 1500, NB = 9, R0 = .115, TR = { x0: -16.1, x1: -6.9, w: 1.12, floor: 2.12, rim: 3.02 }, T0 = 2.9, T1 = 9.9, HZ = 60;   // oranges, barrels, trailer box
export const BAR = Array.from({ length: NB }, (_, i) => [7.2 + i * 1.3, 0, 3.25 + i * .14 + (i % 2) * .1]);
export const LOOSE = [ // things on the dead car that come off: size, place on the car, throw
  { n: 'case1', s: [.8, .26, .55], p: [-.45, 1.75, .3], v: [6.5, 5, -1.6] }, { n: 'case2', s: [.6, .24, .45], p: [-.35, 2.02, .3], v: [4.2, 7.0, 1.2] }, { n: 'board', s: [2.3, .07, .52], p: [-.1, 1.68, -.38], v: [7.5, 5.4, -2.2] },
  { n: 'trunk', s: [.75, .05, 1.3], p: [-1.6, 1.12, 0], v: [2.5, 7.6, -1.2] }, { n: 'bumper', s: [.12, .16, 1.6], p: [-2.1, .5, 0], v: [5.5, 3.2, -3.4] }, { n: 'cap1', s: [.42, .06, .42], p: [-1.3, .4, -.95], v: [7.5, 3.8, -4.2] }, { n: 'cap2', s: [.42, .06, .42], p: [1.3, .4, -.95], v: [9, 3.2, -2.6] }];
