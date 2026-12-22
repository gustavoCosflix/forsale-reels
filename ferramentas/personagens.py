"""Personagens 3D da série "Irmãos Abacaxi" (bpy 5.x, tudo por código).

    rig = criar("abacaxao" | "caxinho", colecao=None)
    pose(rig, "parado", 1); expressao(rig, "feliz", 1); olhar(rig, 0.3, 0, 1)
    boca(rig, 0.6, 10); piscar(rig, 30)

Pés na origem de rig["raiz"], frente = -Y, metros. ".L" = esquerda DO PERSONAGEM (+X).
A malha é gerada por campos de distância (corpo/roupa) e por uma superfície paramétrica (cabeça);
o resultado fica em cache (pasta temporária, chave = hash deste arquivo).
"""
import hashlib
import math
import os
import tempfile

import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector

EMOCOES = ("neutro", "feliz", "triste", "bravo", "malicioso", "surpreso")
POSES = ("parado", "bracos_cruzados", "falando_a", "falando_b", "apontando", "flexao_biceps",
         "levantando_peso", "cansado", "mao_no_ombro", "comemorando", "caido", "andando_a", "andando_b")

# ============================================================ matemática / SDF


def V(*a):
    return np.array(a, dtype=np.float32)


def norm(v):
    v = np.asarray(v, dtype=np.float32)
    return v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-9)


def sstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def smin(a, b, k):
    h = np.maximum(k - np.abs(a - b), 0) / k
    return np.minimum(a, b) - h * h * k * 0.25


def smax(a, b, k):
    return -smin(-a, -b, k)


def cone(p, a, b, ra, rb):
    a, b = np.asarray(a, np.float32), np.asarray(b, np.float32)
    ba = b - a
    pa = p - a
    h = np.clip(pa @ ba / float(ba @ ba), 0, 1)
    return np.linalg.norm(pa - h[:, None] * ba, axis=1) - (ra + (rb - ra) * h)


def base_orto(d, hint):
    """Matriz (colunas) com 1a coluna = d e 2a o mais perto possível de hint."""
    d = norm(d)
    h = np.asarray(hint, np.float32)
    h = norm(h - d * float(h @ d))
    return np.stack([d, h, np.cross(d, h)], axis=1)


def elip(p, c, r, R=None):
    q = p - np.asarray(c, np.float32)
    if R is not None:
        q = q @ R
    r = np.asarray(r, np.float32)
    k0 = np.linalg.norm(q / r, axis=1)
    k1 = np.linalg.norm(q / (r * r), axis=1) + 1e-6
    return k0 * (k0 - 1) / k1


def caixa(p, c, half, rd, R=None):
    q = p - np.asarray(c, np.float32)
    if R is not None:
        q = q @ R
    q = np.abs(q) - (np.asarray(half, np.float32) - rd)
    return np.linalg.norm(np.maximum(q, 0), axis=1) + np.minimum(q.max(axis=1), 0) - rd


_rng = np.random.default_rng(7)
_PERM = _rng.permutation(256).astype(np.int32)
_VAL = _rng.random(256).astype(np.float32) * 2 - 1


def ruido(p, f=1.0, semente=0):
    q = p * f + semente * 17.3
    i = np.floor(q).astype(np.int32)
    t = q - i
    t = t * t * t * (t * (t * 6 - 15) + 10)
    out = 0
    for dx in (0, 1):
        wx = t[:, 0] if dx else 1 - t[:, 0]
        hx = _PERM[(i[:, 0] + dx) & 255]
        for dy in (0, 1):
            wy = t[:, 1] if dy else 1 - t[:, 1]
            hy = _PERM[(hx + i[:, 1] + dy) & 255]
            for dz in (0, 1):
                wz = t[:, 2] if dz else 1 - t[:, 2]
                out = out + _VAL[_PERM[(hy + i[:, 2] + dz) & 255]] * wx * wy * wz
    return out


def dobras(p, d, f, semente=0, turb=1.6, ft=9.0):
    """Dobras de tecido: cristas ao longo da direção perpendicular a d, em [-1,1]."""
    d = norm(d)
    q = p - (p @ d)[:, None] * d * .72                       # ruído esticado ao longo da dobra
    fase = (p @ d) * f + .75 * turb * ruido(q, ft * .75, semente)
    s = .5 + .5 * np.cos(fase * 2 * np.pi)
    amp = np.clip(.62 + .85 * ruido(q, ft * .9, semente + 5), 0, 1.2)
    return (s ** 1.7 * 1.5 - .5) * amp


def lote(f, p, n=250000):
    if len(p) <= n:
        return f(p).astype(np.float32)
    return np.concatenate([f(p[i:i + n]).astype(np.float32) for i in range(0, len(p), n)])


def grad(f, p, e=0.0012):
    ks = V(1, -1, -1), V(-1, -1, 1), V(-1, 1, -1), V(1, 1, 1)
    g = 0
    for k in ks:
        g = g + k * lote(f, p + k * e)[:, None]
    return g / (4 * e)


# ============================================================ malha (surface nets esparsa)


def vizinhos(faces, n):
    a = np.concatenate([faces[:, i] for i in range(4)] * 2)
    b = np.concatenate([faces[:, (i + 1) % 4] for i in range(4)] + [faces[:, (i - 1) % 4] for i in range(4)])
    return a, b, np.maximum(np.bincount(a, minlength=n), 1).astype(np.float32)


def media(viz, x):
    a, b, c = viz
    if x.ndim == 1:
        return np.bincount(a, x[b], minlength=len(c)).astype(np.float32) / c
    return np.stack([np.bincount(a, x[b, i], minlength=len(c)) / c for i in range(x.shape[1])], 1).astype(np.float32)


