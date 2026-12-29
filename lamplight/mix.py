"""Lamplight V6. 48 kHz stereo environmental sound and contact Foley.

All recorded material is the recovered V4 composite in sound/field.m4a.
Credits and licences are listed in CREDITS.md. The other layers use procedural
synthesis, with direct contacts taken from events.cpp. Run with --stems to
export the four time-aligned, floating-point tracks before bus processing.
"""
import argparse
import csv
from functools import lru_cache
import math
from pathlib import Path
import subprocess

import numpy as np
from scipy import ndimage as ndi, signal
from scipy.io import wavfile

FS = 48000
COUNT = 2442 * 800
DURATION = COUNT / FS
out = Path('out')
clock = np.arange(COUNT) / FS
rng = np.random.default_rng(294934347)
fibre = np.random.default_rng(5032843)
FLOAT = np.float32


def gain(db):
    return 10 ** (db / 20)


def rms(x):
    return np.sqrt(np.mean(np.square(x), dtype=np.float64) + 1e-15)


def decay(t, attack, tail):
    return (1 - np.exp(-t / attack)) * np.exp(-np.maximum(0, t - attack) / tail)


def curve(points, t=clock):
    return np.interp(t, *zip(*points)).astype(FLOAT)


def fade(left, right, t=clock):
    x = np.clip(((t - left) / (right - left)).astype(FLOAT), 0, 1)
    return x * x * (3 - 2 * x)


def bell(centre, width, t=clock):
    return np.exp(-np.square(((t - centre) / width).astype(FLOAT)))


def random_curve(hz, t=clock):
    count = math.ceil(hz * (float(t[-1]) + .04)) + 2
    return np.interp(t, np.arange(count) / hz, rng.normal(size=count)).astype(FLOAT)


@lru_cache(maxsize=64)
def filterbank(lo, hi, order):
    if lo == 0:
        return signal.butter(order, hi, 'lowpass', fs=FS, output='sos')
    if hi == 0:
        return signal.butter(order, lo, 'highpass', fs=FS, output='sos')
    return signal.butter(order, (lo, hi), 'bandpass', fs=FS, output='sos')


def band(x, lo, hi, order=2):
    return signal.sosfilt(filterbank(lo, hi, order), x, axis=0).astype(FLOAT)


def texture(n, lo, hi, order=2):
    x = band(rng.standard_normal(n, dtype=FLOAT), lo, hi, order)
    return x / rms(x)


def burst(lo, hi, attack, tail, duration):
    n = round(duration * FS)
    t = np.arange(n) / FS
    env = decay(t, attack, tail) * fade(duration, .85 * duration, t)
    return texture(n, lo, hi) * env.astype(FLOAT)


def place(track, mono, t, pan, level):
    """Quietly attenuate and delay the far ear above the head-shadow band."""
    pan = min(.985, max(-.985, pan))
    for ch, ear in enumerate((-1, 1)):
        shade = max(0., -pan * ear)
        start = round((t + .00062 * shade) * FS)
        end = min(COUNT, start + len(mono))
        if end <= max(0, start):
            continue
        x = mono[max(0, -start):end-start]
        if shade > .18:
            x = x + .73 * shade * (band(x, 0, 4750, 1) - x)
        track[max(0, start):end, ch] += gain(level) * math.sqrt(1 + .78 * ear * pan) * x


def grains(duration, lo, hi, count, attack, tail):
    """Sparse granular noise with short, variable groups of brittle cracks."""
    n = round(duration * FS)
    v = np.zeros(n, FLOAT)
    pos = rng.integers(0, n - 32, count)
    mass = rng.random(count) ** 2 * rng.choice((-1., 1.), count)
    np.add.at(v, pos, mass)
    np.add.at(v, pos + rng.integers(5, 31, count), mass * rng.uniform(-.57, .56, count))
    # Convolve the impact train with a short, damped grain response.
    # This controls isolated spikes without blurring the order of contacts.
    m = int(fibre.uniform(.00082, .00191) * FS)
    grain = fibre.normal(size=m) * np.exp(-np.arange(m) / (m * .21))
    v = band(np.convolve(v, grain, mode='full')[:n], lo, hi)
    v /= rms(v)
    v /= np.sqrt(1 + (v / 5.84)**2)
    t = np.arange(n) / FS
    return (v * decay(t, attack, tail) * fade(duration, .69 * duration, t)).astype(FLOAT)


