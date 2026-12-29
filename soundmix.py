#!/usr/bin/env python3
"""The Sea Upstairs. Sixty seconds at 48 kHz, no music or narration.

Three isolated stereo takes, point-source Foley, geometric first arrivals and
binaural diffuse tails. Render once with --stems for a sample-aligned split.
"""
import argparse
import os
from pathlib import Path
import re
import subprocess as sp
import time

for setting in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[setting] = "1"

import numpy as np
from scipy import signal, ndimage
from scipy.interpolate import CubicHermiteSpline, PchipInterpolator
from scipy.io import wavfile

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "out"
SR = 48000
LENGTH = 60
N = SR * LENGTH
F = np.float32
PI = np.pi
TAU = PI * 2
WATER, TOUCH, ABOVE, ROOM = range(4)
STEMS = ("01-water", "02-material", "03-above", "04-architecture")


def samples(sec):
    return int(round(sec * SR))


def axis(size):
    return np.arange(size, dtype=np.float64) / SR


def db(level):
    return float(10.0 ** (level / 20.0))


def level(val):
    return 20.0 * np.log10(np.maximum(1e-12, val))


def rms(x):
    return float(np.sqrt(np.mean(x * x, dtype=np.float64)))


def at(x, target, average=False):
    ref = rms(x) if average else float(np.max(np.abs(x)))
    return x * F(db(target) / max(ref, 1e-10))


def smooth(a, b, x):
    v = np.clip((x-a)/(b-a), 0.0, 1.0)
    return v*v*(3.0-2.0*v)


def envelope(t, keys):
    k = np.asarray(keys)
    return PchipInterpolator(k[:, 0], k[:, 1])(
        np.clip(t, k[0, 0], k[-1, 0])).astype(F)


def shape(x, keys):
    w = envelope(axis(len(x)), keys)
    return x * (w if x.ndim == 1 else w[:, None])


def taper(x, attack=.006, release=.024):
    y = x.copy()
    for view, duration in ((y, attack), (y[::-1], release)):
        k = min(len(y), max(1, samples(duration)))
        ramp = np.sin(np.linspace(0, PI*.5, k, dtype=F))**2
        view[:k] *= ramp if x.ndim == 1 else ramp[:, None]
    return y


def put(buf, t, y, amount=1.0):
    i = samples(t)
    start, stop = max(0, -i), min(len(y), len(buf)-i)
    if start < stop:
        buf[i+start:i+stop] += y[start:stop] * F(amount)


def filt(x, lo=0, hi=0, poles=2):
    if lo and hi:
        hz, typ = (lo, hi), "bandpass"
    elif lo:
        hz, typ = lo, "highpass"
    elif hi:
        hz, typ = hi, "lowpass"
    else:
        return x
    sos = signal.butter(poles, hz, typ, fs=SR, output="sos")
    return signal.sosfilt(sos, x, axis=0).astype(F)


def rand(seed):
    return np.random.default_rng(seed)


def breeze(rng, length, low, high, poles=2):
    y = filt(rng.standard_normal(length, dtype=F), low, high, poles)
    return y / F(max(1e-9, rms(y)))


def wander(rng, size, rate):
    count = max(4, int(np.ceil(size*rate/SR))+1)
    t = np.linspace(0., 1., count)
    u = rng.normal(0., .82, count)
    return PchipInterpolator(t, u)(np.linspace(0., 1., size)).astype(F)


def read_take(name):
    path = ROOT / "sound" / (name + ".flac")
    data = sp.check_output([
        "ffmpeg", "-nostdin", "-v", "error", "-threads", "1", "-i", str(path),
        "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"])
    return np.frombuffer(data, dtype="<f4").reshape(-1, 2)


def respeed(x, speed):
    if speed == 1.:
        return x.copy()
    count = int(len(x) / speed)
    source = np.arange(len(x), dtype=np.float64)
    pos = np.arange(count, dtype=np.float64) * speed
    if speed > 1.12:
        x = filt(x, hi=20400/speed, poles=4)
    if x.ndim == 1:
        return np.interp(pos, source, x).astype(F)
    return np.stack([np.interp(pos, source, v) for v in x.T], axis=1).astype(F)


def mono(x):
    return x if x.ndim == 1 else .5 * (x[:, 0] + x[:, 1])


def read_knots(source, name):
    """Use the actual metre and second values from the shot's spline."""
    block = re.search(r"const\s+Knot\s+" + name +
                      r"\[\]\s*=\s*\{(.*?)\};", source, re.S)
    if block is None:
        raise ValueError("Missing shot path: " + name)
    body = re.sub(r"//[^\n]*", "", block[1])
    values = re.findall(r"[-+]?(?:\d+\.?\d*|\.\d+)", body)
    path = np.asarray(values, dtype=np.float64).reshape(-1, 4)
    tk, v = path[:, 0], path[:, 1:]
    m = np.diff(v, axis=0)/np.diff(tk)[:, None]
    h = np.zeros_like(v)
    a, b = m[:-1], m[1:]
    np.divide(2*a*b, a+b, where=a*b > 0., out=h[1:-1])
    spline = CubicHermiteSpline(tk, v, h)
    return lambda t: spline(np.clip(t, tk[0], tk[-1]))


def unit(v):
    return v / np.maximum(1.e-9, np.linalg.norm(v, axis=-1, keepdims=True))


def dot(a, b):
    return np.sum(a*b, axis=-1)


class Listener:
    """The ears follow the lens, including the horizon roll in the final shot."""
    def __init__(self):
        walk = (ROOT / "src/walk.h").read_text()
        boat = (ROOT / "src/boat.h").read_text()
        high = re.search(r"highTide\s*=\s*([\d.]+)", walk)[1]
        self.vessel = read_knots(boat.replace("highTide", high), "voyage")
        self.impacts = []
        for args in re.findall(r"^\s*drip\(([^)]*)\);", boat, re.M):
            nums = [float(s.strip().rstrip("f")) for s in args.split(",")]
            self.impacts.append(nums)

        first = read_knots(walk, "approach")
        look = read_knots(walk, "gaze")
        lens = read_knots(walk, "lenspath")
        second = read_knots(walk, "path")
        up = read_knots(walk, "aim")
        final = read_knots(walk, "seaWalk")
        skyline = read_knots(walk, "seaAim")
        turn = read_knots(walk, "seaLens")
        t = np.arange(-120, 120*LENGTH+121, dtype=np.float64)/120.
        self.t0 = t[0]
        sway = t*1.58+.25*np.sin(t*1.51)
        step = np.stack((.014*np.sin(sway*3.01), .011*np.sin(sway*6.02-.37),
                         .009*np.cos(sway*6.02+.576)), axis=-1)
        step *= smooth(4.8, 7., t)[:, None]
        p = np.where(t[:, None] < 24.6, first(t)+step, second(t))
        target = np.where(t[:, None] < 24.6, look(t)+step*.84, up(t))
        drift = np.stack((.022*np.sin(t*2.361), .016*np.sin(t*2.761+.941),
                          .011*np.cos(t*2.31)), axis=-1)
        p = np.where(t[:, None] < 45., p, final(t) + drift)
        target = np.where(t[:, None] < 45., target, skyline(t))
        fw = unit(target-p)
        rt = unit(np.cross((0., 1., 0.), fw))
        horizon = unit([1., 0., 0.] - fw*fw[:, 0:1])
        pull = smooth(31.1, 35.27, t)*(t<45.)
        rt = unit(rt + pull[:, None]*(horizon-rt))
        roll = np.where(t < 24.6, lens(t)[:, 2],
                        1.53*np.sin(t)-6.4*smooth(33, 39, t)+9.6*smooth(40, 45, t))
        roll = np.deg2rad(np.where(t<45., roll, turn(t)[:, 2]))[:, None]
        rt = rt*np.cos(roll)+np.cross(fw, rt)*np.sin(roll)
        self.table = np.stack((p, rt, np.cross(fw, rt), fw), axis=1)

    def frame(self, t):
        u = np.clip((t-self.t0)*120, 0, len(self.table)-1.001)
        i = np.asarray(u, dtype=int)
        f = (u-i)[..., None, None]
        return np.moveaxis(self.table[i] + f*(self.table[i+1]-self.table[i]), -2, 0)

    def ship(self, t):
        p = self.vessel(t)
        p[..., 0] += .033*np.sin(1.15*t) + .015*np.sin(2.72*t)
        p[..., 1] += .045*np.cos(PI*smooth(53.066, 58.04, t))
        return p

    def observe(self, where, t):
        if isinstance(where, Orbit):
            return where.at(t)
        p, right, top, front = self.frame(t)
        xyz = where(t) if callable(where) else np.asarray(where)
        ray = xyz-p
        axis = unit(ray)
        return (dot(axis, right), dot(axis, top), np.maximum(0, -dot(axis, front)),
                np.linalg.norm(ray, axis=-1))


