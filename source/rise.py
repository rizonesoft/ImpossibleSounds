"""Set 1, The endless rise. Material: glass. Idea: one impossible staircase, and every sound is a place on it."""
from dsp import *

FC, SIG = 480.0, 1.12                      # the fixed "window" of loudness that the notes climb through
def window(f, fc=FC, sig=SIG):
    x = np.log2(np.maximum(f, 1) / fc)
    return np.exp(-.5 * (x / sig) ** 2) * smooth((f - 38) / 40) * smooth((13000 - f) / 5000)

# Four chords, one for each side of the logo. From each to the next, all four voices move up by one to three semitones;
# from the fourth they move up again and land on the first. D=2.
CHORDS = [(2, 6, 9, 13), (4, 7, 11, 14), (5, 9, 12, 16), (6, 10, 13, 17), (9, 13, 14, 18)]   # Dmaj7 Em7 Fmaj7 F#maj7 Dmaj7
ROOTS = [2, 4, 5, 6, 2]
def sweet(chord, v, root):
    """A major seventh sits a semitone under the root in every octave, so it is kept softer than the rest."""
    return .5 if (chord[v] - root) % 12 == 11 else 1.0
STAIRS = [2, 6, 9, 11, 16, 19, 21, 24, 28, 30, 34, 37, 38]                                   # 12 steps up, 3 octaves, back on D

ROOM = room({62: 2.2, 250: 3.0, 1000: 3.1, 4000: 2.1, 12000: .9}, 11, pre=.018, build=.05,
            early=[(.011, .22, -.7), (.017, .2, .75), (.027, .16, -.35), (.036, .14, .5)], bright=-.6)
SHORT = room({62: .7, 250: 1.0, 1000: 1.15, 4000: .9, 12000: .5}, 12, pre=.006, build=.012,
             early=[(.007, .3, -.6), (.0113, .26, .65), (.019, .2, -.3)], bright=-.5)


def rubbed(traj, amp, rng, place=0.0, root=None, fc=FC, spread=.55):
    """A rubbed-glass voice: octaves of one note under the fixed window. traj is in semitones, D of octave 0 = 2."""
    n = len(traj); out = np.zeros((2, n)); T = np.arange(n) / SR
    for o in range(1, 10):
        for l, cents in enumerate((-3.2, .4, 3.6)):
            p = traj + 12 * o + 12 + (cents + drift(rng, n, .7, 1.3)) / 100
            f = midi(p)
            a = window(f, fc)
            if a.max() < 1e-4: continue
            if root is not None:                                    # only roots are allowed deep down
                a = a * (1 - (1 - root) * smooth((230 - f) / 90))
            a = a * amp * (1 + .16 * drift(rng, n, 2.3, 1))
            ph = TAU * np.cumsum(f) / SR + rng.uniform(0, TAU)
            s = np.sin(ph) + .085 * np.sin(2 * ph + 1) + .10 * np.sin(3 * ph + 2) * smooth((5200 - 3 * f) / 2500)
            out += pan(s * a / 3, place + spread * (l - 1) * (.35 + .65 * min(1, o / 5)))
    return out


GLASS = [(1.0, .9, .050), (2.32, .8, .036), (4.25, .55, .024), (6.63, .32, .015), (9.38, .16, .010)]
def tapped(p, rng, vel=1.0, tau=.75, dark=0.0, fc=FC, tink=1.0, sec=3.0, place=0.0):
    """A tapped-glass step. The ring climbs; the tap itself never changes, so nothing but the step gives height away."""
    t = tline(sec); out = np.zeros((2, len(t)))
    for o in range(1, 10):
        f = float(midi(p % 12 + 12 * o + 12)); a = window(f, fc) * db(-dark * max(0, np.log2(f / 400)))
        if a < 1e-4: continue
        d = tau * (480 / f) ** .55
        att = .0025 + .006 * min(1, 200 / f)
        for k, (c, x) in enumerate(((-1.1, -.4), (1.3, .4))):
            ff = f * 2 ** (c / 1200)
            s = np.sin(TAU * ff * t + rng.uniform(-.6, .6)) + .16 * np.sin(TAU * 2.003 * ff * t) * np.exp(-t / (d * .4)) * (ff < 5000)
            env = strike_env(t, att, d) * .75 + strike_env(t, att, d * .22) * .5
            out += pan(s * env * a * .5, np.clip(place + x * .5, -1, 1))
    for r, g, d in GLASS:
        out += pan(np.sin(TAU * 1310 * r * t + r) * strike_env(t, .0009, d) * g * .085 * tink * db(-dark * 1.5), place)
    return out * vel