def wave(track, t, sound, pan, level):
    """Move a continuous recording across the listener without pan jumps."""
    begin = round(t * FS)
    n = len(sound)
    x = np.arange(n)
    core = band(sound, 0, 1310, 1)
    high = sound - core
    for channel, ear in enumerate((-1, 1)):
        shade = np.maximum(0, -ear * pan)
        # Interaural phase drives low-frequency localisation. Use level
        # differences above the crossover so mono playback stays stable.
        shift = x - FS * .00049 * shade
        value = np.interp(shift, x, core, left=0)
        value += high * (1 - .67 * shade)
        value *= gain(level) * np.sqrt(1 + .85 * ear * pan)
        start, stop = max(0, begin), min(COUNT, begin + n)
        track[start:stop, channel] += value[start-begin:stop-begin]


# Only a mixed location track survived. Reduce competing old accents in their
# local time/frequency neighbourhood, then reuse their material under the new
# contact times. A broadband reduction would also duck the wind between steps.
ACCENTS = {
    .15: .16, 1.42: 1.32, 2.70: 2.92, 4.69: 5.02, 5.31: 5.48,
    8.16: 7.93, 8.84: 8.53, 11.20: 11.52, 11.86: 12.14,
    12.60: 12.93, 13.54: 13.87, 14.24: 14.59, 14.83: 15.29,
    16.47: 16.43, 17.02: 16.93, 17.62: 17.62, 19.91: 19.97,
    20.42: 20.43, 20.86: 20.9, 22.25: 22.38, 22.81: 22.97,
    25.65: 25.32, 27.56: 27.18,
    29.02: 29.18, 29.86: 29.93, 30.64: 31.03, 31.55: 31.73, 32.02: 32.15,
    33.46: 33.53, 34.37: 34.38, 35.14: 35.16, 35.72: 35.73,
    38.14: 37.9, 39.13: 38.73, 40.19: 39.93,
}


def distant_calls(left, right, scale, frequencies, times, settings):
    """Shape the depth of each recorded phrase in the flower field.

    The guide frequencies follow the bird calls in the recovered recording.
    The original stereo phase and every onset are retained. Only these narrow
    moving bands and their partials excite the diffuse returns from the grove.
    """
    # Start / end, low and high contours in Hz, breadth, attenuation, decay.
    calls = [
        (18.73, 19.052, (3590, 3720, 3670, 3440, 3210), (7130, 7430, 7330, 6820, 6480), 283, 5.7, .146),
        (21.952, 22.31, (3580, 3680, 3530, 3290, 2960), (7110, 7360, 6280, 5940, 5540), 286, 2.3, .091),
        (22.537, 22.852, (3820, 3850, 3730, 3570, 3280), (7640, 7710, 6870, 6150, 6660), 341, 8.6, .195),
        (24.12, 24.417, (3750, 3710, 3530, 3430, 3270), (7510, 7470, 7140, 6940, 6530), 304, 3.6, .112),
        (24.667, 24.945, (3700, 3710, 3590, 3510, 3390), (7410, 7420, 7180, 7020, 6810), 304, 9.3, .184),
        (25.598, 25.916, (3960, 3320, 3130, 3040, 2980), (8540, 8270, 6780, 6550, 6330), 446, 3.1, .131),
        (26.226, 26.535, (3840, 3320, 3010, 3050, 3120), (8510, 8490, 6630, 6480, 6410), 449, 4.7, .144),
        (26.674, 26.92, (2630, 2920, 2760, 2190, 2110), (5330, 4800, 4460, 4210, 4250), 337, 2.7, .098),
    ]
    returned = np.zeros((COUNT, 2), FLOAT)
    grove = np.random.default_rng(42810)
    hop = settings['nperseg'] - settings['noverlap']
    for first, last, base, upper, width, loss, tail in calls:
        ia, ib = np.searchsorted(times, [first - .13, last + .14])
        current = times[ia:ib]
        knots = np.linspace(first, last, len(base))
        a = np.interp(current, knots, base)
        b = np.interp(current, knots, upper)
        window = fade(first - .045, first + .018, current) * fade(last + .058, last - .035, current)
        body = bell(a, width, frequencies[:, None])
        overtone = bell(b, 1.93 * width, frequencies[:, None])
        depth = window * np.maximum(loss * body, (loss + 2.68) * overtone)
        distance = gain(-depth)
        reduced = (left[:, ia:ib] + right[:, ia:ib]) * .5 * scale[:, ia:ib] * (1 - distance)
        scale[:, ia:ib] *= distance
        heard = signal.istft(reduced, **settings)[1]
        start = ia * hop
        # Two uncorrelated, low-passed paths give the farther replies a
        # longer tail. No fragments are copied to another phrase.
        for ear in (0, 1):
            ir = grove.standard_normal(round(FS * tail * 4.2))
            t = np.arange(len(ir)) / FS
            ir *= fade(.036, .069 + .008 * ear, t) * np.exp(-t / tail)
            ir = band(ir, 720, 5270 - 114 * loss)
            wash = signal.oaconvolve(heard, ir)
            target = rms(heard) * (.164 + .013 * loss)
            wash *= target / (rms(wash[:len(heard)]) + 1e-9)
            returned[start:start + len(wash), ear] += wash
    return returned


