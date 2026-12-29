"""Mix the recovered location bed with new spatial weather and contact sounds.

The event table comes directly from the camera and lens simulators. All arrays
are at 48 kHz. Set --stems to also save the editable pre-limiter submixes.
"""
import argparse
import csv
import math
from pathlib import Path
import subprocess
import numpy as np
from scipy import signal
from scipy.io import wavfile

FS = 48000
COUNT = 2442 * 800
time = np.arange(COUNT) / FS
rng = np.random.default_rng(294934347)
folder = Path('out')
cli = argparse.ArgumentParser()
cli.add_argument('--stems', action='store_true')
args = cli.parse_args()


def gain(db):
    return 10 ** (db / 20)


def rms(x):
    return np.sqrt(np.mean(x * x) + 1e-14)


def unit(x):
    return x / rms(x)


def band(x, lo, hi, order=2):
    filt = signal.butter(order, (lo, hi), fs=FS, btype='bandpass', output='sos')
    return signal.sosfilt(filt, x, axis=0)


def env(points):
    return np.interp(time, *zip(*points))


def gaussian(at, width):
    return np.exp(-((time - at) / width) ** 2)


def texture(n, lo, hi):
    return unit(band(rng.standard_normal(n), lo, hi))


def burst(lo, hi, attack, decay, dur):
    n = round(dur * FS)
    t = np.arange(n) / FS
    a = np.minimum(1, t / attack) * np.exp(-np.maximum(t - attack, 0) / decay)
    a *= np.minimum(1, (dur - t) / (.16 * dur))
    return texture(n, lo, hi) * a


def place(to, mono, at, pan, level):
    pan = np.clip(pan, -.99, .99)
    for ch, side in enumerate((-1, 1)):
        first = round((at + .00058 * max(0, -side * pan)) * FS)
        last = min(first + mono.size, COUNT)
        if last <= max(0, first):
            continue
        v = mono[max(0, -first):last-first]
        if side * pan < -.33:
            v = signal.sosfilt(signal.butter(1, 8100, fs=FS, output='sos'), v)
        to[max(0, first):last, ch] += v * (gain(level) * math.sqrt(1 + side * pan))


def wander(hz):
    k = int(40.7 * hz) + 2
    return np.interp(time, np.arange(k) / hz, rng.normal(size=k))


def render_track(name, wave):
    wavfile.write(folder / (name + '.wav'), FS, wave.astype('float32'))
    print(name, 'dBFS', round(20 * np.log10(rms(wave)), 2),
          'peak', round(float(np.max(np.abs(wave))), 3))


raw = subprocess.check_output(['ffmpeg', '-v', 'error', '-i', 'sound/field.m4a',
                               '-f', 'f32le', '-ac', '2', '-ar', str(FS), '-'])
source = np.frombuffer(raw, dtype='<f4').reshape(-1, 2)[:COUNT].astype(float)
assert source.shape == (COUNT, 2)
rain = env([(0, 1), (14.4, 1), (15.35, .73), (16.51, 0)])
warm = env([(15, 0), (16.52, 1), (27.55, 1), (29.73, 0)])
ice = env([(27.38, 0), (28.58, .42), (29.91, 1)])
gust = (gaussian(5.92, .7) + .43 * gaussian(8.11, .66)
        + .74 * gaussian(14.94, .82) + .58 * gaussian(21.34, 1.26)
        + .31 * gaussian(25.84, 1.09) + .84 * gaussian(28.92, .92)
        + 1.08 * gaussian(32.09, .42) + 1.38 * gaussian(35.96, .62)
        + 1.14 * gaussian(39.29, .76))
# Leave breathing room on the window reveal. Use the full mix only as the bed.
source -= .34 * signal.sosfiltfilt(signal.butter(2, 96, fs=FS, output='sos'), source, axis=0)
source -= .15 * signal.sosfiltfilt(signal.butter(2, 4400, 'highpass', fs=FS, output='sos'),
                                  source, axis=0) * ice[:, None]
mid = source.mean(axis=1, keepdims=True)
bed = (mid + (source-mid)*(1.04 + .15*warm[:, None]))
bed *= gain(-1.65 - 2.06 * gaussian(12.51, 1.06) - 1.27 * ice)[:, None]

