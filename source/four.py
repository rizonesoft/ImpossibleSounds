"""Set 3, Four notes. Material: felt, wood and a small choir humming. Idea: the tune says the name.

im - POS - si - ble  is  B flat, E flat, F, D: short, long, short, long. Backwards it comes home to B flat.
Drop the first note and the name turns into "possible": that is the notification."""
from dsp import *

IM, POS, SI, BLE = 58, 63, 65, 62                                         # B flat 3, E flat 4, F 4, D 4

ROOM = room({62: .7, 250: 1.35, 1000: 1.45, 4000: .95, 12000: .4}, 31, pre=.009, build=.022,
            early=[(.0075, .32, -.5), (.0124, .3, .6), (.0187, .22, -.25), (.0262, .16, .35)], bright=-1.0)
CLOSE = room({62: .35, 250: .6, 1000: .65, 4000: .45, 12000: .25}, 32, pre=.004, build=.010,
             early=[(.0052, .34, .5), (.0089, .3, -.55), (.0141, .2, .2)], bright=-1.0)


def felt(p, rng, vel=.7, hold=None, place=0.0, sec=4.0, knock=1.0, ring=1.0, mellow=1.0):
    """A felt piano note: stiff strings in threes, a soft hammer, the wood of the case."""
    t = tline(sec); n = len(t); f0 = float(midi(p)); out = np.zeros((2, n))
    B = 2.2e-4 * 2 ** ((p - 60) / 12 * .9); cut = (850 + 1900 * vel) * (f0 / 262) ** .35 / mellow
    damp = np.ones(n) if hold is None else np.exp(-np.maximum(t - hold, 0) / .075)
    for k in range(1, 30):
        fk = f0 * k * np.sqrt((1 + B * k * k) / (1 + B))
        if fk > 9500: break
        a = (.35 + .65 * abs(np.sin(k * np.pi / 8.3))) / k ** .75 * np.exp(-(fk / cut) ** 1.1)
        if a < 1e-5: continue
        tau = ring * 2.3 / (1 + (fk / 520) ** 1.05) * (262 / f0) ** .30
        for c, g, pl in ((-.75, .36, -.26), (.05, .40, 0), (.95, .34, .26)):
            f = fk * 2 ** (c / 1200)
            env = smooth(t / (.0032 + .0022 * mellow)) * (.68 * np.exp(-t / (tau * .30)) + .32 * np.exp(-t / tau))
            out += pan(np.sin(TAU * f * t + rng.uniform(-.5, .5)) * a * g * env, np.clip(place + pl + (p - 65) * .008, -1, 1))
    out *= damp
    nz = filt(rng.standard_normal(n), bp(330, .8), lp(1500)) * strike_env(t, .0025, .016) * .55
    wood = sum(np.sin(TAU * f * t + f) * strike_env(t, .002, d) * g for f, d, g in ((98, .045, .09), (163, .035, .08), (247, .026, .06), (412, .018, .035)))
    out += pan((nz + wood) * knock * (.4 + .6 * vel) * .55, place)
    return out * vel


F = np.linspace(40, 9000, 1800)
def _hum_shape(tract):
    """Loudness of a closed-mouth hum against frequency: a strong nose resonance, a dip, then two faint ones."""
    r = lambda c, bw: 1 / np.sqrt((1 - (F / c) ** 2) ** 2 + (F * bw / c ** 2) ** 2)
    m = r(270 * tract, 95) * 1.0 + r(1050 * tract, 190) * .050 + r(2250 * tract, 320) * .016 + r(3300 * tract, 420) * .006
    dip = 1 - .75 * np.exp(-.5 * ((F - 720 * tract) / 140) ** 2)
    return m * dip


