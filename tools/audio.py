"""Original procedural audio for FRACTURED TIME: dark-fantasy soundtrack, region themes,
boss themes (dynamic phase-2 variant), piano themes, ambience loops and 40 SFX.

All sounds are synthesized from scratch with numpy (no samples) and written as WAV.
Run:  C:\\tools\\python\\python.exe tools\\audio.py
"""
from __future__ import annotations

import os
import wave

import numpy as np

SR = 22050
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "audio")
rng = np.random.default_rng(1234)


def mtof(m):
    return 440.0 * (2.0 ** ((m - 69) / 12.0))


def tarr(n):
    return np.arange(n, dtype=np.float32) / SR


def env_adsr(n, a=0.01, d=0.08, s=0.7, r=0.1):
    a_n, d_n, r_n = int(a * SR), int(d * SR), int(r * SR)
    s_n = max(0, n - a_n - d_n - r_n)
    e = np.concatenate([
        np.linspace(0, 1, max(1, a_n), dtype=np.float32),
        np.linspace(1, s, max(1, d_n), dtype=np.float32),
        np.full(max(0, s_n), s, dtype=np.float32),
        np.linspace(s, 0, max(1, r_n), dtype=np.float32),
    ])
    if len(e) < n:
        e = np.pad(e, (0, n - len(e)))
    return e[:n].astype(np.float32)


def env_perc(n, attack=0.002, decay=6.0):
    t = tarr(n)
    return (np.minimum(1.0, t / max(1e-4, attack)) * np.exp(-t * decay)).astype(np.float32)


def lowpass(x, cutoff):
    """One-pole low-pass (cutoff in Hz)."""
    if cutoff >= SR / 2:
        return x
    a = np.exp(-2 * np.pi * cutoff / SR)
    y = np.empty_like(x)
    acc = 0.0
    b = 1 - a
    # vectorised via scipy if available for speed
    try:
        from scipy.signal import lfilter
        return lfilter([b], [1, -a], x).astype(np.float32)
    except Exception:
        for i in range(len(x)):
            acc = b * x[i] + a * acc
            y[i] = acc
        return y


def highpass(x, cutoff):
    return (x - lowpass(x, cutoff)).astype(np.float32)


def noise(n):
    return rng.uniform(-1, 1, n).astype(np.float32)


# ---------------------------------------------------------------------------
# oscillators / instruments (return mono float32 arrays)
# ---------------------------------------------------------------------------
def i_sine(f, dur, vol=1.0, attack=0.005, release=0.08, vib=0.0, vibf=5.0):
    n = int(dur * SR)
    t = tarr(n)
    ph = 2 * np.pi * f * t + (vib * np.sin(2 * np.pi * vibf * t) if vib else 0)
    return (np.sin(ph) * env_adsr(n, attack, 0.05, 0.85, release) * vol).astype(np.float32)


def i_tri(f, dur, vol=1.0, attack=0.005, release=0.08):
    n = int(dur * SR)
    t = tarr(n)
    x = 2 * np.abs(2 * ((t * f) % 1.0) - 1) - 1
    return (x * env_adsr(n, attack, 0.05, 0.85, release) * vol).astype(np.float32)


def i_square(f, dur, vol=1.0, duty=0.5, attack=0.004, release=0.05, cutoff=3200):
    n = int(dur * SR)
    t = tarr(n)
    x = np.where(((t * f) % 1.0) < duty, 1.0, -1.0).astype(np.float32)
    x = lowpass(x, cutoff)
    return (x * env_adsr(n, attack, 0.04, 0.8, release) * vol).astype(np.float32)


def i_saw(f, dur, vol=1.0, attack=0.005, release=0.08, cutoff=2200, detune=0.0):
    n = int(dur * SR)
    t = tarr(n)
    x = 2 * ((t * f) % 1.0) - 1
    if detune:
        x = 0.5 * (x + 2 * ((t * f * (1 + detune)) % 1.0) - 1)
    x = lowpass(x.astype(np.float32), cutoff)
    return (x * env_adsr(n, attack, 0.06, 0.8, release) * vol).astype(np.float32)


def i_piano(f, dur, vol=1.0, bright=1.0):
    n = int(dur * SR)
    t = tarr(n)
    x = np.zeros(n, dtype=np.float32)
    for k, ratio, amp, dec in ((1, 1.0, 1.0, 1.6), (2, 2.0, 0.42 * bright, 2.6), (3, 3.0, 0.2 * bright, 4.0),
                               (4, 4.01, 0.1 * bright, 6.0), (5, 5.02, 0.05 * bright, 8.1)):
        fk = f * ratio
        if fk > SR * 0.45:
            continue
        x += amp * np.sin(2 * np.pi * fk * t) * np.exp(-t * dec * (0.8 + f / 900.0))
    x *= np.minimum(1.0, t / 0.004)
    x += 0.012 * noise(n) * np.exp(-t * 60)
    return (x * vol * 0.5).astype(np.float32)


def i_bell(f, dur, vol=1.0):
    n = int(dur * SR)
    t = tarr(n)
    x = np.zeros(n, dtype=np.float32)
    for ratio, amp, dec in ((1.0, 1.0, 2.2), (2.0, 0.5, 3.4), (2.76, 0.3, 4.6), (5.4, 0.16, 7.0), (8.9, 0.07, 10.0)):
        fk = f * ratio
        if fk > SR * 0.45:
            continue
        x += amp * np.sin(2 * np.pi * fk * t) * np.exp(-t * dec * (0.7 + f / 1400.0))
    x *= np.minimum(1.0, t / 0.003)
    return (x * vol * 0.42).astype(np.float32)


def i_musicbox(f, dur, vol=1.0):
    n = int(dur * SR)
    t = tarr(n)
    x = np.sin(2 * np.pi * f * t) * np.exp(-t * 4.2) + 0.32 * np.sin(2 * np.pi * f * 2.0 * t) * np.exp(-t * 6.5) \
        + 0.14 * np.sin(2 * np.pi * f * 4.0 * t) * np.exp(-t * 10.0)
    x *= np.minimum(1.0, t / 0.002)
    return (x * vol * 0.55).astype(np.float32)


def i_pluck(f, dur, vol=1.0, cutoff=2600):
    n = int(dur * SR)
    t = tarr(n)
    x = np.zeros(n, dtype=np.float32)
    for k in range(1, 9):
        if f * k > SR * 0.4:
            break
        x += (1.0 / k) * np.sin(2 * np.pi * f * k * t) * np.exp(-t * (2.2 + k * 2.4))
    x *= np.minimum(1.0, t / 0.003)
    x = lowpass(x.astype(np.float32), cutoff)
    return (x * vol * 0.55).astype(np.float32)


def i_pad(f, dur, vol=1.0, attack=0.35, release=0.5, cutoff=1000, detune=0.004):
    n = int(dur * SR)
    t = tarr(n)
    x = np.zeros(n, dtype=np.float32)
    for d, ph in ((1 - detune, 0.0), (1.0, 0.3), (1 + detune, 0.7)):
        x += 2 * ((t * f * d + ph) % 1.0) - 1
    x = lowpass(x.astype(np.float32) / 3.0, cutoff)
    e = env_adsr(n, attack, 0.2, 0.85, release)
    return (x * e * vol).astype(np.float32)


def i_choir(f, dur, vol=1.0, attack=0.25, release=0.45):
    n = int(dur * SR)
    t = tarr(n)
    vib = 0.008 * np.sin(2 * np.pi * 5.1 * t + f)
    x = np.zeros(n, dtype=np.float32)
    for mult, amp in ((1.0, 0.6), (2.0, 0.3), (3.0, 0.14), (4.0, 0.05)):
        x += amp * np.sin(2 * np.pi * f * mult * t + vib * mult * 2 * np.pi * f)
    x += 0.5 * np.sin(2 * np.pi * f * 0.5 * t) * 0.4
    e = env_adsr(n, attack, 0.15, 0.88, release)
    return (x * e * vol * 0.4).astype(np.float32)


