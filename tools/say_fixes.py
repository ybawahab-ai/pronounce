"""How each text is spoken. espeak guesses some words wrong (live, EKG, the verb "permit", -teen stress);
the fixes here keep the audio in line with what the units teach."""
import re

# whole texts whose sounds are given by hand (espeak phonemes, en-us)
EXACT = {
 "live": "lˈɪv.", "EKG": "ˌiːkˌeɪdʒˈiː.", "ICU": "ˌaɪsˌiːjˈuː.", "CT scan": "sˌiːtˈiː skˌæn.",
 "employee": "ɛmplˌɔɪˈiː.", "psoriasis": "səɹˈaɪəsɪs.", "mountain": "mˈaʊnʔn.",
 "twenty": "twˈɛni.", "internet": "ˈɪnɚnˌɛt.", "center": "sˈɛnɚ.", "interview": "ˈɪnɚvjˌuː.",
 "got it": "ɡˈɑːɾ ɪt.", "a lot of": "ɐ lˈɑːɾ ʌv.",
 "the White House": "ðə wˈaɪt hˌaʊs.", "a parking lot": "ɐ pˈɑːɹkɪŋ lˌɑːt.", "a hot dog": "ɐ hˈɑːt dˌɑːɡ.",
 "a bus stop": "ɐ bˈʌs stˌɑːp.", "a phone number": "ɐ fˈoʊn nˌʌmbɚ.",
 "a green house": "ɐ ɡɹˌiːn hˈaʊs.", "a hot day": "ɐ hˌɑːt dˈeɪ.", "a new number": "ɐ nˌuː nˈʌmbɚ.",
 "to work out": "tə wˌɜːk ˈaʊt.", "to set up": "tə sˌɛt ˈʌp.", "to clean up": "tə klˌiːn ˈʌp.",
 "a delegate": "ɐ dˈɛlɪɡət.", "though": "ðˈoʊ.", "were": "wˈɜː.",
}
# changes inside one text: (text, wrong, right), first match only
PART = [
 ("City Hall wouldn't permit them to get a permit.", "pˈɜːmɪt", "pɚmˈɪt"),
 ("Prices increase every year, but the increase is small.", "ˈɪŋkɹiːs", "ɪŋkɹˈiːs"),
 ("The police suspect the suspect.", "sˈʌspɛkt", "səspˈɛkt"),
 ("Please update me when you get the update.", "ˈʌpdeɪt", "ʌpdˈeɪt"),
 ("My name is Sam: S as in Sam, A as in apple, M as in Mary.", "ɐ æz", "ˈeɪ æz"),
 ("What time does it close?", "klˈoʊs", "klˈoʊz"), ("What time does it close today?", "klˈoʊs", "klˈoʊz"),
]
# everywhere: -teen numbers are stressed at the end
EVERY = [("θˈɜːtiːn", "θɜːtˈiːn"), ("fˈɔːɹtiːn", "fɔːɹtˈiːn"), ("fˈɪftiːn", "fɪftˈiːn"), ("sˈɪkstiːn", "sɪkstˈiːn"),
 ("sˈɛvəntˌiːn", "sˌɛvəntˈiːn"), ("ˈeɪtiːn", "eɪtˈiːn"), ("nˈaɪntiːn", "nˌaɪntˈiːn"),
 ("kˌɑːɹdɪˈoʊlədʒˌɪst", "kˌɑːɹdiˈɑːlədʒˌɪst"), ("vˈɛdʒɪɾəbəl", "vˈɛdʒtəbəl"), ("ɛmplˈɔɪiːz", "ɛmplˌɔɪˈiːz")]
# small words in the middle of a sentence take their weak form
WEAK = [(" kæn ", " kən "), (" fɔːɹ ", " fɚ "), (" ænd ", " ənd "), (" æt ", " ət "), (" æz ", " əz "), (" ʌv ", " əv ")]

def phonemes(tok, text, weak=False):
    if text in EXACT: return EXACT[text]
    p = tok.phonemize(text if text[-1] in ".?!" else text + ".", "en-us")
    for a, b in EVERY: p = p.replace(a, b)
    for t, a, b in PART:
        if t == text:
            assert a in p, (text, p); p = p.replace(a, b, 1)
    if weak and text[-1] in ".?!":
        for a, b in WEAK: p = p.replace(a, b)
    return p