weather = np.zeros_like(source)
touch = np.zeros_like(source)
glass = np.zeros_like(source)
pressure = texture(COUNT, 37, 103)
for ch, ear in enumerate((-1, 1)):
    pre = np.roll(gust, round(.061*FS*ear))
    pressure_gain = .34*rain + .12*warm + .47*ice + .87*pre
    weather[:, ch] += (.74*pressure+.28*texture(COUNT, 43, 132)) * pressure_gain * gain(-30)
    wind = texture(COUNT, 156, 615)
    air = texture(COUNT, 1860, 7630)
    snow = texture(COUNT, 684, 2371)
    weather[:, ch] += gain(-37.5)*wind*(.43+.082*wander(7))*(.76 + pre*2.3)
    weather[:, ch] += gain(-39)*air*(.57+.18*wander(5))*(.84*rain+warm*.47+pre)
    weather[:, ch] += gain(-35)*snow*(.44+.125*wander(16))*ice*(.68+pre)
    weather[:, ch] += gain(-39)*texture(COUNT, 3050, 13200)*(rain*.67+ice*.79)
    weather[:, ch] += gain(-41)*texture(COUNT, 816, 1440)*warm*(1+.14*wander(1.1))

events = list(csv.DictReader((folder / 'events.csv').open()))
for ev in events:
    at, pan, load = (float(ev[k]) for k in ['time', 'balance', 'weight'])
    name = ev['name']
    if name == 'glass':
        # A short broadband hit on the lens, then a smaller wet contact.
        place(glass, burst(812, 10240, .0007, .004, .034), at, pan, -40+14*load)
        place(glass, burst(234, 1230, .0014, .009, .064), at+.0018, pan, -39+12*load)
        place(glass, burst(744, 4611, .0008, .0031, .022), at+.012, pan, -46+11*load)
        continue
    acc = 20*math.log10(load) + rng.uniform(-1.3, 1.3)
    if name == 'wet':
        place(touch, burst(86, 320, .011, .054, .23), at-.008, pan, -33+acc)
        place(touch, burst(1060, 4741, .022, .039, .17), at, pan, -39+acc)
        for _ in range(17):
            place(touch, burst(1421, 8214, .001, .004, .023),
                  at+rng.exponential(.043), pan+rng.normal(0, .17), rng.uniform(-55, -41)+acc)
    elif name == 'grass':
        place(touch, burst(184, 937, .012, .038, .22), at, pan, -40+acc)
        place(touch, burst(1704, 8129, .08, .067, .287),
              at-.096, .76*np.sign(pan), -42+acc)
    else:
        place(touch, burst(59, 378, .021, .078, .354), at-.012, pan, -30+acc)
        place(touch, burst(565, 3060, .022, .092, .43), at-.007, pan, -32+acc)
        for _ in range(82):
            hi = rng.uniform(4500, 12042)
            place(touch, burst(hi*.41, hi, .0008, .0025, .018),
                  at + rng.exponential(.056), pan + .11*rng.normal(), rng.uniform(-55, -36)+acc)
        place(touch, burst(126, 1430, .071, .046, .273), at+.23, -pan, -38+acc)

# Short waves of leaves and powder cross the head, with a lead before each impact.
for at, strength, rate, direction in [(1.23,-36,.88,-1),(4.98,-30,1.1,1),
        (7.89,-34,.73,1),(10.12,-33,1.15,-1),(13.96,-31,1.41,1),
        (16.87,-37,1.08,1),(19.25,-38,.71,-1),(20.89,-33,1.35,1),
        (24.93,-37,1.84,1),(27.58,-34,.87,-1),(28.37,-31,1.22,-1),
        (31.66,-27,.77,1),(35.28,-26,1.1,-1),(38.81,-28,1.08,1)]:
    for i in range(72):
        p = rng.uniform(0, 1)
        dur = rng.uniform(.033, .28)
        high = rng.uniform(3320, 9270)
        v = burst(high*.34,high,dur*.31,dur*.21,dur)
        place(weather,v,at+p*rate,direction*(2*p-1),strength-9-15*(p-.5)**2+rng.uniform(-3,2))

fader = env([(0,0),(.13,1),(40,1),(40.46,.51),(40.69,0)])[:, None]
weather *= fader
touch *= fader
glass *= fader
for ch in (0, 1):
    decay = rng.normal(size=int(.57*FS))*np.exp(-np.arange(int(.57*FS))/(.12*FS))
    decay[:1317] = 0
    decay = band(decay, 170, 6120)
    decay *= .12/np.linalg.norm(decay)
    weather[:,ch] += signal.oaconvolve(touch[:,ch]+.46*glass[:,ch],decay)[:COUNT]
if args.stems:
    for name, track in [('bed',bed),('weather',weather),('steps',touch),('water',glass)]:
        render_track(name,track)
mix = bed + weather + touch + glass
mix = signal.sosfilt(signal.butter(2, 26, 'highpass', fs=FS, output='sos'), mix, axis=0)
mix = .86*np.tanh(1.355*mix)
render_track('mix', mix)