def i_organ(f, dur, vol=1.0, attack=0.02, release=0.12):
    n = int(dur * SR)
    t = tarr(n)
    x = np.zeros(n, dtype=np.float32)
    for k, amp, cut in ((1, 1.0, 1.0), (2, 0.6, 0.9), (3, 0.4, 0.8), (4, 0.3, 0.7), (6, 0.18, 0.6), (8, 0.1, 0.5)):
        if f * k < SR * 0.4:
            x += amp * np.sin(2 * np.pi * f * k * t + 0.2 * np.sin(2 * np.pi * 6.0 * t) * k)
    x *= (1 + 0.04 * np.sin(2 * np.pi * 6.2 * t))
    e = env_adsr(n, attack, 0.06, 0.9, release)
    return (x * e * vol * 0.26).astype(np.float32)


def i_bass(f, dur, vol=1.0, drive=1.6):
    n = int(dur * SR)
    t = tarr(n)
    x = np.sin(2 * np.pi * f * t) + 0.35 * (2 * ((t * f) % 1.0) - 1)
    x = np.tanh(x * drive) * env_adsr(n, 0.005, 0.08, 0.75, 0.06)
    return (x * vol * 0.55).astype(np.float32)


def i_flute(f, dur, vol=1.0):
    n = int(dur * SR)
    t = tarr(n)
    vib = 0.006 * np.sin(2 * np.pi * 5.3 * t) * np.minimum(1, t / 0.25)
    x = np.sin(2 * np.pi * f * t + vib * 2 * np.pi * f) + 0.18 * np.sin(2 * np.pi * f * 2 * t) + 0.05 * np.sin(2 * np.pi * f * 3 * t)
    x += 0.06 * lowpass(noise(n), 2400) * env_perc(n, 0.02, 3.0)
    return (x * env_adsr(n, 0.06, 0.1, 0.78, 0.12) * vol * 0.42).astype(np.float32)


def i_brass(f, dur, vol=1.0, attack=0.04, release=0.1):
    n = int(dur * SR)
    t = tarr(n)
    x = 2 * ((t * f) % 1.0) - 1 + 0.6 * (2 * ((t * f * 1.003) % 1.0) - 1)
    x = lowpass(x.astype(np.float32), 1500) * 0.5
    e = env_adsr(n, attack, 0.12, 0.8, release)
    return (x * e * vol).astype(np.float32)


# drums -----------------------------------------------------------------------
def d_kick(dur=0.22, vol=1.0, f0=130, f1=42):
    n = int(dur * SR); t = tarr(n)
    fr = f1 + (f0 - f1) * np.exp(-t * 26)
    ph = 2 * np.pi * np.cumsum(fr) / SR
    x = np.sin(ph) * np.exp(-t * 11) + 0.25 * noise(n) * np.exp(-t * 220)
    return (np.tanh(x * 1.5) * vol * 0.8).astype(np.float32)


def d_snare(dur=0.18, vol=1.0):
    n = int(dur * SR); t = tarr(n)
    x = highpass(noise(n), 1200) * np.exp(-t * 22) + 0.45 * np.sin(2 * np.pi * 185 * t) * np.exp(-t * 30)
    return (x * vol * 0.7).astype(np.float32)


def d_hat(dur=0.05, vol=1.0, open_=False):
    n = int((0.18 if open_ else dur) * SR); t = tarr(n)
    x = highpass(noise(n), 5200) * np.exp(-t * (14 if open_ else 70))
    return (x * vol * 0.5).astype(np.float32)


def d_tom(f=90, dur=0.3, vol=1.0):
    n = int(dur * SR); t = tarr(n)
    fr = f * (0.6 + 0.4 * np.exp(-t * 12))
    x = np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 10)
    return (x * vol * 0.75).astype(np.float32)


def d_crash(dur=1.6, vol=1.0):
    n = int(dur * SR); t = tarr(n)
    x = highpass(noise(n), 2600) * np.exp(-t * 2.6)
    return (x * vol * 0.42).astype(np.float32)


def d_shaker(dur=0.06, vol=1.0):
    n = int(dur * SR); t = tarr(n)
    x = highpass(noise(n), 4200) * np.sin(np.pi * t / dur) ** 2
    return (x * vol * 0.35).astype(np.float32)


# mixing helpers --------------------------------------------------------------
class Mix:
    def __init__(self, seconds, loop=True):
        self.n = int(seconds * SR)
        self.buf = np.zeros(self.n, dtype=np.float32)
        self.loop = loop

    def add(self, t, sig, gain=1.0):
        if sig is None or len(sig) == 0:
            return
        start = int(t * SR) % self.n if self.loop else int(t * SR)
        if not self.loop:
            if start >= self.n:
                return
            sig = sig[: self.n - start]
            self.buf[start:start + len(sig)] += sig * gain
            return
        i = 0
        m = len(sig)
        while i < m:
            s = (start + i) % self.n
            k = min(m - i, self.n - s)
            self.buf[s:s + k] += sig[i:i + k] * gain
            i += k

    def echo(self, delays=(0.23, 0.37, 0.53), gains=(0.26, 0.17, 0.1)):
        wet = np.zeros_like(self.buf)
        for d, g in zip(delays, gains):
            sh = int(d * SR)
            wet += np.roll(self.buf, sh) * g
        self.buf += wet

    def out(self, peak=0.86):
        x = self.buf - self.buf.mean()
        m = np.max(np.abs(x)) + 1e-9
        return np.tanh(x / m * 1.25) / np.tanh(1.25) * peak


def write_wav(name, data, sr=SR):
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, name if name.endswith(".wav") else name + ".wav")
    data = np.clip(data, -1.0, 1.0).astype(np.float32)
    pcm = (data * 32767.0).astype(np.int16)
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes(pcm.tobytes())
    return path


# ---------------------------------------------------------------------------
# note helpers for composing
# ---------------------------------------------------------------------------
CH = {"m": (0, 3, 7), "M": (0, 4, 7), "m7": (0, 3, 7, 10), "M7": (0, 4, 7, 11), "sus2": (0, 2, 7),
      "sus4": (0, 5, 7), "m9": (0, 3, 7, 10, 14), "dim": (0, 3, 6), "add9": (0, 4, 7, 14)}
INST = {"piano": i_piano, "bell": i_bell, "musicbox": i_musicbox, "pad": i_pad, "choir": i_choir, "organ": i_organ,
        "flute": i_flute, "pluck": i_pluck, "brass": i_brass, "tri": i_tri, "sine": i_sine,
        "bass": i_bass, "saw": i_saw, "square": i_square}


def play(mix, t, midi, dur, inst="piano", gain=1.0, **kw):
    sig = INST[inst](mtof(midi), dur, 1.0, **kw)
    mix.add(t, sig, gain)


def pad_chord(mix, t, root, kind, dur, inst="pad", gain=0.5, octave=0, spread=0.0, **kw):
    notes = [root + 12 * octave + iv for iv in CH[kind]]
    for i, m in enumerate(notes):
        play(mix, t + i * spread, m, dur, inst, gain, **kw)


def arp(mix, t, notes, step, dur, inst="piano", gain=0.6, **kw):
    for i, m in enumerate(notes):
        if m is not None:
            play(mix, t + i * step, m, dur, inst, gain, **kw)


def seq(mix, t, seq_, step, dur, inst="piano", gain=0.6, gate=1.0, **kw):
    for i, m in enumerate(seq_):
        if m is not None:
            play(mix, t + i * step, m, dur * gate, inst, gain, **kw)


