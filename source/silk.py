"""Set 2, Silk. Material: cloth and silk strings. Idea: the sounds are cut from the default wallpaper itself.

silk_score.json holds the two folds of the wallpaper. Left to right is time, height is pitch, light is loudness."""
import json, os
from dsp import *

_d = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "silk_score.json")))
BRIGHT, INDIGO = (np.array(_d[k], float) / 99 for k in ("bright", "indigo"))
ROWS, COLS = BRIGHT.shape
LOW, HIGH = 38.0, 98.0                                                   # MIDI notes at the bottom and top of the picture

HALL = room({62: 1.8, 250: 2.9, 1000: 2.6, 4000: 1.5, 12000: .6}, 21, pre=.022, build=.07,
            early=[(.013, .2, .6), (.021, .2, -.65), (.031, .15, .3)], bright=-1.6)
SMALL = room({62: .6, 250: .95, 1000: .95, 4000: .6, 12000: .3}, 22, pre=.007, build=.014,
             early=[(.006, .3, .55), (.0103, .27, -.6), (.017, .2, .2)], bright=-1.4)

BEFORE = (7, 10, 14, 17, 21)     # G minor 9 while the folds approach
AFTER = (5, 9, 12, 16, 19)       # F major 9 once they have crossed
CLOSED = (5, 8, 12, 15, 19)


def look(layer, x, p):
    """Light of the picture at column x (0..1) and pitch p, softened a little."""
    cx = np.clip(x, 0, 1) * (COLS - 1); ry = np.clip((HIGH - p) / (HIGH - LOW), 0, 1) * (ROWS - 1)
    v = 0
    for dy, w in ((-1.6, .25), (0, .5), (1.6, .25)):
        yy = np.clip(ry + dy, 0, ROWS - 1.001); xx = np.clip(cx, 0, COLS - 1.001)
        i, j = np.floor(yy).astype(int), np.floor(xx).astype(int); fy, fx = yy - i, xx - j
        v = v + w * ((layer[i, j] * (1 - fx) + layer[i, j + 1] * fx) * (1 - fy) + (layer[i + 1, j] * (1 - fx) + layer[i + 1, j + 1] * fx) * fy)
    return v * smooth((HIGH + 1 - p) / 5) * smooth((p - LOW + 1) / 3)       # nothing beyond the frame