def recording():
    raw = subprocess.check_output(['ffmpeg', '-v', 'error', '-i', 'sound/field.m4a',
                                   '-ac', '2', '-ar', str(FS), '-f', 'f32le', '-'])
    original = np.frombuffer(raw, '<f4').reshape(-1, 2)[:COUNT]
    assert original.shape == (COUNT, 2)
    # One linked stereo mask retains phase relationships at all times.
    settings = dict(fs=FS, nperseg=1536, noverlap=1152)
    f, t, left = signal.stft(original[:, 0], **settings)
    right = signal.stft(original[:, 1], **settings)[2]
    power = abs(left) ** 2 + abs(right) ** 2
    colour = np.array([24, 55, 95, 180, 360, 740, 1450, 2830, 4250, 7000, 11000, 15900])
    def eq(levels):
        return np.interp(f, colour, levels).astype(FLOAT)[:, None]
    rain = eq([-6, -2.3, -.91, -.5, -1.1, -1.42, -1.36, -1.73, -1.56, -1.1, -.77, -1.85])
    calm = eq([-5, -2, -.3, -.3, .3, .67, .3, -1.54, -1.99, -1.03, -.68, -1.4])
    cold = eq([-7, -1.3, -.72, -1.16, -2.47, -2.79, -2.97, -2.4, -2.18, -2.77, -4.2, -6.3])
    meadow = fade(15.32, 16.73, t) * fade(29.67, 27.43, t)
    snow = fade(27.43, 29.67, t)
    mask = rain + (calm - rain) * meadow + (cold - rain) * snow
    # Give distant calls some space. Apply a modest cut to narrow, bright
    # spectral ridges only, leaving the broader rustle of the meadow intact.
    ridge = ndi.gaussian_filter(power, (.78, 1.19))
    floor = ndi.uniform_filter(power, size=(23, 12))
    prominence = 10 * np.log10(np.maximum(1e-10, ridge) / np.maximum(1e-10, floor))
    bird_band = fade(1050, 2420, f) * fade(11500, 6200, f)
    bird_cut = fade(3.1, 9.34, prominence) * bird_band[:, None] * meadow
    mask -= ndi.gaussian_filter(bird_cut, (.84, 1.47)) * 6.6
    # The loudest five calls have a repeatable upper partial near 3.6 kHz.
    # Recede those phrases without suppressing the answering distant birds.
    close_calls = sum(bell(at, width, t) for at, width in
                      [(18.76, .31), (22.17, .29), (22.58, .28),
                       (24.16, .28), (24.78, .29)])
    bird_body = bell(3660, 956, f) + .73 * bell(7150, 1380, f)
    mask -= bird_body[:, None] * (4.96 * close_calls + 1.09 * bell(26.39, .94, t))
    del ridge, floor, prominence, bird_cut

    local = ndi.uniform_filter(power, size=(13, 5))
    base = ndi.uniform_filter1d(local, 63, axis=1)
    contrast = 10 * np.log10(np.maximum(1e-11, local) / np.maximum(1e-11, base))
    transient = ndi.gaussian_filter(fade(.16, 5.14, contrast), (2.04, 2.66))
    move = np.zeros(len(t), FLOAT)
    for new, old in ACCENTS.items():
        separation = min(1, abs(new - old) / .139)
        amount = (.30 + .66 * separation) * (.81 if old < 15.7 else 1.)
        width = np.where(t > old, .143, .079)
        move = np.maximum(move, amount * bell(old, width, t))
    separate = transient * move * (.45 + .55 * fade(50, 147, f)[:, None])
    pickups = (left + right) * .5 * separate
    isolated = signal.istft(pickups, **settings)[1][:COUNT]
    del local, base, contrast, transient, pickups, power

    # The passing pressure front leaves a narrow lull over the lit window.
    # On the ascent a strong gust covers the ears briefly, then blows clear.
    window = bell(12.43, 1.04, t)
    shield = bell(36.054, .213, t) + .47 * bell(32.016, .192, t)
    mask -= (2.7 * window + 6.74 * shield) * fade(710, 3700, f)[:, None]
    mask += curve([(0, -.94), (2.37, -.27), (4.42, -.93), (6.09, -1.22),
                   (7.71, -.25), (9.89, -1.03), (12.47, -1.48), (14.3, -.52),
                   (15.46, -2.24), (16.62, .41), (17.28, 1.21), (18.79, -.93),
                   (20.23, -.47), (22.4, -1.32), (24.48, .92), (26.49, .33),
                   (28.8, -1.34), (30, -1.89), (31.91, -2.19), (34.38, -1.5),
                   (35.78, -2.99), (36.09, -4.14), (36.75, -1.48),
                   (38.35, -1.22), (39.73, -1.83), (40.7, -4.3)], t)
    scale = gain(mask) * (1 - separate)
    returns = distant_calls(left, right, scale, f, t, settings)
    bed = np.stack([signal.istft(c * scale, **settings)[1][:COUNT]
                    for c in (left, right)], axis=1)
    mid = bed.mean(axis=1)
    spread = .99 + .107 * fade(15.63, 16.92) * fade(29.31, 27.98) - .20 * bell(36.08, .31)
    bed = mid[:, None] + spread[:, None] * (bed - mid[:, None])
    return bed + returns, isolated