def hum(notes, rng, length, singers=5, vel=1.0, place=0.0, tract=1.0, release=.35, vib=1.0, scoop=.8, stops=None):
    """A few people humming one line. notes = [(start, midi, loudness)], the last is held to length."""
    n = n_of(length + 1.2); t = np.arange(n) / SR; out = np.zeros((2, n))
    for s in range(singers):
        late = rng.uniform(-.012, .032); own = rng.normal(0, 4.5); shape = _hum_shape(tract * rng.uniform(.95, 1.06))
        p = np.full(n, float(notes[0][1])); a = np.zeros(n)
        for i, (at, q, g) in enumerate(notes):
            at = at + late + rng.uniform(-.008, .008)
            if i: p += (q - notes[i - 1][1]) * ramp(t, at - .045, at + .055)
            p -= scoop * rng.uniform(.5, 1.1) * (1 if i == 0 else .28) * np.where(t >= at - .02, np.exp(-np.maximum(t - at, 0) / .055), 0) * ramp(t, at - .05, at)
            end = notes[i + 1][0] + late if i + 1 < len(notes) else length + late
            gap = stops[i] if stops else None
            if gap: end = at + gap
            up = ramp(t, at - .035, at + (.10 if i == 0 else .06))
            dn = 1 - ramp(t, end - (.050 if i + 1 < len(notes) or gap else .02), end + (.030 if i + 1 < len(notes) or gap else release))
            a += g * up * dn * (1 - .16 * ramp(t, at + .15, at + .7))
            if i + 1 < len(notes) and not gap: a += .60 * min(g, notes[i + 1][2]) * np.exp(-.5 * ((t - end) / .022) ** 2)
        rate = rng.uniform(4.9, 5.8); grow = ramp(t, notes[-1][0] + .22, notes[-1][0] + .9)
        v = vib * rng.uniform(.10, .20) * grow * np.sin(TAU * np.cumsum(rate + drift(rng, n, 1.5, .25)) / SR + rng.uniform(0, TAU))
        cents = own + drift(rng, n, 2.2, 5.0) + drift(rng, n, 11, 2.2)
        f = midi(p + v + cents / 100); ph = TAU * np.cumsum(f) / SR + rng.uniform(0, TAU)
        a = np.maximum(a, 0) * (1 + .05 * drift(rng, n, 6, 1)); s_ = np.zeros(n)
        for k in range(1, 18):
            fk = f * k
            if fk.min() > 5000: break
            s_ += np.sin(k * ph + rng.uniform(0, .8) * k) * np.interp(fk, F, shape) * k ** -1.35 * (a ** (1 + .06 * k))
        air = filt(rng.standard_normal(n), bp(420, .8), lp(1800)) * a * .030
        out += pan((s_ * .30 + air) / np.sqrt(singers), np.clip(place + (s - (singers - 1) / 2) / max(1, singers - 1) * .95, -.95, .95))
    return out * vel


def choir(rng, times, end, vel=1.0, order=(0, 1, 2, 3), louds=(.62, 1.0, .78, .92), release=.55, low=1.0):
    """Tune plus three inner parts: the chords are B flat, E flat, F and B flat again."""
    tune = [IM, POS, SI, BLE]; alto = [53, 58, 60, 60]; tenor = [50, 55, 57, 53]; bass = [46, 51, 53, 46]
    m = Mix(end + 1.6)
    for line, g, pl, tr, k in ((tune, 1.0, 0, 1.0, 5), (alto, .50, .30, .98, 3), (tenor, .46, -.30, .92, 3), (bass, .50 * low, 0, .86, 3)):
        m.add(hum([(times[i], line[o], louds[i]) for i, o in enumerate(order)], rng, end, k, vel * g, pl, tr, release))
    return m.b