def malha(f, lo, hi, h, it=4):
    lo, hi = V(*lo), V(*hi)
    B = 6
    nb = np.ceil((hi - lo) / (h * B)).astype(int)
    g = np.stack(np.meshgrid(*[np.arange(k) for k in nb], indexing="ij"), -1).reshape(-1, 3)
    d = lote(f, (lo + (g + 0.5) * h * B).astype(np.float32))
    at = g[np.abs(d) < h * B * 1.5]
    vol = np.full(nb * B + 1, 1.0, np.float32)
    # preenche o interior com sinal negativo por bloco
    dv = d.reshape(nb)
    vol[:-1, :-1, :-1] = np.repeat(np.repeat(np.repeat(np.where(dv < 0, -1, 1), B, 0), B, 1), B, 2)
    o = np.stack(np.meshgrid(*[np.arange(B)] * 3, indexing="ij"), -1).reshape(-1, 3)
    idx = (at[:, None] * B + o[None]).reshape(-1, 3)
    vol[idx[:, 0], idx[:, 1], idx[:, 2]] = lote(f, (lo + idx * h).astype(np.float32))
    ins = vol < 0
    nid = np.array(ins.shape)
    st = np.array([nid[1] * nid[2], nid[2], 1])
    qs = []
    for ax in range(3):
        s0 = [slice(None)] * 3
        s1 = [slice(None)] * 3
        s0[ax] = slice(0, -1)
        s1[ax] = slice(1, None)
        a, b = ins[tuple(s0)], ins[tuple(s1)]
        e = np.argwhere(a != b)
        e = e[((e > 0) & (e < nid - 2)).all(1)]
        u, w = [(1, 2), (2, 0), (0, 1)][ax]
        du = np.zeros(3, int); du[u] = 1
        dw = np.zeros(3, int); dw[w] = 1
        q = np.stack([(e - du - dw) @ st, (e - dw) @ st, e @ st, (e - du) @ st], 1)
        fl = ~a[tuple(e.T)]
        q[fl] = q[fl][:, ::-1]
        qs.append(q)
    q = np.concatenate(qs)
    un, inv = np.unique(q, return_inverse=True)
    F = inv.reshape(-1, 4).astype(np.int64)
    c = np.stack([un // st[0], (un // st[1]) % nid[1], un % nid[2]], 1)
    P = (lo + (c + 0.5) * h).astype(np.float32)
    viz = vizinhos(F, len(P))
    P = media(viz, P)
    for k in range(it):
        P = projeta(f, P, h)
        if k < it - 1:
            P = 0.5 * P + 0.5 * media(viz, P)
    return P, F


def projeta(f, P, h=0.004):
    g = grad(f, P)
    d = lote(f, P)
    gg = (g * g).sum(1) + 1e-6
    st = np.clip(d / gg, -h * 1.5, h * 1.5)
    return (P - g * st[:, None]).astype(np.float32)


def compacta(P, F, keep):
    F = F[keep]
    us, inv = np.unique(F, return_inverse=True)
    return P[us], inv.reshape(-1, F.shape[1])


def recorta(f, P, F, g, it=5):
    """Mantém g<0 e encosta a borda exatamente em g=0 (bainha limpa)."""
    P, F = compacta(P, F, lote(g, P[F].mean(1)) < 0)
    e = np.concatenate([F[:, [i, (i + 1) % 4]] for i in range(4)])
    e.sort(axis=1)
    u, c = np.unique(e, axis=0, return_counts=True)
    ed = u[c == 1]
    bd = np.unique(ed)
    mp = np.full(len(P), -1); mp[bd] = np.arange(len(bd))
    a = mp[ed].ravel(); b = mp[ed[:, ::-1]].ravel()
    cn = np.maximum(np.bincount(a, minlength=len(bd)), 1)
    Q = P[bd]
    for k in range(it):
        for ff in (g, f):
            Q = projeta(ff, Q, 0.006)
        if k < it - 1:
            m = np.stack([np.bincount(a, Q[b, i], minlength=len(bd)) / cn for i in range(3)], 1)
            Q = (0.4 * Q + 0.6 * m).astype(np.float32)
    P = P.copy()
    P[bd] = Q
    # relaxa a 1a fila interna
    viz = vizinhos(F, len(P))
    fix = np.zeros(len(P), bool); fix[bd] = True
    perto = np.zeros(len(P), bool)
    perto[F[fix[F].any(1)].ravel()] = True
    m = perto & ~fix
    for _ in range(3):
        P[m] = 0.4 * P[m] + 0.6 * media(viz, P)[m]
        P[m] = projeta(f, P[m], 0.004)
    return P, F


def normais(P, F):
    n = np.cross(P[F[:, 2]] - P[F[:, 0]], P[F[:, 3]] - P[F[:, 1]])
    N = np.stack([sum(np.bincount(F[:, i], n[:, k], minlength=len(P)) for i in range(4)) for k in range(3)], 1)
    return norm(N)


def cavidade(P, F, it=3):
    """>0 em vincos, <0 em cristas (aprox. -1..1)."""
    viz = vizinhos(F, len(P))
    N = normais(P, F)
    Q = P
    for _ in range(3):
        Q = media(viz, Q)
    c = ((Q - P) * N).sum(1)
    for _ in range(it):
        c = media(viz, c)
    return np.clip(c / 0.0009, -1, 1)


def tubo(C, r, n=8, fechado=False):
    C = np.asarray(C, np.float32)
    m = len(C)
    T = norm(np.roll(C, -1, 0) - np.roll(C, 1, 0)) if fechado else norm(np.gradient(C, axis=0))
    up = V(0, 0, 1) if abs(T[0][2]) < 0.9 else V(0, 1, 0)
    A = []
    a = norm(np.cross(T[0], up))
    for t in T:
        a = norm(a - t * float(a @ t))
        A.append(a)
    A = np.array(A)
    B = np.cross(T, A)
    r = np.broadcast_to(np.asarray(r, np.float32), (m,))
    if not fechado:
        r = r.copy(); r[0] *= 0.35; r[-1] *= 0.35
    th = np.arange(n) / n * 2 * np.pi
    P = C[:, None] + r[:, None, None] * (np.cos(th)[None, :, None] * A[:, None] + np.sin(th)[None, :, None] * B[:, None])
    F = []
    for i in range(m if fechado else m - 1):
        j = (i + 1) % m
        for k in range(n):
            l = (k + 1) % n
            F.append((i * n + k, i * n + l, j * n + l, j * n + k))
    return P.reshape(-1, 3).astype(np.float32), np.array(F)


def junta(*ms):
    P, F, C, o = [], [], [], 0
    for m in ms:
        P.append(m[0]); F.append(m[1] + o); o += len(m[0])
        C.append(m[2])
    return np.concatenate(P), np.concatenate(F), np.concatenate(C)


def cor(n, rgb):
    return np.broadcast_to(V(*rgb), (n, 3)).copy()


def mix(a, b, t):
    t = np.asarray(t, np.float32)[..., None]
    return np.asarray(a, np.float32) * (1 - t) + np.asarray(b, np.float32) * t


# ============================================================ especificações

ESP = {
    "abacaxao": dict(
        ombro=V(.225, .015, 1.365), ang=47, Lu=.285, Lf=.265, quadril=V(.090, .005, .90), joelho=V(.108, -.012, .50),
        tornoz=V(.122, .025, .105), z_quadril=.92, z_coluna=1.02, z_peito=1.17, z_pesc=1.40, z_cab=1.47,
        C=V(0, -.010, 1.680), W=.184, H=.234, D=.94, hx=1.0, olho=1.0,
        mao=dict(pl=.085, pw=.086, pt=.036, fl=.088, fr=.0114, sp=.0228), h=.0042,
        pele=(.74, .262, .013), pele_esc=(.32, .072, .005), pele_luz=(.88, .415, .026), casca=(.37, .125, .012)),
    "caxinho": dict(
        ombro=V(.118, .012, 1.035), ang=50, Lu=.215, Lf=.205, quadril=V(.062, .005, .69), joelho=V(.072, -.010, .375),
        tornoz=V(.078, .022, .075), z_quadril=.705, z_coluna=.79, z_peito=.90, z_pesc=1.07, z_cab=1.125,
        C=V(0, -.008, 1.309), W=.167, H=.206, D=.95, hx=.9, olho=1.13,
        mao=dict(pl=.062, pw=.057, pt=.023, fl=.066, fr=.0071, sp=.0158), h=.0032,
        pele=(.66, .345, .018), pele_esc=(.28, .125, .006), pele_luz=(.76, .48, .035), casca=(.31, .215, .018)),
}


def eixos(E):
    """Referencial dos braços em A-pose (lado +X)."""
    a = math.radians(E["ang"])
    d = V(math.cos(a), 0, -math.sin(a))
    u = V(math.sin(a), 0, math.cos(a))
    fr = V(0, -1, 0)
    b = norm(d * math.cos(.2) + fr * math.sin(.2))
    S = E["ombro"]
    El = S + d * E["Lu"]
    W = El + b * E["Lf"]
    n = -u                                   # palma
    l = norm(np.cross(n, b) * 1.0)
    if l[1] > 0:
        l = -l                               # lado do polegar = frente
    return dict(S=S, d=d, u=u, f=fr, E=El, b=b, W=W, n=n, l=l)


def dedos(E, X):
    m = E["mao"]
    W, b, l, n = X["W"], X["b"], X["l"], X["n"]
    out = []
    for i, (k, esc) in enumerate([(1.5, .93), (.5, 1.05), (-.5, 1.0), (-1.5, .80)]):
        r = m["fr"] * (1 if i < 3 else .9)
        d = norm(b + l * k * .095 + n * .06)
        A = W + b * (m["pl"] * (.98 - .035 * abs(k - .3) ** 1.5)) + l * k * m["sp"]
        B = A + d * m["fl"] * esc * .50
        d2 = norm(d + n * .16)
        C = B + d2 * m["fl"] * esc * .50
        out.append((A, B, C, r))
    A = W + b * m["pl"] * .30 + l * m["pw"] * .36 + n * m["pt"] * .1
    d = norm(b * .72 + l * .62 + n * .30)
    B = A + d * m["fl"] * .52
    d2 = norm(b * .92 + l * .32 + n * .22)
    out.append((A, B, B + d2 * m["fl"] * .42, m["fr"] * 1.12))
    return out


def sdf_mao(p, E, X, D):
    m = E["mao"]
    W, b, l, n = X["W"], X["b"], X["l"], X["n"]
    d = None
    for A, B, C, r in D[:4]:
        q = smin(cone(p, A, B, r * 1.06, r), cone(p, B, C, r, r * .86), .004)
        d = q if d is None else smin(d, q, .0025)
    R = np.stack([b, l, n], 1)
    pl = caixa(p, W + b * m["pl"] * .52, (m["pl"] * .54, m["pw"] * .5, m["pt"] * .5), m["pt"] * .49, R)
    pl = smin(pl, elip(p, W + b * m["pl"] * .38 + l * m["pw"] * .30 + n * m["pt"] * .35,
                       (m["pl"] * .36, m["pw"] * .22, m["pt"] * .5), R), .012)
    d = smin(d, pl, m["pt"] * .35)
    A, B, C, r = D[4]
    t = smin(cone(p, A, B, r * 1.25, r), cone(p, B, C, r, r * .85), .005)
    return smin(d, t, m["pt"] * .4)


def sim(p):
    q = p.copy()
    q[:, 0] = np.sqrt(p[:, 0] ** 2 + .006 ** 2)
    return q


def sdf_bracos_forte(q, E, X, D):
    S, d, u, f, El, b, W = [X[k] for k in "SdufEbW"]
    R = np.stack([d, f, u], 1)
    Rb = base_orto(b, f)
    at = lambda t, ff=0, uu=0: S + d * t + f * ff + u * uu
    a = cone(q, S, El, .058, .046)
    a = smin(a, elip(q, at(.034, .034, .012), (.098, .050, .066), R), .02)     # deltoide ant.
    a = smin(a, elip(q, at(.034, -.030, .012), (.094, .050, .064), R), .016)
    a = smin(a, elip(q, at(.055, .002, .026), (.105, .050, .054), R), .014)
    a = smin(a, elip(q, at(.172, .034, .004), (.086, .043, .050), R), .013)    # bíceps
    a = smin(a, elip(q, at(.158, -.032, .010), (.100, .042, .044), R), .012)   # tríceps
    a = smin(a, elip(q, at(.150, -.028, -.026), (.095, .036, .032), R), .010)
    fb = cone(q, El, W, .050, .036)
    fb = smin(fb, elip(q, El + b * .070 + u * .014 + f * .010, (.095, .049, .044), Rb), .014)
    fb = smin(fb, elip(q, El + b * .075 - u * .016 - f * .006, (.092, .046, .040), Rb), .012)
    a = smin(a, fb, .020) - .0045 * (1 - sstep(E["Lf"] * .55, E["Lf"] * .95, (q - El) @ b))
    return smin(a, sdf_mao(q, E, X, D), .022)


def sdf_tronco_forte(q, pano=False):
    t = elip(q, (0, .005, 1.240), (.186, .118, .175))
    t = smin(t, elip(q, (0, .0, 1.02), (.143, .096, .170)), .06)
    t = smin(t, elip(q, (0, .012, .905), (.158, .108, .110)), .05)
    t = smin(t, elip(q, (.134, .026, 1.205), (.056, .080, .210), base_orto((1, 0, -.22), (0, 1, 0))), .05)   # dorsal
    t = smin(t, cone(q, (.0, .035, 1.415), (.205, .020, 1.380), .058, .048), .04)                          # trapézio
    t = smin(t, elip(q, (.092, -.084, 1.280), (.102, .056, .078), base_orto((1, .25, .12), (0, -1, 0))), .016)  # peitoral
    for z, w in ((1.165, .037), (1.098, .036), (1.030, .034)):
        t = smin(t, elip(q, (.037, -.078 if pano else -.080, z), (w, .026, .034)), .020 if pano else .010)
    t = smin(t, elip(q, (.115, -.045, 1.07), (.038, .045, .10)), .016)
    t = smin(t, cone(q, (0, .022, 1.36), (0, .004, 1.53), .080, .074), .035)
    t = smin(t, cone(q, (.022, -.052, 1.392), (.062, -.018, 1.50), .012, .016), .018)                       # esternocleido
    return t


def sdf_corpo_forte(E, X, D):
    def f(p):
        q = sim(p)
        return smin(sdf_tronco_forte(q), sdf_bracos_forte(q, E, X, D), .034)
    return f


def sdf_corpo_fraco(E, X, D):
    S, d, u, fr, El, b, W = [X[k] for k in "SdufEbW"]
    K, T, Q = E["joelho"], E["tornoz"], E["quadril"]

    def f(p):
        q = sim(p)
        t = elip(q, (0, .005, .935), (.112, .073, .125))
        t = smin(t, elip(q, (0, .0, .80), (.085, .062, .120)), .05)
        t = smin(t, elip(q, (0, .01, .705), (.100, .075, .070)), .05)
        t = smin(t, cone(q, (0, .012, 1.0), (0, .002, 1.18), .043, .040), .03)
        t = smin(t, cone(q, (0, .012, 1.045), S, .030, .034), .03)
        t = smin(t, cone(q, (.012, -.036, 1.030), S + V(-.02, -.02, .012), .006, .007), .010)      # clavícula
        a = cone(q, S, El, .036, .024)
        a = smin(a, elip(q, S + d * .12 + fr * .008, (.065, .025, .025), np.stack([d, fr, u], 1)), .012)
        a = smin(a, elip(q, El + V(.0, .012, .0), (.020, .016, .018)), .014)                      # cotovelo
        fb = smin(cone(q, El, W, .0245, .0185), elip(q, El + b * .055, (.06, .027, .026), base_orto(b, fr)), .012)
        a = smin(a, fb, .012)
        a = smin(a, sdf_mao(q, E, X, D), .014)
        t = smin(t, a, .018)
        g = cone(q, Q, K, .062, .037)
        g = smin(g, elip(q, K + V(0, -.016, .004), (.030, .024, .034)), .014)                      # joelho
        c = cone(q, K, T, .034, .0235)
        c = smin(c, elip(q, K + (T - K) * .28 + V(0, .016, 0), (.032, .032, .075)), .014)
        g = smin(g, c, .012)
        x0 = T[0]
        pf = elip(q, (x0, .032, .043), (.030, .034, .034))
        pf = smin(pf, cone(q, (x0, .015, .058), (x0 + .004, -.085, .036), .030, .0225), .02)
        pf = smin(pf, elip(q, (x0 + .003, -.060, .034), (.041, .062, .020)), .02)
        for i, (dx, y, r) in enumerate([(-.027, -.121, .0150), (-.004, -.126, .0110), (.0135, -.120, .0102), (.0285, -.110, .0096), (.0415, -.097, .0088)]):
            pf = smin(pf, cone(q, (x0 + dx * .8 + .003, -.085, .034), (x0 + dx + .003, y, .029), r, r), .0025)
        g = smin(g, pf, .02)
        return smin(t, g, .02)
    return f


# ============================================================ pesos (mesma função para corpo e roupa)


def segmentos(E, X, D):
    """[(osso, [(a, b, raio)...])] — .L é +X; .R é espelhado."""
    Q, K, T = E["quadril"], E["joelho"], E["tornoz"]
    S = X["S"]
    forte = E["hx"] == 1.0
    rt = .125 if forte else .085
    zc, zp, zn, zk = E["z_coluna"], E["z_peito"], E["z_pesc"], E["z_cab"]
    zq = E["z_quadril"]
    centro = [
        ("quadril", [(V(-Q[0], .01, zq - .03), V(Q[0], .01, zq - .03), rt), (V(0, 0, zq - .02), V(0, 0, zc - .02), rt)]),
        ("coluna", [(V(0, 0, zc), V(0, 0, zp - .03), rt)]),
        ("peito", [(V(-S[0] * .55, 0, zp + .06), V(S[0] * .55, 0, zp + .06), rt), (V(0, 0, zp), V(0, 0, zn - .06), rt)]),
        ("pescoco", [(V(0, .01, zn + .01), V(0, 0, zk), rt * .55)]),
        ("cabeca", [(V(0, 0, zk + .04), V(0, 0, zk + .3), rt * .6)]),
    ]
    ra = .062 if forte else .036
    rf = .045 if forte else .026
    rl = .085 if forte else .060
    m = E["mao"]
    lado = [
        ("ombro", [(V(S[0] * .42, .01, S[2] + .005), S * V(.80, 1, 1), ra * 1.0)]),
        ("braco", [(S + X["d"] * .02, X["E"], ra)]),
        ("antebraco", [(X["E"], X["W"], rf)]),
        ("mao", [(X["W"] + X["b"] * m["pl"] * .15, X["W"] + X["b"] * m["pl"] * .85, m["pw"] * .42)]),
        ("coxa", [(Q, K, rl)]),
        ("canela", [(K, T, rl * .75)]),
        ("pe", [(T, V(T[0], -.12, .03), rl * .6)]),
    ]
    return centro, lado


def dseg(p, a, b):
    ba = b - a
    pa = p - a
    h = np.clip(pa @ ba / float(ba @ ba), 0, 1)
    return np.linalg.norm(pa - h[:, None] * ba, axis=1)


def pesos(P, E, X, D, so=None):
    """-> dict osso -> pesos (n,)"""
    centro, lado = segmentos(E, X, D)
    n = len(P)
    W = {}
    pw = 6.0
    for nome, segs in centro:
        e = np.min([dseg(P, a, b) / r for a, b, r in segs], 0)
        W[nome] = np.maximum(e, .15) ** -pw
    for s, suf in ((1, ".L"), (-1, ".R")):
        q = P * V(s, 1, 1)
        for nome, segs in lado:
            e = np.min([dseg(q, a, b) / r for a, b, r in segs], 0)
            if nome in ("coxa", "canela", "pe"):
                e = e * (1 + 5 * np.clip(-q[:, 0] / .05, 0, 4))
                if nome == "coxa":
                    e = e * (1 + 1.2 * sstep(E["quadril"][2] - .01, E["quadril"][2] + .10, q[:, 2]))
            else:
                e = e * (1 + 6 * np.clip(-q[:, 0] / .05, 0, 4))
            if nome in ("braco", "antebraco"):                      # axila/dorsal ficam com o tronco
                uu = (q - X["S"]) @ X["u"]
                e = e * (1 + 1.6 * sstep(-1.05 * E["hx"] ** 4 * .062, -.125 * E["hx"] ** 4, uu) * ((q - X["S"]) @ X["d"] < E["Lu"] * .9))
            w = np.maximum(e, .15) ** -pw
            if nome == "mao":
                tb = (q - X["W"]) @ X["b"]
                w = w * (1 + 1e5 * sstep(.12, .75, tb / E["mao"]["pl"]) * (e < 4.5))
                # dedos: cadeia vencedora, separação dura entre dedos
                m = E["mao"]
                ds = np.stack([np.minimum(dseg(q, a, b), dseg(q, b, c)) - r for a, b, c, r in D])
                win = ds.argmin(0)
                for i, (a, b, c, r) in enumerate(D):
                    dd = norm(b - a)
                    t = (q - a) @ dd
                    L1 = np.linalg.norm(b - a)
                    j = .010 if E["hx"] == 1 else .007
                    ini = -.2 * m["fl"] if i < 4 else 0.0
                    dentro = (win == i) * sstep(ini * .5 - j, ini * .5 + j * 1.4, t) * (ds[i] < r * 1.2)
                    seg2 = sstep(L1 - j, L1 + j, t)
                    nm = f"dedo{i + 1}" if i < 4 else "polegar"
                    W[f"{nm}_1{suf}"] = w * dentro * (1 - seg2)
                    W[f"{nm}_2{suf}"] = w * dentro * seg2
                    w = w * (1 - dentro)
            W[nome + suf] = w
    if so:
        W = {k: v for k, v in W.items() if k.split(".")[0] in so}
    ks = list(W)
    M = np.stack([W[k] for k in ks], 1)
    M /= M.sum(1, keepdims=True)
    # mantém os 5 maiores
    if M.shape[1] > 5:
        lim = np.sort(M, 1)[:, -5][:, None]
        M[(M < lim) | (M < .004)] = 0
        M /= M.sum(1, keepdims=True)
    return {k: M[:, i] for i, k in enumerate(ks) if M[:, i].max() > 0}


# ============================================================ cabeça paramétrica

NEUTRO = dict(Hu=.037, Hl=.027, tilt=0., brow=0., btilt=0., barch=0., ba=0., bl=0., cl=.005, cr=.005, wide=1., oU=0., oL=0.,
              cheek=0., pucker=0., sneer=0.)
EXPR = {   # tilt>0: canto interno da pálpebra desce (bravo); btilt>0: ponta interna da sobrancelha desce
    "feliz": dict(Hu=.040, Hl=.019, brow=.012, barch=.006, cl=.021, cr=.021, wide=1.22, oU=.006, oL=.021, cheek=1.),
    "triste": dict(Hu=.031, Hl=.029, tilt=-.012, brow=.006, btilt=-.020, cl=-.017, cr=-.017, wide=.88, oU=0, oL=.0, pucker=.5),
    "bravo": dict(Hu=.028, Hl=.020, tilt=.016, brow=-.016, btilt=.022, cl=-.012, cr=-.012, wide=1.02, oU=.010, oL=.011, sneer=1.),
    "malicioso": dict(Hu=.021, Hl=.017, tilt=.009, brow=-.004, btilt=.013, ba=.022, bl=.0035, cl=.027, cr=.002, wide=1.14, oU=.002, oL=.003, cheek=.55),
    "surpreso": dict(Hu=.054, Hl=.036, brow=.026, barch=.008, wide=.72, oU=.012, oL=.036, pucker=.4),
}


class Cabeca:
    def __init__(s, E):
        s.E = E
        s.k = E["W"] / .2
        s.W, s.H, s.D, s.C = E["W"], E["H"], E["D"], E["C"]
        k = s.k
        s.ze, s.zm = .012 * k, -.108 * k
        s.xe, s.we = .083 * k * (1 + .02 * (E["olho"] - 1)), .056 * k * E["olho"]
        s.wm = .060 * k
        s.eo = E["olho"]
        s.Re = .072 * k * E["olho"]
        az = s.xe / s.W
        r = s.base(az, V(s.ze))[0]
        pt = V(r * math.sin(az), -r * math.cos(az) * s.D, s.ze)
        nn = norm(V(math.sin(az) * .55, -1, .02))
        s.ce = pt - nn * (s.Re - .0110 * k)
        s.nn = nn

    def base(s, az, z):
        u = np.clip(np.abs(z / s.H), 0, 1)
        rho = s.W * (1 - u ** 2.5) ** (1 / 2.15)
        return rho * (1 - .10 * np.clip(z / s.H, -1, 1) * 1.0 + .0)

    def casca(s, az, z):
        N = 15
        a = az * N / (2 * np.pi)
        b = z / (s.H * .335)
        p, q = a + b, a - b
        u, w = p - np.floor(p) - .5, q - np.floor(q) - .5
        pc, qc = np.floor(p) + .5, np.floor(q) + .5
        azc = (pc + qc) / 2 * 2 * np.pi / N
        zc = (pc - qc) / 2 * s.H * .335
        m = np.maximum(np.abs(u), np.abs(w)) * 2
        # suavização na aresta com o losango vizinho (evita serrilhado na borda rosto/casca)
        pu = np.abs(u) > np.abs(w)
        pv, qv = np.where(pu, pc + np.where(u > 0, 1, -1), pc), np.where(pu, qc, qc + np.where(w > 0, 1, -1))
        def am_(p_, q_):
            return sstep(.98, 1.16, s.mascara(((p_ + q_) * np.pi / N + np.pi) % (2 * np.pi) - np.pi, (p_ - q_) / 2 * s.H * .335))
        t_ = sstep(.80, 1.0, m) * .5
        s.am = am_(pc, qc) * (1 - t_) + am_(pv, qv) * t_
        # coordenadas locais do losango: lateral / vertical
        la, ve = (u + w), (u - w)
        return m, azc, zc, la, ve, pc * 7.1 + qc * 3.3

    def mascara(s, az, z):
        k = s.k
        x = az * s.W
        return np.sqrt((x / (.176 * k)) ** 2 + (np.abs((z + .012 * k) / (.180 * k))) ** 2.0)

    def surf(s, X, z, lado, fenda, prm, relevo=True):
        """X,z: coord. materiais do rosto. Devolve posição (n,3) e raio."""
        g = dict(NEUTRO); g.update(prm)
        k = s.k
        X0, z0 = X, z
        front = np.exp(-(X / (.17 * k)) ** 4)
        # ---- boca
        t = z - s.zm
        ac = np.where(fenda == 2, lado > 0, t > 0)
        sm = X / s.wm
        q = np.clip(1 - np.abs(sm) ** 2.4, 0, 1) ** .72
        dz = np.where(ac, g["oU"] * k * q * np.exp(-(t / (.045 * k)) ** 2),
                      -g["oL"] * k * q * np.exp(-(np.abs(t) / (.085 * k)) ** 2.4))
        dz = dz - (1 - ac) * g["oL"] * k * .18 * np.exp(-(X / (.10 * k)) ** 2) * sstep(0, .05 * k, -t) * sstep(-s.H, -s.H * .8, z)
        cs = np.where(X > 0, g["cl"], g["cr"]) * k
        am = np.minimum(np.abs(sm), 1.6)
        lift = np.where(am < 1, am ** 1.8, np.exp(-((am - 1) / .55) ** 2))
        wz = np.exp(-(t / (.050 * k)) ** 2)
        dz = dz + cs * lift * wz
        dX = X * (g["wide"] - 1) * np.exp(-(X / (.095 * k)) ** 4) * wz
        X, z = X + dX, z + dz * front
        # ---- olhos
        xa = np.abs(X0)
        se = (xa - s.xe) / s.we
        qe = np.clip(1 - np.abs(se) ** 2.5, 0, 1) ** .80
        te = z0 - s.ze
        ace = np.where(fenda == 1, lado > 0, te > 0)
        up = (g["Hu"] * s.eo * k + g["tilt"] * s.eo * k * se * .95) * qe + g["bl"] * k * qe * (X0 > 0)
        dn = g["Hl"] * s.eo * k * qe
        T = .082 * k * s.eo
        ph = lambda x: np.where(x < 1, (1 - np.clip(x, 0, 1)) ** 2 * (1 + 2 * np.clip(x, 0, 1)), 0)
        z = z + np.where(ace, up * ph(np.abs(te) / T), -dn * ph(np.abs(te) / (T * .8)))
        # ---- superfície
        az = X / s.W
        r = s.base(az, z)
        gs = lambda x, y, a, b: np.exp(-((X - x * k) / (a * k)) ** 2 - ((z - y * k) / (b * k)) ** 2)
        off = np.zeros_like(r)
        off += .021 * gs(0, -.050, .017, .016) + .008 * gs(0, -.015, .012, .035)            # nariz
        off += .007 * (gs(.017, -.055, .010, .009) + gs(-.017, -.055, .010, .009))
        off += .006 * gs(0, -.112, .075, .035)                                               # focinho
        off += .006 * gs(0, -.168, .045, .020)                                               # queixo
        ck = .003 + .014 * g["cheek"]
        for sg in (1, -1):
            off += ck * gs(sg * .108, -.058 + .010 * g["cheek"], .038, .030)
            off += -.004 * gs(sg * .083, .078, .06, .018)                                    # sob a sobrancelha
            off += .004 * g["cheek"] * gs(sg * .086, -.030, .05, .010)
            off -= .004 * g["cheek"] * np.exp(-((np.abs(X) - .084 * k) / (.010 * k)) ** 2) * wz * (np.sign(X) == sg)
        off += g["sneer"] * .006 * gs(0, .055, .022, .022)
        lab = np.exp(-((t - (.0070 + .0016 * np.cos(X0 / k / .0085) * np.exp(-(X0 / k / .022) ** 2)) * k) / (.0062 * k)) ** 2) * ac * .9 + np.exp(-((t + .0095 * k) / (.0080 * k)) ** 2) * (1 - ac) * 1.15
        ql = np.clip(1 - (np.abs(X0) / (s.wm * 1.06)) ** 3, 0, 1)
        off += (.0052 + .008 * g["pucker"]) * lab * ql
        off -= .0035 * np.exp(-(t / (.0030 * k)) ** 2) * ql
        off -= .0040 * np.exp(-((np.abs(X0) - s.wm * 1.05) / (.007 * k)) ** 2 - (t / (.010 * k)) ** 2)
        off *= k
        r = r + off
        # pálpebras encostam no globo
        dirx, diry = np.sin(az), -np.cos(az) * s.D
        cx = np.where(X >= 0, s.ce[0], -s.ce[0])
        R = s.Re + .0044 * k
        A = dirx ** 2 + diry ** 2
        Bq = dirx * cx + diry * s.ce[1]
        Cq = cx ** 2 + s.ce[1] ** 2 + (z - s.ce[2]) ** 2 - R * R
        disc = Bq * Bq - A * Cq
        re = np.where(disc > 0, (Bq + np.sqrt(np.maximum(disc, 0))) / A, 0)
        ee = np.sqrt(((np.abs(X) - s.xe) / (s.we * 1.12)) ** 2 + ((z - s.ze - .005 * k) / (.052 * k * s.eo)) ** 2)
        re = smax(re, s.base(az, z) - .011 * k, .010 * k)
        m = np.exp(-(np.maximum(ee - .93, 0) / (.36 + .14 * sstep(.02 * k, -.02 * k, z - s.ze))) ** 2) * (1 - .8 * np.exp(-(X / (.024 * k)) ** 2))
        r = r * (1 - m) + np.maximum(re, r * m + re * (1 - m) if False else re) * m
        dl = np.where(ace, te, -te)
        bor = np.exp(-(dl / (.0042 * k)) ** 2) * (np.abs(se) < 1.12)
        r = r + .0022 * k * bor
        r = r - .0032 * k * np.exp(-((te - .017 * k) / (.0035 * k)) ** 2) * np.clip(1.15 - np.abs(se) ** 4, 0, 1) * ace   # vinco
        if relevo:
            ms, azc, zc, la, ve, _ = s.casca(X0 / s.W, z0)
            am = s.am
            pil = (1 - np.clip(ms, 0, 1) ** 3.2)
            esp = np.exp(-((la) / .16) ** 2 - ((ve + .05) / .22) ** 2)
            pol = sstep(1.0, .90, np.abs(z0) / s.H)
            r = r + k * (am * pol * (.0125 * pil + .0065 * esp - .006) + (1 - am) * .0007 * (pil - .7) * (ee > 1.3))
        return np.stack([r * dirx, r * diry, z], 1).astype(np.float32) , r

    # ------------------------------------------------ grade com fendas
    def grade(s):
        k = s.k

        def linhas(a, b, dens):
            x = np.linspace(a, b, 4000)
            c = np.concatenate([[0], np.cumsum((dens(x[1:]) + dens(x[:-1])) / 2 * np.diff(x))])
            n = max(int(round(c[-1])), 2)
            return np.interp(np.linspace(0, c[-1], n + 1), c, x)
        dz = lambda z: (1 / .0032 + 220 * np.exp(-((z + .03 * k) / (.13 * k)) ** 6)
                        + 480 * np.exp(-((z - s.zm) / (.012 * k)) ** 2) + 480 * np.exp(-((z - s.ze) / (.012 * k)) ** 2)
                        + 900 * np.exp(-((s.H - np.abs(z)) / (.012)) ** 2)) / k ** .5
        zs = np.concatenate([linhas(-s.H * .9995, s.zm, dz)[:-1], linhas(s.zm, s.ze, dz)[:-1], linhas(s.ze, s.H * .9995, dz)])
        jm = int(np.abs(zs - s.zm).argmin()); je = int(np.abs(zs - s.ze).argmin())
        dx = lambda x: (1 / .0040 + 270 * np.exp(-(x / (.165 * k)) ** 8)) / k ** .5
        half = linhas(0, math.pi * s.W, dx)
        xs = np.concatenate([-half[::-1][:-1], half[1:-1]])     # -pi..pi sem repetir
        # reinsere x=0
        xs = np.sort(np.append(xs, 0.0))
        xs = xs[:-1] if abs(xs[-1] - math.pi * s.W) < 1e-6 else xs
        nx, nz = len(xs), len(zs)
        X = np.tile(xs, nz); Z = np.repeat(zs, nx)
        lado = np.zeros(nx * nz); fenda = np.zeros(nx * nz, int)
        F = []
        idx = np.arange(nx * nz).reshape(nz, nx)
        baixo = idx.copy(); alto = idx.copy()       # visto pelas faces de baixo / de cima
        loops = []
        ex, ez, el, ef = [], [], [], []
        prox = nx * nz

        def abre(j, x0, x1, tipo):
            nonlocal prox
            i0, i1 = int(np.abs(xs - x0).argmin()), int(np.abs(xs - x1).argmin())
            cols = np.arange(i0 + 1, i1)
            fenda[idx[j, i0:i1 + 1]] = tipo
            lado[idx[j, cols]] = 1                 # original = lado de cima
            nv = np.arange(prox, prox + len(cols)); prox += len(cols)
            ex.append(xs[cols]); ez.append(np.full(len(cols), zs[j])); el.append(np.full(len(cols), -1.)); ef.append(np.full(len(cols), tipo))
            baixo[j, cols] = nv
            loops.append((tipo, np.concatenate([idx[j, i0:i1 + 1], nv[::-1]]), len(cols)))
        abre(jm, -s.wm, s.wm, 2)
        abre(je, -s.xe - s.we, -s.xe + s.we, 1)
        abre(je, s.xe - s.we, s.xe + s.we, 1)
        for j in range(nz - 1):
            a, b = alto[j], baixo[j + 1]
            F.append(np.stack([a, np.roll(a, -1), np.roll(b, -1), b], 1))
        X = np.concatenate([X] + ex); Z = np.concatenate([Z] + ez)
        lado = np.concatenate([lado] + el); fenda = np.concatenate([fenda] + ef).astype(int)
        # anéis internos: (origem, recuo, expansão z)
        n0 = len(X)
        orig = [np.arange(n0)]; rec = [np.zeros(n0)]; exp = [np.zeros(n0)]; inter = [np.zeros(n0)]
        for tipo, lp, nc in loops:
            m = len(lp)
            aneis = [(.004, .0, 0.), (.0085, .001, .0)] if tipo == 1 else \
                [(.004, -.0005, 0), (.009, .0015, .3), (.013, .020, 1), (.030, .036, 1), (.065, .034, 1), (.095, .020, 1)]
            ant = lp
            for d, e, c in aneis:
                nv = np.arange(prox, prox + m); prox += m
                orig.append(lp); rec.append(np.full(m, d * k)); exp.append(np.full(m, e * k)); inter.append(np.full(m, c if tipo == 2 else -1.))
                F.append(np.stack([ant, np.roll(ant, -1), np.roll(nv, -1), nv], 1))
                ant = nv
            if tipo == 2:
                cima = ant[:nc + 2]
                bai = np.concatenate([[ant[0]], ant[nc + 2:][::-1], [ant[nc + 1]]])
                f = np.stack([cima[:-1], cima[1:], bai[1:], bai[:-1]], 1)
                F.append(f[1:-1])
                # pontas (triângulos degenerados evitados)
        s.orig, s.rec, s.exp, s.inter = [np.concatenate(v) for v in (orig, rec, exp, inter)]
        s.X, s.Z, s.lado, s.fenda, s.n0 = X, Z, lado, fenda, n0
        F = np.concatenate(F)
        return F

    def pos(s, prm):
        P, r = s.surf(s.X, s.Z, s.lado, s.fenda, prm)
        o = s.orig[s.n0:]
        Q = P[o].copy()
        nh = Q * V(1, 1, 0)
        nh = nh / (np.linalg.norm(nh, axis=1, keepdims=True) + 1e-9)
        Q -= nh * s.rec[s.n0:, None]
        Q[:, 2] += (s.lado[o] * s.exp[s.n0:]).astype(np.float32)
        return np.concatenate([P, Q])

    # ------------------------------------------------ peças
    def sobrancelha(s, sg, prm, grande=1.0):
        g = dict(NEUTRO); g.update(prm)
        k = s.k
        ns, nt = 120, 18
        u = np.linspace(-1, 1, ns)                # -1 interno, +1 externo
        esp = (.0150 * (1 - .10 * u - .30 * u ** 2)) * np.clip((1 - np.abs(u) ** 7), .03, 1) ** .5 * grande
        xc = s.xe + .003 * k + u * .062 * k * s.eo
        zc = s.ze + k * (.078 * s.eo + .013 * (1 - u ** 2) - .006 * u) + k * (g["brow"] + g["barch"] * (1 - u ** 2) + g["btilt"] * u * .75)
        if sg > 0:
            zc = zc + k * g["ba"] * (1 + .25 * u)
        th = np.arange(nt) / nt * 2 * np.pi
        U, TH = np.meshgrid(np.arange(ns), th, indexing="ij")
        c, sn = np.cos(TH), np.sin(TH)
        Xb = xc[U] ; Zb = zc[U] + esp[U] * k * c
        fio = (.0010 * np.sin(U * .92 + c * 5.0) + .0008 * np.sin(U * .37 - c * 7)) * np.clip(sn, 0, 1)
        P, r = s.surf((sg * Xb).ravel(), Zb.ravel(), np.zeros(ns * nt), np.zeros(ns * nt, int), {}, relevo=False)
        nh = norm(P * V(1, 1, 0))
        P = P + nh * (.007 * k * sstep(.85, 1.1, s.mascara(sg * Xb.ravel() / s.W, Zb.ravel())) + sn.ravel() * .0075 * k * np.clip(esp[U].ravel() / .012, .2, 1) + fio.ravel() * k - .0005)[:, None]
        i = np.arange(ns * nt).reshape(ns, nt)
        F = np.stack([i[:-1], np.roll(i, -1, 1)[:-1], np.roll(i, -1, 1)[1:], i[1:]], -1).reshape(-1, 4)
        caps = [[i[e, a], i[e, a + 1], i[e, nt - 2 - a], i[e, nt - 1 - a]] for e in (0, -1) for a in range(nt // 2 - 1)]
        return P, np.concatenate([F, np.array(caps)])

    def dentes(s, sup, prm):
        g = dict(NEUTRO); g.update(prm)
        k = s.k
        nd = 8
        na, nv = nd * 12 + 1, 12
        x = np.linspace(-1, 1, na) * s.wm * 1.02
        fr = np.linspace(0, nd, na) % 1
        sulco = np.abs(np.sin(np.linspace(0, nd, na) * np.pi)) ** .35
        alt = (.021 if sup else .017) * k
        th = np.linspace(0, 2 * np.pi, nv, endpoint=False)
        c, sn = np.cos(th), np.sin(th)
        sc = np.sign(c) * np.abs(c) ** .5; ss = np.sign(sn) * np.abs(sn) ** .5
        r0 = s.base(0, V(s.zm))[0] - (.0135 if sup else .0165) * k
        rr = (r0 - .0035 * k + (.0035 * k) * sc[None] * (.55 + .45 * sulco[:, None]))
        zc = s.zm + (alt * .5 - .0085 * k if sup else -alt * .5 - .0125 * k)
        zz = zc + alt * .5 * ss[None] * np.where((ss[None] < 0) == sup, .86 + .14 * sulco[:, None], 1)
        if not sup:
            zz = zz - g["oL"] * k * .50
            rr = rr - g["oL"] * k * .16
        az = (x / s.W)[:, None] * 1.0
        cur = 1 - .10 * (x / s.wm)[:, None] ** 2
        P = np.stack(np.broadcast_arrays(rr * cur * np.sin(az), -rr * cur * np.cos(az) * s.D, zz), -1).reshape(-1, 3).astype(np.float32)
        i = np.arange(na * nv).reshape(na, nv)
        F = np.stack([i[:-1], np.roll(i, -1, 1)[:-1], np.roll(i, -1, 1)[1:], i[1:]], -1).reshape(-1, 4)
        return P, F

    def lingua(s, prm):
        g = dict(NEUTRO); g.update(prm)
        k = s.k
        P, F = esfera(20, 14)
        r0 = s.base(0, V(s.zm))[0]
        P = P * V(.036, .040, .011) * k
        P[:, 2] += -.004 * k * np.exp(-(P[:, 0] / (.006 * k)) ** 2) * (P[:, 2] > 0) + .15 * np.abs(P[:, 0])
        P += V(0, -r0 * s.D + .056 * k, s.zm - .021 * k - g["oL"] * k * .72)
        return P.astype(np.float32), F


def esfera(nu, nv):
    """Esfera unitária com polo em -Y."""
    v = np.linspace(.0, np.pi, nv + 1); v[0] = 1e-3; v[-1] = np.pi - 1e-3
    u = np.arange(nu) / nu * 2 * np.pi
    VV, U = np.meshgrid(v, u, indexing="ij")
    P = np.stack([np.sin(VV) * np.cos(U), -np.cos(VV), np.sin(VV) * np.sin(U)], -1).reshape(-1, 3)
    i = np.arange(len(P)).reshape(nv + 1, nu)
    F = np.stack([i[:-1], np.roll(i, -1, 1)[:-1], np.roll(i, -1, 1)[1:], i[1:]], -1).reshape(-1, 4)
    return P.astype(np.float32), F


CHAVES = ["olho_" + e for e in EMOCOES[1:]] + ["rosto_" + e for e in EMOCOES[1:]] + \
    ["palp_meia", "palp_fechada", "boca_aberta", "boca_o"]
_OLHO = ("Hu", "Hl", "tilt", "bl")


def prm_chave(ch):
    if ch.startswith("olho_"):
        return {a: b for a, b in EXPR[ch[5:]].items() if a in _OLHO}
    if ch.startswith("rosto_"):
        return {a: b for a, b in EXPR[ch[6:]].items() if a not in _OLHO}
    return {"palp_meia": dict(Hu=.012, Hl=.011), "palp_fechada": dict(Hu=-.0178, Hl=.0142),
            "boca_aberta": dict(oU=.008, oL=.034, wide=1.0), "boca_o": dict(oU=.003, oL=.006, wide=.70, pucker=.8)}[ch]


def gera_cabeca(E):
    s = Cabeca(E)
    F = s.grade()
    k = s.k
    pc = {}
    P = s.pos({})
    n = len(P)
    # ---- cores
    X = s.X[s.orig]; Z = s.Z[s.orig]; lado = s.lado[s.orig]; fen = s.fenda[s.orig]
    az = X / s.W
    ms, azc, zc, la, ve, idc = s.casca(az, Z)
    am = s.am
    rnd = np.sin(idc * 12.9898) * 43758.5453
    rnd = rnd - np.floor(rnd)
    pele, esc, luz, cas = [V(*E[c]) for c in ("pele", "pele_esc", "pele_luz", "casca")]
    nz = ruido(P, 14, 1) * .5 + ruido(P, 34, 2) * .3
    C = mix(pele, luz, np.clip(.35 + .5 * nz + .8 * (Z / s.H) * .3, 0, 1))
    faixa = sstep(.72, 1.05, s.mascara(az, Z))
    C = mix(C, pele * V(.86, .74, .8), faixa * .7)
    for sg in (1, -1):                                                    # bochecha corada
        rb = np.exp(-((X - sg * .112 * k) / (.034 * k)) ** 2 - ((Z + .056 * k) / (.026 * k)) ** 2)
        C = mix(C, (.80, .17, .06), rb * .42)
    C = mix(C, (.78, .19, .055), np.exp(-(X / (.022 * k)) ** 2 - ((Z + .052 * k) / (.016 * k)) ** 2) * .28)
    pil = 1 - np.clip(ms, 0, 1) ** 4
    esp = np.exp(-(la / .15) ** 2 - ((ve + .05) / .20) ** 2)
    verde = V(.17, .24, .035) if E["hx"] < 1 else V(.28, .20, .025)
    alto = sstep(-.1, 1.0, Z / s.H) * (.75 if E["hx"] < 1 else .5)
    cc = mix(mix(cas, luz * V(.95, .8, .8), rnd * .55), verde, np.clip(alto + (rnd - .5) * .3, 0, 1) * .75)
    sulco = V(.10, .045, .010)
    cc = mix(sulco, cc, np.clip(pil * 1.25, 0, 1))
    cc = mix(cc, (.13, .055, .015), esp * .8)
    C = mix(C, cc, am)
    C = mix(C, C * V(.72, .60, .5), (1 - am) * (1 - pil) * .30)
    t = Z - s.zm
    ac = np.where(fen == 2, lado > 0, t > 0)
    ql = np.clip(1 - (np.abs(X) / (s.wm * 1.0)) ** 4, 0, 1)
    lab = np.where(ac, 1 - sstep(.010 * k, .0165 * k, t), 1 - sstep(.013 * k, .021 * k, -t)) * ql
    C = mix(C, (.56, .125, .050), lab * .50)
    te = Z - s.ze
    se = (np.abs(X) - s.xe) / s.we
    ace = np.where(fen == 1, lado > 0, te > 0)
    lash = np.where(ace, 1 - sstep(.0022 * k, .0042 * k, te), (1 - sstep(.0004 * k, .0016 * k, -te)) * .75) * (np.abs(se) < 1.06)
    sombra = np.exp(-((te - .012 * k) / (.014 * k)) ** 2) * (np.abs(se) < 1.1) * np.clip(1.1 - np.abs(se) ** 4, 0, 1)
    C = mix(C, pele * V(.70, .52, .5), sombra * .45)
    C = mix(C, (.012, .007, .005), lash)
    it = s.inter
    C[it > .9] = (.16, .012, .012)
    C[(it > .1) & (it < .9)] = (.42, .05, .035)
    C[it < -.5] = mix(C[it < -.5] * 0 + V(.35, .08, .04), (.012, .007, .005), .85)
    rug = np.clip(.46 + .22 * am + .05 * nz - .16 * lab, .2, 1)
    rug[it > .1] = .30
    rug[lash > .5] = .45
    pecas = [(P, F, C, rug)]
    chaves = {c: [s.pos(prm_chave(c)) - P] for c in CHAVES}

    def poe(fn, rgb, rg):
        A, f = fn({})
        c = cor(len(A), rgb) if not callable(rgb) else rgb(A)
        pecas.append((A, f, c, np.full(len(A), rg)))
        for ch in CHAVES:
            chaves[ch].append(fn(prm_chave(ch))[0] - A)
    bc = (.030, .014, .007) if E["hx"] == 1 else (.040, .021, .009)
    for sg in (1, -1):
        poe(lambda q, sg=sg: s.sobrancelha(sg, q, 1.18 if E["hx"] == 1 else .92), bc, .70)
    poe(lambda q: s.dentes(True, q), (.86, .82, .72), .18)
    poe(lambda q: s.dentes(False, q), (.80, .75, .64), .20)
    poe(s.lingua, (.62, .10, .09), .28)
    P = np.concatenate([a[0] for a in pecas]); C = np.concatenate([a[2] for a in pecas]); R = np.concatenate([a[3] for a in pecas])
    o, Fs = 0, []
    for a in pecas:
        Fs.append(a[1] + o); o += len(a[0])
    out = dict(P=P + s.C, F=np.concatenate(Fs), cor=C, rug=R)
    for c in CHAVES:
        out["k_" + c] = np.concatenate(chaves[c])
    # ---- olhos
    olhos = {}
    for sg, suf in ((1, "L"), (-1, "R")):
        A, f = esfera(56, 60)
        ang = np.arccos(np.clip(-A[:, 1], -1, 1))
        ai = .455                                                          # raio angular da íris
        ri = ang / ai
        th = np.arctan2(A[:, 2], A[:, 0])
        raio = .5 + .5 * np.sin(th * 23 + 2 * np.sin(th * 7)) * np.sin(th * 11 + 1.3)
        iris = mix(V(.30, .120, .028), V(.105, .036, .010), np.clip(.25 + .75 * raio * .7 + .5 * (A[:, 2] / math.sin(ai)), 0, 1))
        iris = mix(iris, (.018, .008, .004), sstep(.80, 1.0, ri))
        iris = mix((.004, .003, .003), iris, sstep(.50, .56, ri))
        esc_ = mix(V(.86, .85, .82), V(.78, .60, .50), sstep(1.6, 3.2, ri))
        c = mix(iris, esc_, sstep(.985, 1.06, ri))
        A = A * (s.Re * (1 + .018 * np.exp(-(ri / .95) ** 4)))[:, None]
        giro = math.atan2(s.nn[0], -s.nn[1]) * sg * .55
        cg, sn = math.cos(giro), math.sin(giro)
        A = A @ np.array([[cg, sn, 0], [-sn, cg, 0], [0, 0, 1]], np.float32)
        ct = s.ce * V(sg, 1, 1) + s.C
        olhos["olho" + suf] = dict(P=A + ct, F=f, cor=c, rug=np.full(len(A), .06), centro=ct)
        # brilho (ponto de luz fixo, não gira)
        br = []
        for (dx, dz_, rr) in ((.20, .23, .085), (-.17, -.17, .040)):
            B, fb = esfera(20, 10)
            m = B[fb].mean(1)[:, 1] < -.0
            B, fb = compacta(B, fb, m)
            d = norm(V(dx, -1, dz_))
            Rm = np.stack([norm(np.cross(-d, V(0, 0, 1))), -d, V(0, 0, 1)], 1)
            br.append(((B * V(rr, .008, rr) * s.Re) @ Rm.T + ct + d * s.Re * 1.019, fb, cor(len(B), (1, 1, 1))))
        b = junta(*br)
        olhos["brilho" + suf] = dict(P=b[0], F=b[1], cor=b[2], rug=np.full(len(b[0]), .5))
    out_o = olhos
    out_o["cabeca"] = out
    out_o["coroa"] = gera_coroa(E, s)
    return out_o


def gera_coroa(E, s):
    forte = E["hx"] == 1
    rg = np.random.default_rng(3 if forte else 11)
    ms = []
    n = 62 if forte else 34
    k = s.k
    for i in range(n):
        f = i / (n - 1)                                  # 0 externo -> 1 centro
        phi = i * 2.39996 + rg.normal(0, .08 if forte else .30)
        inc = math.radians((74 - 66 * f ** .8) if forte else (80 - 58 * f ** .9)) + rg.normal(0, .05 if forte else .20)
        L = ((.085 + .185 * f ** .75) if forte else (.060 + .085 * f ** .8) * rg.uniform(.75, 1.35)) * rg.uniform(.92, 1.08)
        w = (.021 if forte else .0155) * (1.1 - .35 * f)
        cai = (.55 if forte else 1.15) * rg.uniform(.7, 1.3) * (1 - .55 * f)
        r0 = k * (.052 * (1 - f) + .004)
        e = V(math.cos(phi), math.sin(phi), 0)
        lat = V(-math.sin(phi), math.cos(phi), 0)
        p = e * r0 + V(0, 0, s.H * (.955 + .035 * f) if forte else s.H * (.945 + .035 * f)) + s.C
        ns = 12
        C_, N_ = [], []
        a = inc * .55
        for j in range(ns):
            t = j / (ns - 1)
            d = e * math.sin(a) + V(0, 0, 1) * math.cos(a)
            C_.append(p.copy()); N_.append(np.cross(lat, d))
            p = p + d * L / (ns - 1)
            a += (inc * .45 + cai * t) / (ns - 1) * 1.5
        C_, N_ = np.array(C_), np.array(N_)
        t = np.linspace(0, 1, ns)
        wd = w * k * (1 - t ** 2.2) ** .9 * (.75 + .6 * t * (1 - t) * 2) + .0006
        perfil = np.array([(-1, .42), (-.5, .12), (0, 0), (.5, .12), (1, .42), (.5, .0), (0, -.17), (-.5, .0)])
        tw = rg.normal(0, .25 if forte else .5) * t
        Q = []
        for a_, b_ in perfil:
            nn = N_ * -1
            lt = lat[None] * np.cos(tw)[:, None] + nn * np.sin(tw)[:, None]
            Q.append(C_ + lt * (a_ * wd)[:, None] + nn * (b_ * wd)[:, None])
        Q = np.stack(Q, 1)
        ii = np.arange(ns * 8).reshape(ns, 8)
        Fl = np.stack([ii[:-1], np.roll(ii, -1, 1)[:-1], np.roll(ii, -1, 1)[1:], ii[1:]], -1).reshape(-1, 4)
        T = np.repeat(t, 8); bordo = np.tile(np.abs(perfil[:, 0]), ns)
        v = rg.uniform(0, 1)
        g1 = V(.060, .150, .022) * (1 - v) + V(.110, .205, .030) * v if forte else V(.115, .215, .022) * (1 - v) + V(.20, .27, .035) * v
        c = mix(g1 * V(1.7, 1.45, 1.3), g1, sstep(0, .5, T))
        c = mix(c, V(.42, .27, .05), sstep(.80, 1.0, T) * .8)
        c = mix(c, g1 * 1.7, (bordo > .9) * .35)
        ms.append((Q.reshape(-1, 3).astype(np.float32), Fl, c))
    P, F, C = junta(*ms)
    return dict(P=P, F=F, cor=C, rug=np.full(len(P), .42))


# ============================================================ roupas e acessórios


def tecido(f, g, lo, hi, h, bainha=.0016, larg=.016):
    """Superfície f recortada em g<0 com bainha levemente saltada."""
    def ff(p):
        a = np.abs(g(p))
        return f(p) - bainha * ((1 - sstep(larg * .8, larg, a)) - .9 * np.exp(-((a - larg * 1.08) / .0022) ** 2))
    P, F = malha(ff, lo, hi, h)
    return recorta(ff, P, F, g)


def elos(C, passo, R, r):
    C = np.asarray(C)
    D = np.concatenate([C, C[:1]])
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(D, axis=0), axis=1))])
    n = int(s[-1] / passo / 2) * 2
    u = np.arange(n) / n * s[-1]
    Q = np.stack([np.interp(u, s, D[:, i]) for i in range(3)], 1)
    T = norm(np.roll(Q, -1, 0) - np.roll(Q, 1, 0))
    eixo = norm(Q - Q.mean(0))
    ms = []
    a = np.arange(14) / 14 * 2 * np.pi
    for i in range(n):
        A = T[i]; B0 = norm(np.cross(A, eixo[i])); N0 = np.cross(A, B0)
        g = .75 if i % 2 else -.75
        B = B0 * math.cos(g) + N0 * math.sin(g)
        anel = Q[i] + np.cos(a)[:, None] * A * R * 1.25 + np.sin(a)[:, None] * B * R * .85
        P, F = tubo(anel, r, 6, True)
        ms.append((P, F, cor(len(P), (.85, .52, .10))))
    return junta(*ms)


