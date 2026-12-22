#!/usr/bin/env python3
"""Áudio da série Irmãos Abacaxi (vozes sintéticas, efeitos, ambiente e trilha, tudo gerado por código).

Uso (com o python do venv de voz, ver PRODUCAO.md):
  python ferramentas/audio.py                 usa as falas .wav que já existem, cria as que faltam, refaz mix e tempos.json
  python ferramentas/audio.py --vozes         regrava todas as falas
  python ferramentas/audio.py --vozes c01_f01 regrava só as falas citadas
  python ferramentas/audio.py --conferir      transcreve falas e mix com faster-whisper e compara com o roteiro

Se faster-whisper estiver disponível, cada fala é gravada em várias tomadas e fica a mais bem compreendida.
As tomadas são aleatórias: regravar muda as durações, então refaça também a animação.
"""
import argparse, difflib, json, math, os, re, subprocess, sys, unicodedata, wave
from pathlib import Path
import numpy as np
from scipy.signal import butter, sosfilt, sosfiltfilt, resample_poly, lfilter
from scipy.ndimage import minimum_filter1d, uniform_filter1d

RAIZ = Path(__file__).resolve().parent.parent
VOZES = Path(os.environ.get("VOZES_PIPER", "/tmp/claude-0/s/150881876499/scratchpad/voices"))
SR, FPS = 44100, 24
LUFS_ALVO, TETO_DBTP = -14.0, -1.5   # 0,5 dB de folga para a conversão em AAC
TOMADAS = 24   # para antes se já houver 4 e a melhor não perdeu nenhuma palavra

# semitons = altura total; formante = parte dela que também muda o "tamanho" da garganta
PERSONAGENS = {
    "abacaxao": dict(modelo="cadu", semitons=-3.0, formante=-1.6, ritmo=0.93),
    "caxinho": dict(modelo="faber", semitons=5.5, formante=2.0, ritmo=0.95),
}
# ritmo multiplica a duração; ruido/ruido_w dão variação de entonação e de tempo; st soma semitons
EMOCOES = {
    "feliz": dict(ritmo=0.96, ruido=0.75, ruido_w=0.85, st=0.5, db=0),
    "bravo": dict(ritmo=0.95, ruido=0.80, ruido_w=0.80, st=0.4, db=1),
    "triste": dict(ritmo=1.08, ruido=0.65, ruido_w=0.85, st=-0.8, db=-1),
    "malicioso": dict(ritmo=1.03, ruido=0.75, ruido_w=0.95, st=-0.7, db=-0.5),
    "surpreso": dict(ritmo=0.98, ruido=0.85, ruido_w=0.90, st=1.0, db=0.5),
    "neutro": dict(ritmo=1.02, ruido=0.65, ruido_w=0.80, st=0.0, db=0),
}
# correções de pronúncia nos fonemas do espeak (o texto do roteiro não muda)
FONEMAS = [("sˈeɪm", "sˈẽɪŋ"), ("sˈeɪn", "sˈẽɪŋ"), ("pˌɔdʒj ˈiɾ", "pˈɔdʒɪ ˈiːɾ"),
          ("ẽŋɡɐnˈeɪ", "ẽɪŋ ɡˌɐnˈeɪ"), ("kɪ ʒˌiɡˈɐ̃ntʃɪ", "kˈe ʒˌiɡˈɐ̃ntʃɪ")]
# O modelo engole o começo de palavras soltas. Duas saídas, sempre fiéis ao roteiro:
# APOIO: diz um "é, eu" antes e corta fora no vale de energia (faixa da frase onde procurar o corte)
APOIO = {("c05_f01", 0): ("ˈɛ ˈeʊ ", .25, .5)}
# JUNTAR: grava a 1ª e a 2ª frase de um fôlego só e separa na respiração
JUNTAR = {"c03_f04": (.1, .45)}
# silêncio entre as frases de uma mesma fala (s); padrão 0.16
PAUSAS = {
    "c01_f03": [1.25], "c02_f01": [0.2], "c02_f05": [0.4], "c03_f01": [0.45], "c03_f04": [0.5, 0.35],
    "c04_f04": [0.85], "c05_f03": [0.22], "c05_f05": [0.35],
}
# ritmo por frase: palavras soltas saem engolidas se não forem mais lentas
FRASES_RITMO = {"c03_f04": [1.05, 1.05, 1], "c05_f01": [1.15, 1], "c05_f03": [1.1, 1], "c05_f04": [.93], "c05_f05": [1, 1.1], "c04_f03": [1.1]}
# altura extra por frase (semitons)
FRASES_ST = {"c02_f05": [1.5, 0], "c05_f05": [0, 1.2], "c01_f03": [0, 1.0]}