class Orbit:
    """Authored path through the listener's space for offscreen sound."""
    def __init__(self, *keys):
        if np.isscalar(keys[0]):
            keys = ((0., *keys), (61., *keys))
        self.keys = np.array(keys, dtype=float)
        self.interp = PchipInterpolator(self.keys[:, 0], self.keys[:, 1:], axis=0)

    def at(self, t):
        v = self.interp(np.clip(t, self.keys[0, 0], self.keys[-1, 0]))
        p, h = v[..., 0], v[..., 1]
        rear = v[..., 2] if v.shape[-1] > 2 else np.zeros_like(p)
        return p, h, rear, np.zeros_like(p)


def binaural(x, listener, t0, where):
    """Sphere-head arrival times and ear-dependent shadow and elevation cues."""
    n = len(x)
    block = 400
    knots = np.arange(0, n+block, block, dtype=np.float64)
    pan, height, back, distance = listener.observe(where, t0+knots/SR)
    pan = np.clip(pan, -.999, .999)
    itd = .086 / 343. * (np.arcsin(pan) + pan)
    q = np.arange(n, dtype=np.float64)
    # Propagation changes very slightly as the pass-by approaches and recedes.
    travel = np.clip((distance-distance[0])/343., -.014, .014)
    delay = np.interp(q, knots, travel) * SR
    delay = np.clip(delay, -.42*(n-1-q), .42*q)
    half = .5*SR*np.interp(q, knots, itd)
    side = np.interp(q, knots, pan).astype(F)
    elev = np.interp(q, knots, height).astype(F)
    rear = np.interp(q, knots, back).astype(F)
    low = filt(x, hi=705, poles=1)
    wide = filt(x, hi=2750, poles=1)
    mid, high = wide-low, x-wide
    shell = filt(x, 2360, 4480, 1)
    crest = filt(x, 6450, 9080, 2)
    out = np.empty((n, 2), F)
    for channel, earside in enumerate((-1., 1.)):
        p = side*earside
        shadow = np.minimum(p, 0.)
        y = (low*(.972 + .062*p) + mid*(.981 + .217*p + .146*shadow-.085*rear)
             + high*(.98 + .311*p + .361*shadow-.211*rear)
             + shell*(.081 + .156*elev) - crest*(.112 + .202*elev))
        # The far ear receives the same front later, not a decorrelated copy.
        pos = q - delay + earside*half
        out[:, channel] = np.interp(pos, q, y, left=0., right=0.)
    return out


def first_arrivals(listener, t, where, room, salt):
    """Sparse wall / soffit / pillar images, before the diffuse field."""
    rng = rand(salt)
    eye, right, top, _ = listener.frame(t)
    o = np.asarray(where(t) if callable(where) else where)
    direct = np.linalg.norm(o-eye)
    images = []
    if room == "lockers":
        faces = [(0, -2.34, .67), (0, 2.36, .72), (1, 3.39, .69),
                 (2, 13.4, .56), (2, -5.9, .42)]
        if o[1] > .24:
            faces.append((1, .01, .55))
    else:
        faces = [(0, -8.06, .71), (0, 8.06, .64), (1, 10.85, .68),
                 (2, 13.71, .46), (0, 16.21, .63), (0, -16.3, .62)]
        for px in (-4.03, 4.03):
            for z in (21.25, 30.03, 38.81):
                pillar = np.array((px, .83+rng.random()*1.2, z))
                reach = np.linalg.norm(o-pillar)+np.linalg.norm(pillar-eye)
                images.append((pillar, reach, .34))
    for dim, value, gain in faces:
        image = o.copy().astype(float)
        image[dim] = 2*value-o[dim]
        images.append((image, np.linalg.norm(image-eye), gain))
    ir = np.zeros((samples(.196), 2), F)
    for pos, path, gain in images:
        if path-direct < .32 or path-direct > 60:
            continue
        ray = unit(pos-eye)
        p = np.clip(dot(ray, right), -.999, .999)
        h = dot(ray, top)
        itd = .086/343.*(np.arcsin(p)+p)
        size = gain*min(.84, (direct+.63)/(path+.62))
        size *= (.88 + .16*rng.random())
        for ch, sign in enumerate((-1., 1.)):
            delay = (path-direct)/343. - sign*itd*.5
            # Short roughness scatter, wider on the far side of the head.
            j = samples(delay)
            amp = size * (1+.249*p*sign+.03*h)
            tau = .63 + 1.44*max(0., -p*sign)+.018*path
            lobe = np.exp(-np.arange(24)/tau)
            ir[j:j+24, ch] += amp*lobe/lobe.sum()
            loc = j + rng.integers(17, 325, 12)
            ir[loc, ch] += amp*rng.standard_normal(12)*.051
    return ir


def diffuse(room):
    """Stochastic late ray clusters. Frequency-dependent T60 in seconds."""
    onset, decay, gain, seed = {
        "lockers": (.022, (2.7, 2.41, 2.03, 1.7, 1.41, 1.03),
                    (.68, .93, 1.02, .97, .78, .49), 618103),
        "vault": (.061, (6.83, 6.27, 5.49, 4.78, 3.75, 2.66),
                  (.68, 1.08, 1.01, .92, .69, .43), 76017),
        "below": (.033, (4.12, 3.81, 3.15, 2.78, 2.15, 1.34),
                  (.77, 1.03, .96, .76, .41, .15), 813430),
    }[room]
    rng = rand(seed)
    n = samples(decay[0]+.21)
    t = axis(n)
    prob = np.minimum(.922, .012 + (t/(onset*7))**1.68)
    starts = np.flatnonzero((rng.random(n)<prob) & (t>onset) & (t<t[-1]-.09))
    p = rng.uniform(-.998, .998, len(starts))
    itd = .5*SR*.086/343*(np.arcsin(p)+p)
    weights = rng.normal(0, 1, len(starts)) / np.sqrt(prob[starts])
    early = smooth(onset, onset*2.71, t)
    cuts = (38, 128, 377, 1130, 2980, 7160, 15950)
    ir = np.zeros((n, 2), F)
    for ch, sign in enumerate((-1., 1.)):
        rays = np.zeros(n, F)
        np.add.at(rays, starts-np.rint(sign*itd).astype(int),
                  weights*(1+.216*sign*p))
        for j, (lo, hi) in enumerate(zip(cuts, cuts[1:])):
            part = filt(rays, lo, hi)
            part *= early*np.exp(-6.908*(t-onset)/decay[j])
            energy = np.sqrt(np.sum(part*part))
            ir[:, ch] += part * F(gain[j]*np.sqrt(2*(hi-lo)/SR)/energy)
    return ir


class Stage:
    def __init__(self):
        self.head = Listener()
        self.assets = {name: read_take(name) for name in ("pool", "sea", "whale")}
        self.prints = [np.zeros((N, 2), F) for _ in STEMS]
        self.sends = {k: np.zeros(N, F) for k in ("lockers", "vault", "below")}
        self.salt = 814673

    def take(self, name, start, end, speed=1., channel="stereo",
             freq=(0, 0), ramps=(.008, .024)):
        a = self.assets[name][samples(start):samples(end)]
        if channel == "mid":
            a = mono(a)
        if isinstance(channel, int):
            a = a[:, channel]
        if speed < 0:
            a = a[::-1]
        y = respeed(a, abs(speed))
        y = filt(y, *freq)
        return taper(y, *ramps)

    def play(self, bus, t, clip, target, where=None, *,
             room=None, wet=-8, avg=False, bounce=0., echo_time=None):
        """Put a source on the timeline. Use peak dB for one-shots, RMS for beds."""
        self.salt += 1789
        y = at(clip, target, avg).astype(F)
        if where is None:
            stereo = y if y.ndim == 2 else y[:, None]
        else:
            stereo = binaural(mono(y), self.head, t, where)
        put(self.prints[bus], t, stereo)
        if room:
            x = mono(y)
            put(self.sends[room], t, x, db(wet))
            if bounce and where is not None and not isinstance(where, Orbit):
                time = t + min(.35, len(x)*.221/SR) if echo_time is None else echo_time
                ir = first_arrivals(self.head, time, where, room, self.salt)
                for ch in range(2):
                    put(self.prints[ROOM][:, ch], t,
                        signal.oaconvolve(x, ir[:, ch]), bounce)

    def rooms(self):
        for space, x in self.sends.items():
            begin = np.flatnonzero(np.abs(x)>1e-10)
            if not len(begin):
                continue
            l, r = int(begin[0]), int(begin[-1]+1)
            impulse = diffuse(space)
            for ch in range(2):
                y = signal.oaconvolve(x[l:r], impulse[:, ch])
                put(self.prints[ROOM][:, ch], l/SR, y)