def sombra_tecido(P, F, base, escuro, claro, forca=.6):
    c = cavidade(P, F)
    C = mix(cor(len(P), base), escuro, np.clip(c, 0, 1) * forca)
    return mix(C, claro, np.clip(-c, 0, 1) * forca * .45)


def jeans_cor(P, F, zj, desb, base=(.036, .088, .195)):
    b = V(*base)
    c = cavidade(P, F)
    C = mix(cor(len(P), b), b * .33, np.clip(c, 0, 1) * .65)
    C = mix(C, V(.17, .28, .43), np.clip(-c, 0, 1) * .35)
    n = ruido(P, 9, 4) * .5 + ruido(P, 30, 5) * .3
    C = mix(C, V(.17, .28, .44), np.clip(desb * (.75 + n), 0, .8))
    return C


def gera_forte(E, X, D):
    corpo = sdf_corpo_forte(E, X, D)
    Q, K, T = E["quadril"], E["joelho"], E["tornoz"]
    out = {}

    # ---- regata
    def g_reg(p):
        ax, z = np.abs(p[:, 0]), p[:, 2]
        ea = (np.sqrt(((ax - .272) / .122) ** 2 + ((z - 1.325) / .165) ** 2) - 1) * .122
        zz = np.where(p[:, 1] < 0, .205, .105)
        en = (np.sqrt((ax / .108) ** 2 + ((z - 1.475) / zz) ** 2) - 1) * .108
        return np.maximum.reduce([-ea, -en, .930 - z, ax - .30])

    def f_reg(p):
        z = p[:, 2]
        w = np.exp(-((z - 1.03) / .09) ** 2)
        lat = sstep(.02, .14, np.abs(p[:, 0]))
        dd = .0030 * w * dobras(p, (.55, .2, 1), 15, 1, 2.4) + .0028 * lat * np.exp(-((z - 1.17) / .09) ** 2) * dobras(p, (.9, 0, 1), 15, 2, 2.4)
        ax = np.abs(p[:, 0])
        ea = np.abs(np.sqrt(((ax - .272) / .122) ** 2 + ((z - 1.325) / .165) ** 2) - 1) * .122
        return sdf_tronco_forte(sim(p), True) - .0070 - .0055 * np.exp(-(ea / .035) ** 2) - dd - .004 * np.exp(-((z - .975) / .025) ** 2)
    P, F = tecido(f_reg, g_reg, (-.33, -.22, .88), (.33, .22, 1.47), .0052, .0018, .013)
    out["regata"] = dict(P=P, F=F, cor=sombra_tecido(P, F, (.80, .79, .755), (.50, .47, .44), (.86, .85, .82), .55), rug=np.full(len(P), .85), solid=.0030)

    # ---- calça
    def g_jea(p):
        return np.maximum(p[:, 2] - (.968 + .10 * p[:, 1]), .138 - p[:, 2] + .10 * (p[:, 1] - .02))

    def f_jea(p):
        q = sim(p)
        z = p[:, 2]
        d = elip(q, (0, .014, .900), (.151, .117, .130))
        d = smin(d, elip(q, (.075, .070, .875), (.088, .070, .085)), .03)
        d = smin(d, sdf_tronco_forte(q) - .010, .012)
        pf = cone(q, Q + V(.006, 0, 0), K, .103, .077)
        pf = smin(pf, elip(q, Q + (K - Q) * .42 + V(.006, -.028, 0), (.075, .070, .15)), .03)
        cn = cone(q, K, V(T[0], T[1], .10), .074, .077)
        cn = smin(cn, elip(q, K + (T - K) * .30 + V(.004, .026, 0), (.062, .058, .12)), .03)
        d = smin(d, smin(pf, cn, .03), .028)
        jo = np.exp(-((z - K[2]) / .075) ** 2)
        tz = np.exp(-((z - .185) / .062) ** 2)
        vi = np.exp(-((z - .84) / .060) ** 2) * sstep(.02, .06, -p[:, 1] + .03)
        lado = np.sign(p[:, 0])
        dd = .0042 * jo * dobras(p, (.40, .30, 1), 17, 3, 3.2) + .0095 * tz * dobras(p, (.30, .25, 1), 21, 4, 3.0)
        dd += .0050 * vi * dobras(np.stack([np.abs(p[:, 0]), p[:, 1], z], 1), (-.75, 0, 1), 26, 5)
        dd += .0022 * dobras(p, (.55, .3, 1), 7, 6)
        # costuras: lateral, braguilha, bolsos
        ax = np.abs(p[:, 0])
        xl = Q[0] + (K[0] - Q[0]) * np.clip((Q[2] - z) / (Q[2] - K[2]), 0, 1.9)
        cost = np.exp(-((p[:, 1] - .012) / .0035) ** 2) * (ax > xl) * (z < .93)
        bol = (p[:, 1] < .0) * np.exp(-((np.sqrt((ax - .185) ** 2 + (z - .955) ** 2) - .092) / .0035) ** 2) * (ax > .085)
        bra = (p[:, 1] < 0) * np.exp(-((ax * (p[:, 0] > 0) - .024) / .003) ** 2) * (z > .85) * (z < .925) * (p[:, 0] > 0)
        bt = (p[:, 1] > .02) * np.exp(-((np.maximum(np.abs(ax - .083) / .058, np.abs(z - .865) / .062) - 1) * .06 / .0032) ** 2)
        return d - dd + .0032 * np.maximum.reduce([cost, bol, bra, bt])
    P, F = tecido(f_jea, g_jea, (-.30, -.20, .08), (.30, .22, 1.03), .0050, .0026, .030)
    desb = .55 * np.exp(-((P[:, 2] - .68) / .13) ** 2) * sstep(0, .06, -P[:, 1]) + .30 * np.exp(-((P[:, 2] - .47) / .06) ** 2) * sstep(0, .05, -P[:, 1]) + .10
    out["calca"] = dict(P=P, F=F, cor=jeans_cor(P, F, 0, desb), rug=np.full(len(P), .82), solid=.0040)
    # botão + passantes
    ms = []
    B, fb = esfera(20, 10)
    y = projeta(f_jea, projeta(f_jea, np.array([[.0, -.12, .950]], np.float32), .05), .05)[0]
    ms.append((B * V(.0105, .005, .0105) + y + V(0, -.004, 0), fb, cor(len(B), (.42, .25, .09))))
    out["metal"] = ms

    # ---- botas
    yaw = .14
    cy, sy = math.cos(yaw), math.sin(yaw)

    def pe(p):
        q = p.copy(); q[:, 0] = np.abs(p[:, 0]) - T[0]; q[:, 1] = p[:, 1] - T[1]
        x = q[:, 0] * cy + q[:, 1] * sy
        yy = -q[:, 0] * sy + q[:, 1] * cy
        return np.stack([x, yy, q[:, 2]], 1).astype(np.float32)

    def f_bota(p):
        q = pe(p)
        x, y, z = q.T
        u = cone(q, (0, .004, .07), (0, .000, .19), .055, .056)
        u = smin(u, cone(q, (0, -.03, .085), (.002, -.135, .058), .052, .048), .045)
        u = smin(u, elip(q, (.003, -.150, .052), (.056, .060, .046)), .02)
        u = smin(u, elip(q, (0, .025, .055), (.054, .056, .055)), .02)
        u -= .0022 * dobras(p, (0, .8, .6), 24, 8) * np.exp(-((y + .055) / .03) ** 2) * sstep(.06, .09, z)
        u += .0020 * np.exp(-((y + .105 - .25 * (z - .06)) / .003) ** 2) * (z > .04) + .0018 * np.exp(-((np.abs(x) - .034) / .003) ** 2) * (y < .0) * (y > -.09) * (z > .09)
        u -= .002 * sstep(.168, .172, z) * (1 - sstep(.21, .215, z))
        yc, a = np.clip(y, -.150, .022), 0
        larg = .053 + .010 * np.exp(-((y + .125) / .055) ** 2) - .003 * np.exp(-((y + .045) / .03) ** 2)
        d2 = np.sqrt(x ** 2 + (y - yc) ** 2) - larg - .003
        s = smax(d2, np.abs(z - .0185) - .0175, .008)
        s += .0022 * (np.abs(((np.arctan2(x, y + .06) * 26) % 2) - 1) > .6) * (z < .017)
        return np.minimum(s, smin(u, s, .004))
    P, F = malha(f_bota, (-.26, -.24, -.012), (.26, .13, .235), .0042)
    P, F = recorta(f_bota, P, F, lambda p: p[:, 2] - .178)
    sola = 1 - sstep(.034, .037, P[:, 2])
    cv = cavidade(P, F)
    bn = ruido(P, 18, 6) * .5 + ruido(P, 60, 7) * .25
    C = mix(cor(len(P), (.46, .200, .040)), (.20, .070, .014), np.clip(cv * .7 + .25 * bn, 0, .8))
    C = mix(C, (.58, .30, .085), np.clip(-cv, 0, 1) * .4)
    C = mix(C, (.24, .125, .050), sstep(.168, .172, P[:, 2]) * .8)
    C = mix(C, mix((.16, .085, .040), (.40, .25, .12), sstep(.018, .020, P[:, 2])), sola)
    out["botas"] = dict(P=P, F=F, cor=C, rug=np.clip(.68 + .1 * bn, .4, 1), solid=.004)
    ms = []

    def cad(pts, sg, r=.0036):
        c = np.array(pts, np.float32)
        t = np.linspace(0, 1, 14)
        c = np.stack([np.interp(t, np.linspace(0, 1, len(c)), c[:, i]) for i in range(3)], 1).astype(np.float32)
        w = np.stack([(c[:, 0] * cy - c[:, 1] * sy) + T[0], c[:, 0] * sy + c[:, 1] * cy + T[1], c[:, 2]], 1).astype(np.float32)
        fo = lambda p: f_bota(p) - r * .8
        for _ in range(5):
            w = projeta(fo, w, .02)
        w[:, 0] *= sg
        P_, F_ = tubo(w, r, 7)
        ms.append((P_, F_, cor(len(P_), (.30, .165, .06))))
    for sg in (1, -1):
        for (y0, z0), (y1, z1) in [((-.118, .088), (-.098, .098)), ((-.098, .098), (-.080, .110)), ((-.080, .110), (-.066, .126))]:
            cad([(-.026, y0, z0), (0, (y0 + y1) / 2 - .02, (z0 + z1) / 2 + .02), (.026, y1, z1)], sg)
            cad([(.026, y0, z0), (0, (y0 + y1) / 2 - .02, (z0 + z1) / 2 + .02), (-.026, y1, z1)], sg)
        cad([(0, -.080, .132), (.022, -.085, .130), (.040, -.085, .108)], sg)
        cad([(0, -.080, .132), (-.022, -.085, .130), (-.040, -.085, .106)], sg)
    a = junta(*ms)
    out["cadarcos"] = dict(P=a[0], F=a[1], cor=a[2], rug=np.full(len(a[0]), .8))

    # ---- corrente e munhequeira
    fo = lambda p: np.minimum(corpo(p) - .0055, np.where(g_reg(p) < .004, f_reg(p) - .006, 9))
    ph = np.arange(90) / 90 * 2 * np.pi
    W_ = np.stack([.090 * np.sin(ph), -.10 * np.cos(ph) + .01, 1.405 - .100 * np.cos(ph)], 1).astype(np.float32)
    fs = lambda p: sdf_tronco_forte(sim(p)) - .017
    for _ in range(8):
        W_ = projeta(fs, W_, .02)
        W_ = .5 * W_ + .25 * (np.roll(W_, 1, 0) + np.roll(W_, -1, 0))
    W_ = projeta(fs, W_, .02)
    out["metal"].append(elos(W_, .0118, .0078, .0027))
    # medalha: folhinha/losango
    B, fb = esfera(4, 8)
    m0 = W_[0] + V(0, -.006, -.024)
    out["metal"].append((B * V(.017, .0045, .022) + m0, fb, cor(len(B), (.85, .52, .10))))
    a = junta(*out.pop("metal"))
    out["metal"] = dict(P=a[0], F=a[1], cor=a[2], rug=np.full(len(a[0]), .20))

    def g_mun(p):
        t = (p - X["W"]) @ X["b"]
        return np.maximum(np.abs(t + .030) - .024, .3 - p[:, 0])
    f_mun = lambda p: corpo(p) - .0055 - .0012 * np.cos(((p - X["W"]) @ X["b"]) * 2 * np.pi / .012)
    P, F = tecido(f_mun, g_mun, (.38, -.16, .75), (.72, .08, 1.12), .0038, .001, .005)
    out["munhequeira"] = dict(P=P, F=F, cor=sombra_tecido(P, F, (.42, .035, .03), (.2, .01, .01), (.5, .06, .05)), rug=np.full(len(P), .95), solid=.004)

    # ---- pele
    P, F = malha(corpo, (-.78, -.24, .70), (.78, .24, 1.56), E["h"])
    c = P[F].mean(1)
    esconde = (g_reg(c) < -.016) | ((c[:, 2] < .95) & (np.abs(c[:, 0]) < .30))
    P, F = compacta(P, F, ~esconde)
    out["corpo"] = dict(P=P, F=F, cor=pele_cor(P, F, E, X, D), rug=np.clip(.47 + .10 * ruido(P, 30, 3), .3, .8), k_biceps=biceps(P, F, X, .050, .024))
    return out