def soften(x, sec):
    k = max(3, n_of(sec)); w = np.hanning(k); w /= w.sum()
    N = 1 << int(np.ceil(np.log2(len(x) + k)))
    return np.maximum(np.fft.irfft(np.fft.rfft(x, N) * np.fft.rfft(w, N), N)[k // 2:k // 2 + len(x)], 0)


def cloth(x, rng, chord_a=BEFORE, chord_b=AFTER, twist=.51, bright=1.0, indigo=.8, breath=1.0, bow=.05, sway=1.0, shift=0.0, low=36, top=97, edge=.07):
    """Sings a cut of the picture. x is the path of the eye across it, one value per sample."""
    n = len(x); out = np.zeros((2, n)); mix = smooth((x - twist) / edge * .5 + .5)
    for chord, share in ((chord_a, np.cos(mix * np.pi / 2)), (chord_b, np.sin(mix * np.pi / 2))):
        if share.max() < 1e-3: continue
        for p in range(low, top):
            if (p % 12) not in [c % 12 for c in chord]: continue
            if p < 48 and (p % 12) not in (chord[0] % 12, (chord[0] + 7) % 12): continue
            b = look(BRIGHT, x, p - shift); d = look(INDIGO, x, p - shift)
            f0 = float(midi(p)); tilt = (f0 / 260) ** -.50 if f0 > 260 else 1.0
            if (p + 1) % 12 in [c % 12 for c in chord]: tilt *= .5        # the note a semitone under another stays back
            for layer, g, side, voices in ((b, bright, .30, 4), (d, indigo * .62, -.30, 3)):
                a = soften(layer, .09) ** 1.4 * g * tilt * share
                if a.max() < 2e-3: continue
                for v in range(voices):
                    c = (v - (voices - 1) / 2) * 5.0 + rng.normal(0, 1.2)
                    f = f0 * 2 ** ((c + sway * drift(rng, n, 1.1, 3.0)) / 1200)
                    ph = TAU * np.cumsum(f) / SR + rng.uniform(0, TAU)
                    s = np.sin(ph)
                    if f0 < 1500: s = s + .30 * np.sin(2 * ph + rng.uniform(0, TAU)) + .12 * np.sin(3 * ph + rng.uniform(0, TAU))
                    flick = 1 + .22 * drift(rng, n, 3.1, 1)
                    pl = np.clip((x - .5) * 1.1 + side + (v - 1.5) * .28, -.95, .95)
                    out += pan(s * a * flick * .10, pl)
    if breath:                                                            # the rustle: noise lit by the same folds
        out += breath * bow * rustle(x, rng, bright, indigo, shift)
    return out


def rustle(x, rng, bright=1.0, indigo=.8, shift=0.0):
    n = len(x); W = 1024; H = 256
    win = np.sqrt(np.hanning(W + 1)[:-1]); fr = np.fft.rfftfreq(W, 1 / SR); p = 69 + 12 * np.log2(np.maximum(fr, 20) / 440)
    out = np.zeros((2, n + 2 * W)); norm = np.zeros(n + 2 * W)
    nz = rng.standard_normal((2, n + 2 * W))
    for i in range(0, n + W, H):
        xx = np.full(len(fr), x[min(max(i - W // 2, 0), n - 1)])
        m = bright * look(BRIGHT, xx, p - shift - 7) ** 1.2 + .5 * indigo * look(INDIGO, xx, p - shift - 7) ** 1.2
        m = m * (np.maximum(fr, 100) / 900) ** -.35 * (p < HIGH + 14) * smooth((fr - 150) / 200)
        out[:, i:i + W] += np.fft.irfft(np.fft.rfft(nz[:, i:i + W] * win) * m) * win
        norm[i:i + W] += win ** 2
    return (out / np.maximum(norm, .5))[:, W // 2:W // 2 + n]


def string(p, rng, vel=1.0, place=0.0, ring=1.0, soft=1.0, bend=6.0, sec=3.2, glide=None, touch=1.0):
    """A plucked silk string: warm, few high overtones, a fingertip at the start."""
    t = tline(sec); n = len(t); f0 = float(midi(p)); out = np.zeros((2, n)); beta = .19
    cents = bend * np.exp(-t / .045)
    if glide is not None: cents = cents + 100 * glide(t)
    base = np.cumsum(2 ** (cents / 1200)) / SR
    cut = 1500 * vel ** .5 / soft
    for k in range(1, 26):
        fk = f0 * k * np.sqrt(1 + 9e-5 * k * k)
        if fk > 11000: break
        a = abs(np.sin(k * np.pi * beta)) / k ** 1.05 * np.exp(-(fk / cut) ** 1.0 * .55)
        tau = ring * 1.15 / (1 + (fk / 620) ** 1.25) * (300 / max(f0, 120)) ** .35
        for c, g, d, x in ((-.35, .62, 1.0, -.16), (.45, .45, .42, .16)):
            s = np.sin(TAU * fk * 2 ** (c / 1200) * base + rng.uniform(-.3, .3))
            out += pan(s * a * g * strike_env(t, .0022 + .0016 * soft, tau * d), np.clip(place + x, -1, 1))
    nz = filt(rng.standard_normal(n), bp(900, .7), lp(2600)) * strike_env(t, .0015, .009) * .30 * touch
    body = np.sin(TAU * 172 * t) * strike_env(t, .003, .030) * .10 + np.sin(TAU * 318 * t) * strike_env(t, .003, .022) * .07
    out += pan(nz + body, place)
    return filt(out, pk(240, 2.0, .9), pk(480, 1.5, 1.2)) * vel


def startup():
    rng = np.random.default_rng(201); L = 6.6; m = Mix(L); t = tline(L)
    T = 4.7
    x = np.interp(t, [0, T], [.045, .93]) + .045 * np.maximum(t - T, 0) / (L - T)
    s = cloth(x, rng, bow=.105, bright=1.15)
    env = ramp(t, 0, .7) * np.exp(-np.maximum(t - T, 0) / .62)
    m.add(s * env)
    ground = np.zeros((2, len(t)))                                        # the dark behind the folds
    light = soften(np.interp(np.clip(x, 0, 1) * (COLS - 1), np.arange(COLS), (BRIGHT + .35 * INDIGO).sum(0)), .35)
    light /= light.max(); tw = np.interp(.51, x[:n_of(T)], t[:n_of(T)])
    for a, b, g in ((43, 41, .055), (50, 53, .085), (55, 57, .065)):
        pt = a + (b - a) * ramp(t, tw - .16, tw + .16)
        for c, pl in ((-2.5, -.35), (2.5, .35)):
            ph = TAU * np.cumsum(midi(pt + (c + drift(rng, len(t), .8, 1.5)) / 100)) / SR
            ground += pan((np.sin(ph) + .22 * np.sin(2 * ph) + .06 * np.sin(3 * ph)) * g * light ** 1.1, pl)
    m.add(ground * env * .85)
    # two strings where the folds cross: they start a third apart and open into a ninth
    for p, dt, v, pl in ((69, 0, .5, .10), (72, .03, .5, -.10), (65, .50, .62, -.45), (79, .53, .72, .45)):
        m.add(string(p, rng, vel=v, place=pl, ring=1.7, soft=1.3), tw - .42 + dt, .46)
    return reverb(m.b, HALL, -7.5), dict(twist=tw, T=T)


def shutdown():
    """The cloth is drawn back: the picture right to left, the strings closing up again."""
    rng = np.random.default_rng(202); L = 5.0; m = Mix(L); t = tline(L); T = 3.0
    x = .90 - .80 * (t / T) ** .92
    s = cloth(x, rng, chord_a=(5, 9, 12, 14, 19), chord_b=AFTER, bow=.11, bright=1.0, indigo=.9)
    env = ramp(t, 0, .30) * np.exp(-np.maximum(t - T * .80, 0) / .50)
    m.add(s * env)
    for p, g in ((41, .065), (48, .085), (53, .085)):
        for c, pl in ((-2.5, -.35), (2.5, .35)):
            ph = TAU * np.cumsum(midi(p + (c + drift(rng, len(t), .8, 1.5)) / 100)) / SR
            m.add(pan((np.sin(ph) + .22 * np.sin(2 * ph)) * g * .55 * ramp(t, 0, 1.3) * np.exp(-np.maximum(t - 2.3, 0) / .6), pl))
    for p, at, v, pl in ((79, .30, .55, .45), (65, .34, .5, -.45), (72, .86, .5, -.10), (69, .90, .5, .10), (53, 1.62, .7, 0)):
        m.add(string(p, rng, vel=v, place=pl, ring=1.6, soft=1.35), at, .50)
    return reverb(m.b, HALL, -8), {}


def notify():
    """The twist alone: two strings a third apart, then two higher ones wide apart to the left and right, and the lit fold flares behind them."""
    rng = np.random.default_rng(203); L = 2.0; m = Mix(L); t = tline(L)
    x = np.interp(t, [0, .75], [.46, .80])
    m.add(cloth(x, rng, chord_a=AFTER, chord_b=AFTER, bow=.13, indigo=.3, low=57, shift=5) * ramp(t, .02, .30) * np.exp(-np.maximum(t - .30, 0) / .26) * 1.5)
    for p, at, v, pl in ((69, 0, .72, .08), (72, .012, .72, -.08), (77, .150, .72, -.42), (79, .162, 1.0, .42)):
        m.add(string(p, rng, vel=v, place=pl, ring=.72 if at < .1 else 1.0, soft=.85, sec=1.9), at)
    return reverb(m.b, SMALL, -11), dict(at=[0, .15])


def error():
    """A snag: the thread catches, and the two strings close on each other instead of opening."""
    rng = np.random.default_rng(204); L = 1.5; m = Mix(L); t = tline(L)
    x = np.interp(t, [0, .5], [.12, .30])
    m.add(cloth(x, rng, chord_a=CLOSED, chord_b=CLOSED, bow=.2, bright=.5, indigo=1.0, low=48, top=80) * ramp(t, .0, .05) * np.exp(-t / .16) * 1.7)
    for p, at, v, pl in ((60, 0, .95, -.2), (56, .010, .8, .2), (53, .185, 1.0, -.08), (54, .195, .85, .08)):
        m.add(string(p, rng, vel=v, place=pl, ring=.24 if at < .1 else .42, soft=1.25, sec=1.3, touch=1.5), at)
    for at, g in ((.0, .6), (.172, 1.0)):                                  # the catch in the weave
        for j in range(5):
            tt = tline(.03)
            m.add(pan(filt(rng.standard_normal(len(tt)), bp(1500 + 250 * j, 1.4)) * strike_env(tt, .0012, .0035) * .16 * g, rng.uniform(-.4, .4)), at + .0046 * j)
    return reverb(m.b, SMALL, -14), dict(at=[0, .185])


def click():
    """A fingertip on taut silk."""
    rng = np.random.default_rng(205); m = Mix(.4)
    m.add(string(65, rng, vel=.55, ring=.020, soft=1.1, sec=.25, touch=2.6))
    t = tline(.2)
    m.add(pan(np.sin(TAU * (178 * t + .5 * (1 - np.exp(-t / .006)))) * strike_env(t, .0018, .012) * .30, 0))
    return reverb(m.b, SMALL, -24), {}


def recycle():
    """The cloth slips off the edge: the lit fold slides down the picture with a swish."""
    rng = np.random.default_rng(206); L = 2.0; m = Mix(L); t = tline(L); n = len(t)
    x = .74 - .50 * smooth(t / .95)
    sw = rustle(x, rng, 1.0, .5, 8)
    m.add(sw * ramp(t, 0, .13) * np.exp(-np.maximum(t - .52, 0) / .17) * 1.0)
    m.add(cloth(x, rng, chord_a=AFTER, chord_b=AFTER, breath=0, low=53, top=92, indigo=.5) * ramp(t, 0, .10) * np.exp(-np.maximum(t - .50, 0) / .20) * 1.3)
    for p, at, v, pl in ((79, 0, .8, .35), (72, .13, .72, .12), (69, .25, .68, -.10), (65, .38, .75, -.32)):
        last = p == 65
        m.add(string(p, rng, vel=v, place=pl, ring=.40 if not last else .75, soft=1.1, sec=1.5,
                     glide=(lambda u: -5.0 * smooth((u - .05) / .42)) if last else None), at)
    return reverb(m.b, SMALL, -10), {}


def device_in():
    """A thread goes through the cloth: two strings, a fifth up, and the fold lights where it comes out."""
    rng = np.random.default_rng(207); L = 1.8; m = Mix(L); t = tline(L); at = [0, .13]
    x = np.interp(t, [0, .5], [.52, .74])
    m.add(cloth(x, rng, chord_a=AFTER, chord_b=AFTER, bow=.10, indigo=.3, low=60, shift=3) * ramp(t, .05, .22) * np.exp(-np.maximum(t - .22, 0) / .15) * .8)
    for p, a, v, pl in ((65, at[0], .75, -.25), (72, at[1], 1.0, .25)):
        m.add(string(p, rng, vel=v, place=pl, ring=.42 if a == 0 else .75, soft=.95, sec=1.6), a)
    return reverb(m.b, SMALL, -12), dict(at=at)


def device_out():
    """The thread is drawn out again: the fifth down, and a short brush of the cloth."""
    rng = np.random.default_rng(208); L = 1.8; m = Mix(L); t = tline(L); at = [0, .13]
    x = np.interp(t, [0, .5], [.70, .50])
    m.add(rustle(x, rng, 1.0, .5, 4) * ramp(t, .02, .10) * np.exp(-np.maximum(t - .12, 0) / .09) * .30)
    for p, a, v, pl in ((72, at[0], .85, .25), (65, at[1], .85, -.25)):
        m.add(string(p, rng, vel=v, place=pl, ring=.40 if a == 0 else .50, soft=1.2, sec=1.5), a)
    return reverb(m.b, SMALL, -12), dict(at=at)


def device_failed():
    """The needle meets a knot: the same string three times, held shorter each time."""
    rng = np.random.default_rng(209); m = Mix(1.6); at = [0, .15, .30]
    for i, a in enumerate(at):
        m.add(string(65, rng, vel=.95, place=(-.2, 0, .2)[i], ring=.16 - .045 * i, soft=1.1 + .15 * i, sec=1.0, touch=1.4 + .5 * i), a)
        m.add(string(53, rng, vel=.42 + .12 * i, place=0, ring=.16, soft=1.4, sec=1.0, touch=.6), a)
    return reverb(m.b, SMALL, -14), dict(at=at)


def battery_low():
    """The cloth hangs lower and lower: three strings down, and the last sags a little."""
    rng = np.random.default_rng(210); L = 2.8; m = Mix(L); t = tline(L); at = [0, .27, .60]
    x = np.interp(t, [0, 1.2], [.66, .40])
    m.add(cloth(x, rng, chord_a=AFTER, chord_b=AFTER, bow=.08, bright=.7, indigo=.8, low=53, top=84) * ramp(t, .05, .40) * np.exp(-np.maximum(t - .75, 0) / .25) * .7)
    for i, (a, p) in enumerate(zip(at, (72, 69, 65))):
        m.add(string(p, rng, vel=.88 - .08 * i, place=.3 - .3 * i, ring=.55 + .15 * i, soft=1.1 + .15 * i, sec=2.0, glide=(lambda u: -.6 * smooth((u - .45) / .6)) if i == 2 else None), a)
    return reverb(m.b, SMALL, -11), dict(at=at)


def battery_critical():
    """The same three strings twice, pulled short: the thread is about to tear."""
    rng = np.random.default_rng(211); m = Mix(2.4); at = [0, .13, .26, .52, .65, .78]
    for i, (a, p) in enumerate(zip(at, (72, 69, 65) * 2)):
        m.add(string(p, rng, vel=1.0, place=(.3, 0, -.3)[i % 3], ring=.20 if i < 5 else .40, soft=.9, sec=1.3, touch=1.6), a)
    return reverb(m.b, SMALL, -13), dict(at=at)


def charging():
    """The fold fills with light again, under three strings that climb."""
    rng = np.random.default_rng(212); L = 2.4; m = Mix(L); t = tline(L); at = [0, .15, .30]
    x = np.interp(t, [0, .9], [.52, .84])
    m.add(cloth(x, rng, chord_a=AFTER, chord_b=AFTER, bow=.10, bright=1.1, indigo=.4, low=57, shift=2) * ramp(t, .05, .50) * np.exp(-np.maximum(t - .55, 0) / .25) * 1.0)
    for i, (a, p) in enumerate(zip(at, (65, 72, 77))):
        m.add(string(p, rng, vel=.72 + .12 * i, place=-.3 + .3 * i, ring=.45 if i < 2 else .85, soft=1.0, sec=1.9), a)
    return reverb(m.b, SMALL, -11), dict(at=at)


def message():
    """A quick turn on one string: the fingertip goes up and comes back."""
    rng = np.random.default_rng(213); m = Mix(2.0); at = [0, .11, .22]
    for i, (a, p) in enumerate(zip(at, (72, 74, 72))):
        m.add(string(p, rng, vel=(.72, .80, .92)[i], place=.2 - .2 * i, ring=.35 if i < 2 else .8, soft=.95, sec=1.7, touch=1.2), a)
    return reverb(m.b, SMALL, -11), dict(at=at)


def reminder():
    """One string twice, unhurried, and a little of the fold behind the second."""
    rng = np.random.default_rng(214); L = 3.0; m = Mix(L); t = tline(L); at = [0, .50]
    x = np.interp(t, [0, 1.4], [.60, .72])
    m.add(cloth(x, rng, chord_a=AFTER, chord_b=AFTER, bow=.08, bright=.9, indigo=.5, low=57) * ramp(t, .43, .88) * np.exp(-np.maximum(t - .90, 0) / .30) * .7)
    for i, a in enumerate(at):
        m.add(string(69, rng, vel=.80 + .08 * i, place=-.15 + .3 * i, ring=.8 + .2 * i, soft=1.0, sec=2.4), a)
    m.add(string(53, rng, vel=.45, place=0, ring=.9, soft=1.3, sec=2.2, touch=.3), at[1] + .004)
    return reverb(m.b, SMALL, -11), dict(at=at)


def alarm():
    """Two strings take turns, four times and four times, as cloth is shaken out at a window: it goes round without a seam."""
    rng = np.random.default_rng(215); m = Mix(7.2); beat = .3; at = [beat * k for k in (0, 1, 2, 3, 6, 7, 8, 9)]
    for i, (a, p) in enumerate(zip(at, (65, 72, 69, 72, 65, 72, 74, 72))):
        m.add(string(p, rng, vel=.84 + .06 * (i > 3), place=-.3 if p == 65 else .1 + .1 * (i % 3), ring=1.1 if i % 4 == 3 else .6, soft=.9, sec=2.8), a)
    return reverb(m.b, SMALL, -10), dict(at=at)


def question():
    """Two strings up to the note just under the last one, and the second leans upwards."""
    rng = np.random.default_rng(216); m = Mix(2.4); at = [0, .20]
    m.add(string(72, rng, vel=.74, place=-.2, ring=.45, soft=1.0, sec=1.6), at[0])
    m.add(string(76, rng, vel=.92, place=.2, ring=.95, soft=.95, sec=2.1, glide=lambda u: .25 * smooth((u - .30) / .5)), at[1])
    return reverb(m.b, SMALL, -11), dict(at=at)


def permission():
    """Two short tugs at one string, and the fifth above it stands."""
    rng = np.random.default_rng(217); m = Mix(2.6); at = [0, .11, .34]
    for i, (a, p) in enumerate(zip(at, (65, 65, 72))):
        m.add(string(p, rng, vel=(.86, .86, 1.0)[i], place=(-.1, -.1, .1)[i], ring=(.22, .22, .85)[i], soft=1.1, sec=2.0, touch=1.7), a)
        m.add(string(p - 12, rng, vel=(.40, .40, .50)[i], ring=(.25, .25, .7)[i], soft=1.3, sec=1.8, touch=.4), a + .003)
    return reverb(m.b, SMALL, -12), dict(at=at)


def screenshot():
    """A fold pulled tight and let go: two touches of the thread."""
    rng = np.random.default_rng(218); m = Mix(.8); at = [0, .10]
    m.add(string(77, rng, vel=.75, place=-.2, ring=.055, soft=.8, sec=.5, touch=3.0), at[0])
    m.add(string(72, rng, vel=.85, place=.2, ring=.055, soft=.9, sec=.5, touch=3.0), at[1])
    return reverb(m.b, SMALL, -25), dict(at=at)                           # a small room: a click may not ring


def volume():
    """One string, short, and nothing behind it."""
    rng = np.random.default_rng(219); m = Mix(.8)
    m.add(string(72, rng, vel=.85, ring=.16, soft=.95, sec=.6), 0)
    return reverb(m.b, SMALL, -18), dict(at=[0])