def chord_notes(root, kind, octave=0):
    return [root + 12 * octave + iv for iv in CH[kind]]


def melody_from(root, pattern, octave=0, scale=(0, 2, 3, 5, 7, 8, 10)):
    """pattern: list of (degree or None) in minor-ish scale (use None for rest)."""
    out = []
    for p in pattern:
        if p is None:
            out.append(None)
        else:
            deg = p % 7
            octv = p // 7
            out.append(root + 12 * (octave + octv) + scale[deg])
    return out


# ---------------------------------------------------------------------------
# MUSIC
# ---------------------------------------------------------------------------
def theme_menu():
    """Title theme: slow dark-fantasy piano (A minor), string pad, distant bells. 32 s loop."""
    bpm = 66.0; beat = 60 / bpm; bars = 8; total = bars * 4 * beat
    mx = Mix(total)
    prog = [(57, "m"), (53, "M"), (60, "M"), (55, "M"), (57, "m"), (50, "m"), (53, "M"), (52, "M")]
    for b, (root, kind) in enumerate(prog):
        t0 = b * 4 * beat
        cn = chord_notes(root, kind)
        pad_chord(mx, t0, root, kind, 4 * beat + 0.5, "pad", 0.36, cutoff=900, attack=0.6, release=0.8)
        pad_chord(mx, t0, root - 12, kind, 4 * beat + 0.5, "pad", 0.24, cutoff=520, attack=0.5, release=0.8)
        # piano arpeggio (8th notes)
        notes = [cn[0], cn[1], cn[2], cn[0] + 12, cn[2], cn[1], cn[0] + 12, cn[2]]
        for i, m in enumerate(notes):
            play(mx, t0 + i * beat * 0.5, m + 12, 1.6, "piano", 0.5 if i % 4 else 0.62, bright=0.9)
    # melody (bell + piano octave)
    mel = [(57 + 12, 2, 1.25), (56 + 12, 0.5, 0.95), (55 + 12, 1.5, 1.2), (60 + 12, 2, 1.0), (64 + 12, 1.0, 0.95),
           (62 + 12, 1.0, 0.95), (60 + 12, 2, 1.0), (59 + 12, 2, 0.98), (60 + 12, 1.5, 0.95), (64 + 12, 0.5, 0.9),
           (65 + 12, 2.5, 1.05), (69 + 12, 1.5, 0.95), (67 + 12, 1.5, 1.0), (64 + 12, 1.0, 0.95), (60 + 12, 2, 1.0), (62 + 12, 2, 0.95)]
    tm = 0.0
    for m, beats, g in mel:
        play(mx, tm, m, beats * beat * 1.6, "bell", 0.30 * g)
        play(mx, tm, m - 12, beats * beat * 1.4, "piano", 0.46 * g, bright=0.85)
        tm += beats * beat
    # low bell tolls
    for i, m in enumerate((45, 45, 41, 43)):
        play(mx, i * 8 * beat, m, 4.0, "bell", 0.35)
    mx.echo((0.32, 0.48, 0.71), (0.26, 0.17, 0.1))
    return mx.out(0.84)


