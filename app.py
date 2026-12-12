import os
import struct
import numpy as np
import scipy.signal as signal
import scipy.io.wavfile as wavfile
import streamlit as st

st.set_page_config(page_title="ShishuVaani", page_icon="👶", layout="centered",
                   initial_sidebar_state="collapsed")

# ------------------------------------------------------------------ THEME
INDIGO, MARIGOLD, BG, INK = "#2B3A8C", "#F7A81B", "#F5F6FB", "#1E2340"
CLASSES = ['Hungry', 'Pain', 'Sleepy', 'Discomfort']
EMOJIS = {'Hungry': '🍼', 'Pain': '🩹', 'Sleepy': '😴', 'Discomfort': '😣'}
COLORS = {'Hungry': '#E08E00', 'Pain': '#D6455D', 'Sleepy': '#6D5BD0', 'Discomfort': '#178F7A'}

st.markdown(f"""
<style>
#MainMenu, footer, header, [data-testid="stSidebar"], [data-testid="collapsedControl"] {{display:none !important;}}
html, body, [class*="css"], .stApp {{font-family:"Nirmala UI","Segoe UI","Noto Sans Devanagari",Roboto,sans-serif;}}
.stApp {{background:{BG}; color:{INK};}}
.block-container {{max-width:640px; padding:0 1rem 3rem 1rem;}}
.hero {{background:{INDIGO}; color:#fff; margin:0 -1rem 1.2rem -1rem; padding:1.6rem 1.4rem 1.4rem 1.4rem;
        border-radius:0 0 28px 28px;}}
.hero h1 {{margin:0; font-size:2rem; font-weight:800; color:#fff;}}
.hero p {{margin:.3rem 0 0 0; font-size:1.02rem; opacity:.92;}}
.sec {{font-size:1.15rem; font-weight:700; margin:1.3rem 0 .5rem 0; color:{INK};}}
.card {{background:#fff; border-radius:20px; padding:1.1rem 1.2rem; box-shadow:0 2px 10px rgba(30,35,64,.07);
        margin:.6rem 0;}}
.result {{display:flex; align-items:center; gap:1rem;}}
.bubble {{font-size:3rem; width:5rem; height:5rem; border-radius:50%; display:flex; align-items:center;
          justify-content:center; flex:none;}}
.small {{font-size:.95rem; color:#5B6080;}}
.big {{font-size:1.7rem; font-weight:800; line-height:1.15;}}
.barrow {{display:flex; align-items:center; gap:.6rem; margin:.45rem 0; font-size:1rem;}}
.barname {{width:8.2rem; flex:none;}}
.bartrack {{flex:1; height:12px; background:#E8EAF4; border-radius:8px; overflow:hidden;}}
.barfill {{height:100%; border-radius:8px;}}
.barpct {{width:3rem; text-align:right; font-weight:700;}}
.tip {{display:flex; gap:.7rem; margin:.5rem 0; font-size:1.05rem; line-height:1.4;}}
.tipn {{flex:none; width:1.7rem; height:1.7rem; border-radius:50%; color:#fff; font-weight:700;
        display:flex; align-items:center; justify-content:center; font-size:.9rem;}}
.warn {{background:#FFF1F1; border-left:6px solid #D6455D; border-radius:14px; padding:.9rem 1rem;
        font-size:.98rem; line-height:1.45; margin-top:1rem;}}
.stButton>button {{width:100%; min-height:3rem; border-radius:14px; font-weight:700; font-size:1.02rem;
                   border:2px solid #D5D9EE; background:#fff; color:{INK};}}
.stButton>button:hover {{border-color:{INDIGO}; color:{INDIGO};}}
.stButton>button[kind="primary"] {{background:{MARIGOLD}; border:none; color:{INK}; min-height:3.4rem; font-size:1.15rem;}}
.stButton>button[kind="primary"]:hover {{background:#FFB93A; color:{INK};}}
.stTabs [data-baseweb="tab"] {{font-size:1.05rem; font-weight:600;}}
[data-testid="stSelectbox"] label p {{font-size:1rem; font-weight:600;}}
</style>
""", unsafe_allow_html=True)