# Wind fronts arrive first in the sub-bass. Higher shear and local debris
# follow the camera, including the two distinct blasts near 32 and 36 s.
PRESSURE = [(0, -38), (.76, -35), (1.59, -29.6), (2.52, -34), (3.72, -32.7),
            (4.83, -30.7), (5.42, -24.1), (5.95, -25.4), (6.38, -27.8),
            (7.15, -39.8), (7.97, -29.1), (8.66, -33.6), (9.7, -28.8),
            (10.79, -32), (11.68, -39), (12.51, -42.7), (13.43, -35.4),
            (14.61, -29.6), (15.28, -26.7), (15.87, -33), (16.78, -42),
            (18, -41), (19.64, -38), (20.45, -35), (21.72, -31.7),
            (22.72, -33), (23.74, -40), (24.82, -42), (26.64, -35),
            (27.43, -34), (28.6, -27.4), (29.28, -26.6), (30.43, -34.2),
            (31.26, -28.3), (31.86, -23.4), (32.056, -22.6), (32.3, -27.9),
            (33.12, -36.3), (34.64, -31.3), (35.47, -23.6), (35.96, -21.7),
            (36.08, -21), (36.36, -25.4), (36.83, -30), (37.69, -34.1),
            (38.57, -29.7), (39.27, -24.7), (39.96, -25.4), (40.68, -32.6)]


def edge_noise(n, centre, bandwidth):
    # Quadrature noise excites a passband whose centre follows the changing
    # air speed. There is no pitched oscillator left in the output.
    angle = np.cumsum(centre, dtype=np.float64) * (2 * np.pi / FS)
    a = texture(n, 0, bandwidth)
    b = texture(n, 0, bandwidth)
    return (a * np.cos(angle) + b * np.sin(angle)).astype(FLOAT)


def eddy(to, centre, length, direction, level, start, peak, width):
    n = round(length * FS)
    t = np.arange(n) / FS
    u = t / length
    arch = np.sin(u * np.pi) ** 1.77
    speed = .8 * arch + .14 * np.sin(5.7 * u + .73) + .058 * random_curve(4.8, t)
    frequency = start + (peak - start) * speed
    sound = edge_noise(n, frequency, width)
    sound *= arch * (.88 + .11 * random_curve(8.4, t))
    pan = direction * (.61 * np.tanh((u - .48) * 4.2) + .074 * random_curve(2.41, t))
    wave(to, centre - .46 * length, sound, np.clip(pan, -.91, .91), level)


def rake(to, centre, duration, direction, level, kind):
    # A gust through stems arrives over a broad front. The many small contacts
    # follow the same path with individually offset onset, pitch and travel.
    lo, hi, rough, count, attack = {
        'rush': (726, 5340, .33, 43, .014),
        'petal': (1160, 6840, .29, 19, .027),
        'drift': (1640, 10240, .22, 76, .005),
    }[kind]
    n = round(duration * FS)
    t = np.arange(n) / FS
    u = t / duration
    curve_x = np.tanh((u - .494) * 3.67) * direction
    pan = np.clip(curve_x + .082 * random_curve(3.8, t), -.978, .978)
    buffet = texture(n, lo, hi) + .67 * texture(n, lo * .34, lo)
    buffet *= (np.sin(u * np.pi) ** 2.1) * (.81 + rough * random_curve(19, t))
    wave(to, centre - .52 * duration, buffet, pan, level)
    for _ in range(count):
        p = rng.uniform(0, 1)
        dur = rng.uniform(.042, .164)
        a = rng.uniform(.68, 1.47)
        tap = burst(lo * a, hi * a, attack, dur * .19, dur)
        place(to, tap, centre + (p - .54) * duration,
              float(pan[int(p * (n - 1))]), level - 8 - 28 * (p - .5)**2 + rng.uniform(-4.2, 2.7))