def biceps(P, F, X, larg, alt):
    """Shape key do bíceps contraído."""
    q = P.copy(); q[:, 0] = np.abs(P[:, 0])
    r = q - X["S"]
    t, f, u = r @ X["d"], r @ X["f"], r @ X["u"]
    g = np.exp(-((t - .60 * np.linalg.norm(X["E"] - X["S"])) / larg) ** 2) * sstep(-.3 * larg, .8 * larg, f) * (np.abs(u) < 2 * larg)
    lado = V(1, 1, 1) * np.stack([np.sign(P[:, 0]), np.ones(len(P)), np.ones(len(P))], 1)
    return (normais(P, F) * .35 + X["f"] * lado * .65) * (g * alt)[:, None]


def pele_cor(P, F, E, X, D):
    pele, esc, luz = [V(*E[c]) for c in ("pele", "pele_esc", "pele_luz")]
    c = cavidade(P, F, 5)
    n = ruido(P, 14, 1) * .5 + ruido(P, 34, 2) * .3
    C = mix(cor(len(P), pele), luz, np.clip(.30 + .5 * n - .5 * np.clip(c, -1, 0), 0, 1))
    C = mix(C, esc, np.clip(c, 0, 1) * .50)
    q = P * V(1, 1, 1); q[:, 0] = np.abs(q[:, 0])
    # ombros/nós dos dedos/cotovelo mais avermelhados, como fruta madura
    for ct, r in ((X["S"] + X["d"] * .05 + X["u"] * .07, .09), (X["E"] - X["f"] * .04, .035), (X["W"] + X["b"] * E["mao"]["pl"], .035)):
        C = mix(C, (.72, .17, .03) if E["hx"] == 1 else (.68, .28, .04), np.exp(-((q - ct) ** 2).sum(1) / r ** 2) * .38)
    # unhas
    for a, b, cc, r in D:
        d = norm(cc - b)
        t = (q - cc) @ d
        lado = (q - cc) @ (-X["n"])
        w = np.exp(-(((t + r * .1) / (r * .95)) ** 4)) * sstep(.35, .62, lado / r) * (np.linalg.norm(q - cc, axis=1) < r * 1.6)
        C = mix(C, luz * V(1, 1.12, 1.9), w * .55)
    return C


