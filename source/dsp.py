"""Small signal kit for the Impossible OS sound sets. numpy only, no samples. All audio is float64 at 48 kHz."""
import numpy as np

SR = 48000
TAU = 2 * np.pi
midi = lambda m: 440.0 * 2 ** ((np.asarray(m, float) - 69) / 12)
db = lambda x: 10 ** (np.asarray(x, float) / 20)
n_of = lambda s: int(round(s * SR))
tline = lambda s: np.arange(n_of(s)) / SR


def smooth(x):
    x = np.clip(x, 0, 1)
    return x * x * x * (x * (6 * x - 15) + 10)


def ramp(t, a, b):
    return smooth((t - a) / max(b - a, 1e-9))


def curve(t, pts):
    """Smooth curve through (time, value) points."""
    out = np.full_like(t, pts[0][1], dtype=float)
    for (t0, v0), (t1, v1) in zip(pts, pts[1:]):
        out += (v1 - v0) * ramp(t, t0, t1)
    return out


def strike_env(t, attack, tau):
    return smooth(t / attack) * np.exp(-np.maximum(t - attack, 0) / tau)


def drift(rng, n, rate, depth):
    """Slow random wander, about unit variance times depth."""
    k = max(4, int(n / SR * rate) + 4)
    pts = rng.standard_normal(k)
    x = np.linspace(0, k - 3.001, n) + 1
    i = x.astype(int); f = x - i
    p0, p1, p2, p3 = pts[i - 1], pts[i], pts[i + 1], pts[np.minimum(i + 2, k - 1)]
    return depth * (p1 + .5 * f * (p2 - p0 + f * (2 * p0 - 5 * p1 + 4 * p2 - p3 + f * (3 * (p1 - p2) + p3 - p0))))


def pan(sig, x):
    """Equal power pan, x from -1 (left) to 1 (right)."""
    a = (np.clip(x, -1, 1) + 1) * np.pi / 4
    return np.stack([sig * np.cos(a), sig * np.sin(a)])


