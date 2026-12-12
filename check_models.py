"""Test the two ShishuVaani TFLite models on REAL clips.

Usage:  python check_models.py  <folder_of_cry_wavs>  <folder_of_not_cry_wavs>
Run it in Colab (tensorflow is already there) or locally after: pip install ai-edge-litert scipy numpy
Use the SAME preprocessing you used when training. This script uses a plain 64x94 log-mel
of the loudest 3 seconds; change logmel() if your training used noise reduction or other settings.
"""
import sys, glob, os
import numpy as np
import scipy.signal as signal
import scipy.io.wavfile as wavfile
try:
    from ai_edge_litert.interpreter import Interpreter
except ImportError:
    try:
        from tflite_runtime.interpreter import Interpreter
    except ImportError:
        from tensorflow.lite.python.interpreter import Interpreter

CLASSES = ['Hungry', 'Pain', 'Sleepy', 'Discomfort']

def mel_bank(sr=16000, n_fft=1024, n_mels=64):
    mm = 2595.0 * np.log10(1.0 + (sr / 2) / 700.0)
    hz = 700.0 * (10.0 ** (np.linspace(0, mm, n_mels + 2) / 2595.0) - 1.0)
    b = np.floor((n_fft + 1) * hz / sr).astype(int)
    fb = np.zeros((n_mels, n_fft // 2 + 1))
    for i in range(1, n_mels + 1):
        l, c, r = b[i - 1], b[i], b[i + 1]
        for j in range(l, c): fb[i - 1, j] = (j - l) / (c - l)
        for j in range(c, r): fb[i - 1, j] = (r - j) / (r - c)
    return fb
FB = mel_bank()

def logmel(path):
    sr, y = wavfile.read(path)
    if y.ndim > 1: y = y.mean(axis=1)
    y = y.astype(np.float32) / (np.iinfo(y.dtype).max if y.dtype.kind == 'i' else 1.0)
    if sr != 16000: y = signal.resample(y, int(len(y) * 16000 / sr))
    W = 48000
    if len(y) > W:   # loudest 3 seconds
        starts = range(0, len(y) - W + 1, 8000)
        s = max(starts, key=lambda s: float(np.sum(y[s:s + W] ** 2)))
        y = y[s:s + W]
    y = np.pad(y, (0, W - len(y)))
    _, _, S = signal.stft(y, fs=16000, nperseg=1024, noverlap=512)
    l = 10 * np.log10(np.maximum(FB @ (np.abs(S) ** 2), 1e-10))
    l = (l - l.min()) / (l.max() - l.min() + 1e-8)
    return np.pad(l, ((0, 0), (0, max(0, 94 - l.shape[1]))))[:, :94].astype(np.float32)

def load(p):
    it = Interpreter(model_path=p); it.allocate_tensors(); return it

def run(it, x):
    it.set_tensor(it.get_input_details()[0]['index'], x[None, :, :, None]); it.invoke()
    return {tuple(d['shape'])[-1]: it.get_tensor(d['index'])[0].copy() for d in it.get_output_details()}

if __name__ == '__main__':
    cry_dir, non_dir = sys.argv[1], sys.argv[2]
    here = os.path.dirname(os.path.abspath(__file__))
    s1 = load(os.path.join(here, 'stage1_gatekeeper_quant.tflite'))
    s2 = load(os.path.join(here, 'stage2_student_crnn_distilled.tflite'))
    cry = sorted(glob.glob(os.path.join(cry_dir, '*.wav'))); non = sorted(glob.glob(os.path.join(non_dir, '*.wav')))
    p_cry = np.array([run(s1, logmel(f))[1][0] for f in cry])
    p_non = np.array([run(s1, logmel(f))[1][0] for f in non])
    print(f"STAGE 1  cry files: {len(cry)}  mean prob {p_cry.mean():.3f}   not-cry files: {len(non)}  mean prob {p_non.mean():.3f}")
    print(f"  cry detected correctly : {(p_cry >= .5).mean()*100:.1f}%")
    print(f"  not-cry rejected       : {(p_non < .5).mean()*100:.1f}%   <- if this is near 0, the gatekeeper is not working")
    out = np.array([run(s2, logmel(f))[4] for f in cry])
    pred = out.argmax(1)
    print("STAGE 2  predicted class counts on cry files:")
    for i, c in enumerate(CLASSES):
        print(f"  {c:11s} {int((pred == i).sum()):4d}   mean logit {out[:, i].mean():6.2f}")
    print("If one class takes almost all predictions, the model is guessing the majority class.")