def air():
    track = np.zeros((COUNT, 2), FLOAT)
    wet = fade(16.54, 15.42)
    cold = fade(27.43, 29.73)
    warm = 1 - wet - cold
    pressure = gain(curve(PRESSURE))
    low = texture(COUNT, 34, 83)
    middle = texture(COUNT, 83, 176)
    movement = .97 + .079 * random_curve(6.1)
    hush = 1 - .61 * bell(12.43, 1.07) - .71 * bell(36.07, .223)
    for channel, ear in enumerate((-1, 1)):
        local = gain(curve(PRESSURE, clock - ear * .073 - .127))
        # Long wavelengths are mostly common to both ears.
        track[:, channel] += pressure * movement * (.80 * low + .37 * middle)
        track[:, channel] += local * texture(COUNT, 66, 159) * (.19 + .063 * random_curve(17))
        track[:, channel] += local * texture(COUNT, 203, 674) * (.346 + .091 * random_curve(4.2))
        flutter = .73 + .169 * random_curve(13.7)
        track[:, channel] += texture(COUNT, 1240, 8340) * flutter * hush * (
            gain(-39) * wet + gain(-43) * warm + gain(-40) * cold + .183 * local)
        track[:, channel] += gain(-40.6) * texture(COUNT, 494, 1590) * warm
        track[:, channel] += gain(-33.9) * texture(COUNT, 489, 2030) * cold * (
            .63 + .19 * random_curve(8.6)) * hush

    for cue in [
        (1.37, 2.76, 1, -36.2, 190, 338, 67),
        (5.46, 3.67, 1, -29.4, 162, 348, 54),
        (6.24, 1.83, 1, -36, 379, 667, 98),
        (8.01, 1.67, -1, -32.1, 265, 478, 73),
        (10.06, 2.35, -1, -34.4, 247, 169, 42),
        (14.93, 2.89, 1, -32, 185, 466, 74),
        (16.29, 1.99, 1, -40.7, 523, 397, 134),
        (21.18, 2.69, 1, -38, 265, 527, 91),
        (25.84, 2.34, 1, -39.5, 359, 275, 71),
        (28.94, 3.03, 1, -32, 315, 177, 51),
        (30.36, 2.14, -1, -34.2, 433, 651, 64),
        (31.79, 3.16, 1, -27.1, 171, 326, 71),
        (32.28, 1.95, -1, -31.8, 583, 864, 106),
        (34.05, 2.16, 1, -34.3, 360, 491, 61),
        (35.67, 3.38, -1, -26.7, 141, 309, 74),
        (35.73, 1.87, 1, -29.7, 562, 896, 153),
        (36.91, 2.22, 1, -33, 487, 312, 76),
        (39.44, 3.42, 1, -27.9, 153, 319, 67),
    ]:
        eddy(track, *cue)
    for cue in [
        (1.68, 1.01, 1, -34.7, 'rush'), (3.63, .92, -1, -38, 'rush'),
        (5.64, 1.56, 1, -29.5, 'rush'), (6.18, .64, 1, -33, 'rush'),
        (8.12, 1.32, 1, -32.9, 'rush'), (10.67, .98, -1, -37.4, 'rush'),
        (13.89, .81, 1, -37.5, 'rush'), (15.21, 1.73, 1, -31.4, 'rush'),
        (16.72, .87, -1, -39.8, 'petal'), (17.76, 1.02, 1, -36.8, 'petal'),
        (19.29, .79, 1, -39.1, 'petal'), (20.37, 1.11, 1, -34.2, 'petal'),
        (21.74, 1.82, 1, -32.9, 'petal'), (23.76, 1.08, -1, -37.3, 'petal'),
        (25.76, 1.16, 1, -36.2, 'petal'), (27.21, .86, 1, -36.7, 'petal'),
        (28.62, 1.39, 1, -32.6, 'petal'), (29.45, 1.3, -1, -35.9, 'drift'),
        (31.99, 1.69, 1, -30.3, 'drift'), (33.44, 1.25, -1, -35.7, 'drift'),
        (35.74, 1.23, 1, -29.8, 'drift'), (36.45, .91, -1, -32.6, 'drift'),
        (38.36, .96, 1, -35.6, 'drift'), (39.43, 1.36, 1, -30.8, 'drift'),
    ]:
        rake(track, *cue)
    return track