class Mix:
    def __init__(self, seconds):
        self.b = np.zeros((2, n_of(seconds)))

    def add(self, st, at=0.0, gain=1.0):
        i = n_of(at)
        m = min(st.shape[1], self.b.shape[1] - i)
        if m > 0:
            piece = gain * st[:, :m]
            k = min(n_of(.35), m // 4)                                  # nothing is ever cut off: every piece closes softly
            piece[:, -k:] *= np.cos(np.linspace(0, np.pi / 2, k)) ** 2
            self.b[:, i:i + m] += piece
        return self


# ---------------------------------------------------------------- filters (exact IIR response, run in the FFT domain)
def _nfft(n):
    return 1 << int(np.ceil(np.log2(n)))


def filt(x, *hs, tail=1.0):
    n = x.shape[-1]; N = _nfft(n + n_of(tail))
    w = np.exp(-1j * TAU * np.fft.rfftfreq(N))
    H = 1
    for b, a in hs:
        H = H * np.polyval(b[::-1], w) / np.polyval(a[::-1], w)
    return np.fft.irfft(np.fft.rfft(x, N) * H, N)[..., :n]


def _rbj(kind, f, q=.7071, g=0.0):
    w = TAU * f / SR; c = np.cos(w); al = np.sin(w) / (2 * q); A = 10 ** (g / 40)
    if kind == 'lp': b = [(1 - c) / 2, 1 - c, (1 - c) / 2]; a = [1 + al, -2 * c, 1 - al]
    if kind == 'hp': b = [(1 + c) / 2, -(1 + c), (1 + c) / 2]; a = [1 + al, -2 * c, 1 - al]
    if kind == 'bp': b = [al, 0, -al]; a = [1 + al, -2 * c, 1 - al]
    if kind == 'pk': b = [1 + al * A, -2 * c, 1 - al * A]; a = [1 + al / A, -2 * c, 1 - al / A]
    s = 2 * np.sqrt(A) * al
    if kind == 'hs':
        b = [A * ((A + 1) + (A - 1) * c + s), -2 * A * ((A - 1) + (A + 1) * c), A * ((A + 1) + (A - 1) * c - s)]
        a = [(A + 1) - (A - 1) * c + s, 2 * ((A - 1) - (A + 1) * c), (A + 1) - (A - 1) * c - s]
    if kind == 'ls':
        b = [A * ((A + 1) - (A - 1) * c + s), 2 * A * ((A - 1) - (A + 1) * c), A * ((A + 1) - (A - 1) * c - s)]
        a = [(A + 1) + (A - 1) * c + s, -2 * ((A - 1) + (A + 1) * c), (A + 1) + (A - 1) * c - s]
    return np.array(b) / a[0], np.array(a) / a[0]


lp = lambda f, q=.7071: _rbj('lp', f, q)
hp = lambda f, q=.7071: _rbj('hp', f, q)
bp = lambda f, q=1.0: _rbj('bp', f, q)
pk = lambda f, g, q=1.0: _rbj('pk', f, q, g)
hs = lambda f, g: _rbj('hs', f, .7071, g)
ls = lambda f, g: _rbj('ls', f, .7071, g)


# ---------------------------------------------------------------- rooms
def room(rt, seed, pre=.012, build=.02, early=(), bright=0.0, low_mono=300.0):
    """A synthetic room: dense noise with its own decay time in every octave, plus a few early reflections.

    rt maps a frequency to the seconds it takes that octave to fall 60 dB."""
    rng = np.random.default_rng(seed)
    fs = np.array(sorted(rt)); ts = np.array([rt[f] for f in fs], float)
    n = n_of(max(ts) * 1.15 + pre + build); N = _nfft(n)
    t = np.arange(n) / SR
    f = np.fft.rfftfreq(N, 1 / SR); lf = np.log2(np.maximum(f, 1))
    noise = [np.fft.rfft(rng.standard_normal(N)) for _ in range(2)]
    mono = (noise[0] + noise[1]) / np.sqrt(2)
    wide = smooth((lf - np.log2(low_mono) + .5) / 1.6)          # low notes stay in the middle, so mono keeps them
    sig = [mono * np.sqrt(1 - .75 * wide) * 1 + (noise[i] - noise[1 - i]) / np.sqrt(2) * np.sqrt(.75 * wide) for i in (0, 1)]
    out = np.zeros((2, n))
    cent = np.log2(np.array([62, 125, 250, 500, 1000, 2000, 4000, 8000, 16000.]))
    for k, c in enumerate(cent):
        m = np.clip(1 - np.abs(lf - c), 0, 1)
        if k == 0: m[lf < c] = 1
        if k == len(cent) - 1: m[lf > c] = 1
        m = np.sin(m * np.pi / 2)
        T = np.interp(c, np.log2(fs), ts)
        g = db(bright * (c - np.log2(1000)))
        e = np.exp(-6.9078 * t / T) * g
        for i in (0, 1):
            out[i] += np.fft.irfft(sig[i] * m, N)[:n] * e
    out *= smooth(t / build)
    out /= np.sqrt((out ** 2).sum() / 2)
    d = n_of(pre)
    h = np.zeros((2, n + d)); h[:, d:] = out
    for at, g, p in early:
        i = n_of(at); s = pan(np.array([g]), p)[:, 0]
        k = np.hanning(7); k /= k.sum()                          # softened taps, no fizz
        h[:, i:i + 7] += s[:, None] * k
    return h


def reverb(st, h, wet_db, dry=1.0):
    n = st.shape[1] + h.shape[1]; N = _nfft(n)
    m = (st[0] + st[1]) * .5; s = (st[0] - st[1]) * .5
    H = np.fft.rfft(h, N)
    w = np.fft.irfft(np.fft.rfft(m, N) * H + np.stack([1, -1])[:, None] * np.fft.rfft(s, N) * H * .8, N)[:, :n]
    w *= db(wet_db)
    w[:, :st.shape[1]] += dry * st
    return w


# ---------------------------------------------------------------- measures and mastering
def kweight(x):
    b1 = [1.53512485958697, -2.69169618940638, 1.19839281085285]; a1 = [1, -1.69065929318241, .73248077421585]
    b2 = [1, -2, 1]; a2 = [1, -1.99004745483398, .99007225036621]
    return filt(x, (np.array(b1), np.array(a1)), (np.array(b2), np.array(a2)), tail=.5)


def momentary(x):
    """BS.1770 momentary loudness (400 ms window) every 10 ms, in LUFS. Short sounds are padded."""
    x = np.atleast_2d(x)
    p = np.pad(x, ((0, 0), (n_of(.4), n_of(.4))))
    c = np.concatenate([[0], np.cumsum((kweight(p) ** 2).sum(0))])
    w = n_of(.4); i = np.arange(0, len(c) - w, n_of(.01))
    return -.691 + 10 * np.log10((c[i + w] - c[i]) / w + 1e-15)


def true_peak(x):
    x = np.atleast_2d(x); n = x.shape[1]; X = np.fft.rfft(x)
    return 20 * np.log10(np.abs(np.fft.irfft(X, 4 * n) * 4).max() + 1e-12)


def master(st, lufs, floor=-66.0, max_len=None, peak=-3.0, fade=.12, lowcut=32.0):
    """Rumble filter, trim, soft close, then set the loudness."""
    st = filt(st, hp(lowcut, .6))
    e = np.abs(st).max(0); w = n_of(.02)
    env = np.maximum.reduceat(e, np.arange(0, len(e), w))
    keep = np.nonzero(env > env.max() * db(floor))[0][-1] + 1
    n = min(keep * w, st.shape[1])
    if max_len: n = min(n, n_of(max_len))
    st = st[:, :n].copy()
    k = min(n_of(fade if not max_len or n < n_of(max_len) else max(fade, .25 * max_len)), n)
    st[:, -k:] *= np.cos(np.linspace(0, np.pi / 2, k)) ** 2
    a = n_of(.0012); st[:, :a] *= smooth(np.linspace(0, 1, a))
    w = np.hanning(n + 2)[1:-1]                                    # take out any leftover offset, still ending on zero
    st -= (st.mean(1, keepdims=True) / w.mean()) * w
    st *= db(lufs - momentary(st).max())
    over = true_peak(st) - peak
    if over > 0: st *= db(-over)
    return st