def gurgle(duration, seed, density=38, scale=1.0, fizzle=.24):
    """Small oscillating bubbles. Radius determines both pitch and ring-down."""
    rng = rand(seed)
    n = samples(duration)
    y = np.zeros(n, F)
    for _ in range(int(duration*density)):
        start = rng.uniform(0, duration)
        radius_mm = np.clip(np.exp(rng.normal(.3, .58))*scale, .32, 8.8)
        pitch = 3258./radius_mm
        tau = (.0037+.00161*radius_mm)*rng.uniform(.53, 1.68)
        t = axis(samples(6.5*tau))
        bend = rng.uniform(.017, .124)
        phase = TAU*pitch*(t + .5*bend*t*t/tau)
        pulse = np.sin(phase) + .23*np.sin(2*phase+.61)
        pulse *= (1.-np.exp(-t*3216.))*np.exp(-t/tau)
        pulse += fizzle*rng.normal(0, 1, len(t))*np.exp(-t/(.32*tau))
        strength = rng.uniform(.124, .857)*np.sqrt(radius_mm)
        put(y, start, pulse, strength)
    return taper(filt(y, 220, 13440), .002, .018)


def ripple(duration, seed, size=1., fizz=1.):
    """An irregular rolling lip of water. Different scales progress at different speeds."""
    rng = rand(seed)
    n = samples(duration)
    t = axis(n)
    f = 1./size
    lift = rng.uniform(.31, .47)
    arrival = smooth(.0, lift, t/duration)
    fall = smooth(.993, lift+.17, t/duration)
    a = (arrival*fall).astype(F)
    suction = breeze(rng, n, 92*f, 317*f)*a
    surge = breeze(rng, n, 263*f, 993*f) * (.61 + .23*wander(rng, n, 7))
    froth = breeze(rng, n, 983*f, min(18100., 6132*f))
    froth *= np.maximum(0., .39+.265*wander(rng, n, 19))*fizz
    surface = gurgle(duration, seed+44, 83*fizz, size*1.42)
    surface = at(surface, -6.4, True)
    y = .77*suction + a*(surge + (.89*surface + .46*froth)*a)
    return taper(y, .014, .037)


def strip_of_paper(duration, seed, soaked=1.):
    """Damped fibre cracks in short trains on a flexing wet sheet."""
    rng = rand(seed)
    n = samples(duration)
    y = np.zeros(n, F)
    for j in range(int(43*duration)+6):
        t0 = rng.random()*duration
        tau = rng.uniform(.00096, .0047)
        t = axis(samples(tau*6.))
        amp = rng.uniform(.093, .6)**2
        click = rng.normal(0., 1., len(t))*np.exp(-t/tau)
        put(y, t0, click, amp)
        if rng.random() < .53:
            put(y, t0+rng.uniform(.0017, .013), click, -amp*.47)
    y = at(filt(y, 1234, 9800-2420*soaked), -6., True)
    rubbing = breeze(rng, n, 660, 4890-1540*soaked)
    rubbing *= np.maximum(0., .32+.39*wander(rng, n, 20.))
    y += rubbing
    y += .37*breeze(rng, n, 400, 1240) * np.maximum(.0, .39+.36*wander(rng, n, 16.))
    y *= np.maximum(.01, .51+.45*wander(rng, n, 8.6))
    return taper(y, min(.077, duration*.24), min(.151, duration*.32))


def wet_edge(duration, seed, sheen=.74):
    """Fine air shear along a wet fold. Flecks break off the receding edge."""
    rng = rand(seed)
    n = samples(duration)
    soak = breeze(rng, n, 484, 1473)
    film = breeze(rng, n, 1290, 3990)
    edge = breeze(rng, n, 3650, 8630)
    bed = np.maximum(.0, .79+.228*wander(rng, n, 14.6))
    fizz = np.maximum(.0, .32+.176*wander(rng, n, 64.))
    y = bed*(.51*soak+.54*film)+sheen*edge*fizz
    y *= np.maximum(.06, .69+.176*wander(rng, n, 5.7))
    return taper(y, .19*duration, .49*duration)


def splat(force, seed):
    """Falling column, transient cavity, the little secondary ring from its jet."""
    rng = rand(seed)
    n = samples(.241)
    t = axis(n)
    p = np.exp(-t/.0049)*smooth(0., .00065, t)
    thud = breeze(rng, n, 138, 799)*p
    thud += .5*breeze(rng, n, 1863, 8700)*p
    y = thud.astype(F)
    for k, start in enumerate((.0052, .0162, .027, .068, .083, .114, .148)):
        delay = start+rng.uniform(-.002, .003)
        f0 = (792. if k==1 else rng.uniform(1184., 3610.))/np.sqrt(force)
        decay = rng.uniform(.00186, .00394)*(1.61 if k==1 else 1.)
        cycle = TAU*f0*(t+.012*t*t/decay)
        amp = [.943, 1.13, .494, .524, .646, .343, .143][k]
        tap = (np.sin(cycle)+.37*rng.standard_normal(n))*smooth(0., .00061, t)*np.exp(-t/decay)
        put(y, delay, tap, amp)
    return taper(y, .00023, .016)


def iron(seed, kind="sheet"):
    """An inharmonic impact on the clock, metalwork or an overstressed arch."""
    rng = rand(seed)
    resonances, attack, decay = {
        "sheet": ((117, 167, 274, 339, 529, 764, 903, 1239, 1924, 3117), .0061, .127),
        "latch": ((283, 609, 986, 1486, 2553, 3114, 4681, 5983), .0021, .057),
        "clock": ((615, 1032, 2143, 2936, 3699, 5278), .0017, .018),
        "tube": ((367, 689, 1132, 1891, 2632, 3817, 5764), .0028, .19),
        "pier": ((38, 51, 73, 121, 126, 162, 200, 313, 526, 948), .019, .19),
    }[kind]
    t = axis(samples(decay*6.8))
    impulse = rng.normal(0, 1, len(t))*np.exp(-t/attack)
    y = 1.02*filt(impulse, min(resonances)*.61, max(resonances)*1.24)
    if kind not in ('clock', 'pier'):
        smear = rng.standard_normal(len(t)).astype(F)
        y += .26*filt(smear, 214, 1421)*np.exp(-t/(attack*3.4))
        for dt, weight in ((.0043, -.47), (.0132, .36), (.0296, .15)):
            put(y, dt*rng.uniform(.62, 1.24), y.copy(), weight)
    for i, hz in enumerate(resonances):
        f = hz*rng.uniform(.975, 1.025)
        life = decay*rng.uniform(.392, 1.13)/(1+.092*i)
        a = rng.uniform(.068, .37)/(1+.076*i)
        phase = TAU*f*(t+.00032*np.exp(-t/.021))+rng.uniform(0, TAU)
        if kind in ('clock', 'pier'):
            y += (a*np.sin(phase)*np.exp(-t/life)).astype(F)
        else:
            for off in rng.normal(0., .051, 4):
                beating = np.sin(phase + TAU*t*f*off)
                y += (.31*a*beating*np.exp(-t/(.52*life))).astype(F)
    return taper(y, attack*.267, .012)


def flex(seed, duration=.6):
    """Sparse friction exciting a hinge, not a pitched sweep."""
    rng = rand(seed)
    n = samples(duration)
    y = np.zeros(n, F)
    source = iron(seed, "sheet")
    t = 0.
    while t<duration:
        t += rng.uniform(.0023, .017)
        strength = rng.uniform(.021, .176)
        put(y, t, source, strength)
    y += breeze(rng, n, 263, 923)*.079
    y += breeze(rng, n, 1430, 6753)*.017
    y *= np.maximum(0., .52+.56*wander(rng, n, 9))
    return taper(y, duration*.39, duration*.32)