def startup():
    rng = np.random.default_rng(101); m = Mix(9.0)
    step = np.array([.30, .285, .275, .265, .26, .255, .25, .25, .255, .265, .28, .305])         # leans in, then settles
    at = .16 + np.concatenate([[0], np.cumsum(step)])
    side = [at[0], at[3], at[6], at[9], at[12]]
    n = m.b.shape[1]; t = np.arange(n) / SR
    land = side[4]
    swell = curve(t, [(0, 0), (.9, .42), (side[2], .62), (side[3], .78), (land + .12, 1.0)]) * np.exp(-np.maximum(t - land - .35, 0) / .95)
    for v in range(4):
        tr = np.full(n, float(CHORDS[0][v])); rt = np.full(n, 1.0 if CHORDS[0][v] % 12 == ROOTS[0] else .06); sw = np.full(n, sweet(CHORDS[0], v, ROOTS[0]))
        for c in range(1, 5):
            s = side[c] - .13 + .035 * v                             # the voices slip upward one after another
            tr += (CHORDS[c][v] - CHORDS[c - 1][v]) * ramp(t, s, s + .30)
            r0 = 1.0 if CHORDS[c - 1][v] % 12 == ROOTS[c - 1] else .06
            r1 = 1.0 if CHORDS[c][v] % 12 == ROOTS[c] else .06
            rt += (r1 - r0) * ramp(t, s, s + .30)
            sw += (sweet(CHORDS[c], v, ROOTS[c]) - sweet(CHORDS[c - 1], v, ROOTS[c - 1])) * ramp(t, s, s + .30)
        ang = TAU * (t - side[0]) / (land - side[0]) + v * np.pi / 2  # each voice walks once round the square
        m.add(rubbed(tr, swell * .54 * sw, rng, place=.45 * np.sin(np.clip(ang, 0, 9)), root=rt))
    for i, p in enumerate(STAIRS):
        a = TAU * i / 12
        back = .5 - .5 * np.cos(a)
        last = i == 12
        m.add(tapped(p, rng, vel=(.50 + .28 * i / 12) * (1 - .12 * back) * (1.25 if last else 1), tau=1.5 if last else .62,
                     dark=2.2 * back, place=.72 * np.sin(a), sec=4.5 if last else 3), at[i])
    for p, dl, v in ((6, .02, .42), (9, .045, .42), (13, .075, .20)):                    # the landing blooms into the home chord
        m.add(tapped(p, rng, vel=v, tau=1.35, place=(p - 9) * .12, sec=4), land + dl)
    return reverb(filt(m.b, hs(5200, -2.5)), ROOM, -8.5), dict(at=at, side=side)