# Linha do tempo: ids são falas, números são pausas em segundos.
LINHA = {
    "cena01": [0.12, "c01_f01", 0.3, "c01_f02", 0.25, "c01_f03", 0.85, "c01_f04", 0.3, "c01_f05", 0.7],
    "cena02": [0.25, "c02_f01", 0.35, "c02_f02", 0.4, "c02_f03", 0.55, "c02_f04", 0.35, "c02_f05", 1.4],
    "cena03": [0.35, "c03_f01", 0.35, "c03_f02", 0.3, "c03_f03", 1.95, "c03_f04", 0.45],
    "cena04": [0.25, "c04_f01", 0.3, "c04_f02", 0.35, "c04_f03", 0.95, "c04_f04", 0.35, "c04_f05", 1.3],
    "cena05": [0.12, "c05_f01", 0.9, "c05_f02", 0.3, "c05_f03", 0.3, "c05_f04", 0.35, "c05_f05", 1.0],
}
# Efeitos: (tipo, fala, frase, "ini"|"fim", deslocamento em s, ganho)
EFEITOS = {
    "cena01": [
        ("esforco_lata", "c01_f03", 0, "fim", 0.02, .5), ("tombo", "c01_f03", 0, "fim", 0.80, 1.0),
        ("metal_batendo", "c01_f03", 0, "fim", 0.86, .8),
        ("passo", "c01_f03", 1, "fim", 0.10, .8), ("passo", "c01_f03", 1, "fim", 0.45, .9)],
    "cena02": [("metal_levanta", "c02_f05", 1, "fim", 0.15, .9), ("metal_batendo", "c02_f05", 1, "fim", 0.75, .5)],
    "cena03": [
        ("metal_levanta", "c03_f01", 0, "ini", -0.35, .5), ("metal_batendo", "c03_f01", 0, "fim", 0.12, .9),
        ("passo", "c03_f03", 0, "fim", 0.15, 1.0), ("passo", "c03_f03", 0, "fim", 0.53, .85),
        ("passo", "c03_f03", 0, "fim", 0.91, .65), ("passo", "c03_f03", 0, "fim", 1.29, .45),
        ("passo", "c03_f03", 0, "fim", 1.67, .28), ("lata_oca", "c03_f04", 2, "fim", 0.08, .4)],
    "cena04": [
        ("esforco_lata", "c04_f03", 0, "fim", 0.25, .8), ("esforco_lata", "c04_f04", 0, "fim", 0.12, 1.0),
        ("vento_gesto", "c04_f05", 0, "fim", 0.02, 1.0), ("lata_leve", "c04_f05", 0, "fim", 0.30, .7)],
    "cena05": [("lata_oca", "c05_f01", 1, "fim", 0.30, 1.0), ("susto", "c05_f05", 1, "fim", 0.12, 1.0)],
}
# Trechos em que a trilha para: (fala, frase, borda, desl) até (fala, frase, borda, desl) ou None = fim da cena
SILENCIOS = {
    "cena01": [(("c01_f03", 0, "fim", 0.7), ("c01_f04", 0, "ini", 0))],
    "cena03": [(("c03_f03", 0, "fim", 1.7), ("c03_f04", 1, "ini", 0))],
    "cena04": [(("c04_f03", 0, "fim", 0.1), ("c04_f05", 0, "ini", 0))],
    "cena05": [(("c05_f01", 1, "fim", 0.28), ("c05_f03", 0, "ini", 0)), (("c05_f05", 0, "ini", 0), None)],
}

db = lambda x: 10 ** (x / 20)
def filtro(x, f, tipo, ordem=2, zero=False):
    s = butter(ordem, f, tipo, fs=SR, output="sos")
    return (sosfiltfilt if zero else sosfilt)(s, x)