def duct(seed, duration, base):
    """Turbulent grille flow, low motor wobble and the changing speed of a fan."""
    rng = rand(seed)
    n = samples(duration)
    wobble = wander(rng, n, .57)
    turns = np.cumsum(base*(1+.011*wobble+.002*wander(rng, n, 6)), dtype='d')*TAU/SR
    fan = (.68*breeze(rng, n, 44, 136)
           +.51*breeze(rng, n, 128, 282)
           +.26*breeze(rng, n, 335, 742)
           +.058*breeze(rng, n, 893, 2571))
    fan *= .83+.058*np.sin(turns*4.0)+.17*wander(rng, n, 1.93)
    fan += (.269*np.sin(turns)+.34*np.sin(turns*2+.8)
            +.128*np.sin(turns*3)+.05*np.sin(turns*7))*(.75+.36*wobble)
    return taper(fan, .29, .42)


def ballast(seed, duration):
    rng = rand(seed)
    n = samples(duration)
    f = np.cumsum(100.+.18*wander(rng, n, 3.), dtype='d')*TAU/SR
    tone = np.zeros(n, F)
    for harmonic, amount in ((1, .74), (2, .47), (3, .28), (6, .12), (10, .063)):
        tone += amount*np.sin(f*harmonic+rng.uniform(0, TAU))
    rough = breeze(rng, n, 984, 3891)*(.11+.11*np.sin(f*2))
    rough += breeze(rng, n, 260, 950)*.22
    y = (tone+rough)*(.7+.16*wander(rng, n, 4.1))
    y *= .96-.29*smooth(.62, 1.41, wander(rng, n, 10.61))
    return taper(y, .16, .23)


def air(seed, duration, profile):
    """Broad pressure field. Only the very slow partials are shared by the ears."""
    rng = rand(seed)
    n = samples(duration)
    common = breeze(rng, n, 31, 92)
    large = 1. + .23*wander(rng, n, .79)
    stereo = []
    for i in range(2):
        low = common*.94+breeze(rng, n, 33, 93)*.34
        mid = breeze(rng, n, 87, 265)
        body = breeze(rng, n, 219, 743)
        fine = breeze(rng, n, 580, 2482)
        y = low*profile[0]*(large+.17*wander(rng, n, 1.1))
        y += mid*profile[1]*(large+.23*wander(rng, n, 1.61))
        y += body*profile[2]*(1.+.21*wander(rng, n, 2.4))
        y += fine*profile[3]*(.83+.28*wander(rng, n, 1.06))
        stereo.append(y)
    return taper(np.stack(stereo, axis=1), .32, .55)


# --------------------------------------------------------------------------
# Cue sheets. All times are seconds on the finished 30 fps timeline.
# --------------------------------------------------------------------------

def crowns(s):
    # Source onset / cut boundaries / strongest channel / rate / peak.
    # The original coordinates, strength and time come from boat.h.
    details = [
        (9.792, 9.715, 9.944, "mid", .827, -16.41),
        (4.924, 4.797, 5.026, 0, .759, -16.17),
        (24.018, 23.956, 24.18, 1, 1.114, -23.71),
        (10.892, 10.84, 11.068, 0, 1.095, -19.7),
        (7.300, 7.224, 7.41, 1, .923, -20.5),
        (3.072, 3.031, 3.32, 1, 1.078, -22.6),
        (2.378, 2.32, 2.482, 0, .715, -23.2),
        (19.782, 19.726, 19.916, 0, .811, -16.14),
    ]
    if len(s.head.impacts) != len(details):
        raise ValueError("The droplet shot changed. Check the timing list in crowns().")
    for (x, z, t, strength, seed), cue in zip(s.head.impacts, details):
        peak, start, end, ch, speed, target = cue
        room = "lockers" if t < 16 else "vault"
        point = (x, .017, z)
        d = float(s.head.observe(point, np.float64(t))[-1])
        wet = -4.07 + min(5.9, 1.26*d)
        # The trapped bubble sounds only after the rim has begun to collapse.
        clip = s.take("pool", start, end, speed, ch, (209, 11800), (.013, .028))
        if t < .6:
            clip = filt(clip, 212, 6380, poles=1)
        if t > 25.:
            clip = filt(clip, 162, 5210, poles=2)
        tc = t + d/343
        s.play(WATER, tc+.016-(peak-start)/speed, clip, target,
               point, room=room, wet=wet, bounce=.93)
        y = splat(strength, int(seed))
        s.play(WATER, tc, y, target-5.7, point, room=room, wet=wet-1., bounce=.81)
        if t<2. or t>25.:
            film = wet_edge(.213, int(seed)+478, .763)
            s.play(WATER, tc+.012, film, target-10.21, point,
                   room=room, wet=wet, bounce=.46)
        if strength > 1.3 or t > 25.:
            r = gurgle(.27, int(seed)+713, 42, 1.05, .19)
            r = shape(r, [(0, .28), (.073, .92), (.121, .23), (.27, .01)])
            s.play(WATER, tc+.015, r, target-15.4, point, room=room, wet=wet-.7)
    # An undertone from the same air pocket is reflected by the open drain.
    undertone = s.take("pool", 15.202, 15.395, .751, "mid", (124, 818), (.024, .084))
    s.play(WATER, .424, undertone, -26.4, (-.15, .012, .146),
           room="lockers", wet=-1.5, bounce=.85)


def paper(s):
    where = s.head.ship
    # The same folded material is very close twice, with a different angle.
    for j, (t, duration, target, wetness) in enumerate((
        (.141, .31, -33.7, .93), (1.061, .224, -36.4, 1.),
        (2.186, .526, -28.05, .91), (2.942, .324, -35.3, .97),
        (3.605, .478, -28.2, .79), (5.038, .298, -34.8, .88),
        (24.86, .342, -34.1, 1.), (26.441, .712, -29.2, .93),
        (27.663, .267, -26.7, .83), (28.77, .561, -31.2, .99),
        (30.163, .386, -32.7, .95),
    )):
        space = "lockers" if t < 9. else "vault"
        y = filt(strip_of_paper(duration, 199077+j, wetness), hi=5100)
        s.play(TOUCH, t, y, target, where, room=space, wet=-9.1, bounce=.57)

    # Short separate ripples wetting the crease, with a subdued surface wake.
    for j, (t, dur, size, peak) in enumerate((
        (.212, .331, .72, -31.8), (.826, .54, .871, -27.7),
        (1.954, .774, 1.342, -27.6), (3.08, .484, 1.06, -29.3),
        (3.782, .862, .932, -29.6), (5.366, .7, 1.01, -34.7),
        (24.416, .846, 1.27, -28.4), (25.38, .416, 1.41, -27.9),
        (26.538, .916, 1.19, -26.8), (27.724, .439, .84, -29.6),
        (28.633, .562, 1.12, -31.2),
    )):
        y = ripple(dur, 96635+j, size, .43)
        s.play(WATER, t, y, peak, where,
               room="lockers" if t<9. else "vault", wet=-8.6, bounce=.45)

    for t, l, r, rate, channel, peak in (
        (2.43, 13.026, 13.811, .883, "mid", -22.4),
        (3.619, 18.785, 19.341, .922, "mid", -26.9),
        (25.722, 21.118, 21.87, .82, "mid", -23.8),
        (27.338, 4.207, 4.723, 1.17, "mid", -22.4),
    ):
        piece = s.take("pool", l, r, rate, channel, (177, 7160), (.092, .055))
        s.play(WATER, t, piece, peak, where, room="lockers" if t<9. else "vault",
               wet=-8.1, bounce=.69)


    # Surface tension pulls water up the fibre while the air moves past.
    for i, (t, span, volume) in enumerate((
        (.663, .71, -36.71), (2.029, .903, -33.6), (3.72, .871, -35.4),
        (25.522, .912, -32.63), (27.429, .714, -33.02),
    )):
        space = "lockers" if t<10. else "vault"
        s.play(TOUCH, t, wet_edge(span, 288115+i, .75), volume, where,
               room=space, wet=-7.9)