def theme_region(key):
    """Seven region themes, 8 bars each, distinct key/tempo/instrumentation."""
    cfg = {
        "forgotten": dict(bpm=70, prog=[(50, "m"), (46, "M"), (43, "m"), (45, "m"), (50, "m"), (48, "M"), (46, "M"), (45, "M")],
                          pad=("pad", 0.34), mel_inst="piano", arp_inst="piano", bells=True, drums=None),
        "forest": dict(bpm=84, prog=[(52, "m"), (48, "M"), (55, "M"), (50, "M"), (52, "m"), (48, "M"), (57, "m"), (50, "M")],
                       pad=("choir", 0.22), mel_inst="flute", arp_inst="pluck", bells=False, drums="soft"),
        "depths": dict(bpm=92, prog=[(48, "m"), (49, "M"), (48, "m"), (46, "M"), (48, "m"), (51, "M"), (49, "M"), (46, "M")],
                       pad=("brass", 0.22), mel_inst="brass", arp_inst="bass", bells=False, drums="heavy"),
        "frozen": dict(bpm=76, prog=[(54, "m"), (51, "M"), (59, "M"), (57, "M"), (54, "m"), (51, "M"), (56, "m"), (57, "M")],
                       pad=("choir", 0.30), mel_inst="bell", arp_inst="musicbox", bells=True, drums=None),
        "drowned": dict(bpm=62, prog=[(45, "m9"), (41, "M7"), (50, "m7"), (52, "m"), (45, "m9"), (48, "M7"), (41, "M"), (40, "M")],
                        pad=("choir", 0.26), mel_inst="musicbox", arp_inst="musicbox", bells=True, drums="none"),
        "fractured": dict(bpm=104, prog=[(54, "m"), (53, "M"), (52, "m"), (49, "M"), (54, "m"), (56, "dim"), (53, "M"), (52, "m")],
                          pad=("pad", 0.24), mel_inst="square", arp_inst="square", bells=False, drums="glitch"),
        "lasthour": dict(bpm=74, prog=[(50, "m"), (48, "M"), (46, "M"), (45, "M"), (50, "m"), (48, "M"), (43, "m"), (45, "M")],
                         pad=("organ", 0.30), mel_inst="choir", arp_inst="organ", bells=True, drums="clock"),
    }[key]
    bpm = cfg["bpm"]; beat = 60 / bpm; bars = 8; total = bars * 4 * beat
    mx = Mix(total)
    prog = cfg["prog"]
    # pads + arpeggios + bass
    for b, (root, kind) in enumerate(prog):
        t0 = b * 4 * beat
        pad_inst, pg = cfg["pad"]
        cn = chord_notes(root, kind)
        pad_chord(mx, t0, root, kind, 4 * beat + 0.4, pad_inst, pg, **({"cutoff": 800, "attack": 0.5, "release": 0.7} if pad_inst == "pad" else {"attack": 0.35, "release": 0.6}))
        if key in ("depths", "lasthour", "forgotten", "drowned"):
            pad_chord(mx, t0, root - 12, kind, 4 * beat + 0.3, "pad", 0.26, cutoff=420, attack=0.3, release=0.6)
        arp_i = cfg["arp_inst"]
        if key == "fractured":
            seqn = [cn[0] + 12, cn[2] + 12, cn[1] + 12, cn[0] + 24, cn[2] + 12, cn[1] + 24, cn[2] + 12, cn[0] + 12]
            for i, m in enumerate(seqn):
                play(mx, t0 + i * beat * 0.5, m, beat * 0.42, "square", 0.24, cutoff=2600, duty=0.25)
            for i in range(8):
                if i % 2 == 0:
                    play(mx, t0 + i * beat * 0.5 + (0.04 if i % 4 == 2 else 0), mtof(root - 12), 0.09, "sine", 0.3)
        elif key == "depths":
            for i in range(8):
                if i % 2 == 0:
                    play(mx, t0 + i * beat * 0.5, root - 24 + (0 if i % 4 == 0 else 7), beat * 0.42, "bass", 0.62, drive=2.0)
                else:
                    play(mx, t0 + i * beat * 0.5, root - 12, beat * 0.3, "bass", 0.3, drive=1.4)
        elif key == "drowned":
            seqn = [cn[0] + 12, cn[2] + 12, cn[1] + 24, None, cn[3] + 12 if len(cn) > 3 else cn[2] + 12, None, cn[2] + 12, cn[0] + 24]
            arp(mx, t0, seqn, beat * 0.5, beat * 1.2, "musicbox", 0.34)
        elif key == "frozen":
            seqn = [cn[0] + 12, cn[1] + 24, cn[2] + 12, cn[0] + 24, cn[1] + 12, cn[2] + 24, cn[0] + 24, cn[2] + 12]
            arp(mx, t0, seqn, beat * 0.5, beat * 1.1, "musicbox", 0.32)
        elif key == "forest":
            seqn = [cn[0], cn[2], cn[1], cn[2], cn[0] + 12, cn[2], cn[1], cn[2]]
            arp(mx, t0, seqn, beat * 0.5, beat * 1.3, "pluck", 0.44)
        elif key == "lasthour":
            seqn = [cn[0], cn[1], cn[2], cn[1], cn[0] + 12, cn[2], cn[1], cn[2]]
            arp(mx, t0, seqn, beat * 0.5, beat * 0.6, "organ", 0.26)
        else:  # forgotten
            seqn = [cn[0] + 12, cn[1] + 12, cn[2] + 12, cn[0] + 24, cn[2] + 12, cn[1] + 12, cn[0] + 12, cn[2] + 12]
            arp(mx, t0, seqn, beat * 0.5, beat * 1.4, "piano", 0.42, bright=0.85)
    # melodies (per 2 bars)
    scale_min = (0, 2, 3, 5, 7, 8, 10)
    scale_dor = (0, 2, 3, 5, 7, 9, 10)
    mel_cfg = {
        "forgotten": (50, scale_min, [(0, 1.5), (2, 0.5), (4, 1), (3, 1), (2, 1.5), (1, 0.5), (0, 2), (4, 1), (5, 1), (7, 1.5), (5, 0.5), (4, 1), (3, 1), (2, 2), (1, 1), (2, 1), (4, 1), (7, 1), (9, 1.5), (7, 0.5), (6, 1), (4, 1), (3, 2), (2, 1), (0, 1), (2, 1), (4, 1)]),
        "forest": (52, scale_dor, [(4, 1.5), (5, 0.5), (7, 1), (4, 1), (2, 1), (4, 1), (5, 1.5), (4, 0.5), (2, 2), (0, 1), (2, 1), (4, 1), (5, 1), (7, 1), (8, 1.5), (7, 0.5), (5, 1), (4, 1), (2, 2), (4, 1), (5, 1), (7, 1), (9, 1), (8, 1), (7, 1), (5, 1), (4, 2)]),
        "depths": (48, (0, 1, 3, 5, 7, 8, 10), [(0, 2), (1, 1), (0, 1), (4, 1.5), (3, 0.5), (1, 1), (0, 1), (0, 2), (3, 1), (4, 1), (5, 1.5), (4, 0.5), (3, 1), (1, 1), (0, 2), (7, 1), (6, 1), (4, 1), (3, 1), (1, 1), (0, 1), (1, 1), (0, 3)]),
        "frozen": (54, scale_min, [(4, 1), (7, 1), (8, 1), (7, 1), (4, 1), (2, 1), (4, 2), (5, 1), (4, 1), (2, 1), (0, 1), (2, 1), (4, 1), (5, 2), (7, 1), (8, 1), (9, 1), (8, 1), (7, 1), (5, 1), (4, 2), (2, 1), (4, 1), (5, 1), (4, 1), (2, 1), (0, 1), (2, 1), (4, 1)]),
        "drowned": (45, (0, 2, 3, 5, 7, 8, 10), [(0, 2), (2, 1), (3, 1), (4, 2), (2, 1), (0, 1), (7, 3), (4, 1), (5, 2), (4, 1), (2, 1), (0, 2), (2, 1), (4, 1), (5, 3), (7, 1), (6, 2), (4, 1), (2, 1), (0, 2), (4, 1), (7, 1), (4, 4)]),
        "fractured": (54, scale_min, [(7, 1), (6, 0.5), (7, 0.5), (4, 1), (8, 1), (7, 1), (4, 0.5), (3, 0.5), (2, 1), (9, 1.5), (8, 0.5), (7, 1), (6, 1), (11, 1), (9, 1), (7, 1), (8, 1.5), (7, 0.5), (6, 1), (4, 1), (3, 1), (4, 1), (7, 2), (6, 1), (7, 1), (9, 1), (8, 1), (7, 1), (4, 2)]),
        "lasthour": (50, scale_min, [(7, 2), (6, 1), (4, 1), (5, 1.5), (4, 0.5), (2, 1), (0, 1), (4, 2), (5, 1), (7, 1), (8, 1.5), (7, 0.5), (5, 1), (4, 1), (6, 2), (5, 1), (4, 1), (3, 1), (2, 1), (3, 1), (4, 1), (5, 1), (7, 1.5), (4, 0.5), (2, 1), (4, 1), (7, 2), (4, 1), (0, 1)]),
    }
    root_m, sc, patt = mel_cfg[key]
    mel = melody_from(root_m, [p[0] for p in patt], octave=1 if key != "depths" else 1, scale=sc)
    tm = 0.0
    for m, (deg, beats) in zip(mel, patt):
        d = beats * beat
        inst = cfg["mel_inst"]
        if inst == "bell":
            play(mx, tm, m + 12, d * 2.2, "bell", 0.42)
        elif inst == "choir":
            play(mx, tm, m, d * 1.05, "choir", 0.52); play(mx, tm, m + 12, d * 1.05, "choir", 0.26)
        elif inst == "brass":
            play(mx, tm, m, d * 0.95, "brass", 0.48); play(mx, tm, m - 12, d * 0.95, "brass", 0.28)
        elif inst == "square":
            play(mx, tm, m + 12, d * 0.85, "square", 0.22, cutoff=2400, duty=0.3)
            play(mx, tm, m, d * 0.85, "tri", 0.24)
        elif inst == "musicbox":
            play(mx, tm, m + 12, d * 1.6, "musicbox", 0.5)
        elif inst == "flute":
            play(mx, tm, m + 12, d * 0.98, "flute", 0.55)
        else:  # piano
            play(mx, tm, m + 12, d * 1.5, "piano", 0.56, bright=0.95)
            if deg % 2 == 3:
                play(mx, tm, m, d * 1.3, "piano", 0.3, bright=0.8)
        tm += d
    # drums
    dr = cfg["drums"]
    if dr == "soft":
        for b in range(bars):
            for k in range(4):
                mx.add(b * 4 * beat + k * beat, d_shaker(0.07), 0.22)
            mx.add(b * 4 * beat, d_kick(0.2), 0.24); mx.add(b * 4 * beat + 2.5 * beat, d_tom(80, 0.22), 0.22)
    elif dr == "heavy":
        for b in range(bars):
            for k in range(8):
                tt = b * 4 * beat + k * beat * 0.5
                if k in (0, 3, 4, 6):
                    mx.add(tt, d_kick(0.2), 0.42 if k in (0, 4) else 0.26)
                if k in (2, 6):
                    mx.add(tt, d_snare(0.15), 0.22)
                mx.add(tt, d_hat(0.04), 0.16)
    elif dr == "clock":
        for b in range(bars):
            for k in range(4):
                mx.add(b * 4 * beat + k * beat, d_shaker(0.035), 0.26 if k % 2 == 0 else 0.18)
            mx.add(b * 4 * beat, d_tom(70, 0.35), 0.36); mx.add(b * 4 * beat + 2 * beat, d_tom(85, 0.3), 0.22)
    elif dr == "glitch":
        for b in range(bars):
            for k in range(8):
                tt = b * 4 * beat + k * beat * 0.5
                if k % 2 == 0:
                    mx.add(tt, d_kick(0.14, f0=150, f1=52), 0.32)
                if k in (2, 6):
                    mx.add(tt, d_snare(0.1), 0.2)
                mx.add(tt, d_hat(0.03), 0.2)
    mx.echo((0.29, 0.43, 0.67), (0.24, 0.15, 0.09)) if key not in ("depths", "fractured") else mx.echo((0.21, 0.33), (0.16, 0.09))
    return mx.out(0.84)