def ler(p):
    with wave.open(str(p)) as w:
        x = np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(float) / 32768
        return x.reshape(-1, w.getnchannels()) if w.getnchannels() > 1 else x

def gravar(p, x):
    x = np.asarray(x)
    with wave.open(str(p), "wb") as w:
        w.setnchannels(x.shape[1] if x.ndim > 1 else 1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(x, -1, 1) * 32767).round().astype("<i2").tobytes())

def ffmpeg_filtro(x, sr_in, af):
    r = subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(sr_in), "-ac", "1", "-i", "-", "-af", af,
                        "-ar", str(SR), "-f", "f32le", "-"], input=x.astype("<f4").tobytes(), stdout=subprocess.PIPE, check=True)
    return np.frombuffer(r.stdout, "<f4").astype(float)

# ---------------------------------------------------------------- vozes
_modelos, _whisper = {}, None

def aparar(x):
    e = np.sqrt(uniform_filter1d(x ** 2, int(.012 * SR))); on = np.flatnonzero(e > e.max() * .012)
    a, b = max(0, on[0] - int(.03 * SR)), min(len(x), on[-1] + int(.05 * SR))
    y = x[a:b].copy(); n = int(.006 * SR); m = int(.03 * SR)
    y[:n] *= np.linspace(0, 1, n); y[-m:] *= np.linspace(1, 0, m)
    return y

def vale(x, a, b):
    e = np.sqrt(np.maximum(0, uniform_filter1d(x ** 2, int(.015 * SR)))); a, b = int(a * len(x)), int(b * len(x))
    return a + int(e[a:b].argmin())

def tomada(f):
    """Gera uma tomada da fala. Retorna áudio e os limites (início, fim) de cada frase em segundos."""
    from piper_tts import PiperVoice, SynthesisConfig
    p, e = PERSONAGENS[f["personagem"]], EMOCOES[f["emocao"]]
    if p["modelo"] not in _modelos:
        _modelos[p["modelo"]] = PiperVoice.load(str(VOZES / (p["modelo"] + ".onnx")))
    v = _modelos[p["modelo"]]; partes, frases, t = [], [], 0
    rf = 2 ** (p["formante"] / 12)
    lista = []
    for fon in v.phonemize(f["texto"]):
        q = unicodedata.normalize("NFD", "".join(fon))
        for a, b in FONEMAS:
            q = q.replace(unicodedata.normalize("NFD", a), unicodedata.normalize("NFD", b))
        lista.append(q)
    total = len(lista)
    if f["id"] in JUNTAR:
        lista[:2] = [lista[0][:-1] + ", " + lista[1]]
    pedacos = []
    for k, s in enumerate(lista):
        i = k + total - len(lista) if k else 0
        apoio = APOIO.get((f["id"], i))
        ritmo = p["ritmo"] * e["ritmo"] * rf * FRASES_RITMO.get(f["id"], [1] * 9)[i]
        cfg = SynthesisConfig(length_scale=ritmo, noise_scale=e["ruido"], noise_w_scale=e["ruido_w"])
        s = unicodedata.normalize("NFD", apoio[0] if apoio else "") + s
        x = np.asarray(v.phoneme_ids_to_audio(v.phonemes_to_ids(list(s)), cfg)).squeeze()
        extra = FRASES_ST.get(f["id"], [0] * 9)[i] + e["st"]
        r = 2 ** ((p["semitons"] + extra - p["formante"]) / 12)
        x = aparar(ffmpeg_filtro(x, int(v.config.sample_rate * rf), f"rubberband=pitch={r:.5f}:formant=preserved:pitchq=quality"))
        if apoio:
            x = x[max(0, vale(x, *apoio[1:]) - int(.01 * SR)):].copy(); x[:350] *= np.linspace(0, 1, 350)
        if k == 0 and f["id"] in JUNTAR:
            c = vale(x, *JUNTAR[f["id"]]); pedacos += [aparar(x[:c]), aparar(x[c:])]
        else:
            pedacos.append(x)
    for i, x in enumerate(pedacos):
        x = x / np.sqrt(np.mean(x ** 2) + 1e-9) * .1
        frases.append((t / SR, (t + len(x)) / SR)); partes.append(x); t += len(x)
        if i < len(pedacos) - 1:
            g = int(PAUSAS.get(f["id"], [.16] * 9)[i] * SR); partes.append(np.zeros(g)); t += g
    x = np.concatenate(partes)
    # limpeza, presença e compressão leve
    x = filtro(x, 75 if f["personagem"] == "abacaxao" else 120, "high")
    x = x + .30 * filtro(x, [2200, 5000], "band", 1)
    env = np.sqrt(uniform_filter1d(x ** 2, int(.03 * SR)) + 1e-8)
    x *= np.minimum(1, (env / .1) ** -.35)
    ativo = env > .02
    x *= .1 * db(e["db"]) / np.sqrt(np.mean(x[ativo] ** 2))
    return np.tanh(x * 1.2 / .9) * .9 / 1.2, frases