def scuff(length, frequency, width, grain_rate):
    """Uneven arcs of friction during a single fold or foot plant."""
    n = round(FS * length)
    u = np.arange(n) / n
    t = u * length
    rise = fibre.uniform(.059, .27)
    arc = fade(0, rise, u) * fade(.98, fibre.uniform(.31, .58), u)
    arc *= .64 + .33 * np.interp(u, np.linspace(0, 1, 9), fibre.random(9))
    slope = .95 + fibre.uniform(-.41, .56) * (u - .5)
    c = frequency * (slope + .13 * random_curve(9.6, t))
    drag = edge_noise(n, c, width)
    chatter = .73 + .36 * random_curve(grain_rate, t)
    return (drag * arc * chatter).astype(FLOAT)


def liquid(scale):
    """Short clusters of damped pressure pulses resonating in a wet film."""
    n = int(.054 * FS)
    result = np.zeros(n, FLOAT)
    u = np.arange(round(.021 * FS)) / FS
    for k in range(5):
        onset = 0 if k == 0 else int(min(.028, fibre.exponential(.006)) * FS)
        f = fibre.uniform(960, 2650) * scale
        if k == 0:
            f = fibre.uniform(820, 1460) * scale
        glide = fibre.uniform(8.1, 31.)
        amplitude = fibre.uniform(.47, 1.21) * (.58 if k else 1.23)
        phase = 2 * np.pi * f * u * (1 + glide * u)
        ring = amplitude * np.sin(phase) * decay(u, .00034, fibre.uniform(.0015, .003))
        result[onset:onset+len(u)] += ring
    return result


def close_rain(layer):
    # Stochastic fine drops striking wet stems above the knees. These are
    # separate from the larger visible arrivals on the lens.
    for _ in range(189):
        t = rng.uniform(.041, 16.31)
        pan = rng.uniform(-.96, .96)
        depth = rng.random()
        length = rng.uniform(.003, .009)
        pitch = rng.uniform(.61, 1.28)
        level = -46 + 9.7 * depth + rng.uniform(-3.5, 2.4)
        crackle = burst(1850 * pitch, 8800 * pitch, .00042, length, .043)
        place(layer, crackle, t, pan, level)
        if depth > .62:
            tick = burst(428 * pitch, 1530 * pitch, .0016, .013, .086)
            place(layer, tick, t + .0016, pan, level + .9)
            if depth > .88:
                place(layer, liquid(pitch), t + .0011, pan, level + 1.2)
    # The pressure eases in front of the house. A few near beads, deliberately
    # irregular in spacing, remain audible through that change of perspective.
    for t, pan, weight in [(11.721, -.82, .76), (11.994, .63, .46),
                           (12.188, -.61, .83), (12.864, .79, .69),
                           (13.032, .49, .51)]:
        tap = grains(.079, 1210, 7010, 41, .00089, .013)
        place(layer, tap, t, pan, -44.4 + 10 * weight)


def glass_hit(track, t, pan, load):
    size = min(1., load)
    scale = .67 + .53 * (1 - size) + rng.uniform(-.089, .089)
    level = -43.4 + 19.3 * size ** .72
    if abs(t - 2.018) < .002 or abs(t - 5.817) < .002:
        level += 2.8
    # A broad, soft initial slap. The much shorter pressure oscillation
    # inside the bead decays almost as soon as it begins.
    snap = burst(1010 * scale, 9620 * scale, .00068, .0043, .031)
    body = burst(223 * scale, 981 * scale, .00121, .0096, .072)
    place(track, snap, t, pan, level - .9)
    place(track, body, t + .0007, pan * .84, level + .31)
    if size > .34:
        bubble = liquid(scale)
        place(track, bubble, t + .00131, pan, level + 1.87)
        fleck = grains(.047, 1670, 9380, 57, .0012, .0074)
        place(track, fleck, t + rng.uniform(.0051, .011), pan + .037, level - 6.8)


def ice_hit(track, t, pan, load, release):
    if release:
        shear = grains(.143, 1090, 6920, 179, .021, .041)
        place(track, shear, t, pan, -43 + 5.1 * load)
        return
    # Powder hits have a dry, spread-out onset and an audible granular tail.
    # Pan follows the same front-element position used by the renderer.
    level = -42.8 + 15.4 * min(1.09, load ** .73)
    duration = .051 + .057 * min(load, 1)
    press = burst(186, 876, .0026, .018 + .006 * load, duration)
    splinter = grains(duration, 1460, 9670, 301, .0018, .019)
    place(track, press, t - .0009, .71 * pan, level + 1)
    place(track, splinter, t, pan, level - 1.4)
    if load > .5:
        brush = burst(863, 5870, .025, .029, .152)
        place(track, brush, t - .045, pan * .84, level - 4.31)
        spray = grains(.117, 2240, 11940, 148, .003, .022)
        place(track, spray, t + .011, pan + .052, level - 5.6)
        drift = scuff(.19 + .082 * load, 1470, 716, 114)
        place(track, drift, t - .018, pan * .67, level - 6.96)