def startup():
    rng = np.random.default_rng(301); m = Mix(6.0)
    at = [.02, .36, 1.06, 1.42]; end = 2.95
    for i, (p, v) in enumerate(((IM, .52), (POS, .80), (SI, .62), (BLE, .74))):
        m.add(felt(p + 12, rng, v, place=.10, sec=4.4, ring=1.0 if i == 3 else .8, hold=None if i == 3 else (at[i + 1] - at[i] + .10)), at[i])
        m.add(felt(p + 24, rng, v * .30, place=.22, sec=3, knock=.2, hold=None if i == 3 else (at[i + 1] - at[i] + .10)), at[i] + .004)
    for at_, ps, v, h in ((at[1], (51, 58, 67), .50, .74), (at[2], (53, 60, 69), .42, .42), (at[3], (46, 53, 60, 65), .50, None)):
        for j, p in enumerate(ps):
            m.add(felt(p, rng, v * (1.0 if j == 0 else .62), place=-.25 + .1 * j, hold=h, knock=.35, mellow=1.25), at_ + .009 * j)
    m.add(choir(rng, at, end, .44, release=.75), .012)
    return reverb(m.b, ROOM, -10), dict(at=at)


def shutdown():
    """The same four notes backwards. Forwards they stay open; backwards they come home."""
    rng = np.random.default_rng(302); m = Mix(5.6)
    at = [.02, .52, .84, 1.42]; end = 2.55; o = (3, 2, 1, 0); tune = [IM, POS, SI, BLE]
    for i in range(4):
        m.add(felt(tune[o[i]] + 12, rng, (.66, .50, .56, .60)[i], place=.08, sec=4, hold=None if i == 3 else at[i + 1] - at[i] + .10, mellow=1.15 + .08 * i), at[i])
    for at_, ps, v, h in ((at[0], (46, 53, 60), .42, .60), (at[2], (51, 58, 67), .40, .66), (at[3], (46, 53, 65), .46, None)):
        for j, p in enumerate(ps):
            m.add(felt(p, rng, v * (1.0 if j == 0 else .6), place=-.25 + .1 * j, hold=h, knock=.35, mellow=1.4), at_ + .010 * j)
    m.add(choir(rng, at, end, .42, o, (.90, .68, .82, .70), release=.70), .012)
    return reverb(m.b, ROOM, -10), dict(at=at)


def notify():
    """Without its first note the name reads "possible"."""
    rng = np.random.default_rng(303); m = Mix(2.4); at = [0, .185, .295]
    for i, (p, v) in enumerate(((POS, .78), (SI, .62), (BLE, .82))):
        h = None if i == 2 else at[i + 1] - at[i] + .07
        m.add(felt(p + 24, rng, v * .85, place=.12, sec=2.2, ring=.62, hold=h, mellow=.95), at[i])
        m.add(felt(p + 12, rng, v * .55, place=-.10, sec=2.2, ring=.55, hold=h, knock=.6), at[i] + .003)
    for j, p in enumerate((65, 70)): m.add(felt(p, rng, .30, place=-.2 + .4 * j, ring=.5, knock=.2, sec=2), at[2] + .008)
    m.add(hum([(at[0], POS + 12, .8), (at[1], SI + 12, .7), (at[2], BLE + 12, .9)], rng, .72, 4, .66, 0, 1.12, .28, vib=.4), .01)
    return reverb(m.b, CLOSE, -11), dict(at=at)


def error():
    """The computer hums "mm-mm", the way a person says no, over two damped keys."""
    rng = np.random.default_rng(304); m = Mix(1.6); at = [.0, .235]
    m.add(hum([(at[0] + .03, BLE, 1.0), (at[1] + .03, IM, .95)], rng, .50, 4, .85, 0, 1.0, .10, vib=0, scoop=.5, stops=[.125, .20]), 0)
    m.add(hum([(at[0] + .03, 53, 1.0), (at[1] + .03, 46, .95)], rng, .50, 3, .42, 0, .88, .10, vib=0, scoop=.5, stops=[.125, .20]), 0)
    for i, (a, b) in enumerate(((BLE, BLE - 12), (IM, IM - 12))):
        m.add(felt(a, rng, .48, hold=.07, sec=1, knock=1.3, mellow=1.35), at[i])
        m.add(felt(a - 1, rng, .24, hold=.07, sec=1, knock=0, mellow=1.35), at[i])  # the neighbour key, caught by mistake
        m.add(felt(b, rng, .46, hold=.08, sec=1, knock=.8, mellow=1.35), at[i])
    return reverb(m.b, CLOSE, -14), dict(at=at)