def shutdown():
    rng = np.random.default_rng(102); m = Mix(7.5)
    down = [38, 37, 34, 30, 28, 24, 21, 16, 11, 9, 6, 2]
    step = np.array([.17, .17, .175, .18, .19, .20, .215, .235, .26, .30, .36])
    at = .06 + np.concatenate([[0], np.cumsum(step)])
    side = [at[0], at[1], at[4], at[7], at[9]]
    n = m.b.shape[1]; t = np.arange(n) / SR; land = at[-1]
    swell = curve(t, [(0, 0), (.22, .85), (1.2, .8), (land, .85)]) * np.exp(-np.maximum(t - land - .1, 0) / .75)
    seq = CHORDS[::-1]; roots = ROOTS[::-1]
    for v in range(4):
        tr = np.full(n, float(seq[0][v])); rt = np.full(n, 1.0 if seq[0][v] % 12 == roots[0] else .06); sw = np.full(n, sweet(seq[0], v, roots[0]))
        for c in range(1, 5):
            s = side[c] - .10 + .03 * (3 - v)
            tr += (seq[c][v] - seq[c - 1][v]) * ramp(t, s, s + .26)
            r0 = 1.0 if seq[c - 1][v] % 12 == roots[c - 1] else .06; r1 = 1.0 if seq[c][v] % 12 == roots[c] else .06
            rt += (r1 - r0) * ramp(t, s, s + .26)
            sw += (sweet(seq[c], v, roots[c]) - sweet(seq[c - 1], v, roots[c - 1])) * ramp(t, s, s + .26)
        m.add(rubbed(tr, swell * .45 * sw, rng, place=-.4 * np.sin(TAU * t / land + v * np.pi / 2), root=rt))
    for i, p in enumerate(down):
        a = -TAU * i / 11
        m.add(tapped(p, rng, vel=.62 * (1 - .035 * i) * (1.2 if i == 11 else 1), tau=.6 if i < 11 else 1.3, dark=.25 * i,
                     place=.6 * np.sin(a), tink=1 - .05 * i), at[i])
    st = m.b                                                            # the light goes down with it
    closed = filt(st, lp(1100, .6)); x = ramp(t, land - .8, land + 1.6) * .8
    return reverb(st * (1 - x) + closed * x, ROOM, -9), dict(at=at)


def notify():
    """Three steps up a D chord. The last sits just under the first, so the next alert goes on climbing."""
    rng = np.random.default_rng(103); m = Mix(2.2)
    for i, (p, at) in enumerate(((9, 0), (14, .115), (18, .235))):
        m.add(tapped(p, rng, vel=(.8, .85, 1.0)[i], tau=(.32, .36, .62)[i], place=(-.4, 0, .4)[i], sec=2), at)
    t = tline(2.0)
    for p in (2, 6, 9):
        m.add(rubbed(np.full(len(t), float(p)), .15 * ramp(t, .1, .42) * np.exp(-np.maximum(t - .42, 0) / .33), rng, root=np.zeros(len(t))), 0)
    return reverb(m.b, SHORT, -11), dict(at=[0, .115, .235])


def error():
    """The tritone paradox: two steps exactly half way round the circle. Some ears hear it rise and others hear it fall."""
    rng = np.random.default_rng(104); m = Mix(1.8)
    for i, (p, at) in enumerate(((2, 0), (8, .20))):
        for c, g in ((0, 1.0), (.16, .42)):                             # a slightly sour twin makes it rub
            m.add(tapped(p + c, rng, vel=.95 * g, tau=.24 if i == 0 else .34, dark=3.0, fc=390, tink=.75, place=(-.25, .25)[i], sec=1.6), at)
        t = tline(.5)
        thud = np.sin(TAU * (118 * t + 5 * (1 - np.exp(-t / .02)) * .3)) * strike_env(t, .004, .055)
        m.add(pan(thud * .5, 0), at)
    return reverb(m.b, SHORT, -14), dict(at=[0, .20])


def click():
    """One step, damped at once by a fingertip."""
    rng = np.random.default_rng(105); m = Mix(.4)
    m.add(tapped(14, rng, vel=.8, tau=.020, dark=1.0, tink=2.0, sec=.3))
    t = tline(.2)
    m.add(pan(np.sin(TAU * 196 * t) * strike_env(t, .0016, .011) * .35, 0))
    return reverb(m.b, SHORT, -26), {}