def lockers(s):
    # Use the low room noise of the pool itself. Tame isolated foreground taps
    # before using this part as distant, nearly motionless water.
    wet = s.take("pool", .14, 18.42, .933, "stereo", (66, 915))
    floor = rms(wet)*1.91
    wet = np.tanh(wet/floor)
    wet = shape(wet, [(0., .23), (.464, .86), (2.87, .96), (6.587, .58),
                      (11.39, .77), (14.77, .424), (16.38, .079), (19.59, 0.)])
    s.play(WATER, 0., wet, -39.8, avg=True)
    s.play(ROOM, -.73, air(875, 17.4, (.66, .95, .49, .118)), -40.9,
           room="lockers", wet=-7., avg=True)
    draft = duct(3041, 19.1, 51.4)
    draft = shape(draft, [(0, .29), (4.01, .46), (7.91, .794), (9.25, 1.1),
                          (11.131, .71), (13.875, .46), (16.238, .37),
                          (17.21, .097), (19.1, 0.)])
    s.play(ROOM, -1.1, draft, -37.3, (2.61, 2.485, 4.12),
           room="lockers", wet=-3.6, avg=True)
    # A darker duct behind the opposite bank of lockers.
    s.play(ROOM, 4.71, duct(15933, 10.84, 43.71), -40.1, (-2.43, 1.79, 9.13),
           room="lockers", wet=-4.4, avg=True)

    for z, approach, length, peak, seed in (
        (1.654, -.476, 9.52, -40.37, 18903), (9.34, 8.3, 8.742, -39.5, 39087),
    ):
        y = shape(ballast(seed, length),
                  [(0., .08), (.37*length, .871), (.513*length, 1.),
                   (.671*length, .72), (length, .04)])
        s.play(ROOM, approach, y, peak, (0., 2.961, z), room="lockers", wet=-5.8,
               avg=True)

    # The clock first passes on the left. Another is high above the exit.
    for clock, position, tick, levels in (
        (0, (-2.651, 2.163, 4.11), 5.855, (-37., -33.5, -29.7, -31.2, -36.1)),
        (1, (0., 3.162, 13.315), 11.316, (-37.2, -34.9, -32.7, -30.1, -28.3, -31.7)),
    ):
        for i, amount in enumerate(levels):
            t = tick+i
            y = iron(4583+clock*7+i, "clock")
            y = respeed(y, (.932 if i%2 else 1.119)*(1-.061*clock))
            s.play(TOUCH, t, y, amount, position, room="lockers", wet=-4.21, bounce=.98)
            s.play(TOUCH, t+.023-.005*(i%2), iron(47633+i, "clock"),
                   amount-8.7, position, room="lockers", wet=-4.2)

    # Fluctuating air makes one open door settle against its catch.
    hinge = (-2.15, 1.22, 5.726)
    s.play(TOUCH, 7.166, flex(78355, .702), -25.2, hinge,
           room="lockers", wet=-4., bounce=.81)
    s.play(TOUCH, 7.702, respeed(iron(5693), .717), -21.4, hinge,
           room="lockers", wet=-3.7, bounce=.89)
    s.play(TOUCH, 7.714, iron(833594, "latch"), -28.1, hinge,
           room="lockers", wet=-5.27, bounce=.63)
    s.play(TOUCH, 7.817, respeed(iron(69454), 1.173), -29.6, hinge,
           room="lockers", wet=-4.2, bounce=.71)
    s.play(TOUCH, 11.681, flex(78373, .424), -31.61, (2.151, 1.33, 9.62),
           room="lockers", wet=-4.8, bounce=.71)

    # Water displacement is intermittent. No repeating footfall loop.
    for j, (t, length, side, peak, depth) in enumerate((
        (5.13, 1.26, -.71, -24.6, 2.21), (6.051, .634, .58, -25.1, 1.82),
        (8.826, .942, -.79, -25.8, 1.572), (10.71, 1.103, .43, -25.3, 2.12),
        (12.974, .836, -.43, -23.6, 2.65), (14.833, 1.475, .58, -21.3, 2.33),
        (16.5, 1.07, -.673, -24.5, 2.04),
    )):
        p = s.head.frame(t+.37*length)[0].copy()
        p[0] += .41*side
        p[1] = .02
        y = ripple(length, 284566+j, depth, .69)
        s.play(WATER, t, y, peak, p,
               room="lockers" if t<16 else "vault", wet=-5.82, bounce=.75)
    for t, l, r, rate, peak, side in (
        (5.359, .833, 1.786, .723, -21.81, -.613),
        (9.213, 19.297, 19.849, .641, -23.7, .823),
        (13.366, 19.88, 20.442, .574, -22.03, -.341),
        (15.149, 20.473, 21.079, .643, -20.5, .497),
    ):
        p = Orbit((t, side, -.672), (t+.776, side*.81, -.771))
        raw = s.take("pool", l, r, rate, "mid", (113, 6427), (.04, .072))
        s.play(WATER, t, raw, peak, p, room="lockers", wet=-5.6)


def gallery(s):
    # The first sound of the impossible room comes through the arch before
    # the camera is able to judge its extent. Reflections bloom in advance.
    airfield = air(515771, 24.812, (1.13, 1., .46, .124))
    airfield = shape(airfield, [
        (0., .0), (2.64, .26), (4.11, .92), (5.363, 1.09), (8.14, .61),
        (9.7, .58), (12.14, .98), (13.48, .72), (16.544, .59),
        (18.473, .17), (19.611, .23), (22.531, .71), (24.812, .0)])
    s.play(ROOM, 11.43, airfield, -35.7, avg=True, room="vault", wet=-4.)
    reflection = s.take("sea", 5.935, 16.89, .697, freq=(73, 1610), ramps=(.86, .94))
    reflection = shape(reflection, [
        (0, .15), (2.36, .49), (4.14, .84), (6.797, .817),
        (8.27, .43), (10.128, .79), (11.487, 1.16),
        (13.56, .49), (15.738, .0)])
    s.play(WATER, 13.314, reflection, -34.7, room="vault", wet=-4.96, avg=True)
    draw = s.take("sea", 1.52, 2.918, -.526, "mid", (138, 913), (.49, .42))
    s.play(ROOM, 14.279, draw, -28.9, (1.23, 2.46, 22.661),
           room="vault", wet=-.77, bounce=.65)

    # A small load travels down the handrail. The far echo carries across
    # the pool much longer than the near sound of the chrome.
    rail = (-1.09, .54, 18.38)
    s.play(TOUCH, 17.218, flex(61642, .475), -26.6, rail,
           room="vault", wet=-2.7, bounce=.76)
    s.play(TOUCH, 17.624, respeed(iron(6516, "tube"), .574), -24.3, rail,
           room="vault", wet=-1.14, bounce=.85)
    s.play(WATER, 17.439, ripple(1.216, 90084, 1.96, .85),
           -20.1, (-.82, .03, 18.578), room="vault", wet=-3.21, bounce=.689)
    s.play(WATER, 18.218, s.take("pool", 1.796, 2.219, .617, "mid",
                               (114, 4803), (.056, .053)),
           -23.88, (-1.06, .02, 19.207), room="vault", wet=-3.43, bounce=.71)

    # Distant calls carry from the bright opening, like gulls at first.
    for t, l, r, speed, target, pan, end in (
        (18.143, .206, 2.574, 1.479, -24.42, .74, .28),
        (21.447, 3.072, 5.321, 1.281, -23.346, -.334, -.763),
    ):
        raw = s.take("whale", l, r, speed, "mid", (256, 3290), (.18, .24))
        where = Orbit((t, pan, .39), (t+len(raw)/SR, end, .58))
        s.play(ABOVE, t, raw, target, where, room="vault", wet=.79)

    # A tether and a small wet knock as we turn past the red ring.
    belt = (-3.99, 1.34, 21.184)
    s.play(TOUCH, 20.113, flex(38852, .863), -32.3, belt,
           room="vault", wet=-1.76, bounce=.57)
    s.play(TOUCH, 20.834, filt(iron(1380), 70, 732), -27.7, belt,
           room="vault", wet=-.42, bounce=.81)
    for j, (t, peak, span, x) in enumerate((
        (19.661, -25.4, 1.15, .51), (21.341, -23.78, 1.53, -.74),
        (23.402, -23.7, 1.29, .41), (24.436, -20.3, .92, -.831),
        (26.773, -22.84, 1.02, .62), (28.235, -27.3, 1.1, .39),
    )):
        y = ripple(span, 893635+j, 1.41+.231*(j%3), .91)
        where = Orbit((t, x*.78, -.65), (t+span, x, -.24))
        s.play(WATER, t, y, peak, where, room="vault", wet=-3.2)
    # Foreground water runs across the frame through the surface match cut.
    y = s.take("pool", 18.616, 19.341, .614, "mid", (110, 5240), (.061, .103))
    s.play(WATER, 24.176, y, -18.5,
           Orbit((24.1, -.49, -.441), (24.886, .39, -.24), (25.6, .69, -.13)),
           room="vault", wet=-4.21)
    s.play(WATER, 26.75, s.take("pool", 2.446, 2.823, 1.271, "mid", (200, 7103)),
           -27.6, (.089, .012, 29.621), room="vault", wet=-5.02, bounce=.65)