def click():
    """One key, only just touched."""
    rng = np.random.default_rng(305); m = Mix(.4)
    m.add(felt(IM + 24, rng, .42, hold=.004, sec=.25, knock=1.6, ring=.12))
    return reverb(m.b, CLOSE, -22), {}


def block(p, rng, vel=1.0, place=0.0, tau=.12):
    """A small wooden ball on a wooden bar."""
    t = tline(.9); f = float(midi(p)); out = np.zeros(len(t))
    for r, g, d in ((1, 1.0, 1.0), (3.98, .30, .34), (9.6, .10, .14)):
        if f * r < 11000: out += np.sin(TAU * f * r * t + r) * strike_env(t, .0014, tau * d) * g
    out += filt(rng.standard_normal(len(t)), bp(1300, .7)) * strike_env(t, .0010, .006) * .28
    return pan(out * vel, place)


def recycle():
    """The name falls into the basket: each note bounces, lower and softer, closer and closer together."""
    rng = np.random.default_rng(306); m = Mix(2.2)
    seq = [(SI + 12, 1.0), (POS + 12, .85), (BLE + 12, .78), (IM + 12, .82), (BLE, .52), (IM, .50), (IM, .34), (IM, .24), (IM, .16), (IM, .10)]
    at = 0; gap = .150; ts = []
    for i, (p, v) in enumerate(seq):
        m.add(block(p, rng, v, .45 * np.cos(i * 1.7) * (1 - i / 12), .15 - .006 * i), at); ts.append(at)
        m.add(felt(p, rng, .42 * v, hold=.05, sec=1, knock=.5), at)
        at += gap; gap *= .80
    t = tline(1.4)                                                          # paper settling in the basket
    pap = filt(rng.standard_normal((2, len(t))), bp(1500, .6), lp(4200)); grains = np.zeros(len(t))
    for g in sorted(rng.uniform(.30, .92, 34)): grains += np.where(t >= g, np.exp(-(t - g) / .010) * smooth((t - g) / .002), 0) * rng.uniform(.2, 1)
    m.add(pap * grains * .055 * ramp(t, .28, .45) * (1 - ramp(t, .6, 1.0)))
    return reverb(m.b, CLOSE, -11), dict(at=ts)


def _device(rng, notes, sec=2.0, ring=.6):
    """notes = [(start, note, loudness, held)]: a key an octave up, a breath of the one above it so that the step is heard in the lower, and the wood of a plug that finds its socket."""
    m = Mix(sec)
    for at, p, v, h in notes:
        m.add(felt(p + 24, rng, v * .24, place=.14, sec=1.6, ring=ring * .8, hold=h, knock=.5), at)
        m.add(felt(p + 12, rng, v * .95, place=-.04, sec=1.6, ring=ring, hold=h, knock=.8), at + .003)
        m.add(block(p + 12, rng, v * .34, .05, .05), at)
    return m


def device_in():
    """The first step of the name, im-POS, a fourth up: something has arrived."""
    rng = np.random.default_rng(307); at = [0, .13]
    m = _device(rng, ((at[0], IM, .62, .16), (at[1], POS, .86, None)))
    m.add(hum([(at[1], POS + 12, .8)], rng, .42, 3, .40, 0, 1.1, .20, vib=0, scoop=.4), .01)
    return reverb(m.b, CLOSE, -12), dict(at=at)


def device_out():
    """The same step back, POS-im, softer: it has gone."""
    rng = np.random.default_rng(308); at = [0, .13]
    m = _device(rng, ((at[0], POS, .74, .16), (at[1], IM, .62, None)), ring=.42)
    return reverb(m.b, CLOSE, -12), dict(at=at)