def recycle():
    """The steps tumble away downward, faster and farther off, and never land."""
    rng = np.random.default_rng(106); m = Mix(3.0)
    pcs = [2, 13, 9, 6, 2, 11, 7, 4, 13, 9, 6, 2, 9]
    at = [0]
    for i in range(len(pcs) - 1): at.append(at[-1] + .098 * .925 ** i)
    for i, p in enumerate(pcs):
        k = i / (len(pcs) - 1)
        m.add(tapped(p, rng, vel=.95 * (1 - .74 * k), tau=.17 + .12 * k, dark=5.0 * k, tink=1.0 - .6 * k, place=.75 * np.sin(TAU * k * 1.25), sec=1.2), at[i])
    n = m.b.shape[1]; t = np.arange(n) / SR
    noise = rng.standard_normal((2, n)); wash = np.zeros((2, n))         # a breath of air follows them down
    for j, f in enumerate((5200, 3600, 2500, 1700, 1150, 800)):
        wash += filt(noise, bp(f, 1.6)) * np.exp(-.5 * ((t - .10 - .135 * j) / .10) ** 2) * (.9 - .08 * j)
    m.add(wash * .055)
    return reverb(m.b, SHORT, -8), dict(at=at)


def device_in():
    """One step of the staircase up, D to F sharp, and the glass rings on. A note sounds in every octave here, so the ear takes the
    shorter way round: a step has to be smaller than half an octave, or it is heard the other way."""
    rng = np.random.default_rng(107); m = Mix(2.0); at = [0, .12]
    m.add(tapped(2, rng, vel=.75, tau=.17, place=-.3, sec=1.4), at[0])
    m.add(tapped(6, rng, vel=1.0, tau=.42, place=.3, sec=1.8), at[1])
    return reverb(m.b, SHORT, -12), dict(at=at)


def device_out():
    """The same step down, and a cloth on the glass."""
    rng = np.random.default_rng(108); m = Mix(2.0); at = [0, .12]
    m.add(tapped(6, rng, vel=.95, tau=.17, dark=.8, place=.3, sec=1.4), at[0])
    m.add(tapped(2, rng, vel=.80, tau=.28, dark=2.0, place=-.3, sec=1.6), at[1])
    return reverb(m.b, SHORT, -12), dict(at=at)


def device_failed():
    """The foot looks for the next step three times and finds the one it stands on, each time duller."""
    rng = np.random.default_rng(109); m = Mix(1.8); at = [0, .14, .28]
    for i, a in enumerate(at):
        m.add(tapped(2, rng, vel=.95 - .05 * i, tau=.13 - .02 * i, dark=1.4 * (i + 1), tink=1.1, place=(-.3, 0, .3)[i], sec=1.2), a)
        t = tline(.4)
        m.add(pan(np.sin(TAU * 124 * t) * strike_env(t, .004, .045) * (.16 + .12 * i), 0), a)
    return reverb(m.b, SHORT, -14), dict(at=at)


def battery_low():
    """Three steps down, A, F sharp and D, each darker and later than the one before."""
    rng = np.random.default_rng(110); m = Mix(3.0); at = [0, .27, .60]
    for i, (a, p) in enumerate(zip(at, (9, 6, 2))):
        m.add(tapped(p, rng, vel=.95 - .10 * i, tau=(.26, .32, .55)[i], dark=.8 + 1.1 * i, place=(.3, 0, -.3)[i], sec=2.2), a)
    return reverb(m.b, SHORT, -11), dict(at=at)


def battery_critical():
    """The same steps down, twice in a hurry."""
    rng = np.random.default_rng(111); m = Mix(2.4); at = [0, .13, .26, .52, .65, .78]
    for i, (a, p) in enumerate(zip(at, (9, 6, 2) * 2)):
        m.add(tapped(p, rng, vel=1.0, tau=.12 if i < 5 else .26, dark=.5 + .4 * (i % 3), tink=1.2, place=(.3, 0, -.3)[i % 3], sec=1.4), a)
    return reverb(m.b, SHORT, -14), dict(at=at)


def charging():
    """Four steps of the staircase, up to the note where it began, and the glass starts to sing."""
    rng = np.random.default_rng(112); m = Mix(2.6); t = tline(2.4); at = [0, .12, .24, .36]
    for i, (a, p) in enumerate(zip(at, (2, 6, 9, 14))):
        m.add(tapped(p, rng, vel=.62 + .10 * i, tau=.20 if i < 3 else .55, dark=1.6 - .5 * i, place=-.3 + .2 * i, sec=1.8), a)
    for p in (2, 6, 9):
        m.add(rubbed(np.full(len(t), float(p)), .13 * ramp(t, .25, .60) * np.exp(-np.maximum(t - .60, 0) / .28), rng, root=np.zeros(len(t))), 0)
    return reverb(m.b, SHORT, -11), dict(at=at)