def ouvir(x, sr=SR):
    """Transcreve; devolve (texto, confiança) ou None se não houver faster-whisper/modelo."""
    global _whisper
    if _whisper is None:
        try:
            from faster_whisper import WhisperModel
            _whisper = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=2, local_files_only=True)
        except Exception as ex:
            print("sem transcrição:", type(ex).__name__, ex); _whisper = False
    if not _whisper:
        return None
    y = np.concatenate([np.zeros(sr // 5), x, np.zeros(sr // 3)]); y = y / max(1e-6, np.abs(y).max()) * .7
    s, _ = _whisper.transcribe(resample_poly(y, 160, 441).astype("f4"), language="pt", condition_on_previous_text=False)
    s = list(s)
    return " ".join(z.text.strip() for z in s), float(np.mean([z.avg_logprob for z in s])) if s else -9.

def palavras(s):
    s = "".join(c for c in unicodedata.normalize("NFD", s.lower()) if unicodedata.category(c) != "Mn")
    # equivalentes ditos igual: números, "pra", e o nome inventado Caxinho
    for a, b in [(r"\b100\b", "cem"), (r"\b99\b", "noventa e nove"), (r"\bpara\b", "pra"), (r"\bcaixinho\b", "caxinho"),
                 (r"\bdescanca\b", "descansa"), (r"^sem\b", "cem")]:
        s = re.sub(a, b, s)
    return re.sub(r"[^a-z0-9 ]", " ", s).split()

def perdidas(texto, ouvido):
    a, b = palavras(texto), palavras(ouvido)
    ok = set()
    for m in difflib.SequenceMatcher(None, a, b, False).get_matching_blocks():
        ok |= set(range(m.a, m.a + m.size))
    return [w for i, w in enumerate(a) if i not in ok], len(b) - len(ok)

def gravar_fala(f, pasta):
    melhor = None
    for k in range(TOMADAS):
        x, frases = tomada(f); o = ouvir(x)
        if o is None:
            melhor = (0, x, frases, "", []); break
        ruins, sobra = perdidas(f["texto"], o[0])
        nota = -len(ruins) - .5 * max(0, sobra) + .8 * o[1]
        if melhor is None or nota > melhor[0]:
            melhor = (nota, x, frases, o[0], ruins)
        if k >= 3 and melhor[0] > -.5: break
    _, x, frases, txt, ruins = melhor
    gravar(pasta / f"{f['id']}.wav", x)
    print(f"{f['id']} {len(x)/SR:.2f}s ouvido: {txt!r} perdidas: {ruins}", flush=True)
    return [[round(a, 3), round(b, 3)] for a, b in frases]

def curva_boca(x):
    """Abertura da boca a 24 fps: energia da voz pesada pelo quanto a vogal é aberta (energia perto de 700 Hz)."""
    n = math.ceil(len(x) / SR * FPS); passo = SR / FPS
    voz = filtro(x, [250, 3500], "band", 2, True); ab = filtro(x, [550, 1300], "band", 2, True); fe = filtro(x, [180, 480], "band", 2, True)
    def rms(s, i):
        c = int((i + .5) * passo); j = s[max(0, c - 900):c + 900]
        return math.sqrt(np.mean(j ** 2)) if len(j) else 0.
    e = np.array([rms(voz, i) for i in range(n)]); a = np.array([rms(ab, i) for i in range(n)]); g = np.array([rms(fe, i) for i in range(n)])
    y = np.clip(e / (np.percentile(e[e > e.max() * .08], 90) + 1e-9), 0, 1) ** .7
    y *= .5 + .5 * np.clip(1.6 * a / (a + g + 1e-9), 0, 1)
    y = np.where(e < e.max() * .06, 0, y)
    k = np.convolve(np.pad(y, 1), [.15, .7, .15], "same")[1:-1]
    k = np.where(y == 0, np.minimum(k, .12), k); k[-1] = 0
    return [round(float(v), 3) for v in np.clip(k, 0, 1)]

# ---------------------------------------------------------------- efeitos
def decai(n, t60): return np.exp(-6.9 * np.arange(n) / SR / t60)

def modal(rng, f0, razoes, dur, t60, brilho=1.):
    n = int(dur * SR); t = np.arange(n) / SR; y = np.zeros(n)
    for i, r in enumerate(razoes):
        f = f0 * r * rng.uniform(.99, 1.01)
        if f < 15000:
            y += np.sin(2 * np.pi * f * t + rng.uniform(0, 6)) * decai(n, t60 / (1 + .35 * i)) * brilho ** i / (1 + .25 * i)
    y += .8 * rng.normal(size=n) * decai(n, .025)
    y[:22] *= np.linspace(0, 1, 22)
    return y / np.abs(y).max()

CHAPA = [1, 1.52, 2.11, 2.77, 3.46, 4.31, 5.6, 7.1]
def efeito(tipo, rng):
    def soma(dur, *itens):
        y = np.zeros(int(dur * SR))
        for t, g, s in itens:
            i = int(t * SR); s = s[:len(y) - i]; y[i:i + len(s)] += g * s
        return y
    def grave(f0, f1, dur, t60):
        n = int(dur * SR); f = f1 + (f0 - f1) * np.exp(-np.arange(n) / SR / .03)
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * decai(n, t60)
    def poeira(dur, fc, t60):
        n = int(dur * SR); s = filtro(rng.normal(size=n), fc, "low") * decai(n, t60); return s / np.abs(s).max()
    if tipo == "passo":
        return soma(.3, (0, .5, grave(130, 70, .2, .12)), (0, .5, poeira(.2, 1400, .09)), (.05, .25, poeira(.2, 3500, .12)))
    if tipo == "tombo":
        return soma(.8, (0, 1, grave(150, 55, .5, .35)), (0, .6, poeira(.4, 900, .2)), (.13, .4, grave(120, 60, .3, .2)), (.05, .2, poeira(.6, 3000, .5)))
    if tipo == "metal_batendo":   # lata cheia de cimento: metal abafado + pancada grave
        return soma(1.0, (0, .8, grave(140, 65, .4, .25)), (0, .5, modal(rng, 310, CHAPA, .9, .35, .8)), (.09, .2, modal(rng, 350, CHAPA, .6, .25, .8)))
    if tipo == "lata_oca":        # lata vazia: ressonância alta, longa, quicando
        q = lambda f: modal(rng, f, CHAPA, 1.1, .75, .95)
        return soma(1.7, (0, .8, q(520)), (.21, .5, q(545)), (.36, .34, q(530)), (.46, .22, q(560)), (.53, .14, q(550)), (.58, .09, q(555)))
    if tipo == "lata_leve":
        return soma(.8, (0, .5, modal(rng, 640, CHAPA, .7, .4, .9)), (.08, .25, modal(rng, 690, CHAPA, .6, .3, .9)))
    if tipo == "metal_levanta":
        n = int(.6 * SR); sopro = filtro(rng.normal(size=n), [300, 1600], "band") * np.sin(np.linspace(0, np.pi, n)) ** 2
        return soma(.9, (0, .35, modal(rng, 420, CHAPA, .5, .2, .8)), (.05, .5, sopro / np.abs(sopro).max()), (.13, .15, modal(rng, 470, CHAPA, .4, .15, .8)))
    if tipo == "esforco_lata":    # lata tremendo no chão
        return soma(.75, *[(t + rng.uniform(0, .015), .25 + .4 * t, modal(rng, rng.uniform(300, 360), CHAPA, .2, .1, .7)) for t in np.arange(.03, .6, .055)])
    if tipo == "vento_gesto":
        n = int(.4 * SR); s = filtro(rng.normal(size=n), [500, 2800], "band") * np.sin(np.linspace(0, np.pi, n)) ** 3
        return .6 * s / np.abs(s).max()
    if tipo == "susto":           # surdo seco de suspense
        return soma(1.0, (0, 1, grave(120, 52, .9, .7)), (0, .2, poeira(.2, 700, .1)))
    raise ValueError(tipo)

def ambiente(n, cenario, luz, rng):
    t = np.arange(n) / SR; out = np.zeros((n, 2))
    lento = lambda f: np.interp(t, np.arange(0, n / SR + 2, 1 / f), rng.uniform(.4, 1, int((n / SR + 2) * f) + 1)[:len(np.arange(0, n / SR + 2, 1 / f))])
    for c in range(2):
        v = filtro(rng.normal(size=n), [90, 700], "band", 1); out[:, c] += v / v.std() * .0075 * lento(.7)
        # vizinhança: burburinho distante e sem palavras (ruído com ritmo de sílabas)
        b = np.zeros(n)
        for _ in range(5):
            s = filtro(rng.normal(size=n), [rng.uniform(250, 450), rng.uniform(700, 1500)], "band", 2)
            b += s / s.std() * lento(4.) ** 3
        out[:, c] += b * (.0045 if cenario == "rua" else .0016)
    for _ in range(int(n / SR * (1.1 if luz == "dia" else .6))):   # pássaros
        i = rng.integers(0, max(1, n - SR)); f = rng.uniform(2600, 4300); pan = rng.uniform(.15, .85); g = rng.uniform(.006, .016)
        for k in range(rng.integers(2, 5)):
            m = int(rng.uniform(.05, .11) * SR); u = np.linspace(0, 1, m)
            s = np.sin(2 * np.pi * np.cumsum(f * (1 + .18 * np.sin(np.pi * u * rng.uniform(.8, 1.6)))) / SR) * np.sin(np.pi * u) ** 2
            j = i + int(k * .13 * SR)
            if j + m < n: out[j:j + m] += (g * s)[:, None] * [1 - pan, pan]
    return out

def trilha(n, cena, rng):
    """Levada original: surdo, pandeiro, tamborim e baixo. Sem melodia."""
    bpm = 100; s16 = 60 / bpm / 4; out = np.zeros((n + SR, 2))
    def poe(t, s, g, pan=.5):
        i = int(t * SR)
        if i < n: s = s[:n + SR - i]; out[i:i + len(s)] += (g * s)[:, None] * [2 * (1 - pan), 2 * pan]
    def tambor(f, t60, d):
        m = int(d * SR); return np.sin(2 * np.pi * np.cumsum(f * (1 + .5 * np.exp(-np.arange(m) / SR / .02))) / SR) * decai(m, t60)
    def platinela(d):
        m = int(d * SR); return filtro(rng.normal(size=m), 6500, "high") * decai(m, d * .8)
    def baixo(f, d):
        m = int(d * SR); u = np.arange(m) / SR
        s = sum(np.sin(2 * np.pi * f * k * u) / k ** 1.6 for k in (1, 2, 3, 4)) * decai(m, d * 1.6)
        s[:200] *= np.linspace(0, 1, 200); s[-400:] *= np.linspace(1, 0, 400); return s
    ralo = cena in ("cena03",); tenso = cena == "cena04"
    notas = {"cena03": [55, 55, 58.27, 51.91], "cena04": [49, 49, 51.91, 49]}.get(cena, [55, 73.42, 82.41, 65.41])
    tamb = [1, 0, 1, 0, 1, 1, 0, 1, 0, 1, 0, 1, 1, 0, 1, 0]
    for k in range(int(n / SR / s16) + 1):
        t = k * s16 + (.012 if k % 2 else 0); p = k % 16; r = notas[(k // 16) % 4]
        if p in (4, 12): poe(t, tambor(62, .45, .5), .20)
        if p in (0, 8): poe(t, tambor(80, .2, .25), .09)
        a = [1, .35, .5, .8][k % 4]
        poe(t, platinela(.07), .035 * a * rng.uniform(.85, 1.1), .62)
        if k % 4 == 0 and not ralo: poe(t, tambor(190, .06, .08), .06, .6)
        if tamb[p] and not ralo: poe(t, tambor(620, .035, .05) + .3 * platinela(.05), .035, .32)
        if p in ((0, 6, 8, 14) if not tenso else (0, 3, 8, 11)):
            poe(t, baixo(r * (1.5 if p in (6, 14) and not tenso else 1) * 1.0, s16 * 2.4), .14)
    return out[:n]

# ---------------------------------------------------------------- mix
def medir(x):
    tmp = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af", "ebur128=peak=true", "-f", "null", "-"],
                         input=x.astype("<f4").tobytes(), stderr=subprocess.PIPE, check=True).stderr.decode().split("Summary:")[-1]
    return float(re.search(r"I:\s+(-?[\d.]+) LUFS", tmp)[1]), float(re.search(r"Peak:\s+(-?[\d.]+) dBFS", tmp)[1])

def limitar(x, teto):
    alto = np.abs(resample_poly(x, 4, 1, axis=0)).max(1)[:len(x) * 4].reshape(-1, 4).max(1)
    j = int(.005 * SR)
    g = minimum_filter1d(np.minimum(1, teto / np.maximum(alto, 1e-9)), 2 * j + 1)
    # solta devagar (60 ms), aperta com antecipação de 5 ms
    a = math.exp(-1 / (.06 * SR)); r = np.empty_like(g); y = 1.
    for i, v in enumerate(g):
        y = v if v < y else v + (y - v) * a; r[i] = y
    return x * uniform_filter1d(r, j)[:, None]

def masterizar(x):
    ganho = 0.
    for _ in range(8):
        y = limitar(x * db(ganho), db(TETO_DBTP)); i, p = medir(y)
        if abs(i - LUFS_ALVO) < .1: break
        ganho += LUFS_ALVO - i
    return y, i, p

def montar(cena, pasta, frases):
    cid = cena["id"]; F = {f["id"]: f for f in cena["falas"]}; t = 0.; ini, som = {}, {}
    for it in LINHA[cid]:
        if isinstance(it, str):
            t = round(t * FPS) / FPS   # falas começam em quadro inteiro
            ini[it] = t; som[it] = ler(pasta / f"{it}.wav"); t += len(som[it]) / SR
        else: t += it
    assert list(ini) == list(F), "linha do tempo não bate com o roteiro"
    quadros = math.ceil(t * FPS); dur = quadros / FPS; n = round(dur * SR)
    ancora = lambda fid, k, borda, d: ini[fid] + frases[fid][k][0 if borda == "ini" else 1] + d
    voz = np.zeros((n, 2)); rng = np.random.default_rng(int(cid[-2:]) * 101)
    for fid, x in som.items():
        i = round(ini[fid] * SR); pan = .43 if F[fid]["personagem"] == "caxinho" else .57
        x = x[:n - i]; y = x[:, None] * [math.sqrt(2 * (1 - pan)), math.sqrt(2 * pan)]
        for d, g in ((.019, .05), (.031, .04), (.047, .025)):    # reflexões curtas do ambiente externo
            k = int(d * SR); y[k:, ::-1] += g * filtro(x, 3000, "low")[:len(x) - k, None]
        voz[i:i + len(y)] += y
    fx = np.zeros((n, 2)); lista = []
    for tipo, fid, k, borda, d, g in EFEITOS[cid]:
        q = max(0, ancora(fid, k, borda, d)); s = efeito(tipo, rng) * g * .5; i = int(q * SR); s = s[:n - i]
        fx[i:i + len(s)] += s[:, None]; lista.append({"tipo": tipo, "tempo": round(q, 3)})
    mus = trilha(n, cid, rng); mudo = np.ones(n)
    for a, b in SILENCIOS.get(cid, []):
        mudo[int(ancora(*a) * SR):(int(ancora(*b) * SR) if b else n)] = 0
    mus *= uniform_filter1d(mudo, int(.05 * SR))[:, None]
    amb = ambiente(n, cena["cenario"], cena["luz"], rng)
    # ducking: a presença de voz abaixa trilha e ambiente
    nivel = np.sqrt(np.maximum(0, uniform_filter1d(voz.mean(1) ** 2, int(.05 * SR)))); lig = (nivel > .008).astype(float)
    duck = np.clip(uniform_filter1d(lig, int(.25 * SR)) * 1.4, 0, 1)[:, None]
    fundo = mus * .55 * db(-9 * duck) + amb * db(-4 * duck) + fx * db(-3 * duck)
    mix = voz + fundo
    f1, f2 = int(.01 * SR), int(.06 * SR); mix[:f1] *= np.linspace(0, 1, f1)[:, None]; mix[-f2:] *= np.linspace(1, 0, f2)[:, None]
    y, lufs, pico = masterizar(mix); gravar(pasta / f"{cid}_mix.wav", y)
    fala = duck[:, 0] > .99
    razao = 20 * np.log10(np.sqrt(np.mean(voz[fala] ** 2)) / np.sqrt(np.mean(fundo[fala] ** 2)))
    print(f"{cid} {dur:.2f}s {quadros}q {lufs:.1f} LUFS pico {pico:.1f} dBTP voz/fundo {razao:.0f} dB", flush=True)
    return {"duracao": round(dur, 4), "quadros": quadros, "mix": f"{cid}_mix.wav",
            "falas": [{"id": i, "personagem": F[i]["personagem"], "inicio": round(ini[i], 4), "fim": round(ini[i] + len(som[i]) / SR, 4),
                       "frases": frases[i], "boca": curva_boca(som[i])} for i in F],
            "efeitos": sorted(lista, key=lambda e: e["tempo"])}

def conferir(roteiro, pasta):
    T = json.loads((pasta / "tempos.json").read_text())
    for modo in ("fala isolada", "dentro do mix"):
        tot = ruim = 0
        for c in roteiro["cenas"]:
            mix = ler(pasta / T[c["id"]]["mix"]).mean(1)
            for f, q in zip(c["falas"], T[c["id"]]["falas"]):
                x = ler(pasta / f"{f['id']}.wav") if modo == "fala isolada" else mix[int(max(0, q["inicio"] - .05) * SR):int((q["fim"] + .1) * SR)]
                o = ouvir(x)
                if o is None: return
                p, _ = perdidas(f["texto"], o[0]); tot += len(palavras(f["texto"])); ruim += len(p)
                if p: print(f"  [{modo}] {f['id']} perdidas {p}: {f['texto']!r} => {o[0]!r}")
        print(f"{modo}: {tot - ruim}/{tot} palavras reconhecidas ({100 * (tot - ruim) / tot:.0f}%)", flush=True)

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--capitulo", default="capitulo-01"); ap.add_argument("--vozes", nargs="*"); ap.add_argument("--conferir", action="store_true")
    a = ap.parse_args()
    roteiro = json.loads((RAIZ / a.capitulo / "roteiro/roteiro.json").read_text()); pasta = RAIZ / a.capitulo / "audio"; pasta.mkdir(parents=True, exist_ok=True)
    if a.conferir: return conferir(roteiro, pasta)
    tj = pasta / "tempos.json"; frases = {}
    if tj.exists():
        frases = {f["id"]: f["frases"] for c in json.loads(tj.read_text()).values() for f in c["falas"]}
    for c in roteiro["cenas"]:
        for f in c["falas"]:
            pedir = a.vozes is not None and (not a.vozes or f["id"] in a.vozes)
            if pedir or f["id"] not in frases or not (pasta / f"{f['id']}.wav").exists():
                frases[f["id"]] = gravar_fala(f, pasta)
    T = {c["id"]: montar(c, pasta, frases) for c in roteiro["cenas"]}
    tj.write_text(json.dumps(T, ensure_ascii=False, indent=1))
    print(f"total {sum(c['duracao'] for c in T.values()):.2f}s")
    for k, c in T.items():
        if not 12 <= c["duracao"] <= 15: print(f"AVISO: {k} com {c['duracao']:.2f}s, fora de 12 a 15 s")

if __name__ == "__main__":
    main()
