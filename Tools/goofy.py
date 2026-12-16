"""Turns a plain reading into a cartoon one: pitch up, bigger swoops, a wobble, a smaller mouth."""
import numpy as np, pyworld as pw
def goofy(x, fs, pitch, swoop, mouth, wobble=0.0, rate=6.5, slow=1.0, rise=0.0):
    x = np.asarray(x, 'float64'); f0, t = pw.harvest(x, fs, f0_floor=60, f0_ceil=400); sp = pw.cheaptrick(x, f0, t, fs); ap = pw.d4c(x, f0, t, fs)
    v = f0 > 0
    if v.any():
        mean = np.exp(np.log(f0[v]).mean()); s = np.arange(len(f0)) * .005
        shaped = mean * pitch * (np.maximum(f0, 1) / mean) ** swoop
        shaped *= 1 + wobble * np.sin(2 * np.pi * rate * s); shaped *= 1 + rise * np.clip((s - s[v][-1] + .35) / .35, 0, 1)
        f0 = np.where(v, np.clip(shaped, 70, 700), 0)
    n = sp.shape[1]; src = np.arange(n) / mouth
    warp = lambda m: np.stack([np.interp(src, np.arange(n), r) for r in m])
    return pw.synthesize(f0, warp(sp).copy(order='C'), np.clip(warp(ap), 0, 1).copy(order='C'), fs, frame_period=5.0 * slow)
STYLES = {'silly': dict(pitch=1.7, swoop=1.7, mouth=1.12, wobble=.035), 'squeaky': dict(pitch=2.3, swoop=1.4, mouth=1.25, wobble=.02),
          'wobbly': dict(pitch=1.75, swoop=1.5, mouth=1.1, wobble=.09, rate=7.5), 'dopey': dict(pitch=1.25, swoop=2.1, mouth=1.02, wobble=.03, slow=1.12, rise=.25)}