def foot(track, kind, t, pan, load, isolated):
    force = 15 * math.log10(load) + rng.uniform(-1.91, 1.67)
    pitch = rng.uniform(.79, 1.14)
    if kind == 'grass':
        force += 2.2 + 20 * math.log10(.14 + .86 * float(fade(29.62, 28.81, np.array(t))))
    if kind == 'wet':
        force += 2.1
    if kind == 'wet' and t > 15.61:
        force -= 7.3
    if kind == 'ice' and t > 39:
        force -= 10.6 * (t - 39)
    source_time = ACCENTS.get(round(t, 2))
    if source_time is not None:
        centre = round(source_time * FS)
        fragment = isolated[centre-5280:centre+10080].copy()
        fragment *= signal.windows.tukey(len(fragment), .52).astype(FLOAT)
        place(track, fragment, t - .087, pan * .58, .12 + .14 * force)

    heel = t - rng.uniform(.004, .013)
    toe = t + rng.uniform(.055, .117)
    side = math.copysign(fibre.uniform(.52, .91), pan)
    pace = fibre.uniform(.79, 1.29)
    if kind == 'wet':
        place(track, burst(67, 241 * pitch, .009, .057 * pace, .291), heel, pan * .61, -27.6 + force)
        place(track, burst(391, 1900 * pitch, .019, .033, .157), t, pan, -34.7 + force)
        place(track, grains(.236, 1027, 7291, 373, .019 * pace, .057), t, pan, -35.2 + force)
        place(track, burst(192, 761, .021, .036, .231), toe, pan, -37.3 + force)
        # A leaf first brushes the leg, then sheds water as it springs back.
        if fibre.random() < .71:
            sweep = scuff(.313 * pace, 2370 * pitch, 1250, 84)
            place(track, sweep, t - .146 * pace, side, -37.2 + force)
        if fibre.random() < .56:
            place(track, liquid(.63 * pitch), toe - .026 * pace, pan, -32.2 + force)
        place(track, scuff(.216 * pace, 449 * pitch, 176, 64),
              t - .029 * pace, pan * .69, -33.3 + force)
        for _ in range(5):
            at = t + rng.exponential(.049)
            place(track, burst(1960, 9780, .00052, .0034, .022), at,
                  pan + rng.normal(0, .19), rng.uniform(-49.4, -39.4) + force)
    elif kind == 'grass':
        place(track, burst(87, 307 * pitch, .009, .047, .232), heel, pan, -34.4 + force)
        place(track, grains(.206, 611, 5980, 422, .028, .047), t, pan, -40.63 + force)
        place(track, burst(262, 1016, .015, .028, .167), toe, pan, -40.8 + force)
        if fibre.random() < .72:
            place(track, scuff(.387 * pace, 1920 * pitch, 1010, 58),
                  t - .168 * pace, side, -38.7 + force)
        if fibre.random() < .44:
            place(track, grains(.23 * pace, 1570, 7590, 394, .044, .081),
                  toe + .013, .77 * side, -44.1 + force)
    else:
        # The planted boot loads the crust before the higher, much drier
        # fractures and then the release of loose snow from the lifted sole.
        place(track, burst(52, 229 * pitch, .012, .078 * pace, .381), heel, pan * .55, -25.3 + force)
        place(track, burst(156, 716 * pitch, .012, .053, .269), t, pan, -30.1 + force)
        place(track, grains(.329 * pace, 771, 4420, 1420, .018, .107 * pace), t, pan, -30.6 + force)
        place(track, grains(.226 * pace, 3490, 11250, 367, .013, .061), t + .013, pan, -35.5 + force)
        place(track, scuff(.32 * pace, 981 * pitch, 426, 78), toe - .03, pan, -32.2 + force)
        place(track, scuff(.28 * pace, 2020 * pitch, 815, 212), t - .019, pan * .78, -34.2 + force)
        if load > .88:
            place(track, grains(.296 * pace, 340, 1990, 677, .032, .071),
                  toe + .009, .85 * pan, -34.9 + force)
        place(track, grains(.254, 749, 6990, 587, .042, .049),
              toe + rng.uniform(.123, .246), -pan, -38.4 + force)
        if 35.65 < t < 36.12:
            place(track, burst(77, 337, .029, .107, .54), t, pan * 1.86, -27.2)