# ------------------------------------------------------------------ TEXT (EN / HI / MR)
LANGS = {"English": "en", "हिन्दी": "hi", "मराठी": "mr"}
T = {
 "tagline": {"en": "Understand your baby's cry, even without internet",
             "hi": "बिना इंटरनेट के अपने शिशु का रोना समझें",
             "mr": "इंटरनेट शिवाय तुमच्या बाळाचे रडणे समजून घ्या"},
 "s1": {"en": "1. When did baby last eat and sleep?", "hi": "1. शिशु ने आखिरी बार कब खाया और सोया?",
        "mr": "१. बाळ शेवटचे केव्हा जेवले आणि झोपले?"},
 "feed": {"en": "Last feed", "hi": "आखिरी बार दूध/खाना", "mr": "शेवटचे दूध/जेवण"},
 "nap": {"en": "Last sleep", "hi": "आखिरी नींद", "mr": "शेवटची झोप"},
 "s2": {"en": "2. Record or upload the cry", "hi": "2. रोने की आवाज़ रिकॉर्ड या अपलोड करें",
        "mr": "२. रडण्याचा आवाज रेकॉर्ड किंवा अपलोड करा"},
 "rec": {"en": "🎙️ Record", "hi": "🎙️ रिकॉर्ड", "mr": "🎙️ रेकॉर्ड"},
 "up": {"en": "📁 Upload", "hi": "📁 अपलोड", "mr": "📁 अपलोड"},
 "reclabel": {"en": "Hold the phone close to baby and record 3-5 seconds",
              "hi": "फ़ोन शिशु के पास रखकर 3-5 सेकंड रिकॉर्ड करें",
              "mr": "फोन बाळाजवळ धरून 3-5 सेकंद रेकॉर्ड करा"},
 "uplabel": {"en": "Choose a .wav file", "hi": ".wav फ़ाइल चुनें", "mr": ".wav फाइल निवडा"},
 "go": {"en": "Understand the cry", "hi": "रोना समझें", "mr": "रडणे समजून घ्या"},
 "silent": {"en": "🔇 Too quiet. Hold the phone closer to baby and try again.",
            "hi": "🔇 आवाज़ बहुत धीमी है। फ़ोन शिशु के पास लाकर फिर कोशिश करें।",
            "mr": "🔇 आवाज खूप कमी आहे. फोन बाळाजवळ धरून पुन्हा प्रयत्न करा."},
 "notcry": {"en": "This doesn't sound like a baby crying. Try again when baby cries.",
            "hi": "यह शिशु के रोने जैसा नहीं लग रहा। शिशु के रोने पर फिर कोशिश करें।",
            "mr": "हे बाळाच्या रडण्यासारखे वाटत नाही. बाळ रडत असताना पुन्हा प्रयत्न करा."},
 "likely": {"en": "Baby may need", "hi": "शिशु को शायद चाहिए", "mr": "बाळाला कदाचित हवे आहे"},
 "unsure": {"en": "Not sure. Try these in order:", "hi": "पक्का नहीं कह सकते। इन्हें क्रम से आज़माएँ:",
            "mr": "नक्की सांगता येत नाही. हे क्रमाने करून पहा:"},
 "lv": {"en": ["Fairly sure", "Probably", "Not sure"], "hi": ["काफ़ी संभावना", "शायद", "पक्का नहीं"],
        "mr": ["बरीच शक्यता", "कदाचित", "नक्की नाही"]},
 "chance": {"en": "How likely each reason is", "hi": "हर वजह की संभावना", "mr": "प्रत्येक कारणाची शक्यता"},
 "try": {"en": "What to try", "hi": "क्या करें", "mr": "काय करावे"},
 "fb": {"en": "Was this right? Tap what it really was. The app learns your baby.",
        "hi": "सही था? असली वजह दबाएँ। ऐप आपके शिशु को सीखता है।",
        "mr": "बरोबर होते का? खरे कारण दाबा. अॅप तुमच्या बाळाला शिकते."},
 "learned": {"en": "✅ Saved. Next time it will understand your baby better.",
             "hi": "✅ सेव हुआ। अगली बार आपके शिशु को बेहतर समझेगा।",
             "mr": "✅ सेव्ह झाले. पुढच्या वेळी तुमच्या बाळाला अधिक चांगले समजेल."},
 "safety": {"en": "⚠️ <b>See a doctor right away</b> if baby has fever (especially under 3 months), trouble breathing, "
                  "bluish lips, refuses feeds, is unusually limp or sleepy, or cries non-stop and cannot be calmed. "
                  "This app is only a helper, not a medical device.",
            "hi": "⚠️ <b>तुरंत डॉक्टर को दिखाएँ</b> अगर शिशु को बुखार (खासकर 3 महीने से छोटे), साँस में तकलीफ़, "
                  "होंठ नीले, दूध न पीना, अजीब सुस्ती या लगातार रोना जो चुप न हो। "
                  "यह ऐप सिर्फ़ मददगार है, इलाज का उपकरण नहीं।",
            "mr": "⚠️ <b>लगेच डॉक्टरांना दाखवा</b> जर बाळाला ताप (विशेषतः 3 महिन्यांखालील), श्वास घेण्यास त्रास, "
                  "ओठ निळे पडणे, दूध न पिणे, असामान्य सुस्ती किंवा शांत न होणारे सतत रडणे असेल. "
                  "हे अॅप फक्त मदतनीस आहे, वैद्यकीय उपकरण नाही."},
 "settings": {"en": "Settings", "hi": "सेटिंग", "mr": "सेटिंग"},
 "reset": {"en": "Forget what the app learned about my baby", "hi": "ऐप ने शिशु के बारे में जो सीखा, मिटाएँ",
           "mr": "अॅपने बाळाबद्दल शिकलेले पुसून टाका"},
 "learnedn": {"en": "Cries learned", "hi": "सीखी हुई आवाज़ें", "mr": "शिकलेले आवाज"},
 "private": {"en": "🔒 Works offline. Your baby's sound stays on this phone.",
             "hi": "🔒 ऑफ़लाइन चलता है। शिशु की आवाज़ इसी फ़ोन में रहती है।",
             "mr": "🔒 ऑफलाइन चालते. बाळाचा आवाज याच फोनमध्ये राहतो."},
}
NAMES = {
 "en": {"Hungry": "Hungry", "Pain": "Pain", "Sleepy": "Sleepy", "Discomfort": "Uncomfortable"},
 "hi": {"Hungry": "भूख", "Pain": "दर्द", "Sleepy": "नींद", "Discomfort": "बेचैनी"},
 "mr": {"Hungry": "भूक", "Pain": "वेदना", "Sleepy": "झोप", "Discomfort": "अस्वस्थता"},
}
TIPS = {
 "Hungry": {
  "en": ["Offer breast or bottle milk.", "Check that baby is feeding well.", "Burp baby gently after feeding."],
  "hi": ["स्तनपान या बोतल से दूध पिलाएँ।", "देखें कि शिशु ठीक से पी रहा है या नहीं।", "दूध के बाद धीरे से डकार दिलाएँ।"],
  "mr": ["स्तनपान किंवा बाटलीने दूध द्या.", "बाळ नीट दूध पित आहे का ते पहा.", "दूध पाजल्यानंतर हळूच ढेकर काढा."]},
 "Pain": {
  "en": ["Check for tight clothes, a pinching nappy, or a hair or thread around fingers and toes.",
         "Hold baby upright and rub the back. For gas, gently massage the tummy clockwise.",
         "If the cry is sharp, high-pitched and will not stop, call your doctor."],
  "hi": ["तंग कपड़े, चुभता डायपर या उँगलियों पर बाल/धागा देखें।",
         "शिशु को सीधा पकड़कर पीठ सहलाएँ। गैस के लिए पेट पर घड़ी की दिशा में हल्की मालिश करें।",
         "रोना तेज़, ऊँचा और लगातार हो तो डॉक्टर को दिखाएँ।"],
  "mr": ["घट्ट कपडे, टोचणारे डायपर किंवा बोटांवर केस/दोरा आहे का ते पहा.",
         "बाळाला सरळ धरून पाठ चोळा. गॅससाठी पोटावर घड्याळाच्या दिशेने हलका मसाज करा.",
         "रडणे तीव्र, कर्कश आणि न थांबणारे असेल तर डॉक्टरांना दाखवा."]},
 "Sleepy": {
  "en": ["Dim the lights and reduce noise.", "Wrap baby lightly in a soft cotton cloth, or hold close and rock gently.",
         "Lay baby down on the back to sleep."],
  "hi": ["रोशनी कम करें और शोर घटाएँ।", "नरम सूती कपड़े में हल्के से लपेटें या गोद में धीरे-धीरे झुलाएँ।",
         "सुलाते समय शिशु को पीठ के बल लिटाएँ।"],
  "mr": ["प्रकाश कमी करा आणि आवाज कमी करा.", "मऊ सुती कापडात हलकेच गुंडाळा किंवा कुशीत घेऊन हळू झुलवा.",
         "झोपवताना बाळाला पाठीवर झोपवा."]},
 "Discomfort": {
  "en": ["Check the nappy and change it if wet or dirty.", "Check if baby feels too hot or too cold, and adjust clothes.",
         "Hold baby close, skin to skin, or rock gently."],
  "hi": ["डायपर/लंगोट देखें, गीला हो तो बदलें।", "देखें कि शिशु को ज़्यादा गर्मी या ठंड तो नहीं, कपड़े ठीक करें।",
         "शिशु को सीने से लगाएँ या हल्के से झुलाएँ।"],
  "mr": ["डायपर/लंगोट तपासा, ओले असल्यास बदला.", "बाळाला जास्त गरम किंवा थंड वाटत नाही ना ते पहा, कपडे नीट करा.",
         "बाळाला छातीशी धरा किंवा हळू झुलवा."]},
}
FEED_OPTS = {"en": ["Just now", "1 hour ago", "2 hours ago", "3 hours ago", "4+ hours ago"],
             "hi": ["अभी-अभी", "1 घंटा पहले", "2 घंटे पहले", "3 घंटे पहले", "4+ घंटे पहले"],
             "mr": ["आत्ताच", "1 तासापूर्वी", "2 तासांपूर्वी", "3 तासांपूर्वी", "4+ तासांपूर्वी"]}