def gera_fraco(E, X, D):
    corpo = sdf_corpo_fraco(E, X, D)
    Q, K, T = E["quadril"], E["joelho"], E["tornoz"]
    S, d_, u_, b_ = X["S"], X["d"], X["u"], X["b"]
    out = {}
    fim = .165                                  # comprimento da manga

    # ---- bermuda
    def g_ber(p):
        return np.maximum(p[:, 2] - .760, .405 + .02 * np.sin(p[:, 0] * 30) * .2 - p[:, 2])

    def f_ber(p):
        q = sim(p); z = p[:, 2]
        d = elip(q, (0, .010, .712), (.116, .088, .080))
        d = smin(d, elip(q, (0, .005, .78), (.105, .078, .08)), .04)
        pf = cone(q, Q + V(.006, 0, 0), K + V(.020, 0, .02), .070, .068)
        d = smin(d, pf, .012)
        hz = np.stack([np.abs(p[:, 0]), p[:, 1], z], 1)
        dd = .0060 * np.exp(-((z - .625) / .055) ** 2) * dobras(hz, (-.7, 0, 1), 26, 5) + .0052 * np.exp(-((z - .48) / .07) ** 2) * dobras(p, (1, .8, .5), 16, 6, 1.2, 8)
        ax = np.abs(p[:, 0])
        cost = np.exp(-((p[:, 1] - .01) / .0035) ** 2) * (ax > .09)
        bol = np.exp(-((np.maximum(np.abs(p[:, 1] - .005) / .042, np.abs(z - .515) / .046) - 1) * .044 / .0032) ** 2) * (ax > .10)
        return d - dd + .003 * np.maximum(cost * (np.abs(z - .515) > .05), bol)

    def g_cam(p):
        q = p.copy(); q[:, 0] = np.abs(p[:, 0])
        t = (q - S) @ d_
        man = np.where((q - S) @ u_ > -.10, t - fim, -1)
        zz = np.where(p[:, 1] < 0, .070, .035)
        en = (np.sqrt((p[:, 0] / .068) ** 2 + ((p[:, 2] - 1.075) / zz) ** 2) - 1) * .06
        barra = np.where(((q - S) @ u_ < -.09) | (q[:, 0] < S[0] + .02), .575 + .012 * np.sin(p[:, 0] * 9) - p[:, 2], -1)
        return np.maximum.reduce([man, -en, barra, p[:, 2] - 1.090])

    def f_cam(p):
        q = sim(p)
        z = p[:, 2]
        t = np.clip((1.02 - z) / .45, 0, 1)
        a, b = .120 + .040 * t, .079 + .038 * t
        tb = (np.sqrt((q[:, 0] / a) ** 2 + ((p[:, 1] - .004) / b) ** 2) - 1) * b * 1.08
        topo = z - (1.060 - .30 * np.maximum(q[:, 0] - .035, 0))
        d = smax(tb, topo, .045)
        mg = cone(q, S + V(-.03, 0, .000), S + d_ * (fim + .03) - u_ * .008, .047, .061)
        d = smin(d, mg, .026)
        d = smin(d, f_ber(p) - .0085 + .5 * np.maximum(z - .68, 0), .012)
        lad = sstep(.0, .10, q[:, 0])
        hz = np.stack([np.abs(p[:, 0]), p[:, 1], z], 1)
        dd = .0075 * np.exp(-((z - .66) / .10) ** 2) * dobras(p, (1, .5, .35), 15, 1, 1.2, 7)
        dd += .0070 * lad * np.exp(-((z - .86) / .09) ** 2) * dobras(hz, (-.75, 0, 1), 17, 2, 1.2, 8)
        dd += .0045 * np.exp(-(((hz - S) @ d_ - .09) / .05) ** 2) * (hz[:, 0] > S[0]) * dobras(hz, d_, 26, 3)
        return smin(d - dd, corpo(p) - .004, .006)
    P, F = tecido(f_cam, g_cam, (-.33, -.20, .53), (.33, .20, 1.12), .0046, .0016, .014)
    vm = (.56, .030, .024)
    out["camiseta"] = dict(P=P, F=F, cor=sombra_tecido(P, F, vm, (.24, .008, .010), (.68, .075, .055), .6), rug=np.full(len(P), .88), solid=.0032)

    P, F = tecido(f_ber, g_ber, (-.22, -.17, .37), (.22, .17, .80), .0044, .0024, .020)
    fr = sstep(0, .05, -P[:, 1])
    C = jeans_cor(P, F, 0, .35 * fr * np.exp(-((P[:, 2] - .52) / .08) ** 2) + .16, (.050, .110, .215))
    desf = sstep(.018, .002, P[:, 2] - .405) * np.clip(.6 + ruido(P, 70, 9), 0, 1)
    out["bermuda"] = dict(P=P, F=F, cor=mix(C, (.42, .50, .56), desf * .7), rug=np.full(len(P), .85), solid=.0038)

    # ---- chinelos
    def f_chi(p):
        x, y, z = np.abs(p[:, 0]) - T[0] - .003, p[:, 1], p[:, 2]
        h = np.clip((.036 - y) / .125, 0, 1)
        d2 = np.sqrt((x - .004 * h) ** 2 + (y - .036 + .125 * h) ** 2) - (.036 + .011 * h)
        return smax(d2, np.abs(z - .0095) - .0090, .006)
    P, F = malha(f_chi, (-.16, -.17, -.010), (.16, .10, .035), .0036)
    C = mix(cor(len(P), (.045, .17, .50)), (.80, .78, .72), sstep(.0145, .0165, P[:, 2]) * .92)
    C = mix(C, (.045, .17, .50), sstep(.006, .003, P[:, 2]))
    ms = [(P, F, C)]
    fc = lambda p: corpo(p) - .0022
    for sg in (1, -1):
        for lx in (-.036, .043):
            t = np.linspace(0, 1, 18)[:, None]
            a, m, b = V(T[0] - .0095, -.096, .030), V(T[0] - .003 + lx * .55, -.070, .072), V(T[0] + .003 + lx * 1.02, -.012, .020)
            c = ((1 - t) ** 2 * a + 2 * t * (1 - t) * m + t ** 2 * b).astype(np.float32)
            for _ in range(4):
                c2 = projeta(fc, c, .012)
                c2[0] = a; c2[-1] = b
                c = c2
                c[1:-1] = .5 * c[1:-1] + .25 * (c[2:] + c[:-2])
            c[:, 2] += .002
            c = np.concatenate([c, [c[-1] + V(0, .002, -.012)]])
            c = np.concatenate([[c[0] + V(0, .002, -.018)], c])
            c = c * V(sg, 1, 1)
            A, f = tubo(c, .0046, 8)
            ms.append((A, f, cor(len(A), (.05, .20, .56))))
    a = junta(*ms)
    out["chinelos"] = dict(P=a[0], F=a[1], cor=a[2], rug=np.full(len(a[0]), .55))

    # ---- fitinha no pulso
    def g_fit(p):
        return np.maximum(np.abs((p - X["W"]) @ X["b"] + .016) - .0055, .2 - p[:, 0])
    P, F = tecido(lambda p: corpo(p) - .0028, g_fit, (.27, -.12, .60), (.52, .06, .86), .0028, .0, .003)
    out["fitinha"] = dict(P=P, F=F, cor=cor(len(P), (.05, .42, .20)), rug=np.full(len(P), .8), solid=.002)

    P, F = malha(corpo, (-.56, -.17, -.01), (.56, .14, 1.19), E["h"])
    c = P[F].mean(1)
    ax = np.abs(c[:, 0])
    man = ((np.abs(c[:, 0]) > S[0] - .01) & (((c * V(1, 1, 1) * np.stack([np.sign(c[:, 0]), np.ones(len(c)), np.ones(len(c))], 1)) - S) @ d_ < fim - .035))
    tr = (g_cam(c) < -.018) & (c[:, 2] > .60) & (ax < S[0] + .02)
    esconde = tr | (man & (c[:, 2] > .75)) | ((c[:, 2] > .44) & (c[:, 2] < .72) & (ax < .20))
    P, F = compacta(P, F, ~esconde)
    C = pele_cor(P, F, E, X, D)
    for sg in (1, -1):
        jo = np.exp(-((P - (K * V(sg, 1, 1) + V(0, -.04, 0))) ** 2).sum(1) / .032 ** 2)
        C = mix(C, (.62, .22, .05), jo * .45)
    out["corpo"] = dict(P=P, F=F, cor=C, rug=np.clip(.50 + .1 * ruido(P, 30, 3), .3, .8), k_biceps=biceps(P, F, X, .030, .006))
    return out