def message():
    """A quick turn, one step up and back: a finger on the glass that says, here."""
    rng = np.random.default_rng(113); m = Mix(2.2); at = [0, .11, .22]
    for i, (a, p) in enumerate(zip(at, (6, 9, 6))):
        m.add(tapped(p, rng, vel=(.78, .86, 1.0)[i], tau=(.15, .15, .45)[i], dark=.3, place=(.3, 0, -.3)[i], sec=1.8), a)
    return reverb(m.b, SHORT, -11), dict(at=at)


def reminder():
    """The same step twice, unhurried, and the glass sings a little after the second."""
    rng = np.random.default_rng(114); m = Mix(3.2); t = tline(2.8); at = [0, .50]
    for i, a in enumerate(at):
        m.add(tapped(9, rng, vel=.86 + .10 * i, tau=.40 + .25 * i, dark=.5, place=-.2 + .4 * i, sec=2.4), a)
    for p in (2, 9):
        m.add(rubbed(np.full(len(t), float(p)), .11 * ramp(t, .48, .83) * np.exp(-np.maximum(t - .85, 0) / .32), rng, root=np.zeros(len(t))), 0)
    return reverb(m.b, SHORT, -11), dict(at=at)


def alarm():
    """Eight steps up the staircase, two octaves of D, and the ninth is the first again: it climbs until somebody comes, and is never any higher."""
    rng = np.random.default_rng(115); m = Mix(7.2); beat = .3; at = [beat * k for k in (0, 1, 2, 3, 6, 7, 8, 9)]
    for i, (a, p) in enumerate(zip(at, (2, 6, 9, 11, 13, 16, 18, 21))):
        m.add(tapped(p, rng, vel=.90, tau=.70 if i % 4 == 3 else .30, place=-.3 + .2 * (i % 4), sec=2.8), a)
    return reverb(m.b, SHORT, -10), dict(at=at)


def question():
    """One wide step up, to the note just under D, and the staircase stops there and waits."""
    rng = np.random.default_rng(116); m = Mix(2.4); at = [0, .20]
    m.add(tapped(9, rng, vel=.80, tau=.22, dark=.4, place=-.25, sec=1.6), at[0])
    m.add(tapped(13, rng, vel=1.0, tau=.60, place=.25, sec=2.2), at[1])
    return reverb(m.b, SHORT, -11), dict(at=at)


def permission():
    """Two knocks on thick glass, and a step up that stands."""
    rng = np.random.default_rng(117); m = Mix(2.6); at = [0, .11, .34]
    for i, (a, p) in enumerate(zip(at, (2, 2, 6))):
        m.add(tapped(p, rng, vel=(.9, .9, 1.0)[i], tau=(.10, .10, .50)[i], dark=1.8, tink=1.5, place=(-.1, -.1, .1)[i], sec=2.0), a)
    return reverb(m.b, SHORT, -12), dict(at=at)


def screenshot():
    """Two small touches of glass, open and shut."""
    rng = np.random.default_rng(118); m = Mix(.8); at = [0, .10]
    m.add(tapped(9, rng, vel=.8, tau=.018, tink=2.6, place=-.15, sec=.5), at[0])
    m.add(tapped(2, rng, vel=.9, tau=.020, tink=2.6, dark=.6, place=.15, sec=.5), at[1])
    return reverb(m.b, SHORT, -20), dict(at=at)


def volume():
    """One step that stays where it is: only the loudness moves."""
    rng = np.random.default_rng(119); m = Mix(.8)
    m.add(tapped(9, rng, vel=.9, tau=.075, dark=.5, sec=.6), 0)
    return reverb(m.b, SHORT, -18), dict(at=[0])