def theme_boss(phase=1):
    """Boss theme (E minor, 152 bpm; phase 2 = 172 bpm + double arps + choir)."""
    bpm = 152.0 if phase == 1 else 174.0
    beat = 60 / bpm; bars = 16; total = bars * 4 * beat
    mx = Mix(total)
    prog = [(52, "m"), (48, "M"), (50, "M"), (47, "M"), (52, "m"), (48, "M"), (50, "M"), (47, "M")] * 2
    for b, (root, kind) in enumerate(prog):
        t0 = b * 4 * beat
        cn = chord_notes(root, kind)
        if phase == 2:
            pad_chord(mx, t0, root, kind, 4 * beat + 0.2, "choir", 0.34, attack=0.15, release=0.3)
            pad_chord(mx, t0, root, kind, 4 * beat + 0.2, "brass", 0.22, attack=0.08, release=0.2)
        else:
            pad_chord(mx, t0, root, kind, 4 * beat + 0.2, "pad", 0.34, cutoff=1300, attack=0.15, release=0.3)
            pad_chord(mx, t0, root - 12, kind, 4 * beat + 0.2, "brass", 0.2)
        # driving bass 8ths
        for k in range(8):
            m = root - 24 + (12 if k in (3, 7) else 0) + (7 if k == 5 else 0)
            play(mx, t0 + k * beat * 0.5, m, beat * 0.42, "bass", 0.62, drive=2.2)
        # arps / stabs
        if phase == 2 or b >= 4:
            for k in range(16):
                m = cn[[0, 1, 2, 1][k % 4]] + 12 + (12 if k % 8 == 6 else 0)
                play(mx, t0 + k * beat * 0.25, m, beat * 0.2, "square", 0.15 if phase == 1 else 0.22, cutoff=2800, duty=0.25)
        if b % 2 == 1:
            t0s = t0 + 2 * beat
            for k in range(4):
                play(mx, t0s + k * beat * 0.25, root + 12 + k * 3, beat * 0.22, "brass", 0.34)
        # drums
        for k in range(16):
            tt = t0 + k * beat * 0.25
            if k % 4 == 0 or k in (6, 14) or (phase == 2 and k in (10, 11)):
                mx.add(tt, d_kick(0.2, f0=140, f1=44), 0.5 if k % 8 == 0 else 0.36)
            if k in (4, 12):
                mx.add(tt, d_snare(0.17), 0.44)
            if k in (15,) and b % 4 == 3:
                mx.add(tt, d_snare(0.1), 0.3); mx.add(tt + beat * 0.125, d_snare(0.1), 0.34)
            mx.add(tt, d_hat(0.035), 0.18 if k % 2 == 0 else 0.1)
            if phase == 2 and k % 8 == 4:
                mx.add(tt, d_hat(0.15, open_=True), 0.22)
        if b % 8 == 0:
            mx.add(t0, d_crash(1.8), 0.34)
        if b % 8 == 4:
            mx.add(t0, d_tom(64, 0.6), 0.4)
    # lead melody: aggressive saw/brass over 16 bars
    lead = [(7, 1.5), (6, 0.5), (4, 1), (0, 1), (2, 1), (3, 0.5), (4, 0.5), (7, 1), (9, 1), (8, 0.5), (7, 0.5), (4, 1), (6, 1), (7, 0.5), (4, 0.5), (2, 1),
            (4, 1), (7, 0.5), (8, 0.5), (9, 1), (11, 1.5), (10, 0.5), (9, 1), (8, 1), (7, 0.5), (6, 0.5), (4, 1), (6, 1), (7, 1), (9, 1.5), (11, 0.5), (12, 1), (11, 1), (9, 1), (7, 2)]
    mel = melody_from(52, [p[0] for p in lead], octave=1, scale=(0, 2, 3, 5, 7, 8, 10))
    tm = 0.0
    for m, (d, beats) in zip(mel, lead):
        du = beats * beat
        if phase == 1:
            play(mx, tm, m + 12, du * 0.9, "saw", 0.30, cutoff=3200, detune=0.006, release=0.05)
            play(mx, tm, m, du * 0.9, "brass", 0.34)
        else:
            play(mx, tm, m + 12, du * 0.9, "saw", 0.30, cutoff=4200, detune=0.008, release=0.05)
            play(mx, tm, m + 24, du * 0.9, "square", 0.13, cutoff=3600, duty=0.3)
            play(mx, tm, m, du * 0.9, "brass", 0.42)
            play(mx, tm, m + 12, du * 1.1, "choir", 0.2)
        tm += du
        if tm >= total - 0.05:
            break
    mx.echo((0.18, 0.29), (0.15, 0.08))
    return mx.out(0.86)


def theme_ending():
    """Hopeful piano + strings + bells finale (C major, 80 bpm, 24 s)."""
    bpm = 80.0; beat = 60 / bpm; bars = 8; total = bars * 4 * beat
    mx = Mix(total)
    prog = [(48, "M"), (43, "M"), (45, "m"), (41, "M"), (48, "M"), (52, "M"), (41, "M"), (43, "M")]
    for b, (root, kind) in enumerate(prog):
        t0 = b * 4 * beat
        cn = chord_notes(root, kind)
        pad_chord(mx, t0, root, kind, 4 * beat + 0.5, "pad", 0.34, cutoff=1400, attack=0.5, release=0.7)
        pad_chord(mx, t0, root + 12, kind, 4 * beat + 0.5, "choir", 0.18, attack=0.5, release=0.7)
        notes = [cn[0], cn[1], cn[2], cn[0] + 12, cn[1] + 12, cn[2] + 12, cn[0] + 24, cn[2] + 12]
        arp(mx, t0, notes, beat * 0.5, beat * 1.6, "piano", 0.5, bright=1.0)
    mel = [(76, 1), (79, 1), (84, 1.5), (83, 0.5), (79, 1), (76, 1), (77, 1), (81, 1), (84, 2), (83, 1), (79, 1), (81, 2), (76, 1), (79, 1), (84, 1), (88, 2), (86, 1), (84, 1), (83, 1), (86, 1), (88, 2), (84, 1), (83, 1), (79, 2)]
    tm = 0.0
    for m, beats in mel:
        d = beats * beat
        play(mx, tm, m, d * 1.8, "piano", 0.62, bright=1.0)
        play(mx, tm, m + 12, d * 2.2, "bell", 0.24)
        tm += d
    for i, m in enumerate((72, 76, 79, 84)):
        play(mx, i * 4 * beat, m, 3.5, "choir", 0.26)
    mx.echo((0.33, 0.5, 0.74), (0.24, 0.15, 0.09))
    return mx.out(0.84)


def theme_piano():
    """Intimate LYRA piano solo (24 s, F minor / Ab major colours)."""
    bpm = 72.0; beat = 60 / bpm; bars = 8; total = bars * 4 * beat
    mx = Mix(total)
    prog = [(53, "m"), (56, "M"), (51, "M"), (48, "M"), (53, "m"), (56, "M"), (46, "M"), (48, "M")]
    for b, (root, kind) in enumerate(prog):
        t0 = b * 4 * beat
        cn = chord_notes(root, kind)
        for i, off in enumerate((0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5)):
            if i == 0:
                m = root - 12
            elif i % 2 == 1:
                m = cn[1] + 12
            elif i == 2:
                m = cn[2] + 12
            elif i == 4:
                m = cn[0] + 24
            else:
                m = cn[i % 3] + 12
            play(mx, t0 + off * beat, m, 1.8, "piano", 0.52 if i in (0, 4) else 0.4, bright=0.9)
    mel = [(72, 1.5), (75, 0.5), (77, 1), (72, 1), (70, 1), (72, 1), (68, 2), (75, 1), (77, 1), (79, 1.5), (77, 0.5), (75, 1), (72, 1), (70, 2), (67, 1), (68, 1), (72, 1), (75, 1), (77, 1), (79, 1), (77, 2), (75, 1), (72, 1), (70, 2)]
    tm = 0.0
    for m, beats in mel:
        play(mx, tm, m + 12, beats * beat * 1.7, "piano", 0.5, bright=1.0)
        play(mx, tm, m, beats * beat * 1.5, "piano", 0.34, bright=0.85)
        tm += beats * beat
    mx.echo((0.3, 0.46, 0.69), (0.22, 0.14, 0.08))
    return mx.out(0.8)