# ============================================================ cache da geometria


def geometria(nome):
    with open(os.path.abspath(__file__), "rb") as fh:
        src = fh.read().split(b"# ==CORTE" + b"-CACHE==")[0]
    chave = hashlib.md5(src).hexdigest()[:12]
    pasta = os.environ.get("CACHE_PERSONAGENS") or os.path.join(tempfile.gettempdir(), "cache_personagens")
    arq = os.path.join(pasta, f"{nome}_{chave}.npz")
    if os.path.exists(arq):
        try:
            z = np.load(arq)
            G = {}
            for k in z.files:
                a, b = k.split("|")
                G.setdefault(a, {})[b] = z[k]
            return G
        except Exception:
            pass
    E = ESP[nome]
    X = eixos(E)
    D = dedos(E, X)
    G = gera_forte(E, X, D) if E["hx"] == 1 else gera_fraco(E, X, D)
    for k, g in G.items():
        so = None
        if k in ("botas", "cadarcos"):
            z = g["P"][:, 2]
            c = sstep(.11, .19, z)
            L = g["P"][:, 0] > 0
            g.update({"w_pe.L": (1 - c) * L, "w_canela.L": c * L, "w_pe.R": (1 - c) * ~L, "w_canela.R": c * ~L})
            continue
        if k == "chinelos":
            L = g["P"][:, 0] > 0
            g.update({"w_pe.L": L * 1., "w_pe.R": ~L * 1.})
            continue
        if k == "camiseta":
            so = ("quadril", "coluna", "peito", "pescoco", "ombro", "braco", "coxa")
        if k == "regata":
            so = ("quadril", "coluna", "peito", "pescoco", "ombro", "braco")
        if k in ("calca", "bermuda"):
            so = ("quadril", "coluna", "coxa", "canela")
        for o, w in pesos(g["P"], E, X, D, so).items():
            g["w_" + o] = w
    H = gera_cabeca(E)
    um = lambda g: np.ones(len(g["P"]))
    for k, g in H.items():
        if k == "coroa":
            c = sstep(E["C"][2] + E["H"] * .95, E["C"][2] + E["H"] * 1.5, g["P"][:, 2])
            g["w_cabeca"], g["w_coroa"] = 1 - c, c
        elif k.startswith("olho"):
            g["w_olho." + k[-1]] = um(g)
        else:
            g["w_cabeca"] = um(g)
    G.update(H)
    try:
        os.makedirs(pasta, exist_ok=True)
        tmp = arq + f".{os.getpid()}.npz"
        np.savez(tmp, **{f"{a}|{b}": np.asarray(v, np.float32 if np.asarray(v).dtype.kind == "f" else None) for a, g in G.items() for b, v in g.items()})
        os.replace(tmp, arq)
    except OSError:
        pass
    return G


# ==CORTE-CACHE==

# ============================================================ materiais


def _img_numero():
    nome = "cx_estampa_2"
    if nome in bpy.data.images:
        return bpy.data.images[nome]
    n = 512
    y, x = np.mgrid[0:n, 0:n].astype(np.float32) / n * 2 - 1
    p = np.stack([x.ravel(), y.ravel(), np.zeros(n * n)], 1).astype(np.float32)
    pts = [(-.42, .36)] + [(.43 * math.cos(a), .36 + .40 * math.sin(a)) for a in np.linspace(math.pi, -.55, 14)] + [(-.46, -.70), (.50, -.70)]
    d = np.min([cone(p, (*a, 0), (*b, 0), .0, .0) for a, b in zip(pts[:-1], pts[1:])], 0)
    a = np.clip((.150 - d) / .008, 0, 1)
    contorno = np.clip((.024 - np.abs(d - .215)) / .008, 0, 1)
    a = np.maximum(a, contorno)
    im = bpy.data.images.new(nome, n, n, alpha=False)
    im.colorspace_settings.name = "Non-Color"
    im.pixels.foreach_set(np.stack([a, a, a, np.ones_like(a)], 1).astype(np.float32).ravel())
    im.pack()
    return im