def device_failed():
    """The first note tries three times, "im, im, im", and the step never comes."""
    rng = np.random.default_rng(309); m = Mix(1.8); at = [0, .15, .30]
    for i, a in enumerate(at):
        m.add(felt(IM + 12, rng, (.80, .72, .66)[i], hold=.055, sec=1, knock=1.1 + .4 * i, mellow=1.1 + .25 * i), a)
        m.add(felt(IM, rng, (.40, .44, .60)[i], hold=.07, sec=1, knock=.9, mellow=1.3), a)
        m.add(block(IM, rng, .22 + .10 * i, 0, .05), a)
    return reverb(m.b, CLOSE, -14), dict(at=at)


def _sinking(rng, m, at, notes, vel, hold, mellow):
    """A key and its lower octave, each softer than the one before."""
    for i, (a, p) in enumerate(zip(at, notes)):
        h = None if hold is None or i == len(notes) - 1 else hold
        m.add(felt(p + 12, rng, vel * (1 - .10 * i), place=.10 - .10 * i, sec=2.2, ring=.60, hold=h, knock=.7, mellow=mellow + .15 * i), a)
        m.add(felt(p, rng, vel * .42, place=-.10, sec=2.2, ring=.5, hold=h, knock=.3, mellow=mellow + .3), a + .004)


def battery_low():
    """The tune runs out of breath: si, POS, im, slower and softer, down to the home note."""
    rng = np.random.default_rng(310); m = Mix(3.0); at = [0, .27, .60]
    _sinking(rng, m, at, (SI, POS, IM), .74, .34, 1.05)
    m.add(hum([(at[2], IM, .7)], rng, 1.05, 3, .30, 0, .95, .30, vib=0, scoop=.3), .01)
    return reverb(m.b, CLOSE, -11), dict(at=at)


def battery_critical():
    """The same three notes twice, quick and without a pause for breath."""
    rng = np.random.default_rng(311); m = Mix(2.6); at = [0, .13, .26, .52, .65, .78]
    _sinking(rng, m, at[:3], (SI, POS, IM), .90, .12, .85)
    _sinking(rng, m, at[3:], (SI, POS, IM), .98, .12, .80)
    for a in (at[0], at[3]): m.add(block(SI, rng, .30, 0, .05), a)
    return reverb(m.b, CLOSE, -13), dict(at=at)


def charging():
    """From the home note up to the next one, im, si, im: the breath comes back."""
    rng = np.random.default_rng(312); m = Mix(2.4); at = [0, .15, .30]
    for i, (a, p) in enumerate(zip(at, (IM, SI, IM + 12))):
        m.add(felt(p + 12, rng, (.55, .66, .74)[i], place=-.15 + .15 * i, sec=2.0, ring=.60, hold=None if i == 2 else .20, mellow=1.1 - .1 * i), a)
    m.add(hum([(at[2], IM + 12, .8)], rng, .75, 4, .42, 0, 1.1, .28, vib=0, scoop=.4), .01)
    return reverb(m.b, CLOSE, -11), dict(at=at)


def message():
    """A quick turn, si-im-si: somebody clears the throat and speaks."""
    rng = np.random.default_rng(313); m = Mix(2.2); at = [0, .11, .22]
    for i, (a, p) in enumerate(zip(at, (SI, IM + 12, SI))):
        m.add(felt(p + 12, rng, (.58, .66, .74)[i], place=.12 * (1 - i), sec=2.0, ring=.55, hold=None if i == 2 else .13, mellow=.95), a)
    m.add(hum([(at[2], SI, .9)], rng, .42, 4, .55, 0, 1.12, .25, vib=.3, scoop=.5), .01)
    return reverb(m.b, CLOSE, -11), dict(at=at)