def integrated(x):
    """ITU-R BS.1770 K weighting, stereo sum, absolute and relative gates."""
    k1 = ([1.53512485958697, -2.69169618940638, 1.19839281085285],
          [1., -1.69065929318241, .73248077421585])
    k2 = ([1., -2., 1.], [1., -1.99004745483398, .99007225036621])
    hop = samples(.1)
    energy = np.zeros(len(x)//hop, dtype=np.float64)
    for y in x.T:
        z = signal.lfilter(*k2, signal.lfilter(*k1, y))
        z = z[:len(energy)*hop].reshape(-1, hop)
        energy += np.mean(z*z, axis=-1)
    blocks = np.convolve(energy, np.ones(4)/4, "valid")
    signal_blocks = blocks[blocks>10.**((-70.+.691)/10.)]
    gate = .1*signal_blocks.mean()
    active = signal_blocks[signal_blocks > gate]
    return -.691 + 10.*np.log10(active.mean())


def peak_trace(y):
    """Four-times polyphase estimate for a common inter-sample limiter."""
    out = np.zeros(len(y), F)
    hop = samples(2.)
    for a in range(0, len(y), hop):
        b = min(len(y), a+hop)
        left, right = max(0, a-64), min(len(y), b+64)
        part = signal.resample_poly(y[left:right], 4, 1, axis=0, window=("kaiser", 9.))
        part = part[(a-left)*4:(b-left)*4]
        out[a:b] = np.max(np.abs(part.reshape(b-a, -1)), axis=1)
    return out


def master(prints):
    timeline = axis(N)
    # The held breath at the cut radically shortens the old room. Very low
    # pressure remains in the opening frames of the ocean on the far side.
    automation = envelope(timeline, [
        (0., .0), (.127, .88), (.41, 1.), (6.1, .981), (9.02, 1.013),
        (14.491, .977), (16.437, 1.041), (22., 1.), (24.666, 1.02),
        (28.41, 1.), (29.33, .732), (30.67, .94), (32.4, 1.),
        (36.39, .97), (39.11, 1.01), (41.65, .994), (43.057, .87),
        (44.17, .43), (44.588, .073), (44.829, .021), (45.028, .044),
        (45.536, .872), (46.19, 1.), (52.553, 1.03), (55.128, .917),
        (57.091, .795), (58.21, 1.), (58.672, .76), (59.626, .078), (59.992, 0.)])
    master = np.zeros((N, 2), F)
    for stem in prints:
        for ch in range(2):
            stem[:, ch] = filt(stem[:, ch], 24, 19700, 2)
        side = .5*(stem[:, 0]-stem[:, 1])
        bottom = filt(side, hi=96., poles=1)*.78
        stem[:, 0] -= bottom
        stem[:, 1] += bottom
        stem *= automation[:, None]
        master += stem
    raw = integrated(master)
    desired = -16.84
    nominal = db(desired-raw)
    tr = peak_trace(master)
    # 6 ms lookahead, 15 ms hold. Slow dual release only on isolated peaks.
    past, future = samples(.015), samples(.006)
    big = ndimage.maximum_filter1d(tr, past+future+1,
                                  origin=(past-future)//2, mode="nearest")
    ceiling = db(-2.49)
    for _ in range(3):
        depth = 1.-np.minimum(1., ceiling/np.maximum(1e-9, nominal*big))
        det = ndimage.uniform_filter1d(depth, samples(.003))
        pole = np.exp(-1./samples(.054))
        rel = signal.lfilter([1.-pole], [1., -pole], det)
        det = np.maximum(det, rel)
        att = 1.-ndimage.uniform_filter1d(det, samples(.0032))
        common = (nominal*att).astype(F)
        prog = master*common[:, None]
        read = integrated(prog)
        if abs(read-desired)<.043:
            break
        nominal *= db(desired-read)
    for x in prints:
        x *= common[:, None]
    mixed = sum(prints)
    print(f"Dry {raw:.2f} LUFS. Release {integrated(mixed):.2f} LUFS, "
          f"peak estimate {level((tr*common).max()):.2f} dBTP. "
          f"Limiter {level(att.min()):.2f} dB worst, {(att<.94).mean()*100:.2f}% above 0.54 dB.")
    return mixed


def export(prints, stems, report=False):
    OUT.mkdir(exist_ok=True)
    mix = master(prints)
    if not np.isfinite(mix).all() or abs(mix).max() >= 1.:
        raise RuntimeError("Check the peak guard.")
    wavfile.write(OUT/"mix.wav", SR, mix)
    if report:
        print("second     water   objects  overhead    room    sum  peak   mono")
        for i in range(LENGTH):
            span = slice(i*SR, (i+1)*SR)
            y = mix[span]
            values = [level(rms(x[span])) for x in prints]
            values += [level(rms(y)), level(np.max(abs(y))), level(rms(mono(y)))]
            print(f"  {i:02d}     "+ " ".join(f"{x:6.1f}" for x in values))
    if stems:
        folder = OUT/"stems"
        folder.mkdir(exist_ok=True)
        for name, stem in zip(STEMS, prints):
            if np.max(np.abs(stem)) >= .99999:
                raise RuntimeError("Hot channel on "+name)
            sp.run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error",
                    "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-",
                    "-c:a", "flac", "-sample_fmt", "s32", "-bits_per_raw_sample", "24",
                    "-compression_level", "7", "-threads", "1",
                    str(folder/(name+".flac"))], check=True, input=stem.astype("<f4").tobytes())


def satellite_drops(s, arc):
    """Reconstruct boat.h's 208 trajectories and sound their two interfaces."""
    state = 239253

    def draw():
        nonlocal state
        state ^= (state << 13) & 0xffffffff
        state ^= state >> 17
        state ^= (state << 5) & 0xffffffff
        return (state >> 8)/16777216.

    rng = rand(672923)
    # Invert the height coordinate to find contact with the two seas.
    timeline = np.linspace(28.7, 36.81, 8193)
    altitude = arc(timeline)[:, 1]
    layers = (np.zeros((samples(4.8), 2), F), np.zeros((samples(4.8), 2), F))
    for i in range(208):
        lag = 0. if i==0 else (.031*i+.072*draw() if i<11 else 3.021*draw())
        size = .0463 if i==0 else (.006+.015*draw() if i<11 else .003+.013*draw()**2)
        width = 0. if not i else (.167*draw() if i<11 else .17+3.12*draw()**2)
        theta, initial = TAU*draw(), TAU*draw()
        kick = smooth(.08, .31, width)
        vert = .094*(2*draw()-1)*kick
        if not i:
            continue
        for layer in range(2):
            t0 = np.interp((11.54 if layer else .0)-vert-size, altitude, timeline)
            p = arc(t0)
            phase = initial+5.36*t0
            p += np.array([np.cos(theta)*width+.041*np.sin(phase*.64)*kick,
                           vert, np.sin(theta)*width+.048*np.cos(.593*phase)*kick])
            t = t0+lag
            pan, _, _, dist = s.head.observe(p, t)
            origin = 35.63 if layer else 28.96
            k = t-origin+dist/343
            # The air cavity is much smaller than its parent globule.
            hz = 3258./(size*1000*rng.uniform(.061, .197))
            hz = np.clip(hz, 581., 9530.)
            decay = rng.uniform(.0017, .0063)
            u = axis(samples(8.*decay))
            phase = TAU*hz*(u+.047*u*u/decay)
            pulse = np.sin(phase)+.39*rng.normal(size=len(u))
            pulse *= smooth(0., .00049, u)*np.exp(-u/decay)
            if not layer:
                pulse = pulse[::-1]
                k -= len(pulse)/SR
            power = (size/.013)**1.45 * rng.uniform(.34, 1.)/(.46+dist)
            for ch, sign in enumerate((-1., 1.)):
                dt = -.00026*sign*pan
                put(layers[layer][:, ch], k+dt, pulse, power*(1+.41*sign*pan))
    s.play(WATER, 28.96, layers[0], -26.6, room="vault", wet=-2.)
    s.play(ABOVE, 35.63, filt(layers[1], hi=4160), -41.3, room="below", wet=.42)