def material(nome, tipo):
    if nome in bpy.data.materials:
        return bpy.data.materials[nome]
    m = bpy.data.materials.new(nome)
    if not m.node_tree:
        m.use_nodes = True
    nt = m.node_tree
    N, L = nt.nodes, nt.links
    bs = N["Principled BSDF"]

    def attr(a):
        q = N.new("ShaderNodeAttribute"); q.attribute_name = a
        return q
    c = attr("cor"); rep = attr("rep"); rg = attr("rug")

    def noise(esc, det=3, v=None):
        q = N.new("ShaderNodeTexNoise")
        q.inputs["Scale"].default_value = esc; q.inputs["Detail"].default_value = det
        if v:
            mp = N.new("ShaderNodeVectorMath"); mp.operation = "MULTIPLY"
            mp.inputs[1].default_value = v
            L.new(rep.outputs["Vector"], mp.inputs[0]); L.new(mp.outputs[0], q.inputs["Vector"])
        else:
            L.new(rep.outputs["Vector"], q.inputs["Vector"])
        return q.outputs[0]

    def conta(op, a, b=None, cc=None):
        q = N.new("ShaderNodeMath"); q.operation = op
        for i, v in enumerate((a, b, cc)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                q.inputs[i].default_value = v
            else:
                L.new(v, q.inputs[i])
        return q.outputs[0]

    def varia(corv, fac, amp):
        q = N.new("ShaderNodeVectorMath"); q.operation = "SCALE"
        L.new(corv, q.inputs[0])
        L.new(conta("MULTIPLY_ADD", fac, amp * 2, 1 - amp), q.inputs["Scale"])
        return q.outputs[0]

    def relevo(h, dist, forca=1.0):
        q = N.new("ShaderNodeBump")
        q.inputs["Strength"].default_value = forca; q.inputs["Distance"].default_value = dist
        L.new(h, q.inputs["Height"]); L.new(q.outputs[0], bs.inputs["Normal"])

    base = c.outputs["Color"]
    L.new(rg.outputs["Fac"], bs.inputs["Roughness"])
    if tipo in ("pele", "cabeca"):
        base = varia(base, noise(55, 4), .16)
        relevo(conta("ADD", noise(420, 2), noise(120, 3)), .0007, .5)
        bs.inputs["Subsurface Weight"].default_value = .16
        bs.inputs["Subsurface Radius"].default_value = (1.0, .42, .12)
        bs.inputs["Subsurface Scale"].default_value = .012
        bs.inputs["Specular IOR Level"].default_value = .42
        bs.inputs["Coat Weight"].default_value = .10
        bs.inputs["Coat Roughness"].default_value = .35
    elif tipo == "tecido":
        fino = conta("ADD", noise(1, 2, (900, 900, 160)), noise(1, 2, (160, 160, 900)))
        base = varia(base, fino, .07); base = varia(base, noise(8, 3), .06)
        relevo(fino, .0006, .55)
        bs.inputs["Sheen Weight"].default_value = .18
        bs.inputs["Specular IOR Level"].default_value = .2
    elif tipo == "jeans":
        fino = conta("ADD", noise(1, 2, (1100, 1100, 110)), noise(1, 2, (260, 260, 900)))
        base = varia(base, fino, .26); base = varia(base, noise(22, 5), .16)
        relevo(fino, .0007, .7)
        bs.inputs["Sheen Weight"].default_value = .10
        bs.inputs["Specular IOR Level"].default_value = .2
    elif tipo == "couro":
        base = varia(base, noise(60, 5), .20)
        relevo(conta("ADD", noise(260, 3), noise(40, 3)), .0010, .5)
        bs.inputs["Specular IOR Level"].default_value = .3
    elif tipo == "metal":
        bs.inputs["Metallic"].default_value = 1
    elif tipo == "folha":
        base = varia(base, noise(1, 3, (180, 180, 14)), .28)
        relevo(noise(1, 2, (300, 300, 20)), .0008, .5)
        bs.inputs["Subsurface Weight"].default_value = .10
        bs.inputs["Subsurface Radius"].default_value = (.4, .8, .1)
        bs.inputs["Subsurface Scale"].default_value = .008
    elif tipo == "olho":
        bs.inputs["Coat Weight"].default_value = 1
        bs.inputs["Coat Roughness"].default_value = .02
        bs.inputs["Specular IOR Level"].default_value = .5
    elif tipo == "brilho":
        bs.inputs["Emission Color"].default_value = (1, .97, .92, 1)
        bs.inputs["Emission Strength"].default_value = .9
    elif tipo == "borracha":
        bs.inputs["Specular IOR Level"].default_value = .35
        relevo(noise(300, 2), .0005, .4)
    if tipo == "tecido" and "camiseta" in nome:
        im = N.new("ShaderNodeTexImage"); im.image = _img_numero(); im.extension = "CLIP"
        mp = N.new("ShaderNodeVectorMath"); mp.operation = "MULTIPLY_ADD"
        t = .155                                      # largura da estampa
        mp.inputs[1].default_value = (1 / t, 0, 1 / t); mp.inputs[2].default_value = (.5, 0, .5 - .845 / t)
        L.new(rep.outputs["Vector"], mp.inputs[0])
        sx = N.new("ShaderNodeSeparateXYZ"); L.new(mp.outputs[0], sx.inputs[0])
        cb = N.new("ShaderNodeCombineXYZ"); L.new(sx.outputs[0], cb.inputs[0]); L.new(sx.outputs[2], cb.inputs[1])
        L.new(cb.outputs[0], im.inputs["Vector"])
        sr = N.new("ShaderNodeSeparateXYZ"); L.new(rep.outputs["Vector"], sr.inputs[0])
        frente = conta("LESS_THAN", sr.outputs[1], 0.0)
        gasto = conta("SMOOTH_MIN", conta("MULTIPLY", conta("SUBTRACT", noise(70, 6), .36), 12.0), 1.0, .1)
        f = conta("MULTIPLY", conta("MULTIPLY", im.outputs[0], frente), conta("MAXIMUM", gasto, 0.0))
        mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"
        L.new(conta("MULTIPLY", f, .92), mx.inputs[0]); L.new(base, mx.inputs[6]); mx.inputs[7].default_value = (.84, .80, .70, 1)
        base = mx.outputs[2]
    L.new(base, bs.inputs["Base Color"])
    if tipo == "brilho":
        for l in list(bs.inputs["Roughness"].links):
            L.remove(l)
    return m


TIPOS = dict(corpo="pele", cabeca="cabeca", coroa="folha", olhoL="olho", olhoR="olho", brilhoL="brilho", brilhoR="brilho",
             regata="tecido", camiseta="tecido", munhequeira="tecido", fitinha="tecido", calca="jeans", bermuda="jeans",
             botas="couro", cadarcos="borracha", chinelos="borracha", metal="metal")

# ============================================================ montagem / rig


def _malha_obj(nome, g, col):
    P, F = g["P"], g["F"].astype(np.int32)
    me = bpy.data.meshes.new(nome)
    me.vertices.add(len(P)); me.vertices.foreach_set("co", P.astype(np.float32).ravel())
    me.loops.add(F.size); me.loops.foreach_set("vertex_index", F.ravel())
    me.polygons.add(len(F)); me.polygons.foreach_set("loop_start", np.arange(len(F), dtype=np.int32) * 4)
    me.update(calc_edges=True)
    me.polygons.foreach_set("use_smooth", np.ones(len(F), bool))
    a = me.attributes.new("cor", "FLOAT_COLOR", "POINT")
    a.data.foreach_set("color", np.concatenate([np.clip(g["cor"], 0, 1), np.ones((len(P), 1))], 1).astype(np.float32).ravel())
    me.attributes.new("rug", "FLOAT", "POINT").data.foreach_set("value", g["rug"].astype(np.float32))
    me.attributes.new("rep", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", P.astype(np.float32).ravel())
    ob = bpy.data.objects.new(nome, me)
    col.objects.link(ob)
    for k in g:
        if k.startswith("w_"):
            vg = ob.vertex_groups.new(name=k[2:])
            w = np.round(g[k] * 100).astype(int)
            for v in np.unique(w):
                if v > 0:
                    vg.add(np.nonzero(w == v)[0].tolist(), v / 100, "REPLACE")
    return ob


def _ossos(E, X, D):
    zq, zc, zp, zn, zk = [E[k] for k in ("z_quadril", "z_coluna", "z_peito", "z_pesc", "z_cab")]
    C, H = E["C"], E["H"]
    B = [("quadril", None, V(0, .005, zq), V(0, .005, zc)), ("coluna", "quadril", V(0, .005, zc), V(0, .005, zp)),
         ("peito", "coluna", V(0, .005, zp), V(0, .005, zn)), ("pescoco", "peito", V(0, .005, zn), V(0, .0, zk)),
         ("cabeca", "pescoco", V(0, .0, zk), C + V(0, 0, H)), ("coroa", "cabeca", C + V(0, 0, H * .97), C + V(0, 0, H * 1.8))]
    s = Cabeca(E)
    for sg, suf in ((1, ".L"), (-1, ".R")):
        m = V(sg, 1, 1)
        ce = s.ce * m + C
        S = X["S"]
        B += [("olho" + suf, "cabeca", ce, ce + V(0, -.1, 0)),
              ("ombro" + suf, "peito", V(S[0] * .15, .01, S[2] + .01) * m, S * m),
              ("braco" + suf, "ombro" + suf, S * m, X["E"] * m), ("antebraco" + suf, "braco" + suf, X["E"] * m, X["W"] * m),
              ("mao" + suf, "antebraco" + suf, X["W"] * m, (X["W"] + X["b"] * E["mao"]["pl"]) * m)]
        for i, (a, b, c, r) in enumerate(D):
            n = f"dedo{i + 1}" if i < 4 else "polegar"
            B += [(f"{n}_1{suf}", "mao" + suf, a * m, b * m), (f"{n}_2{suf}", f"{n}_1{suf}", b * m, c * m)]
        Q, K, T = E["quadril"] * m, E["joelho"] * m, E["tornoz"] * m
        B += [("coxa" + suf, "quadril", Q, K), ("canela" + suf, "coxa" + suf, K, T), ("pe" + suf, "canela" + suf, T, T + V(0, -.1, 0)),
              ("ctrl_pe" + suf, None, T, T + V(0, -.12, 0)), ("ctrl_joelho" + suf, None, K + V(0, -.5, 0), K + V(0, -.6, 0))]
    return B


def criar(nome, colecao=None):
    """Cria o personagem e devolve o rig. `colecao`: Collection, nome de coleção ou None (coleção da cena)."""
    assert nome in ESP, nome
    E = ESP[nome]
    X = eixos(E); D = dedos(E, X)
    G = geometria(nome)
    sc = bpy.context.scene
    if colecao is None:
        col = sc.collection
    elif isinstance(colecao, str):
        col = bpy.data.collections.get(colecao) or bpy.data.collections.new(colecao)
        if col.name not in sc.collection.children:
            sc.collection.children.link(col)
    else:
        col = colecao
    raiz = bpy.data.objects.new(nome, None)
    raiz.empty_display_size = .2
    raiz.rotation_mode = "XYZ"
    col.objects.link(raiz)
    ad = bpy.data.armatures.new(nome + "_arm")
    arm = bpy.data.objects.new(nome + "_armature", ad)
    col.objects.link(arm)
    arm.parent = raiz
    vl = bpy.context.view_layer
    vl.objects.active = arm
    bpy.ops.object.mode_set(mode="EDIT")
    B = _ossos(E, X, D)
    for n, pai, a, b in B:
        eb = ad.edit_bones.new(n)
        eb.head, eb.tail = a.tolist(), b.tolist()
        if pai:
            eb.parent = ad.edit_bones[pai]
        if n.startswith("ctrl"):
            eb.use_deform = False
    bpy.ops.object.mode_set(mode="OBJECT")
    for pb in arm.pose.bones:
        pb.rotation_mode = "QUATERNION"
    arm.hide_render = True
    ad.display_type = "STICK"
    pegas = {}
    # IK das pernas: pés nunca escorregam entre poses
    for suf in (".L", ".R"):
        pb = arm.pose.bones["canela" + suf]
        ik = pb.constraints.new("IK")
        ik.target = arm; ik.subtarget = "ctrl_pe" + suf
        ik.pole_target = arm; ik.pole_subtarget = "ctrl_joelho" + suf
        ik.chain_count = 2; ik.use_stretch = False; ik.iterations = 60
        melhor = None
        for gr in range(-180, 180, 30):
            ik.pole_angle = math.radians(gr); vl.update()
            e = (pb.head - ad.bones["canela" + suf].head_local).length + (pb.x_axis - ad.bones["canela" + suf].x_axis).length * .1
            if melhor is None or e < melhor[0]:
                melhor = (e, gr)
        g0 = melhor[1]
        for gr in np.linspace(g0 - 30, g0 + 30, 61):
            ik.pole_angle = math.radians(gr); vl.update()
            e = (pb.head - ad.bones["canela" + suf].head_local).length
            if e < melhor[0]:
                melhor = (e, gr)
        ik.pole_angle = math.radians(melhor[1])
        cr = arm.pose.bones["pe" + suf].constraints.new("COPY_ROTATION")
        cr.target = arm; cr.subtarget = "ctrl_pe" + suf
        # ponto de pegada na palma (para prender objetos)
        e = bpy.data.objects.new(f"{nome}_pega{suf}", None)
        e.empty_display_size = .04
        col.objects.link(e)
        e.parent = arm; e.parent_type = "BONE"; e.parent_bone = "mao" + suf
        sg = 1 if suf == ".L" else -1
        m = E["mao"]
        alvo = (X["W"] + X["b"] * m["pl"] * .85 + X["n"] * m["pt"] * 1.05) * V(sg, 1, 1)
        bl = arm.pose.bones["mao" + suf].bone
        e.location = (bl.matrix_local @ Matrix.Translation((0, bl.length, 0))).inverted() @ Vector(alvo.tolist())
        pegas["pega" + suf] = e
    objs = {}
    for k, g in G.items():
        ob = _malha_obj(f"{nome}_{k}", g, col)
        ob.parent = arm
        ob.data.materials.append(material(f"{nome}_{k}" if k in ("camiseta",) else f"fr_{TIPOS[k]}", TIPOS[k]))
        if "solid" in g:
            so = ob.modifiers.new("espessura", "SOLIDIFY")
            so.thickness = float(g["solid"]); so.offset = -1; so.use_even_offset = False
        am = ob.modifiers.new("rig", "ARMATURE")
        am.object = arm
        am.use_deform_preserve_volume = k not in ("cabeca", "coroa", "olhoL", "olhoR")
        if k == "cabeca":
            ob.shape_key_add(name="Basis")
            for c in CHAVES:
                sk = ob.shape_key_add(name=c)
                sk.data.foreach_set("co", (g["P"] + g["k_" + c]).astype(np.float32).ravel())
                sk.slider_max = 1.5; sk.slider_min = -.5; sk.value = 0
        if k == "corpo":
            ob.shape_key_add(name="Basis")
            sk = ob.shape_key_add(name="biceps")
            sk.data.foreach_set("co", (g["P"] + g["k_biceps"]).astype(np.float32).ravel())
            sk.value = 0
        if k.startswith("brilho"):
            ob.visible_shadow = False
        objs[k] = ob
    rig = {"raiz": raiz, "armature": arm, "nome": nome, "objetos": objs, "cabeca": objs["cabeca"],
           "_poses": [], "_expr": [], "_q": {}, "_E": E, "_X": X, **pegas}
    vl.update()
    return rig


# ============================================================ poses
# Braço: p = punho relativo ao ombro (fora, frente, cima) em comprimentos de braço; polo = para onde vai o cotovelo;
# d = direção dos dedos; n = normal da palma; c = fechamento dos 4 dedos (graus/falange); t = polegar.
# giros em graus: (x = inclina p/ frente, y = tomba p/ esquerda dele, z = vira p/ esquerda dele).

SOLTO = dict(p=(.27, .10, -.93), polo=(.35, -1, 0), d=(.05, .22, -1), n=(-1, .10, 0), c=(16, 20, 24, 28), t=8)


def _d(b, **k):
    q = dict(b); q.update(k); return q


def tabela(nome):
    f = nome == "abacaxao"
    P = {}
    P["parado"] = dict(q=dict(loc=(-.012, 0, -.008), rot=(0, 1.5, 2)), coluna=(0, -1.5, 0), peito=(-2, -1, -2), cabeca=(2, 1, 0), ombros=(-3, -1),
                       L=_d(SOLTO, p=(.27, .10, -.92) if f else (.22, .05, -.95)), R=_d(SOLTO, p=(.25, .04, -.93) if f else (.22, .09, -.94)),
                       pes=dict(L=dict(o=.03, f=.05, yaw=16), R=dict(o=.0, f=-.02, yaw=9)))
    if not f:
        P["parado"].update(q=dict(loc=(.012, 0, -.010), rot=(-3, 0, 0)), coluna=(5, -2, 0), peito=(6, 2, 0), cabeca=(-9, 4, 0))
    if f:
        P["bracos_cruzados"] = dict(q=dict(loc=(0, .01, -.004), rot=(-3, 0, 0)), peito=(-3, 0, 0), cabeca=(3, 0, 0), ombros=(4, 4),
                                    L=dict(p=(-.42, .56, -.45), polo=(1, .15, -.75), d=(-1, .05, .22), n=(-.15, -1, .1), c=(14, 18, 20, 22), t=4),
                                    R=dict(p=(-.34, .40, -.54), polo=(1, .15, -.75), d=(-1, -.10, .10), n=(-.1, -1, .15), c=(12, 14, 16, 16), t=0))
    else:
        P["bracos_cruzados"] = dict(q=dict(loc=(0, .01, -.004), rot=(-4, 0, 0)), peito=(-2, 0, 0), cabeca=(4, 0, 0), ombros=(4, 4),
                                    L=dict(p=(-.40, .68, -.47), polo=(1, .1, -.8), d=(-1, -.05, .20), n=(-.15, -1, .1), c=(14, 18, 20, 22), t=4),
                                    R=dict(p=(-.30, .44, -.53), polo=(1, .1, -.8), d=(-1, -.15, .12), n=(-.1, -1, .15), c=(12, 14, 16, 16), t=0))
    P["falando_a"] = dict(q=dict(loc=(.012, 0, -.006), rot=(0, 0, 4)), coluna=(0, 0, 2), peito=(3, 0, 4), cabeca=(2, 4, -3),
                          L=dict(p=(.34, .66, -.32), polo=(.45, -.5, -1), d=(.45, .75, .45), n=(-.25, -.15, 1), c=(8, 14, 20, 26), t=-8),
                          R=_d(SOLTO, p=(.36, .10, -.89) if f else (.25, .10, -.93)))
    P["falando_b"] = dict(q=dict(loc=(-.012, 0, -.006), rot=(0, 0, -3)), coluna=(0, 0, -2), peito=(2, 0, -4), cabeca=(-2, -4, 4), ombros=(5, 5),
                          L=dict(p=(.50, .52, -.38), polo=(.4, -.6, -1), d=(.75, .60, .20), n=(.1, -.05, 1), c=(6, 12, 18, 24), t=-10),
                          R=dict(p=(.42, .62, -.26), polo=(.4, -.6, -1), d=(.60, .70, .35), n=(.05, -.10, 1), c=(6, 12, 18, 24), t=-10))
    P["apontando"] = dict(q=dict(loc=(0, -.01, -.006), rot=(2, 0, 5)), coluna=(1, 0, 3), peito=(3, 0, 6), cabeca=(2, 0, -6), ombros=(4, 0),
                          L=dict(p=(.18, .93, -.06), polo=(.6, -.2, -1), d=(.02, 1, .05), n=(-.75, 0, -.65), c=(0, 78, 82, 84), t=34),
                          R=_d(SOLTO, p=(.40, .02, -.88) if f else (.30, .02, -.92), c=(45, 50, 52, 55), t=25))
    P["flexao_biceps"] = dict(q=dict(loc=(0, .005, -.006), rot=(-3, 0, 0)), peito=(-4, 0, 0), cabeca=(3, 0, 8 if f else 0), ombros=(8, 8),
                              L=dict(p=(.44, .20, .44), polo=(1, .1, .06), d=(-.52, .02, .8), n=(-.8, .1, -.52), c=(82, 84, 86, 88), t=42),
                              R=dict(p=(.44, .20, .44), polo=(1, .1, .06), d=(-.52, .02, .8), n=(-.8, .1, -.52), c=(82, 84, 86, 88), t=42))
    if not f:
        for l in "LR":
            P["flexao_biceps"][l].update(p=(.60, .16, .46))
    P["levantando_peso"] = dict(q=dict(loc=(0, .01, -.045), rot=(0, 0, 0)), peito=(-5, 0, 0), cabeca=(-6, 0, 0), ombros=(18, 18), larg=1.28,
                                L=dict(p=(.42 if f else .55, .40, .78 if f else .74), polo=(1, .1, -.25), d=(.03, .35, 1), n=(0, 1, -.35), c=(74, 76, 78, 80), t=45),
                                R=dict(p=(.42 if f else .55, .40, .78 if f else .74), polo=(1, .1, -.25), d=(.03, .35, 1), n=(0, 1, -.35), c=(74, 76, 78, 80), t=45))
    P["cansado"] = dict(q=dict(loc=(0, .085, -.085), rot=(26, 0, 0)), coluna=(12, 0, 0), peito=(10, 0, 0), cabeca=(-22, 0, 0), larg=1.15, mundo=True,
                        L=dict(joelho=True, polo=(1, -.35, .1), d=(-.25, .55, -.85), n=(-.2, -.85, -.6), c=(20, 22, 24, 26), t=-5),
                        R=dict(joelho=True, polo=(1, -.35, .1), d=(-.25, .55, -.85), n=(-.2, -.85, -.6), c=(20, 22, 24, 26), t=-5))
    P["mao_no_ombro"] = dict(q=dict(loc=(.01, -.005, -.006), rot=(2, 0, 4)), coluna=(1, 0, 2), peito=(3, 0, 4), cabeca=(6 if f else -8, 0, 0),
                             ombros=(0 if f else 8, 0),
                             L=dict(p=(.10, .86, -.22 if f else .34), polo=(.8, -.1, -1), d=(-.05, 1, -.10 if f else .15), n=(-.1, -.12, -1), c=(18, 20, 22, 24), t=0),
                             R=_d(SOLTO, p=(.36, .06, -.90) if f else (.25, .08, -.94)))
    P["comemorando"] = dict(q=dict(loc=(0, 0, -.012), rot=(-4, 0, 0)), peito=(-7, 0, 0), cabeca=(-7, 0, 0), ombros=(20, 20), larg=1.18,
                            L=dict(p=(.62, .22, .70), polo=(1, -.1, -.3), d=(.18, .05, 1), n=(-.2, 1, 0), c=(82, 84, 86, 88), t=42),
                            R=dict(p=(.62, .22, .70), polo=(1, -.1, -.3), d=(.18, .05, 1), n=(-.2, 1, 0), c=(82, 84, 86, 88), t=42))
    h = -.785 if f else -.590                  # altura do quadril no chão
    P["caido"] = dict(q=dict(loc=(0, .17 if f else .12, h), rot=(-24, 0, 0)), coluna=(2, 0, 0), peito=(6, 3, 0), cabeca=(14, 7, 0), mundo=True,
                      L=dict(chao=(.17, -.30), polo=(.5, -1, .3), d=(.55, -.80, -.10), n=(0, 0, -1), c=(4, 6, 8, 10), t=-12),
                      R=dict(chao=(.17, -.26), polo=(.5, -1, .3), d=(.65, -.75, -.10), n=(0, 0, -1), c=(4, 6, 8, 10), t=-12),
                      pes=dict(L=dict(f=.42, o=.05, yaw=14), R=dict(f=.60, o=.07, yaw=22, pitch=-28)))
    for nm, s in (("andando_a", 1), ("andando_b", -1)):
        fr, tr = ("L", "R") if s > 0 else ("R", "L")
        P[nm] = {"q": dict(loc=(0, -.01, -.022), rot=(3, 0, -7 * s)), "coluna": (1, 0, 5 * s), "peito": (3, 0, 7 * s), "cabeca": (-3, 0, -5 * s),
                 tr: _d(SOLTO, p=(.28 if f else .16, .50, -.76), polo=(.4, -1, -.2), d=(-.05, .60, -.8), c=(30, 32, 34, 36), t=15),
                 fr: _d(SOLTO, p=(.36 if f else .22, -.32, -.86), polo=(.4, -1, .2), d=(.05, -.15, -1), c=(30, 32, 34, 36), t=15),
                 "pes": {fr: dict(f=.235, o=-.02, pitch=-13), tr: dict(f=-.225, o=-.02, pitch=26, sobe=.055)}}
    return P


def _R(gx, gy, gz):
    return Matrix.Rotation(math.radians(gz), 3, "Z") @ Matrix.Rotation(math.radians(gy), 3, "Y") @ Matrix.Rotation(math.radians(gx), 3, "X")


def _base(d, h):
    d = d.normalized()
    h = (h - d * h.dot(d)).normalized()
    m = Matrix((d, h, d.cross(h)))
    return m.transposed()


def _leva(d0, h0, d1, h1):
    return _base(d1, h1) @ _base(d0, h0).transposed()


EXTRAS = {}      # (personagem, nome_da_pose) -> dict no formato de tabela(); poses criadas por cena (ver render.py)


def _resolve(rig, nome):
    """-> dict osso: (loc|None, quat) em matrix_basis."""
    E, X = rig["_E"], rig["_X"]
    p = EXTRAS.get((rig["nome"], nome)) or tabela(rig["nome"])[nome]
    rig["_falta"] = {}
    bones = rig["armature"].data.bones
    H = {b.name: b.head_local.copy() for b in bones}
    G, Pz = {}, {}
    I = Matrix.Identity(3)
    q = p["q"]
    s = E["tornoz"][2] - E["quadril"][2]
    G["quadril"] = _R(*q["rot"])
    Pz["quadril"] = H["quadril"] + Vector(q["loc"])

    def filho(n, pai, D=I):
        G[n] = G[pai] @ D
        Pz[n] = Pz[pai] + G[pai] @ (H[n] - H[pai])
    filho("coluna", "quadril", _R(*p.get("coluna", (0, 0, 0))))
    filho("peito", "coluna", _R(*p.get("peito", (0, 0, 0))))
    cb = p.get("cabeca", (0, 0, 0))
    filho("pescoco", "peito", _R(*[v * .35 for v in cb]))
    filho("cabeca", "pescoco", _R(*[v * .65 for v in cb]))
    vet = lambda a: Vector([float(v) for v in a])
    kperna = -s / .795                                         # escala das pernas (forte = 1)
    larg = p.get("larg", 1.0)
    pes = {}
    for l, sg in (("L", 1), ("R", -1)):
        e = p.get("pes", {}).get(l, {})
        T = vet(E["tornoz"] * V(sg, 1, 1))
        T.x = sg * (abs(T.x) * larg + e.get("o", 0) * kperna)
        T.y -= e.get("f", 0) * kperna
        T.z += e.get("sobe", 0) * kperna
        G["ctrl_pe." + l] = _R(e.get("pitch", 0), 0, sg * e.get("yaw", 4))
        Pz["ctrl_pe." + l] = T
        pes[l] = T
        G["ctrl_joelho." + l] = I
        qx = Pz["quadril"] + G["quadril"] @ (H["coxa." + l] - H["quadril"])
        meio = (qx + T) / 2
        Pz["ctrl_joelho." + l] = meio + Vector((sg * p.get("joelho_fora", .10), -.75, .02 if nome != "caido" else .65))
    for l, sg in (("L", 1), ("R", -1)):
        a = p[l]
        om = p.get("ombros", (0, 0))[0 if l == "L" else 1]
        filho("ombro." + l, "peito", _R(0, -sg * om, 0))
        filho("braco." + l, "ombro." + l)
        S = Pz["braco." + l]
        M = I if p.get("mundo") or a.get("alvo") else G["peito"]
        dirv = lambda t: M @ Vector((sg * t[0], -t[1], t[2]))
        L1, L2 = E["Lu"], E["Lf"]
        L = L1 + L2
        if a.get("joelho"):
            kn = (Pz["quadril"] + G["quadril"] @ (H["coxa." + l] - H["quadril"]))
            # joelho estimado por IK analítico da perna
            Tq = pes[l]; v = Tq - kn; d = min(v.length, .999 * -s)
            la, lb = (H["canela." + l] - H["coxa." + l]).length, (H["pe." + l] - H["canela." + l]).length
            ca = (la * la + d * d - lb * lb) / (2 * d); alt = math.sqrt(max(la * la - ca * ca, 0))
            u = v.normalized(); po = Pz["ctrl_joelho." + l] - kn; po = (po - u * po.dot(u)).normalized()
            jo = kn + u * ca + po * alt
            W = jo + Vector((sg * .035, -.050, .085)) * (1 if E["hx"] == 1 else .72)
        elif a.get("alvo"):                                    # palma no ponto (x, frente, z) da raiz, em metros
            x, fr, z = a["alvo"]
            W = Vector((x, -fr, z)) - dirv(a["d"]).normalized() * E["mao"]["pl"] * .85 - dirv(a["n"]).normalized() * E["mao"]["pt"] * 1.05
            rig["_falta"][l] = (W - S).length - L * .985
        elif a.get("chao"):
            W = Vector((S.x + sg * a["chao"][0], S.y - a["chao"][1] * kperna, .052 if E["hx"] == 1 else .036))
        else:
            W = S + dirv(a["p"]) * L
        v = W - S
        dist = min(v.length, L * .985)
        u = v.normalized()
        W = S + u * dist
        ca = (L1 * L1 + dist * dist - L2 * L2) / (2 * dist)
        al = math.sqrt(max(L1 * L1 - ca * ca, 0))
        po = dirv(a["polo"]); po = (po - u * po.dot(u)).normalized()
        El = S + u * ca + po * al
        m = V(sg, 1, 1)
        d0, b0, n0 = vet(X["d"] * m), vet(X["b"] * m), vet(X["n"] * m)
        h0 = d0.cross(b0)
        u1, f1 = (El - S).normalized(), (W - El).normalized()
        h1 = u1.cross(f1)
        G["braco." + l] = _leva(d0, h0, u1, h1)
        Pz["antebraco." + l] = El
        Ga = _leva(b0, h0, f1, h1)
        Gm = _leva(b0, n0, dirv(a["d"]), dirv(a["n"]))
        # divide a torção do punho com o antebraço
        qt = (Gm @ Ga.transposed()).to_quaternion()
        tw = 2 * math.atan2(Vector((qt.x, qt.y, qt.z)).dot(f1), qt.w)
        tw = (tw + math.pi) % (2 * math.pi) - math.pi
        Ga = Matrix.Rotation(tw * .55, 3, f1) @ Ga
        # e um pouco com o braço
        G["antebraco." + l] = Ga
        G["mao." + l] = Gm
        eixo = b0.cross(n0).normalized()
        l0 = vet(X["l"] * m)
        for i in range(4):
            c = a["c"][i]
            for j, k in ((1, 1.0), (2, 1.12)):
                n = f"dedo{i + 1}_{j}.{l}"
                pai = "mao." + l if j == 1 else f"dedo{i + 1}_1.{l}"
                G[n] = G[pai] @ Matrix.Rotation(math.radians(c * k), 3, eixo)
        t0 = (H["polegar_2." + l] - H["polegar_1." + l]).normalized()
        et = t0.cross(n0 * .75 - l0 * .65).normalized()
        G["polegar_1." + l] = G["mao." + l] @ Matrix.Rotation(math.radians(a["t"]), 3, et)
        G["polegar_2." + l] = G["polegar_1." + l] @ Matrix.Rotation(math.radians(a["t"] * .9), 3, et)
    out = {}
    for n, g in G.items():
        b = bones[n]
        R0 = b.matrix_local.to_3x3()
        gp = G[b.parent.name] if b.parent else I
        rel = R0.inverted() @ gp.transposed() @ g @ R0
        loc = None
        if b.parent is None:
            loc = R0.inverted() @ (Pz[n] - H[n])
        out[n] = (loc, rel.to_quaternion())
    return out


def _espelha(rig, B):
    """Troca L<->R (reflexão no plano x=0)."""
    bones = rig["armature"].data.bones
    M = Matrix.Diagonal((-1, 1, 1))
    out = {}
    for n, (loc, q) in B.items():
        t = n[:-1] + ("R" if n[-1] == "L" else "L") if n[-2:] in (".L", ".R") else n
        A, Bn = bones[n].matrix_local.to_3x3(), bones[t].matrix_local.to_3x3()
        D = A @ q.to_matrix() @ A.inverted()
        D = M @ D @ M
        l = None
        if loc is not None:
            l = Bn.inverted() @ (M @ (A @ loc))
        out[t] = (l, (Bn.inverted() @ D @ Bn).to_quaternion())
    return out


def _fcurves(idb):
    ad = idb.animation_data
    if not ad or not ad.action:
        return []
    try:
        from bpy_extras import anim_utils
        cb = anim_utils.action_get_channelbag_for_slot(ad.action, ad.action_slot)
        return cb.fcurves if cb else []
    except (ImportError, AttributeError):
        return ad.action.fcurves


FORCA = dict(flexao_biceps=1.0, levantando_peso=.6, comemorando=.6, bracos_cruzados=.45, mao_no_ombro=.2)


def _grava_pose(rig, B, frame, nome):
    kb = rig["objetos"]["corpo"].data.shape_keys.key_blocks["biceps"]
    kb.value = FORCA.get(nome, 0.0)
    kb.keyframe_insert("value", frame=frame)
    pbs = rig["armature"].pose.bones
    for n, (loc, q) in B.items():
        pb = pbs[n]
        ant = [k for k in rig["_q"].get(n, {}) if k <= frame]
        if ant and rig["_q"][n][max(ant)].dot(q) < 0:
            q = -q
        rig["_q"].setdefault(n, {})[frame] = q.copy()
        pb.rotation_quaternion = q
        pb.keyframe_insert("rotation_quaternion", frame=frame)
        if loc is not None:
            pb.location = loc
            pb.keyframe_insert("location", frame=frame)


def pose(rig, nome, frame, transicao=9, espelhar=False):
    """Chega na pose `nome` em `frame`. A pose anterior fica segura até `frame - transicao`
    (transicao=None: interpola desde a chave anterior). espelhar=True troca os lados."""
    assert nome in POSES or (rig["nome"], nome) in EXTRAS, nome
    B = _resolve(rig, nome)
    if espelhar:
        B = _espelha(rig, B)
    ant = [p for p in rig["_poses"] if p[0] < frame]
    if ant:
        f0, B0, n0 = max(ant, key=lambda t: t[0])
        ini = f0 if transicao is None else max(f0, frame - transicao)
        if ini > f0:
            _grava_pose(rig, B0, ini, n0)
        # passada: o pé que avança sai do chão
        if {n0, nome} == {"andando_a", "andando_b"} or (("andando" in n0) != ("andando" in nome)):
            for l in "LR":
                c = "ctrl_pe." + l
                a, b = B0[c][0], B[c][0]
                if (a - b).length > .05:
                    pb = rig["armature"].pose.bones[c]
                    R0 = pb.bone.matrix_local.to_3x3()
                    y0, y1 = (R0 @ a).y, (R0 @ b).y
                    if y1 < y0 or "andando" not in n0 or "andando" not in nome:
                        pb.location = (a + b) / 2 + R0.inverted() @ Vector((0, 0, .07 * rig["_E"]["H"] / .234))
                        pb.keyframe_insert("location", frame=(ini + frame) / 2)
                    else:                                   # pé de apoio: chapado no chão
                        m = R0 @ ((a + b) / 2); m.z = 0
                        pb.location = R0.inverted() @ m
                        pb.keyframe_insert("location", frame=(ini + frame) / 2)
                        pb.rotation_quaternion = Quaternion()
                        pb.keyframe_insert("rotation_quaternion", frame=(ini + frame) / 2)
            if "andando" in n0 and "andando" in nome:       # quadril sobe na passagem
                pb = rig["armature"].pose.bones["quadril"]
                R0 = pb.bone.matrix_local.to_3x3()
                m = R0 @ ((B0["quadril"][0] + B["quadril"][0]) / 2); m.z += .016 * rig["_E"]["H"] / .234
                pb.location = R0.inverted() @ m
                pb.keyframe_insert("location", frame=(ini + frame) / 2)
    _grava_pose(rig, B, frame, nome)
    rig["_poses"].append((frame, B, nome))
    _vida(rig)


def _vida(rig, forca=1.0):
    """Respiração/balanço sutil e contínuo por cima das chaves."""
    amp = {"peito": .010, "cabeca": .016, "coluna": .006, "coroa": .03, "braco.L": .010, "braco.R": .010}
    for fc in _fcurves(rig["armature"]):
        if "rotation_quaternion" not in fc.data_path or fc.array_index == 0 or len(fc.modifiers):
            continue
        n = fc.data_path.split('"')[1]
        if n in amp:
            m = fc.modifiers.new("NOISE")
            m.scale = 34 + 5 * fc.array_index; m.strength = amp[n] * 2 * forca
            m.phase = (hash_estavel(n + rig["nome"]) % 97) * 1.7 + fc.array_index * 11; m.depth = 0


def hash_estavel(s):
    return int(hashlib.md5(s.encode()).hexdigest()[:6], 16)


# ============================================================ rosto


def _chave(rig, nome, v, frame):
    kb = rig["cabeca"].data.shape_keys.key_blocks[nome]
    kb.value = v
    kb.keyframe_insert("value", frame=frame)


def _vals(emocao, forca):
    v = {}
    for e in EMOCOES[1:]:
        v["olho_" + e] = v["rosto_" + e] = forca if e == emocao else 0.0
    return v


def expressao(rig, emocao, frame, transicao=6, forca=1.0):
    """Emoção plena em `frame`; a anterior é mantida até `frame - transicao`."""
    assert emocao in EMOCOES, emocao
    v = _vals(emocao, forca)
    ant = [p for p in rig["_expr"] if p[0] < frame]
    if ant:
        f0, v0 = max(ant, key=lambda t: t[0])
        ini = max(f0, frame - transicao) if transicao is not None else f0
        if ini > f0:
            for k, x in v0.items():
                if x != v[k]:
                    _chave(rig, k, x, ini)
    for k, x in v.items():
        _chave(rig, k, x, frame)
    rig["_expr"].append((frame, v))


def boca(rig, abertura, frame):
    """Abertura 0..1; pode ser chamada em todo quadro. Alterna levemente entre vogal aberta e arredondada."""
    a = max(0.0, min(1.0, float(abertura)))
    ant = [p for p in rig["_expr"] if p[0] <= frame]
    if ant:                                                # surpreso já vem de boca aberta
        a *= 1 - .45 * max(ant, key=lambda t: t[0])[1].get("rosto_surpreso", 0)
    o = .55 * a * (.5 + .5 * math.sin(frame * .83 + math.sin(frame * .31) * 2)) if a > .05 else 0.0
    _chave(rig, "boca_aberta", a * (1 - .15 * o), frame)
    _chave(rig, "boca_o", o, frame)


def piscar(rig, frame):
    """Piscada completa de ~6 quadros com fechamento em `frame`."""
    ant = [p for p in rig["_expr"] if p[0] <= frame]
    v0 = max(ant, key=lambda t: t[0])[1] if ant else {}
    ativos = [(k, x) for k, x in v0.items() if k.startswith("olho_") and x]
    for df, meia, fech, emo in ((-3, 0, 0, 1), (-1.5, 1, 0, .45), (0, 0, 1, 0), (1, 0, 1, 0), (2.5, 1, 0, .45), (4.5, 0, 0, 1)):
        _chave(rig, "palp_meia", meia, frame + df)
        _chave(rig, "palp_fechada", fech, frame + df)
        for k, x in ativos:
            _chave(rig, k, x * emo, frame + df)


def olhar(rig, x, y, frame):
    """x,y em -1..1. x>0 = para a esquerda dele (+X; direita da câmera frontal), y>0 = para cima."""
    x, y = max(-1, min(1, x)), max(-1, min(1, y))
    D = _R(-y * 17, 0, x * 25)
    for l in "LR":
        pb = rig["armature"].pose.bones["olho." + l]
        R0 = pb.bone.matrix_local.to_3x3()
        pb.rotation_quaternion = (R0.inverted() @ D @ R0).to_quaternion()
        pb.keyframe_insert("rotation_quaternion", frame=frame)


def modo_rapido(ligado=True):
    """Desliga subsurface/coat/sheen dos materiais dos personagens (render mais rápido, visual um pouco mais duro)."""
    for m in bpy.data.materials:
        if m.node_tree and (m.name.startswith("fr_") or m.name.startswith("caxinho_")):
            b = m.node_tree.nodes.get("Principled BSDF")
            for k in ("Subsurface Weight", "Sheen Weight") + (() if "olho" in m.name else ("Coat Weight",)):
                if "_" + k not in m:
                    m["_" + k] = b.inputs[k].default_value
                b.inputs[k].default_value = 0 if ligado else m["_" + k]


def remover(rig):
    """Apaga o personagem da cena."""
    for o in [rig["raiz"], rig["armature"], rig["pega.L"], rig["pega.R"], *rig["objetos"].values()]:
        bpy.data.objects.remove(o, do_unlink=True)