def reminder():
    """One key twice, unhurried, like a small clock; the second time the home note is under it."""
    rng = np.random.default_rng(314); m = Mix(3.2); at = [0, .50]
    for i, a in enumerate(at):
        m.add(felt(POS + 12, rng, .70 + .06 * i, place=-.12 + .24 * i, sec=2.6, ring=.75, hold=.48 if i == 0 else None, mellow=1.0), a)
        m.add(block(POS + 24, rng, .10, .2, .10), a)
    m.add(felt(IM, rng, .42, place=-.2, sec=2.4, ring=.7, knock=.3, mellow=1.2), at[1] + .004)
    return reverb(m.b, CLOSE, -10), dict(at=at)


def alarm():
    """The name, im-POS-si-ble, once alone and once with everybody, and so on until somebody comes."""
    rng = np.random.default_rng(315); m = Mix(7.2); beat = .3; at = [beat * k for k in (0, 1, 2, 3, 6, 7, 8, 9)]
    for i, a in enumerate(at):
        p, full = (IM, POS, SI, BLE)[i % 4], i > 3
        m.add(felt(p + 12, rng, .66 + .08 * full, place=-.18 + .12 * (i % 4), sec=2.6, ring=.6, hold=None if i % 4 == 3 else beat + .04, mellow=.95), a)
        if full: m.add(felt(p + 24, rng, .34, place=.18 - .12 * (i % 4), sec=2.0, ring=.45, hold=None if i % 4 == 3 else beat, knock=.3), a + .003)
    m.add(hum([(at[4], IM, .8), (at[5], POS, .9), (at[6], SI, .85), (at[7], BLE, 1.0)], rng, at[7] + .55, 5, .42, 0, 1.0, .30, vib=.4), 0)
    return reverb(m.b, CLOSE, -11), dict(at=at)


def question():
    """Two notes up to the one just below home, and there it waits: "hm-hm?"."""
    rng = np.random.default_rng(316); m = Mix(2.4); at = [0, .20]; low, high = SI, IM + 11
    m.add(felt(low + 12, rng, .58, place=-.12, sec=1.8, ring=.55, hold=.22, mellow=1.0), at[0])
    m.add(felt(high + 12, rng, .70, place=.12, sec=2.2, ring=.70, mellow=.95), at[1])
    m.add(hum([(at[0], low, .8), (at[1], high, .95)], rng, .72, 4, .60, 0, 1.08, .25, vib=0, scoop=1.0), .01)
    return reverb(m.b, CLOSE, -11), dict(at=at)


def permission():
    """A knock, a knock, and a fifth that stands in the door: im-im-si, low and firm."""
    rng = np.random.default_rng(317); m = Mix(2.6); at = [0, .11, .34]
    for i, (a, p) in enumerate(zip(at, (IM, IM, SI))):
        m.add(felt(p + 12, rng, (.66, .66, .84)[i], place=(-.1, -.1, .1)[i], sec=2.2, ring=.60, hold=None if i == 2 else .10, knock=1.4), a)
        m.add(felt(p, rng, (.34, .34, .50)[i], place=0, sec=2.2, ring=.55, hold=None if i == 2 else .10, knock=.8), a + .003)
    return reverb(m.b, CLOSE, -12), dict(at=at)


def screenshot():
    """Two pieces of wood that close on each other, like the shutter of a camera."""
    rng = np.random.default_rng(318); m = Mix(.8); at = [0, .10]
    m.add(block(IM + 24, rng, .8, -.12, .020), at[0])
    m.add(block(POS + 24, rng, .9, .12, .026), at[1])
    return reverb(m.b, CLOSE, -18), dict(at=at)


def volume():
    """One short key in the middle of everything else, so it is as loud as what follows."""
    rng = np.random.default_rng(319); m = Mix(.8)
    m.add(felt(SI + 12, rng, .62, hold=.09, sec=.7, knock=.8, ring=.45), 0)
    return reverb(m.b, CLOSE, -16), dict(at=[0])