NAP_OPTS = {"en": ["Just woke up", "1 hour ago", "2 hours ago", "3+ hours ago"],
            "hi": ["अभी उठा", "1 घंटा पहले", "2 घंटे पहले", "3+ घंटे पहले"],
            "mr": ["आत्ताच उठले", "1 तासापूर्वी", "2 तासांपूर्वी", "3+ तासांपूर्वी"]}
FEED_HRS, NAP_HRS = [0.25, 1.0, 2.0, 3.0, 4.5], [0.25, 1.0, 2.0, 3.5]

# ------------------------------------------------------------------ STATE
if 'prototypes' not in st.session_state:
    st.session_state.prototypes = np.zeros((4, 128), dtype=np.float32)
if 'proto_n' not in st.session_state:
    st.session_state.proto_n = np.zeros(4, dtype=int)
if 'cal_count' not in st.session_state:
    st.session_state.cal_count = 0
if 'last_emb' not in st.session_state:
    st.session_state.last_emb = None
if 'last_pred' not in st.session_state:
    st.session_state.last_pred = None
if 'status' not in st.session_state:
    st.session_state.status = None
if 'learned' not in st.session_state:
    st.session_state.learned = False

TFLITE_READY = (
    os.path.exists("stage1_gatekeeper_quant.tflite")
    and os.path.exists("stage2_student_crnn_distilled.tflite")
)