def contacts(isolated):
    steps = np.zeros((COUNT, 2), FLOAT)
    water = np.zeros_like(steps)
    close_rain(water)
    with (out / 'events.csv').open() as f:
        for cue in csv.DictReader(f):
            t, pan, weight = (float(cue[k]) for k in ('time', 'balance', 'weight'))
            name = cue['name']
            if name == 'glass':
                glass_hit(water, t, pan, weight)
            elif name in ('rime', 'slip'):
                ice_hit(water, t, pan, weight, name == 'slip')
            elif name in ('wet', 'grass', 'ice'):
                foot(steps, name, t, pan, weight, isolated)
            else:
                raise ValueError('Unknown cue ' + name)
    return steps, water


def reflections(weather, steps, water):
    # Sparse early returns from wet blades and snowbanks. The meadow is
    # more diffuse. Keep direct and reflected energy on separate stems.
    for first, last, tail, high, level in [
            (0, 16.36, .058, 6500, -18.1),
            (16.36, 29.37, .096, 7130, -21.3),
            (29.37, DURATION, .134, 4110, -17.7)]:
        a, b = round(first * FS), round(last * FS)
        for channel in (0, 1):
            n = int(FS * tail * 5.3)
            ir = texture(n, 180, high)
            ir *= np.exp(-np.arange(n) / (FS * tail))
            ir[:round(FS * rng.uniform(.018, .046))] = 0
            ir *= gain(level) / np.linalg.norm(ir)
            v = .72 * steps[a:b, channel] + .41 * steps[a:b, 1 - channel] + .49 * water[a:b, channel]
            reverberation = signal.oaconvolve(v, ir)
            size = min(COUNT - a, len(reverberation))
            weather[a:a+size, channel] += reverberation[:size]


def integrated(x):
    """ITU BS.1770, stereo, 400 ms blocks on a 100 ms grid at 48 kHz."""
    weighted = signal.lfilter([1.53512485958697, -2.69169618940638, 1.19839281085285],
                              [1., -1.69065929318241, .73248077421585], x, axis=0)
    weighted = signal.lfilter([1., -2., 1.], [1., -1.99004745483398, .99007225036621],
                              weighted, axis=0)
    tenth = np.mean(np.sum(weighted**2, axis=1).reshape(-1, FS // 10), axis=1)
    blocks = np.convolve(tenth, np.full(4, .25), mode='valid')
    audible = blocks[blocks > 10 ** ((-70 + .691) / 10)]
    gated = audible[audible > .1 * np.mean(audible)]
    return - .691 + 10 * np.log10(np.mean(gated))


def bus(mix):
    """Stereo-linked peak envelope with 5 ms look-ahead and a soft knee.

    The lossless master script adds 1.4 dB after this pass. Leave headroom for
    the final AAC encode and preserve the slow changes between the three scenes.
    """
    target = -17.44
    audio = band(mix, 27, 0)
    adjust = target - integrated(audio)
    audio *= gain(adjust)
    peaks = np.zeros(COUNT // 48, FLOAT)
    for ch in (0, 1):
        up = signal.resample_poly(audio[:, ch], 4, 1)
        peaks = np.maximum(peaks, np.max(np.abs(up.reshape(-1, 192)), axis=1))
    over = 20 * np.log10(peaks + 1e-12) + 3.61
    knee = 1.34
    over = np.where(over >= knee, over, np.maximum(0, over + knee)**2 / (4 * knee))
    hold = ndi.maximum_filter1d(over, size=11)
    release = math.exp(-1/54)
    for i in range(1, len(hold)):
        hold[i] = max(hold[i], hold[i-1] * release)
    linked = ndi.gaussian_filter1d(hold, 1.13)
    print(f'Bus trim {adjust:+.2f} dB, peak reduction {np.max(linked):.2f} dB')
    envelope = np.interp(clock, (np.arange(len(hold)) + .5) / 1000, linked).astype(FLOAT)
    audio *= gain(-envelope)[:, None]
    audio *= gain(min(.24, target - integrated(audio)))
    return audio


def save(name, x):
    assert x.shape == (COUNT, 2) and np.isfinite(x).all()
    wavfile.write(out / (name + '.wav'), FS, x.astype(FLOAT))
    print(f'{name:<8s} RMS {20*math.log10(rms(x)):6.2f} dBFS, peak {np.max(abs(x)):.3f}')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--stems', action='store_true')
    args = parser.parse_args()
    bed, isolated = recording()
    weather = air()
    steps, water = contacts(isolated)
    reflections(weather, steps, water)
    water *= (1 - fade(15.77, 16.47) * fade(28.61, 27.66))[:, None]
    fader = fade(0, .119) * fade(40.699, 40.068)
    mix = np.zeros_like(bed)
    for name, track in [('bed', bed), ('weather', weather), ('steps', steps), ('water', water)]:
        track *= fader[:, None]
        if args.stems:
            save(name, track)
        mix += track
    save('mix', bus(mix))


if __name__ == '__main__':
    main()