# ---------------------------------------------------------------------------
# AMBIENCE LOOPS (8 s each)
# ---------------------------------------------------------------------------
def ambience(key):
    dur = 8.0; n = int(dur * SR); t = tarr(n)
    x = np.zeros(n, dtype=np.float32)
    if key == "forgotten":
        wind = lowpass(noise(n), 420) * (0.55 + 0.45 * np.sin(2 * np.pi * 0.125 * t))
        x += wind * 0.5 + lowpass(noise(n), 180) * 0.3
        # distant bell every 4 s
        for k in range(2):
            b = i_bell(mtof(57), 2.5, 0.22); s = int(k * 4 * SR); x[s:s + len(b)] += b[: n - s]
    elif key == "forest":
        wind = lowpass(noise(n), 900) * (0.4 + 0.3 * np.sin(2 * np.pi * 0.25 * t + 1))
        x += wind * 0.35 + highpass(noise(n), 3000) * 0.05 * (0.5 + 0.5 * np.sin(2 * np.pi * 0.5 * t))
        for k in range(10):  # birds
            f = rng.uniform(1800, 3200); d = rng.uniform(0.05, 0.11); s0 = rng.uniform(0, dur - 0.3)
            s = int(s0 * SR); m = int(d * SR); tt = tarr(m)
            chirp = np.sin(2 * np.pi * (f + 1400 * tt / d) * tt) * np.sin(np.pi * tt / d) ** 2
            x[s:s + m] += chirp.astype(np.float32) * 0.16
    elif key == "depths":
        rumble = lowpass(noise(n), 120) * 0.8 + 0.3 * np.sin(2 * np.pi * 42 * t + 0.6 * np.sin(2 * np.pi * 0.25 * t))
        x += rumble * 0.5
        for k in range(90):  # crackle
            s = int(rng.uniform(0, dur - 0.12) * SR); m = int(rng.uniform(0.01, 0.05) * SR)
            x[s:s + m] += (highpass(noise(m), 2000) * np.exp(-tarr(m) * rng.uniform(60, 160))).astype(np.float32) * rng.uniform(0.15, 0.5)
    elif key == "frozen":
        wind = lowpass(noise(n), 700) * (0.45 + 0.35 * np.sin(2 * np.pi * 0.125 * t)) + highpass(noise(n), 2500) * 0.06
        x += wind * 0.42
        for k in range(12):  # ice chimes
            f = mtof(rng.choice([78, 81, 83, 86, 90, 93])); b = i_bell(f, 1.8, 0.16)
            s = int(rng.uniform(0, dur - 0.2) * SR); m = min(len(b), n - s); x[s:s + m] += b[:m]
    elif key == "drowned":
        hum = lowpass(noise(n), 260) * (0.5 + 0.3 * np.sin(2 * np.pi * 0.125 * t)) + 0.2 * np.sin(2 * np.pi * 55 * t + 2 * np.sin(2 * np.pi * 0.25 * t))
        x += hum * 0.42
        for k in range(22):  # bubbles
            s0 = rng.uniform(0, dur - 0.5); m = int(rng.uniform(0.08, 0.3) * SR); tt = tarr(m)
            f0 = rng.uniform(300, 700); fr = f0 * (1 + 2.2 * tt / (m / SR))
            bub = np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.sin(np.pi * tt / (m / SR)) ** 2
            s = int(s0 * SR); x[s:s + m] += bub.astype(np.float32) * 0.12
    elif key == "fractured":
        base = lowpass(noise(n), 300) * 0.35 + 0.18 * np.sin(2 * np.pi * 66 * t) * np.sign(np.sin(2 * np.pi * 0.25 * t))
        x += base
        for k in range(26):  # glitch bleeps
            s0 = rng.uniform(0, dur - 0.2); m = int(rng.uniform(0.02, 0.09) * SR); tt = tarr(m)
            f = rng.uniform(500, 2600)
            g = np.sign(np.sin(2 * np.pi * f * tt)) * 0.5 * np.sin(np.pi * tt / (m / SR))
            s = int(s0 * SR); x[s:s + m] += lowpass(g.astype(np.float32), 2400) * 0.11
    else:  # lasthour clock ticking + low hum
        x += (0.24 * np.sin(2 * np.pi * 49 * t) + lowpass(noise(n), 200) * 0.3 * np.sin(2 * np.pi * 0.125 * t))
        for k in range(16):  # tick / tock
            s = int(k * 0.5 * SR); tt = tarr(int(0.05 * SR))
            f = 2100 if k % 2 == 0 else 1500
            tick = (np.sin(2 * np.pi * f * tt) * np.exp(-tt * 140) + 0.4 * highpass(noise(len(tt)), 3000) * np.exp(-tt * 180))
            x[s:s + len(tt)] += tick.astype(np.float32) * 0.24
    # gentle crossfade loop ends
    fade = int(0.35 * SR)
    x[:fade] *= np.linspace(0, 1, fade); x[-fade:] *= np.linspace(1, 0, fade)
    return np.tanh(x / (np.max(np.abs(x)) + 1e-9) * 1.1) * 0.55


# ---------------------------------------------------------------------------
# SFX
# ---------------------------------------------------------------------------
def sweep(f0, f1, dur, kind="sine", vol=1.0, curve=1.0):
    n = int(dur * SR); t = tarr(n)
    fr = f0 + (f1 - f0) * (t / dur) ** curve
    ph = 2 * np.pi * np.cumsum(fr) / SR
    if kind == "sine":
        x = np.sin(ph)
    elif kind == "saw":
        x = 2 * ((ph / (2 * np.pi)) % 1.0) - 1
    elif kind == "square":
        x = np.sign(np.sin(ph))
    else:
        x = np.sin(ph)
    return (x * vol).astype(np.float32)


def noise_burst(dur, lo=None, hi=None, vol=1.0, decay=18.0, attack=0.003):
    n = int(dur * SR)
    x = noise(n)
    if lo:
        x = highpass(x, lo)
    if hi:
        x = lowpass(x, hi)
    return (x * env_perc(n, attack, decay) * vol).astype(np.float32)


def mixs(*parts):
    """parts: (offset_seconds, array, gain)."""
    end = max(int(o * SR) + len(a) for o, a, g in parts)
    out = np.zeros(end, dtype=np.float32)
    for o, a, g in parts:
        s = int(o * SR)
        out[s:s + len(a)] += a[: max(0, len(out) - s)] * gait(g) if False else a[: len(out) - s] * g
    return out


def gait(g):
    return g