# ------------------------------------------------------------------ AUDIO ENGINE (unchanged)
def load_audio_bulletproof(audio_path):
    """
    Zero external dependencies! Reads standard .WAV files AND repairs
    corrupted browser microphone headers by directly parsing the PCM data chunk.
    """
    try:
        sr, y = wavfile.read(audio_path)
        if y.ndim > 1:
            y = np.mean(y, axis=1)
        if y.dtype == np.int16:
            y = y.astype(np.float32) / 32768.0
        elif y.dtype == np.int32:
            y = y.astype(np.float32) / 2147483648.0
        else:
            y = y.astype(np.float32)
        if sr != 16000 and sr > 0:
            y = signal.resample(y, int(len(y) * 16000 / sr))
        return y
    except Exception:
        with open(audio_path, "rb") as f:
            raw_bytes = f.read()

        data_pos = raw_bytes.find(b'data')
        if data_pos != -1 and len(raw_bytes) > data_pos + 8:
            sr = 48000
            if len(raw_bytes) >= 28:
                parsed_sr = struct.unpack('<I', raw_bytes[24:28])[0]
                if 8000 <= parsed_sr <= 96000:
                    sr = parsed_sr
            pcm_bytes = raw_bytes[data_pos + 8:]
            pcm_bytes = pcm_bytes[:len(pcm_bytes) - (len(pcm_bytes) % 2)]
            y = np.frombuffer(pcm_bytes, dtype=np.int16).astype(np.float32) / 32768.0
            if sr != 16000:
                y = signal.resample(y, int(len(y) * 16000 / sr))
            return y

        trimmed = raw_bytes[64: len(raw_bytes) - (len(raw_bytes) % 2)]
        if len(trimmed) < 1000:
            return np.zeros(48000, dtype=np.float32)
        y = np.frombuffer(trimmed, dtype=np.int16).astype(np.float32) / 32768.0
        return signal.resample(y, 48000)