def inverted(s):
    ship_file = (ROOT/"src/boat.h").read_text()
    arc = read_knots(ship_file, "ascending")
    satellite_drops(s, arc)
    # The lowest meniscus swells and then tears at the two animated rings.
    for i, (end, start, stop, speed, side, target) in enumerate((
        (29.413, 22.34, 22.572, -.76, 0, -18.5),
        (29.865, 13.122, 13.523, -.81, "mid", -14.2),
        (30.517, 14.82, 15.06, -.693, 1, -21.2),
        (31.244, 19.741, 19.969, -.831, 0, -20.9),
        (31.986, 9.741, 9.889, -.681, 1, -23.8),
        (32.459, 21.344, 21.778, -1.024, "mid", -26.6),
    )):
        piece = s.take("pool", start, stop, speed, side, (186., 9630), (.024, .007))
        if i < 2:
            where = arc
        else:
            delta = (i-1)*.563
            bias = (1 if i%2 else -1)*(.23+.114*i)
            where = lambda t: arc(t-delta)+np.array([bias, .073, .31])
        s.play(WATER, end-len(piece)/SR+.043, piece, target, where, room="vault",
               wet=-1.44, bounce=.93)
    y = shape(splat(1.71, 8431)[::-1], [(0., .04), (.13, .81), (.241, .51)])
    s.play(WATER, 29.632, y, -19.8, arc, room="vault", wet=-.73, bounce=.81)
    s.play(WATER, 29.447, ripple(.544, 1278, 1.33, .56)[::-1], -22.61,
           arc, room="vault", wet=-4.)
    s.play(WATER, 29.865, splat(.76, 7613), -29.87,
           (.34, .017, 31.84), room="vault", wet=-1.07)
    # A moving column of wet sound follows the eye. Its air content changes
    # with height, leaving the ceramic below clearly audible at the start.
    frayed = s.take("pool", 18.812, 21.178, -.589, "mid", (345, 7740), (.36, .61))
    frayed = shape(frayed, [(0, .11), (1.17, .82), (2.57, 1.06), (4.02, .03)])
    s.play(ABOVE, 29.634, frayed, -23.9, arc, room="vault", wet=.16, bounce=.64)
    draw = s.take("sea", 13.06, 14.725, -.318, "mid", (161, 1584), (.53, .71))
    draw = shape(draw, [(0., .04), (1.39, .46), (3.19, .81), (4.341, .92), (5.32, .07)])
    s.play(ABOVE, 29.178, draw, -35.1, arc, room="vault", wet=-2.23, avg=True)
    for j, (t, side, peak) in enumerate((
        (30.015, -.39, -31.2), (30.931, .63, -30.7), (32.006, -.72, -30.1),
        (33.04, .383, -30.4), (33.561, -.221, -32.7), (34.373, -.586, -34.8),
    )):
        dur = 1.28+(.25 if j%2 else .04)
        b = gurgle(dur, 66393+j, 53+23*j, 1.79-.15*j)
        b = taper(b[::-1], .367, .287)
        loc = Orbit((t, side, -.37), (t+dur, .53*side, .681))
        s.play(ABOVE, t, b, peak, loc, room="below", wet=-2.13)

    splash = s.take("pool", 1.178, 2.041, .457, "mid", (186, 4250), (.096, .184))
    s.play(ABOVE, 35.954, splash, -29.3, (-2.53, 11.52, 39.133),
           room="vault", wet=-1.91, bounce=.91)


def leviathan(t):
    """Centreline of the moving body in migration.h."""
    f = t-39.13
    return np.stack((3.07*f+.35*np.sin(.69*f),
                     14.556+.303*np.sin(.76*f+.23)+.064*f,
                     38.324+.403*f), axis=-1)


def crossing(s):
    # A large slow displacement, with the lower pressure arriving first.
    front = s.take("sea", .065, 2.23, .516, "stereo", (71, 2137), (.39, .38))
    s.play(ABOVE, 31.103, front, -33.5, room="below", wet=-1.7, avg=True)
    distant = s.take("whale", 3.06, 5.314, .627, "mid", (91, 1988), (.28, .41))
    s.play(ABOVE, 31.849, distant, -25.49, leviathan, room="vault", wet=.78)
    wake = s.take("sea", 2.511, 5.997, .329, "stereo", (37, 754), (.39, .83))
    wake = shape(wake, [(0, .065), (1.96, .64), (3.54, .92), (5.51, 1.09),
                        (6.327, 1.31), (7.368, .81), (8.68, .376), (10.59, .0)])
    s.play(ABOVE, 33.35, wake, -28.6, avg=True, room="below", wet=-5.21)
    body = air(864519, 13.61, (1.68, .63, .293, .057))
    body = shape(body, [(0., .09), (2.25, .286), (4.034, .48), (6.06, .72),
                        (6.92, .68), (8.29, 1.23), (8.96, .87),
                        (10.37, .64), (11.535, .619), (13.61, 0.)])
    s.play(ABOVE, 30.81, body, -30.1, avg=True, room="below", wet=-6.4)

    # One unbroken natural call. A single playback rate leaves all changes
    # in contour to the animal. The approach changes the binaural path only.
    voice = s.take("whale", 5.114, 13.56, .793, "mid", (57, 3860), (.16, .26))
    voice = shape(voice, [(0., .03), (1.037, .459), (1.881, .51), (2.74, .349),
                          (3.266, .412), (4.248, .879), (4.936, 1.208),
                          (5.682, 1.187), (6.59, 1.083), (7.946, 1.07),
                          (9.611, .756), (10.66, 0.)])
    s.play(ABOVE, 34.283, voice, -13.91, leviathan,
           room="vault", wet=-5.61, bounce=.39)

    # Air at the leading and trailing edges. The middle of the pass is still.
    for j, (t, length, side, destination, strength) in enumerate((
        (34.37, 1.576, -.61, -.24, -35.13), (42.706, .836, .349, .657, -47.66),
    )):
        fizz = gurgle(length, 441137+j, 49, .82, .61)
        fizz = filt(taper(fizz, .414, .49), 1550, 6320)
        bearing = Orbit((t, side, .23), (t+length, destination, .64))
        s.play(ABOVE, t, fizz, strength, bearing, room="below", wet=-2.3)

    # A distant strain passes through three bays of the building.
    for j, (t, p, amount) in enumerate((
        (35.716, (-4.03, 6.83, 30.03), -27.81),
        (38.785, (-4.03, 5.17, 38.81), -21.9),
        (40.931, (4.03, 6.47, 38.81), -23.04),
    )):
        if j == 1:
            plate = filt(respeed(flex(9186+j, .663), .41), 61, 217, 3)
            s.play(TOUCH, t-.612, plate, amount-13.8, p, room="vault", wet=-3.17, bounce=.43)
        s.play(TOUCH, t, filt(iron(282501+j, "pier"), hi=271), amount-4.75, p,
               room="vault", wet=-1.11, bounce=.88)