def sfx_all():
    S = {}

    def put(name, sig, peak=0.9):
        m = np.max(np.abs(sig)) + 1e-9
        S[name] = (sig / m * peak).astype(np.float32)

    # sword swings
    for i, (f0, f1) in enumerate(((900, 2200), (1100, 2600), (700, 1900))):
        n = int(0.17 * SR); t = tarr(n)
        sw = highpass(noise(n), 500) * np.sin(np.pi * np.minimum(1, t / 0.17)) ** 1.5 * (0.6 + 0.4 * np.sin(2 * np.pi * 40 * t))
        sw = lowpass(sw, f1)
        put(f"sfx_swing_{i + 1}", mixs((0, sw, 0.9), (0.02, sweep(f0, f1, 0.1, "sine", 0.25), 1.0), (0.0, i_bell(mtof(84 + i * 2), 0.12, 0.3), 0.5)))
    put("sfx_hit", mixs((0, noise_burst(0.14, 300, 3000, 1.0, 34), 1.0), (0, d_kick(0.14, 0.9, 200, 70), 1.0), (0.005, sweep(900, 380, 0.12, "square", 0.3), 0.7), (0.01, i_bell(mtof(88), 0.2, 0.5), 0.5)))
    put("sfx_hit_heavy", mixs((0, noise_burst(0.24, 180, 2600, 1.0, 20), 1.0), (0, d_kick(0.28, 1.0, 170, 48), 1.2), (0.01, i_bell(mtof(76), 0.4, 0.5), 0.6), (0.02, noise_burst(0.2, 3500, None, 0.5, 16), 0.5)))
    # movement
    put("sfx_jump", mixs((0, sweep(260, 560, 0.13, "sine", 0.8), 1.0), (0, sweep(520, 1120, 0.11, "tri", 0.3), 0.6), (0, noise_burst(0.06, 800, 3000, 0.3, 50), 0.5)))
    put("sfx_double_jump", mixs((0, sweep(420, 880, 0.14, "sine", 0.8), 1.0), (0.03, sweep(880, 1500, 0.12, "sine", 0.4), 0.6), (0.02, i_bell(mtof(88), 0.28, 0.4), 0.7)))
    n = int(0.06 * SR)
    put("sfx_land", mixs((0, d_kick(0.1, 0.8, 110, 55), 1.0), (0, noise_burst(0.06, 200, 1400, 0.5, 45), 0.6)))
    n = int(0.2 * SR); tt = tarr(n)
    dash = highpass(noise(n), 900) * env_perc(n, 0.03, 10) * (0.6 + 0.4 * np.sin(2 * np.pi * 60 * tt))
    put("sfx_dash", mixs((0, lowpass(dash.astype(np.float32), 4200), 1.0), (0, sweep(700, 260, 0.16, "sine", 0.3), 0.8)))
    # player state
    put("sfx_hurt", mixs((0, sweep(340, 110, 0.26, "saw", 0.6), 1.0), (0, noise_burst(0.16, 250, 2200, 0.8, 22), 0.9), (0.02, sweep(200, 90, 0.2, "square", 0.25), 0.5)))
    put("sfx_death", mixs(*[(i * 0.11, i_bell(mtof(m), 0.7, 0.5), 0.8) for i, m in enumerate((69, 65, 62, 57, 50))], (0, lowpass(noise(0.9 * SR if False else int(0.9 * SR)), 300) * env_perc(int(0.9 * SR), 0.1, 3.5), 0.7)))
    put("sfx_respawn", mixs(*[(i * 0.07, i_bell(mtof(m), 0.6, 0.5), 0.8) for i, m in enumerate((57, 62, 65, 69, 74, 81))], (0, sweep(180, 720, 0.6, "sine", 0.3, 1.6), 0.7), (0.2, i_choir(mtof(57), 0.7, 0.5), 0.6)))
    put("sfx_potion", mixs((0, sweep(320, 760, 0.12, "sine", 0.6, 1.5), 0.9), (0.13, sweep(380, 900, 0.12, "sine", 0.6, 1.5), 0.9), (0.26, sweep(460, 1100, 0.14, "sine", 0.6, 1.5), 0.9), (0.34, i_bell(mtof(84), 0.4, 0.5), 0.7), (0.36, i_bell(mtof(88), 0.4, 0.45), 0.6)))
    # pickups
    put("sfx_coin", mixs((0, i_square(mtof(83), 0.06, 0.6, 0.25, cutoff=5000), 1.0), (0.06, i_square(mtof(88), 0.16, 0.6, 0.25, cutoff=5000), 1.0)))
    put("sfx_pickup_energy", mixs((0, i_sine(mtof(74), 0.1, 0.6), 0.8), (0.07, i_sine(mtof(81), 0.1, 0.6), 0.8), (0.14, i_bell(mtof(86), 0.35, 0.5), 0.8), (0.05, sweep(500, 1800, 0.25, "sine", 0.2), 0.6)))
    put("sfx_pickup_item", mixs(*[(i * 0.07, i_bell(mtof(m), 0.5, 0.55), 0.85) for i, m in enumerate((76, 79, 83, 88))], (0, sweep(300, 1200, 0.3, "sine", 0.2, 1.4), 0.5)))
    put("sfx_chest", mixs((0, lowpass(noise(0.3 * SR if False else int(0.3 * SR)), 900) * env_perc(int(0.3 * SR), 0.05, 8) * (0.5 + 0.5 * np.sin(2 * np.pi * 28 * tarr(int(0.3 * SR)))), 0.9), (0.22, d_kick(0.18, 0.6, 150, 70), 0.7), (0.3, i_bell(mtof(79), 0.5, 0.5), 0.8), (0.38, i_bell(mtof(84), 0.5, 0.5), 0.8), (0.46, i_bell(mtof(88), 0.7, 0.55), 0.9)))
    put("sfx_save", mixs((0, i_choir(mtof(57), 1.3, 0.6, attack=0.15), 0.8), (0, i_choir(mtof(64), 1.3, 0.45, attack=0.15), 0.7), (0, i_choir(mtof(69), 1.3, 0.4, attack=0.2), 0.6), (0.1, i_bell(mtof(81), 1.2, 0.5), 0.7), (0.25, i_bell(mtof(88), 1.0, 0.45), 0.6)))
    n = int(0.95 * SR); tt = tarr(n)
    port = lowpass(noise(n), 1600) * env_perc(n, 0.3, 4) * (0.5 + 0.5 * np.sin(2 * np.pi * 8 * tt)) + 0.5 * np.sin(2 * np.pi * np.cumsum(160 + 260 * tt / 0.95) / SR) * np.sin(np.pi * tt / 0.95)
    put("sfx_portal", mixs((0, port.astype(np.float32), 0.9), (0.4, i_bell(mtof(76), 0.7, 0.5), 0.6), (0.5, i_bell(mtof(83), 0.7, 0.5), 0.6)))
    put("sfx_denied", mixs((0, i_square(150, 0.1, 0.5, 0.5, cutoff=900), 1.0), (0.13, i_square(120, 0.14, 0.5, 0.5, cutoff=800), 1.0)))
    # abilities
    put("sfx_freeze", mixs((0, noise_burst(0.35, 2500, None, 0.9, 14), 0.9), (0, sweep(2400, 500, 0.4, "sine", 0.35, 0.7), 0.8), *[(0.04 + i * 0.05, i_bell(mtof(m), 0.5, 0.45), 0.75) for i, m in enumerate((93, 89, 86, 81, 76))], (0.1, noise_burst(0.25, 4000, None, 0.5, 16), 0.6)))
    put("sfx_rewind", mixs((0, sweep(180, 1400, 0.5, "sine", 0.35, 1.8), 0.85), (0.05, i_bell(mtof(81), 0.6, 0.5), 0.7), (0.15, i_bell(mtof(76), 0.6, 0.5), 0.7), (0.25, i_bell(mtof(69), 0.8, 0.5), 0.75), (0, sweep(1400, 300, 0.6, "tri", 0.2, 0.8), 0.6)))
    put("sfx_break", mixs((0, d_kick(0.5, 1.0, 170, 36), 1.2), (0, noise_burst(0.4, 120, 3200, 1.0, 12), 1.0), (0.02, noise_burst(0.35, 3500, None, 0.7, 18), 0.7), (0.05, sweep(600, 130, 0.35, "saw", 0.35), 0.7), (0.1, i_bell(mtof(77), 0.4, 0.4), 0.5)))
    put("sfx_shift", mixs((0, sweep(1400, 260, 0.32, "sine", 0.4, 0.6), 0.8), (0, lowpass(highpass(noise(int(0.35 * SR)), 700), 3000) * env_perc(int(0.35 * SR), 0.02, 9), 0.8), (0.04, i_square(mtof(88), 0.04, 0.4, 0.3, cutoff=5000), 0.6), (0.12, i_square(mtof(93), 0.04, 0.4, 0.3, cutoff=5000), 0.55), (0.2, i_square(mtof(86), 0.06, 0.4, 0.3, cutoff=5000), 0.5)))
    put("sfx_ability_ready", mixs((0, i_bell(mtof(88), 0.16, 0.55), 0.8), (0.07, i_bell(mtof(93), 0.2, 0.55), 0.8)))
    # enemies / bosses
    put("sfx_enemy_hit", mixs((0, noise_burst(0.08, 500, 3400, 0.9, 50), 0.9), (0, sweep(420, 170, 0.1, "saw", 0.45), 0.8), (0, d_kick(0.1, 0.6, 220, 90), 0.7)))
    put("sfx_enemy_die", mixs((0, noise_burst(0.3, 200, 2600, 0.9, 15), 0.9), (0, sweep(520, 70, 0.4, "saw", 0.5, 0.8), 0.9), (0.1, i_bell(mtof(74), 0.4, 0.4), 0.6), (0.18, i_bell(mtof(69), 0.45, 0.4), 0.55)))
    # boss roar (growl)
    n = int(1.3 * SR); tt = tarr(n)
    growl = (2 * ((np.cumsum(62 + 16 * np.sin(2 * np.pi * 3.1 * tt) + 10 * np.exp(-tt * 3)) / SR) % 1) - 1) + 0.5 * noise(n)
    growl = np.tanh(lowpass(growl.astype(np.float32), 950) * 2.2) * env_adsr(n, 0.08, 0.3, 0.8, 0.5)
    put("sfx_boss_roar", growl, 0.95)
    put("sfx_boss_slam", mixs((0, d_kick(0.7, 1.0, 190, 32), 1.3), (0, noise_burst(0.5, 80, 2200, 1.0, 9), 1.0), (0.06, noise_burst(0.45, 1800, 6000, 0.6, 12), 0.6), (0.1, d_tom(60, 0.4), 0.6)))
    put("sfx_boss_projectile", mixs((0, sweep(1500, 420, 0.24, "square", 0.35, 0.7), 0.9), (0, sweep(2200, 700, 0.2, "sine", 0.35), 0.7), (0, noise_burst(0.12, 1500, None, 0.4, 30), 0.5)))
    n = int(1.4 * SR); tt = tarr(n)
    riser = sweep(120, 900, 1.4, "saw", 0.45, 2.2) * (tt / 1.4) ** 1.5
    put("sfx_boss_phase", mixs((0, riser.astype(np.float32), 0.9), (0, lowpass(noise(n), 2800) * (tt / 1.4) ** 1.2 * 0.45, 0.7), (1.28, d_kick(0.6, 1.0, 180, 34), 1.2), (1.28, d_crash(1.3), 0.9), (0.1, growl[: int(1.0 * SR)], 0.6)))
    put("sfx_boss_die", mixs((0, d_kick(0.9, 1.0, 160, 28), 1.3), (0, noise_burst(1.2, 60, 2600, 1.0, 3.2), 1.0), (0.1, noise_burst(0.9, 2500, None, 0.6, 5), 0.6), *[(0.15 + i * 0.16, i_choir(mtof(m), 0.7, 0.55), 0.8) for i, m in enumerate((69, 65, 62, 57, 53, 50))], (0.5, d_crash(1.8), 0.7)))
    put("sfx_boss_nova", mixs((0, sweep(180, 1200, 0.5, "sine", 0.4, 1.5), 0.8), (0.05, d_kick(0.5, 1.0, 200, 36), 1.2), (0.05, noise_burst(0.6, 200, 4200, 0.8, 7), 0.9), (0.1, i_bell(mtof(74), 0.6, 0.45), 0.6)))
    # world
    n = int(0.9 * SR); tt = tarr(n)
    rumble = lowpass(noise(n), 220) * env_perc(n, 0.1, 4.5) * (0.6 + 0.4 * np.sin(2 * np.pi * 17 * tt))
    put("sfx_gate_open", mixs((0, rumble.astype(np.float32), 1.0), (0.3, i_bell(mtof(81), 0.6, 0.5), 0.6), (0.42, i_bell(mtof(86), 0.6, 0.5), 0.6), (0.5, i_choir(mtof(62), 0.8, 0.4), 0.6)))
    put("sfx_break_wall", mixs((0, d_kick(0.32, 1.0, 170, 44), 1.1), (0, noise_burst(0.45, 160, 3600, 1.0, 11), 1.0), (0.04, noise_burst(0.4, 3200, None, 0.7, 14), 0.7), (0.12, d_tom(80, 0.25), 0.5)))
    # UI
    put("sfx_ui_move", i_square(mtof(88), 0.045, 0.5, 0.25, cutoff=4200), 0.65)
    put("sfx_ui_select", mixs((0, i_square(mtof(83), 0.06, 0.5, 0.3, cutoff=4600), 0.8), (0.055, i_bell(mtof(88), 0.22, 0.5), 0.9)), 0.8)
    put("sfx_ui_back", mixs((0, i_square(mtof(74), 0.06, 0.5, 0.3, cutoff=3600), 0.8), (0.05, i_square(mtof(69), 0.1, 0.5, 0.3, cutoff=3200), 0.8)), 0.75)
    n = int(0.26 * SR); tt = tarr(n)
    swoosh = lowpass(highpass(noise(n), 800), 3600) * np.sin(np.pi * tt / 0.26) ** 1.5
    put("sfx_ui_open", mixs((0, swoosh.astype(np.float32), 0.8), (0.08, i_bell(mtof(86), 0.3, 0.45), 0.8)), 0.8)
    put("sfx_ui_close", mixs((0, swoosh[::-1].astype(np.float32), 0.7), (0.0, i_bell(mtof(79), 0.25, 0.4), 0.7)), 0.75)
    return S