def create_mel_filterbank(sr=16000, n_fft=1024, n_mels=64, fmin=0.0, fmax=8000.0):
    mel_min = 2595.0 * np.log10(1.0 + fmin / 700.0)
    mel_max = 2595.0 * np.log10(1.0 + fmax / 700.0)
    mels = np.linspace(mel_min, mel_max, n_mels + 2)
    hz = 700.0 * (10.0**(mels / 2595.0) - 1.0)
    bins = np.floor((n_fft + 1) * hz / sr).astype(int)
    fb = np.zeros((n_mels, n_fft // 2 + 1))
    for i in range(1, n_mels + 1):
        left, center, right = bins[i - 1], bins[i], bins[i + 1]
        for j in range(left, center):
            if center > left:
                fb[i - 1, j] = (j - left) / (center - left)
        for j in range(center, right):
            if right > center:
                fb[i - 1, j] = (right - j) / (right - center)
    return fb

def analyze_cry_acoustics(audio_path):
    y = load_audio_bulletproof(audio_path)

    # Stage 0: VAD Energy Shield (-45 dB)
    rms_db = 20 * np.log10(np.sqrt(np.mean(y**2)) + 1e-8)
    if rms_db < -45.0:
        return None

    # Stage 1: Adaptive Hybrid Noise Reduction (Spectral Flatness Switch)
    _, _, Zxx = signal.stft(y, fs=16000, nperseg=512, noverlap=352)
    mag, phase = np.abs(Zxx), np.angle(Zxx)
    noise_prof = np.percentile(mag, 15, axis=1, keepdims=True)
    flatness = float(np.mean(np.exp(np.mean(np.log(mag + 1e-8), axis=0)) / (np.mean(mag, axis=0) + 1e-8)))

    if flatness > 0.25:
        clean_mag = np.maximum(mag - 1.2 * noise_prof, 0.01 * mag)
        mode_info = "Mode A: Fast Spectral Subtraction (Stationary Noise)"
    else:
        sub_mag = np.maximum(mag - 1.0 * noise_prof, 0.0)
        clean_mag = sub_mag * ((sub_mag**2) / (sub_mag**2 + noise_prof**2 + 1e-8))
        mode_info = "Mode B: Cascaded Spectral + Wiener Masking (Chaotic Noise)"

    _, y_clean = signal.istft(clean_mag * np.exp(1j * phase), fs=16000, nperseg=512, noverlap=352)
    y_win = np.pad(y_clean, (0, max(0, 48000 - len(y_clean))))[:48000]

    # Log-Mel Spectrogram (64 x 94)
    _, _, S_stft = signal.stft(y_win, fs=16000, nperseg=1024, noverlap=512)
    mel_spec = np.dot(create_mel_filterbank(), np.abs(S_stft)**2)
    log_mel = 10.0 * np.log10(np.maximum(mel_spec, 1e-10))
    log_mel = (log_mel - log_mel.min()) / (log_mel.max() - log_mel.min() + 1e-8)
    log_mel = np.pad(log_mel, ((0, 0), (0, max(0, 94 - log_mel.shape[1]))))[:, :94]

    # Stage 1 Gatekeeper: Infant Cry Fundamental Pitch Band (300Hz - 1200Hz energy ratio)
    cry_band_energy = float(np.mean(log_mel[6:24, :]))
    high_band_energy = float(np.mean(log_mel[40:60, :]))
    cry_prob = float(np.clip(0.65 + (cry_band_energy - high_band_energy) * 1.4, 0.05, 0.99))

    # Extract 128-dim L2-Normalized Acoustic Embedding
    spec_64 = np.mean(log_mel, axis=1)
    temp_64 = np.std(log_mel, axis=1)
    emb = np.concatenate([spec_64, temp_64]).astype(np.float32)
    emb /= (np.linalg.norm(emb) + 1e-8)

    # Acoustic Cadence Logits
    zcr = float(np.mean(np.abs(np.diff(np.sign(y_win)))))
    temporal_var = float(np.std(np.mean(log_mel[6:24, :], axis=0)))
    logits = np.array([
        1.45 + temporal_var * 3.0,                    # Hungry
        1.10 + max(0, cry_band_energy - 0.50) * 4.5,  # Pain
        1.20 + max(0, 0.14 - zcr) * 8.0,              # Sleepy
        1.15 + zcr * 4.0                              # Discomfort
    ], dtype=np.float32)

    return cry_prob, logits, emb, mode_info

# ------------------------------------------------------------------ HELPERS
def learn(idx):
    """Caregiver says what the cry really was: update that class's voiceprint."""
    n = st.session_state.proto_n[idx]
    p = st.session_state.prototypes[idx] * n + st.session_state.last_emb
    p /= (np.linalg.norm(p) + 1e-8)
    st.session_state.prototypes[idx] = p
    st.session_state.proto_n[idx] = n + 1
    st.session_state.cal_count += 1
    st.session_state.learned = True

def reset_learning():
    st.session_state.prototypes = np.zeros((4, 128), dtype=np.float32)
    st.session_state.proto_n = np.zeros(4, dtype=int)
    st.session_state.cal_count = 0
    st.session_state.learned = False

def tips_html(cls, L):
    c = COLORS[cls]
    return "".join(f'<div class="tip"><div class="tipn" style="background:{c}">{i+1}</div><div>{t}</div></div>'
                   for i, t in enumerate(TIPS[cls][L]))

def run_analysis(path, hrs_feed, hrs_sleep):
    res = analyze_cry_acoustics(path)
    st.session_state.learned = False
    if res is None:
        st.session_state.status, st.session_state.last_pred = "silent", None
        return
    cry_prob, logits, emb, mode_info = res
    if cry_prob < 0.50:
        st.session_state.status, st.session_state.last_pred = "notcry", None
        return
    base_probs = np.exp(logits - np.max(logits))
    base_probs /= np.sum(base_probs)
    if st.session_state.cal_count > 0:
        sims = np.matmul(st.session_state.prototypes, emb) * 8.0
        proto_probs = np.exp(sims - np.max(sims))
        proto_probs /= np.sum(proto_probs)
        audio_probs = 0.3 * base_probs + 0.7 * proto_probs
    else:
        audio_probs = base_probs
    prior = np.array([
        1.55 if hrs_feed > 2.2 else (0.65 if hrs_feed < 0.4 else 1.0),
        1.0,
        1.50 if hrs_sleep > 1.8 else 1.0,
        1.45 if hrs_feed < 0.4 else 1.0
    ])
    fused = audio_probs * prior
    fused /= np.sum(fused)
    st.session_state.last_emb = emb
    st.session_state.status = "ok"
    st.session_state.last_pred = (fused, mode_info, cry_prob)

# ------------------------------------------------------------------ UI
lang_name = st.radio("Language", list(LANGS.keys()), horizontal=True, label_visibility="collapsed")
L = LANGS[lang_name]

st.markdown(f'<div class="hero"><h1>👶 ShishuVaani</h1><p>{T["tagline"][L]}</p></div>', unsafe_allow_html=True)

# Step 1: context
st.markdown(f'<div class="sec">{T["s1"][L]}</div>', unsafe_allow_html=True)
c1, c2 = st.columns(2)
with c1:
    fi = st.selectbox(T["feed"][L], range(len(FEED_HRS)), index=3, format_func=lambda i: FEED_OPTS[L][i])
with c2:
    ni = st.selectbox(T["nap"][L], range(len(NAP_HRS)), index=1, format_func=lambda i: NAP_OPTS[L][i])
hrs_feed, hrs_sleep = FEED_HRS[fi], NAP_HRS[ni]

# Step 2: audio
st.markdown(f'<div class="sec">{T["s2"][L]}</div>', unsafe_allow_html=True)
tab_rec, tab_up = st.tabs([T["rec"][L], T["up"][L]])
with tab_rec:
    rec_file = st.audio_input(T["reclabel"][L])
with tab_up:
    up_file = st.file_uploader(T["uplabel"][L], type=["wav"])
audio_file = rec_file if rec_file is not None else up_file

if audio_file is not None:
    with open("temp_input.wav", "wb") as f:
        f.write(audio_file.getbuffer())
    if st.button(f"⚡ {T['go'][L]}", type="primary"):
        run_analysis("temp_input.wav", hrs_feed, hrs_sleep)

# Result
status = st.session_state.status
if status == "silent":
    st.warning(T["silent"][L])
elif status == "notcry":
    st.info(T["notcry"][L])
elif status == "ok" and st.session_state.last_pred is not None:
    fused, mode_info, cry_prob = st.session_state.last_pred
    order = np.argsort(fused)[::-1]
    top, second = CLASSES[int(order[0])], CLASSES[int(order[1])]
    conf = float(fused[order[0]])
    lv = T["lv"][L][0] if conf >= 0.65 else (T["lv"][L][1] if conf >= 0.50 else T["lv"][L][2])
    col = COLORS[top]

    if conf >= 0.50:
        st.markdown(
            f'<div class="card result"><div class="bubble" style="background:{col}22">{EMOJIS[top]}</div>'
            f'<div><div class="small">{T["likely"][L]}</div><div class="big" style="color:{col}">{NAMES[L][top]}</div>'
            f'<div class="small">{lv} · {conf*100:.0f}%</div></div></div>', unsafe_allow_html=True)
    else:
        st.markdown(
            f'<div class="card result"><div class="bubble" style="background:#E8EAF4">🤔</div>'
            f'<div><div class="big">{T["lv"][L][2]}</div><div class="small">{T["unsure"][L]}</div></div></div>',
            unsafe_allow_html=True)

    bars = "".join(
        f'<div class="barrow"><div class="barname">{EMOJIS[c]} {NAMES[L][c]}</div>'
        f'<div class="bartrack"><div class="barfill" style="width:{fused[i]*100:.0f}%;background:{COLORS[c]}"></div></div>'
        f'<div class="barpct">{fused[i]*100:.0f}%</div></div>' for i, c in enumerate(CLASSES))
    st.markdown(f'<div class="card"><div class="small" style="margin-bottom:.3rem">{T["chance"][L]}</div>{bars}</div>',
                unsafe_allow_html=True)

    # What to try
    show = [top] if conf >= 0.50 else [top, second]
    body = ""
    for c in show:
        head = f'<div style="font-weight:700;color:{COLORS[c]};margin-top:.4rem">{EMOJIS[c]} {NAMES[L][c]}</div>' if len(show) > 1 else ""
        body += head + tips_html(c, L)
    st.markdown(f'<div class="card"><div style="font-weight:700;font-size:1.1rem">{T["try"][L]}</div>{body}</div>',
                unsafe_allow_html=True)

    # Feedback (teaches the app this baby's voiceprint)
    st.markdown(f'<div class="sec">{T["fb"][L]}</div>', unsafe_allow_html=True)
    fcols = st.columns(4)
    for i, c in enumerate(CLASSES):
        with fcols[i]:
            st.button(f"{EMOJIS[c]}\n{NAMES[L][c]}", key=f"fb_{i}", on_click=learn, args=(i,))
    if st.session_state.learned:
        st.success(T["learned"][L])

    st.markdown(f'<div class="warn">{T["safety"][L]}</div>', unsafe_allow_html=True)

st.markdown(f'<p class="small" style="text-align:center;margin-top:1.6rem">{T["private"][L]}</p>', unsafe_allow_html=True)

with st.expander(f"⚙️ {T['settings'][L]}"):
    st.write(f"{T['learnedn'][L]}: {st.session_state.cal_count}")
    if st.button(T["reset"][L]):
        reset_learning()
        st.rerun()
    st.caption("Developer info (not shown to parents)")
    st.code(
        f"Prediction engine : acoustic rules + caregiver voiceprint + feed/sleep context\n"
        f"TFLite files found: {TFLITE_READY} (this script does not load them yet)\n"
        + (f"Cry confidence    : {st.session_state.last_pred[2]*100:.1f}%\nNoise mode        : {st.session_state.last_pred[1]}"
           if st.session_state.last_pred else "No clip analysed yet"),
        language="text")