def horizon(s):
    # Leave the arch behind. The two seas occupy different planes. Preserve
    # a stable left/right base while the small objects turn in elevation.
    sea = s.take("sea", 18.014, 31.847, .906, "stereo", (54, 13450), (.33, .82))
    sea = shape(sea, [(0., .37), (1.393, 1.16), (3.89, .79), (5.877, .98),
                      (7.01, .84), (8.835, .61), (9.361, .57), (10.37, .46),
                      (11.544, .33), (12.781, .18), (13.19, .31), (15.3, .41)])
    centre = mono(sea)
    width = envelope(axis(len(sea)), [(0., .77), (3.41, 1.06), (8.1, .89),
                                       (10.791, .736), (13.149, 1.052), (15.3, .88)])
    sea = centre[:, None] + width[:, None]*(sea-centre[:, None])
    s.play(WATER, 44.881, sea, -32.86, avg=True)
    wind = air(38946, 15.283, (.53, .82, .45, .095))
    wind = shape(wind, [(0., .21), (1.38, .81), (4.789, .546), (6.13, 1.06),
                        (8.33, .593), (9.147, .64), (11.708, 1.07), (12.91, .29),
                        (13.77, .254), (15.28, .18)])
    s.play(ROOM, 44.847, wind, -35.68, avg=True)
    overhead = s.take("sea", 28.349, 31.825, -.497, "mid", (218, 4000), (.76, .91))
    path = Orbit((45., .331, .867), (47.71, -.194, .77), (52., -.357, .436))
    s.play(ABOVE, 44.911, overhead, -37.51, path, room="below", wet=-5.4, avg=True)

    # Tarnished ladder on the right, a failing lamp behind the left shoulder.
    steps = (2.12, .81, 88.634)
    s.play(TOUCH, 50.551, filt(respeed(iron(4853, "tube"), .62), hi=2870),
           -28.71, steps, room="vault", wet=-4.1)
    y = s.take("pool", 16.298, 16.693, 1.267, 1, (319, 9585))
    s.play(WATER, 51.328, y, -25.8, steps, room="vault", wet=-2.71)
    lamp = (-2.878, 2.923, 82.977)
    light = shape(ballast(8109, 4.19),
                  [(0., .21), (.33, .78), (.738, .68), (.784, .03), (.83, .63),
                   (1.79, .473), (1.842, .03), (1.893, .671), (2.13, .06),
                   (2.254, .33), (3.76, .096), (4.18, .0)])
    s.play(ROOM, 46.632, light, -39.07, lamp, room="vault", wet=-6.71, avg=True)
    for j, t in enumerate((47.416, 48.477, 48.762)):
        s.play(TOUCH, t, filt(iron(11134+j, "clock"), hi=3952), -33.5-j, lamp,
               room="vault", wet=-4.68)
    # The clock above the last arch answers the one above the portal, heard
    # briefly as we pass underneath rather than through the whole seascape.
    for j in range(2):
        y = respeed(iron(5519+j, "clock"), .81+.14*j)
        s.play(TOUCH, 47.316+j, y, -34.9+1.21*j,
               (0., 5.354, 82.76), room="vault", wet=-7.81)

    # Slow open-water laps and the small bow wake have different directions.
    for j, (t, length, target, x) in enumerate((
        (45.416, 1.611, -27.84, .426), (46.779, 2.37, -22.04, -.562),
        (48.699, 2.46, -21.49, .755), (50.452, 2.391, -22.54, -.665),
        (52.12, 1.711, -22.74, -.117), (53.165, .96, -19.65, .261),
        (55.393, 1.944, -25.41, .54), (56.671, 1.406, -29.7, -.42),
    )):
        d = Orbit((t, x*.46, -.533), (t+.61*length, x, -.076),
                  (t+length, .91*x, .126))
        y = ripple(length, 984536+j, 2.47+.167*(j%3), .644)
        s.play(WATER, t, y, target, d)
    for t, a, b, rate, ch, target, pan in (
        (47.662, 19.22, 20.035, .51, 0, -26.21, -.639),
        (49.159, 7.024, 7.604, .563, "mid", -23.9, .523),
        (51.894, 1.368, 1.909, .707, 1, -23.1, -.321),
    ):
        y = s.take("pool", a, b, rate, ch, (164, 7330), (.066, .093))
        s.play(WATER, t, y, target, Orbit(pan, -.16))

    # A gentle twist of the ear as the horizon turns. The sea bed does not
    # follow the boat. The last two droplets still fall into the lower water.
    boat = s.head.ship
    for i, (t, duration, peak) in enumerate((
        (50.622, .537, -32.57), (52.338, .335, -30.2),
        (53.061, .576, -25.51), (53.539, .873, -26.2),
        (54.646, .531, -29.3), (55.784, .724, -26.1),
        (56.71, .49, -29.3), (57.527, .359, -31.1),
    )):
        y = strip_of_paper(duration, 789493+i, .984-.07*i)
        s.play(TOUCH, t, filt(y, hi=4560), peak-2.24, boat, room="below", wet=-12.7)

    # First adhesion gives way. Only a tiny remnant falls back.
    leave = s.take("pool", 4.272, 4.937, -.717, "mid", (115, 5830), (.14, .033))
    s.play(WATER, 52.684, leave, -23.61, boat, room="below", wet=-10.4)
    s.play(WATER, 53.128, splat(1.26, 33989), -23.1, boat,
           room="below", wet=-7.7)
    s.play(WATER, 53.561, s.take("pool", 2.421, 2.706, .799, 0, (239, 7632)),
           -23.81, Orbit(-.16, -.67), room="below", wet=-9.3)
    s.play(WATER, 54.231, s.take("pool", 8.366, 8.586, 1.193, 1, (295, 8410)),
           -27.05, Orbit(.243, -.58), room="below", wet=-10.6)

    for j, (t, span, target) in enumerate((
        (52.719, .421, -33.7), (53.112, .773, -29.9),
        (54.445, .52, -33.4), (56.014, .818, -34.1), (57.786, .704, -30.2),
    )):
        s.play(TOUCH, t, wet_edge(span, 391051+j), target, boat,
               room="below", wet=-8.2)

    # The ring is tied to the underside of the farther ladder. A muted
    # ferrule and one wet line return from the same world-space fastening
    # when the horizon has inverted. They stay behind the nearer paper.
    mooring = (1.155, 5.756, 99.145)
    ferrule = respeed(iron(516262, "tube"), .821)
    s.play(TOUCH, 55.962, filt(ferrule, lo=391, hi=3286), -35.34,
           mooring, room="below", wet=-11.21)
    hemp = wet_edge(.618, 371461)
    s.play(TOUCH, 56.148, filt(hemp, lo=201, hi=4316), -36.82,
           mooring, room="below", wet=-9.41)
    s.play(WATER, 58.641, ripple(.691, 63859, 1.689, .538), -34.62,
           mooring, room="below", wet=-13.5)

    # The overhead sea becomes the water at our feet.
    rising = s.take("sea", 9.177, 11.63, -.593, "mid", (142, 5194), (.841, .547))
    arc = Orbit((53.919, -.281, .738), (55.431, -.063, .526),
                (56.426, .396, .274), (57.796, .178, -.334))
    s.play(ABOVE, 53.91, rising, -34.01, arc, avg=True)
    rip = s.take("pool", 21.764, 22.407, -.728, "mid", (261, 6100), (.164, .021))
    s.play(WATER, 57.211, rip, -24.3, boat, room="below", wet=-8.4)
    s.play(WATER, 57.551, ripple(.478, 56899, 1.44, .617)[::-1], -23.65, boat)
    whole = s.take("pool", 15.183, 15.418, 1.141, "mid", (439, 8939), (.028, .056))
    s.play(WATER, 57.975, whole, -23.51, boat, room="below", wet=-1.13)
    s.play(WATER, 58.04, splat(.86, 98634), -25.82, boat, room="below", wet=-5.17)
    s.play(WATER, 58.168, ripple(1.25, 35716, 1.89, .412), -30.7,
           Orbit((58.1, .044, -.29), (59.4, .26, -.087)))


    # Run-off above becomes run-off below. The distant drain is heard only
    # in reflection, through its small opening in the slab.
    for start, src, ch, rate, peak, side in (
        (53.437, 23.924, 1, 1.13, -27.5, .209),
        (53.676, 16.382, 1, 1.31, -28.8, -.123),
        (58.217, 25.496, 1, 1.077, -23.6, .129),
        (58.506, 9.792, 0, 1.193, -27.9, -.264),
    ):
        y = s.take("pool", src-.046, src+.116, rate, ch, (886, 9780), (.009, .041))
        s.play(WATER, start-.046/rate, y, peak, Orbit(side, -.44),
               room="below", wet=-4.28)
    under = s.take("pool", 19.402, 19.978, .61, "mid", (166, 1100), (.078, .198))
    s.play(ROOM, 58.104, under, -32.61, Orbit(-.193, -.67),
           room="below", wet=-.22)
    for j, dt in enumerate((.087, .163, .331)):
        y = filt(whole, 175, 1790-275*j)
        s.play(ROOM, 57.975+dt, y, -31.1-3.41*j, Orbit((.242 if j==1 else -.27), -.57))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stems", action="store_true", help="Print four aligned 24-bit FLAC stems")
    parser.add_argument("--report", action="store_true", help="Display per-second peak and RMS")
    args = parser.parse_args()
    s = Stage()
    for part in (crowns, paper, lockers, gallery, inverted, crossing, horizon):
        started = time.process_time()
        part(s)
        if args.report:
            print(part.__name__, f"{time.process_time()-started:.2f}s CPU", flush=True)
    s.rooms()
    export(s.prints, args.stems, args.report)


if __name__ == "__main__":
    main()