# Kokoro lets every question fall, so "You're coming?" sounded like "You're coming."; these get a real rise at the end
RISE = {"You're coming?", "She's a doctor?", "It's ready?", "He's from Texas?", "They left already?", "You finished it?", "You're a doctor?", "Really?",
 "Do you live here?", "Is it ready?", "Are you ready?", "Do you work here?", "Did she call you?", "Can you help me with this?", "Can I help you?",
 "Any allergies?", "Do you have any questions for me?", "Does anything make it worse?", "Are you taking any medications?", "Does it hurt?",
 "Sorry, what was your name?"}
# their statement twins and wh-questions: a clear fall where the voice stays flat
FALL = {"You're coming.", "She's a doctor.", "It's ready.", "He's from Texas.", "They left already.", "You finished it.", "Where do you work?", "When did she call?", "What do you think?"}
# some voices skip the pause at a comma; in the thought-groups unit the pause is the point, so the groups are spoken one by one
PAUSED = {"Let's eat, Grandma.", "The patient said, the doctor is busy.", "The patient, said the doctor, is busy.", "I like cooking, my family, and my dog.",
 "Two plus three, times five.", "Two, plus three times five.", "Woman, without her man, is lost.", "Woman: without her, man is lost.",
 "John, said the nurse, is late.", "John said, the nurse is late.", "When I got home, I called my sister.", "If you have time, please call me back.",
 "We ordered labs, a chest X-ray, and an EKG.", "The study, which was small, showed no effect.", "After the meeting, we went to lunch.",
 "If it rains, we can stay inside.", "When the bus came, everyone got on.", "Before you eat, wash your hands.", "As you know, the test is on Monday.",
 "To be honest, I don't like it.", "In my opinion, the first plan is better.", "Because he was tired, he went home early.",
 "For example, some people work at night.", "Once you finish, send me the file."}

def speak(k, tok, text, voice, weak=False):
    """samples (float32) and rate for one text"""
    import numpy as np
    ph = phonemes(tok, text, weak)
    if text in PAUSED:
        out, sr = [], 24000
        for c in [c.strip() for c in re.split(r"(?<=[,:])\s+", ph)]:
            x, sr = k.create(c, voice=voice, speed=1.0, lang="en-us", is_phonemes=True); x = np.asarray(x, np.float32)
            loud = np.where(np.abs(x) > 0.02 * np.abs(x).max())[0]; x = x[max(0, loud[0] - 240):loud[-1] + 480]
            f = min(240, len(x)); x[-f:] *= np.linspace(1, 0, f, dtype=np.float32)
            out += ([np.zeros(int(sr * 0.26), np.float32)] if out else []) + [x]
        return np.concatenate(out), sr
    x, sr = k.create(ph, voice=voice, speed=1.0, lang="en-us", is_phonemes=True); x = np.asarray(x, np.float32)
    return (bend(x, sr, ph, 7.0), sr) if text in RISE else (bend(x, sr, ph, -7.0), sr) if text in FALL else (x, sr)

def bend(x, sr, ph, up):
    """new pitch line from the last stressed syllable to the end: `up` semitones up (or down, if it doesn't fall by itself), with Praat PSOLA"""
    import numpy as np, parselmouth
    from parselmouth.praat import call
    s = parselmouth.Sound(x.astype(np.float64), sr); p = s.to_pitch(0.01, 60, 450); v = p.selected_array["frequency"]; t = p.xs()
    med = float(np.median(v[v > 0])); loud = np.where(np.abs(x) > 0.03 * np.abs(x).max())[0] / sr; a, z = loud[0], min(loud[-1], float(t[v > 0][-1]))
    if up < 0 and 12 * np.log2(np.median(v[v > 0][-6:]) / med) < -2.5: return x
    bare = lambda q: len(re.sub(r"[^\w]|[ˈˌː]", "", q)); k = ph.rfind("ˈ"); tail = bare(ph[k:]) * 1.35; start = z - (z - a) * tail / (bare(ph[:k]) + tail)
    m = call(s, "To Manipulation", 0.01, 60, 450); pt = call(m, "Extract pitch tier")
    call(pt, "Remove points between", max(0, start - 0.02), s.xmax)
    lo = med * 2 ** ((-1.5 if up > 0 else 1) / 12); n = 12
    for i in range(n + 1):
        q = i / n; call(pt, "Add point", start + (z - start) * q, lo * 2 ** (up * q ** 1.5 / 12))
    call([pt, m], "Replace pitch tier"); y = call(m, "Get resynthesis (overlap-add)")
    return y.values[0].astype(np.float32)