def main():
    os.makedirs(OUT, exist_ok=True)
    total = 0
    print("music ...", flush=True)
    tracks = {
        "music_menu": theme_menu, "music_ending": theme_ending, "music_piano_lyra": theme_piano,
        "music_boss": lambda: theme_boss(1), "music_boss_p2": lambda: theme_boss(2),
    }
    for k in ("forgotten", "forest", "depths", "frozen", "drowned", "fractured", "lasthour"):
        tracks[f"music_{k}"] = (lambda kk=k: theme_region(kk))
    for name, fn in tracks.items():
        p = write_wav(name + ".wav", fn())
        total += 1
        print("  ", name, round(os.path.getsize(p) / 1024), "KB", flush=True)
    print("ambience ...", flush=True)
    for k in ("forgotten", "forest", "depths", "frozen", "drowned", "fractured", "lasthour"):
        p = write_wav(f"amb_{k}.wav", ambience(k)); total += 1
        print("  ", f"amb_{k}", round(os.path.getsize(p) / 1024), "KB", flush=True)
    print("sfx ...", flush=True)
    S = sfx_all()
    for name, sig in S.items():
        # small fade-out to avoid clicks
        f = min(len(sig), 200); sig[-f:] *= np.linspace(1, 0, f, dtype=np.float32)
        write_wav(name + ".wav", sig); total += 1
    print(f"audio done: {total} files in {OUT}")


if __name__ == "__main__":
    main()
