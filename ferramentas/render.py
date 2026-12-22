"""Monta, anima e renderiza as cenas do capítulo 1 (Blender como módulo).

    render.py folha   cena01 q=0,40,80 [esc=.33 am=8]     quadros soltos já compostos, em <TMP>/folha/
    render.py frente  cena01 parte=0/4 [esc=.667 am=12]   passe dos personagens (retomável: pula o que já está no disco)
    render.py compor  cena01 parte=0/4                    frente + placa -> 1080x1920 (retomável)
    render.py fechar  cena01                              quadros + áudio -> capitulo-01/cenas/cena01.mp4
    render.py tudo    [cena01 ...]                        frente, compor e fechar com 4 processos

Câmera fixa: o fundo é a placa pronta (cenarios/<cenário>_<luz>_placa.exr) e só os personagens, os halteres e as
sombras são renderizados por quadro. Cortes e aproximações são recortes da mesma câmera (perspectiva idêntica).
Animação em passos de 2 quadros (12 poses/s); trechos rápidos (`rapidos`) em passos de 1.
"""
import json, math, os, random, subprocess, sys, time
import numpy as np
import bpy
from mathutils import Matrix, Vector, Quaternion, Euler
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import cenarios, personagens as P                                      # noqa: E402

CAP = os.path.join(os.path.dirname(AQUI), "capitulo-01")
TMP = os.environ.get("TMP_CENAS", "/tmp/claude-0/s/150881876499/scratchpad/cenas")
TEMPOS = json.load(open(os.path.join(CAP, "audio", "tempos.json")))
ROTEIRO = {c["id"]: c for c in json.load(open(os.path.join(CAP, "roteiro", "roteiro.json")))["cenas"]}
SOMBRA = 50                                                             # % da resolução no passe de sombras
BW, BR, BL = 1.02, .15, .17                                             # halter: comprimento, raio e largura das latas


def suave(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def valor(chaves, f, neutro):
    """chaves = [(ini, fim, vetor)]: vai até o vetor entre ini e fim e fica."""
    v = Vector(neutro)
    for a, b, w in chaves:
        if f >= a:
            v = v.lerp(Vector(w), suave((f - a) / max(b - a, 1e-6)))
    return v


# ============================================================ poses extras (pegar, erguer, segurar)
def pega(nome, x, z, fr=None, cima=False, fecha=78):
    """Os dois braços na barra: altura z, frente fr (metros, referencial da raiz)."""
    d, n = ((.0, .25, 1), (0, 1, -.25)) if cima else ((0, .15, -1), (0, -1, -.15))
    r = {}
    for l, s in (("L", 1), ("R", -1)):
        r[l] = dict(alvo=(s * x, fr, z), polo=(1, -.2, -.35) if cima else (1, -.6, .1), d=d, n=n, c=(fecha - 4, fecha - 2, fecha, fecha + 2), t=45)
    return r


def extra(nome, pose, **k):
    P.EXTRAS[(nome, pose)] = k


def poses_extras():
    for n, f in (("abacaxao", 1), ("caxinho", 0)):
        x, fr = (.25, .37) if f else (.19, .31)
        k = 1 if f else .74
        base = dict(larg=1.55 if f else 1.7, joelho_fora=.42 if f else .34, ombros=(-4, -4))
        # agachado, mãos na barra no chão
        extra(n, "pegando", q=dict(loc=(0, .19 * k, -.46 if f else -.36), rot=(40, 0, 0)), coluna=(9, 0, 0), peito=(6, 0, 0), cabeca=(-36, 0, 0),
              **pega(n, x, BR + .005, fr), **base)
        # força: quadril sobe, costas arqueadas, barra no mesmo lugar
        extra(n, "forcando", q=dict(loc=(0, .27 * k, -.38 if f else -.29), rot=(50, 0, 0)), coluna=(12, 0, 0), peito=(6, 0, 0), cabeca=(-46, 0, 0),
              **pega(n, x, BR + .015, fr), **base)
        # barra na coxa
        extra(n, "coxa", q=dict(loc=(0, .10 * k, -.10), rot=(20, 0, 0)), coluna=(4, 0, 0), peito=(0, 0, 0), cabeca=(-14, 0, 0),
              **pega(n, x, .70 if f else .52, .27 if f else .21), larg=1.4, joelho_fora=.25)
        # barra no peito
        extra(n, "peito", q=dict(loc=(0, .0, -.05), rot=(-4, 0, 0)), peito=(-6, 0, 0), cabeca=(4, 0, 0), ombros=(6, 6),
              **pega(n, x + .03, 1.37 if f else 1.04, .33 if f else .27, True), larg=1.4, joelho_fora=.2)
        # braços esticados, barra na frente da coroa
        extra(n, "alto", q=dict(loc=(0, .02, -.03), rot=(-2, 0, 0)), peito=(-5, 0, 0), cabeca=(-3, 0, 0), ombros=(20, 20),
              **pega(n, x + .03, 1.99 if f else 1.54, .20 if f else .11, True), larg=1.4, joelho_fora=.2)
    # apontando com o braço de trás, na altura do peito do irmão
    b = P.tabela("caxinho")["apontando"]
    b["L"] = P._d(b["L"], p=(.10, .92, .30), d=(.0, 1, .22))
    extra("caxinho", "apontando_alto", **b)
    for n in ("abacaxao", "caxinho"):
        b = P.tabela(n)["bracos_cruzados"]
        b["L"] = P._d(b["L"], d=(-1, -.55, .22), n=(.5, -1, .1), p=(-.44, .50, -.44) if n == "abacaxao" else (-.44, .58, -.46))
        b["R"] = P._d(b["R"], d=(-1, -.55, .10), n=(.5, -1, .1))
        extra(n, "bracos_cruzados", **b)
    for n, z in (("aponta_chao", -.55), ("aponta_reto", -.18)):
        b = P.tabela("abacaxao")["apontando"]
        b["L"] = P._d(b["L"], p=(.10, .86, z), d=(0, 1, z * .8))
        extra("abacaxao", n, **b)
    # Caxinho perde a briga com o peso
    extra("caxinho", "erguendo_mal", q=dict(loc=(.02, .20, -.20), rot=(30, 6, 0)), coluna=(8, 4, 0), peito=(4, 3, 0), cabeca=(-32, -6, 0),
          **pega("caxinho", .20, .33, .27), larg=1.7, joelho_fora=.3)
    extra("caxinho", "caindo", q=dict(loc=(0, .16, -.30), rot=(-22, 0, 0)), coluna=(-4, 0, 0), peito=(4, 0, 0), cabeca=(10, 0, 0), mundo=True,
          L=dict(p=(.45, .75, .25), polo=(.6, -.3, -1), d=(.3, .8, .6), n=(0, 0, -1), c=(4, 6, 8, 10), t=-12),
          R=dict(p=(.45, .75, .35), polo=(.6, -.3, -1), d=(.3, .8, .6), n=(0, 0, -1), c=(4, 6, 8, 10), t=-12),
          pes=dict(L=dict(f=.28, o=.05, yaw=14, sobe=.05, pitch=-20), R=dict(f=.42, o=.07, yaw=22, pitch=-35, sobe=.14)))


# ============================================================ ator
class Ator:
    def __init__(s, nome, x, y, rz):
        s.nome, s.rig = nome, P.criar(nome)
        s.raiz = s.rig["raiz"]
        s.ev, s.r, s.olha_k, s.cab, s.col = [], [(0, 0, (x, y, 0))], [], [], []
        s.rz = [(0, 0, (rz, 0, 0))]
        s.bocas, s.lin, s.treme, s.arfa = [], [], [], []
        arm = s.rig["armature"]
        s.extra = {}
        for o in ("cabeca", "coluna"):
            e = bpy.data.objects.new(f"{nome}_giro_{o}", None)
            bpy.context.scene.collection.objects.link(e)
            e.rotation_mode = "QUATERNION"
            c = arm.pose.bones[o].constraints.new("COPY_ROTATION")
            c.target, c.owner_space, c.target_space, c.mix_mode = e, "LOCAL", "LOCAL", "BEFORE"
            s.extra[o] = e

    # ---- roteiro da atuação (quadros)
    def pose(s, nome, f, t=9, esp=False):
        s.ev.append((f, 0, lambda: P.pose(s.rig, nome, f, t, esp)))

    def emo(s, e, f, t=6, forca=1.0):
        s.ev.append((f, 1, lambda: P.expressao(s.rig, e, f, t, forca)))
        s.ultimo = f

    def pisca(s, *fs):
        for f in fs:
            s.ev.append((f, 3, lambda f=f: P.piscar(s.rig, f)))

    def olhar(s, alvo, f, t=4, giro=.55):
        """alvo: outro Ator, 'camera', ponto (x,y,z) ou função. giro = quanto a cabeça acompanha."""
        s.olha_k.append((f - t, f, alvo, giro))

    def vai(s, a, b, x, y):
        s.r.append((a, b, (x, y, 0)))

    def vira(s, a, b, rz):
        s.rz.append((a, b, (rz, 0, 0)))

    def cabeca(s, a, b, yaw=0, pitch=0, roll=0):
        s.cab.append((a, b, (yaw, pitch, roll)))

    def tronco(s, a, b, yaw=0, pitch=0, roll=0):
        s.col.append((a, b, (yaw, pitch, roll)))

    def anda(s, f, n, passo, x, y, com="a"):
        """n passos de `passo` quadros até (x, y); o primeiro contato é em f + passo."""
        x0, y0 = s.onde(f)
        s.r.append((f, f + n * passo, (x, y, 1)))
        for k in range(n):
            s.pose("andando_a" if (k % 2 == 0) == (com == "a") else "andando_b", f + (k + 1) * passo, passo if k == 0 else None)
        s.lin.append((f + passo, f + n * passo))

    def onde(s, f):
        v = Vector((0, 0, 0))
        for a, b, w in s.r:
            if f >= a:
                t = (f - a) / max(b - a, 1e-6)
                t = max(0, min(1, t)) if w[2] else suave(t)
                v = v.lerp(Vector((w[0], w[1], 0)), t)
        return v.x, v.y

    def giro(s, f):
        return valor(s.rz, f, (0, 0, 0)).x

    def matriz(s, f):
        x, y = s.onde(f)
        return Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.radians(s.giro(f)), 4, "Z")

    def ponto(s, p, f):
        """ponto do referencial da raiz (x, frente, z) -> mundo"""
        return s.matriz(f) @ Vector((p[0], -p[1], p[2]))

    def local(s, w, f):
        v = s.matriz(f).inverted() @ Vector(w)
        return v.x, -v.y, v.z

    def fechar(s):
        for f, _, g in sorted(s.ev, key=lambda e: (e[0], e[1])):
            g()
        for ini, L in s.bocas:
            f0 = round(ini * 24)
            P.boca(s.rig, 0, max(f0 - 1, -1))
            for i, a in enumerate(L):
                P.boca(s.rig, a, f0 + i)
            P.boca(s.rig, 0, f0 + len(L))
        for fc in P._fcurves(s.rig["armature"]):
            if "ctrl_pe" in fc.data_path or "quadril" in fc.data_path:
                for k in fc.keyframe_points:
                    if any(a <= k.co.x < b for a, b in s.lin):
                        k.interpolation = "LINEAR"

    # ---- por quadro
    def _rot(s, osso, yaw, pitch, roll):
        b = s.rig["armature"].data.bones[osso].matrix_local.to_3x3()
        D = P._R(pitch, roll, yaw)
        s.extra[osso].rotation_quaternion = (b.inverted() @ D @ b).to_quaternion()

    def _mira(s, alvo, f, H):
        """ângulos (yaw, pitch) do alvo vistos da cabeça H (matriz de rotação da cabeça, mundo) """
        if isinstance(alvo, Ator):
            p = alvo.olhos_mundo
        elif alvo == "camera":
            p = CAMERA
        elif callable(alvo):
            p = alvo(f)
        else:
            p = Vector(alvo)
        v = H.inverted() @ (p - s.olhos_mundo)
        return math.degrees(math.atan2(v.x, -v.y)), math.degrees(math.atan2(v.z, math.hypot(v.x, v.y)))

    def quadro0(s, f):
        x, y = s.onde(f)
        s.raiz.location = (x, y, 0)
        s.raiz.rotation_euler = (0, 0, math.radians(s.giro(f)))
        c = valor(s.col, f, (0, 0, 0))
        for a, b, amp, per in s.arfa:
            if a <= f <= b:
                c.y += amp * math.sin(2 * math.pi * (f - a) / per)
        for a, b, amp in s.treme:
            if a <= f <= b:
                c += Vector((math.sin(f * 2.4), math.sin(f * 3.1 + 1), math.sin(f * 2.7 + 2))) * amp * .5
        s._rot("coluna", *c)
        s._rot("cabeca", 0, 0, 0)
        s._olhos(0, 0)

    def _olhos(s, x, y):
        D = P._R(-max(-1, min(1, y)) * 17, 0, max(-1, min(1, x)) * 25)
        for l in "LR":
            pb = s.rig["armature"].pose.bones["olho." + l]
            R = pb.bone.matrix_local.to_3x3()
            pb.rotation_quaternion = (R.inverted() @ D @ R).to_quaternion()

    def cab_mundo(s):
        arm = s.rig["armature"]
        pb = arm.pose.bones["cabeca"]
        m = arm.matrix_world @ pb.matrix @ pb.bone.matrix_local.inverted()
        s.H = m.to_3x3().normalized()
        s.olhos_mundo = m @ Vector((0, -s.rig["_E"]["W"], float(s.rig["_E"]["C"][2])))

    def quadro1(s, f):
        """cabeça e olhos seguem o alvo; a fala dá acento."""
        yaw = pit = gy = gp = 0.0
        for a, b, alvo, g in s.olha_k:
            if f >= a:
                t = suave((f - a) / max(b - a, 1e-6))
                m = s._mira(alvo, f, s.H)
                y1, p1 = max(-62, min(62, m[0])), max(-45, min(38, m[1]))
                # cabeça chega um pouco depois dos olhos
                tc = suave((f - a - 1) / max((b - a) * 2.2, 1e-6))
                yaw, pit = yaw + (y1 - yaw) * t, pit + (p1 - pit) * t
                gy, gp = gy + (y1 * g - gy) * tc, gp + (p1 * g * .8 - gp) * tc
        gy, gp = max(-34, min(34, gy)), max(-22, min(18, gp))
        c = valor(s.cab, f, (0, 0, 0))
        fala = 0.0
        for ini, L in s.bocas:
            i = f - ini * 24
            if -3 < i < len(L) + 3:
                j = [L[k] for k in range(int(i) - 3, int(i) + 4) if 0 <= k < len(L)]
                fala = sum(j) / 7
        tr = [a for a in s.treme if a[0] <= f <= a[1]]
        tx = tr[0][2] * math.sin(f * 2.9) if tr else 0
        sw = math.sin(f * .19 + len(s.nome)) * (1.0 + 5 * fala)
        s._rot("cabeca", gy + c.x + sw * .6, -gp - c.y - 7 * fala + tx * .5, c.z + sw * .5 + tx)
        s._olhos((yaw - gy) / 25, (pit - gp) / 17)


# ============================================================ halter
class Halter:
    def __init__(s, nome, x, y, rz, cores=((.55, .07, .04), (.75, .45, .04))):
        s.ob = cenarios._malha_halter(nome, BW, BR, BL, cores)
        s.ob.rotation_mode = "QUATERNION"
        s.est = [("chao", -999, s.mat(x, y, rz))]

    def mat(s, x, y, rz, z=BR * 1.03, rola=0, tomba=0):
        return Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(rz), 4, "Z") @ Matrix.Rotation(math.radians(tomba), 4, "Y") @ Matrix.Rotation(math.radians(rola), 4, "X")

    def pegar(s, ator, f, t=3):
        s.est.append(("mao", f, ator, t))

    def soltar(s, f, bate, x, y, rz, quique=.03, rola=0, tomba=0):
        s.est.append(("solta", f, bate, s.mat(x, y, rz, rola=rola), quique, tomba))

    def _mao(s, ator):
        a, b = (ator.rig["pega." + l].matrix_world.translation for l in "LR")
        x = (a - b).normalized()
        z = Vector((0, 0, 1)); y = z.cross(x).normalized(); z = x.cross(y)
        m = Matrix((x, y, z)).transposed().to_4x4()
        return Matrix.Translation((a + b) / 2) @ m

    def preparar(s, quadro):
        """grava a matriz de onde cada soltura começa"""
        s.ini = {}
        for i, e in enumerate(s.est):
            if e[0] == "solta":
                quadro(e[1])
                s.ini[i] = s.ob.matrix_world.copy() if s.est[i - 1][0] != "mao" else s._mao(s.est[i - 1][2])

    def quadro(s, f, ate=None):
        i = max(k for k, e in enumerate(s.est) if e[1] <= f)
        e = s.est[i]
        if e[0] == "chao":
            m = e[2]
        elif e[0] == "mao":
            m = s._mao(e[2])
            ant = s.est[i - 1]
            base = ant[2] if ant[0] == "chao" else ant[3]
            t = suave((f - e[1]) / e[3])
            if t < 1:
                m = Matrix.LocRotScale(base.translation.lerp(m.translation, t), base.to_quaternion().slerp(m.to_quaternion(), t), None)
        else:
            _, f0, bate, fim, q, tomba = e
            if i not in getattr(s, "ini", {}):
                return
            m0 = s.ini[i]
            if f < bate:
                t = (f - f0) / (bate - f0)
                z0, z1 = m0.translation.z, fim.translation.z
                T = (bate - f0) / 24
                vz = (z1 - z0 + 4.9 * T * T) / T                          # queda livre exata nesse tempo
                tt = t * T
                loc = m0.translation.lerp(fim.translation, t); loc.z = max(z1, z0 + vz * tt - 4.9 * tt * tt)
                m = Matrix.LocRotScale(loc, m0.to_quaternion().slerp(fim.to_quaternion() @ Quaternion((0, 1, 0), math.radians(tomba)), t), None)
            else:
                z, u, dur, h, gir = 0.0, f - bate, 7.0 * math.sqrt(q / .03) if q else 1, q, tomba
                while u > dur and h > .004:
                    u -= dur; dur *= .6; h *= .36; gir *= -.4
                if h > .004:
                    p = u / dur
                    z = 4 * h * p * (1 - p)
                    r = gir * (1 - p)
                else:
                    r = 0
                m = fim.copy(); m.translation.z += z + abs(math.sin(math.radians(r))) * BW * .35
                m = m @ Matrix.Rotation(math.radians(r), 4, "Y")
        s.ob.matrix_world = m


# ============================================================ cenas
CAMERA = Vector((0, -5.5, 1.9))
S = lambda t: round(t * 24)


def mao_no_ombro(A, C, f, lado="L", ombro="R", nome="mao_ombro", inclina=0, dz=.055, baixa=0.0, ponto=None):
    """Pose do Abacaxão com a palma no ombro do Caxinho (posições das raízes em f)."""
    sg = 1 if ombro == "L" else -1
    w = Vector(ponto) if ponto else C.ponto((sg * .135, -.01, 1.035 + dz), f)
    a = A.local(w, f)
    s2 = 1 if lado == "L" else -1
    outro = P._d(P.SOLTO, p=(.36, .06, -.90))
    v = Vector((a[0] * s2, a[1])).normalized()
    braco = dict(alvo=a, polo=(.8, -.1, -1), d=(v.x, v.y, -.12), n=(0, -.12, -1), c=(18, 20, 22, 24), t=0)
    extra("abacaxao", nome, q=dict(loc=(0, .02 + inclina * .003, -.006 - baixa), rot=(3 + inclina, 0, 5 * -s2)), coluna=(1 + inclina * .4, 0, 3 * -s2),
          peito=(3 + inclina * .3, 0, 6 * -s2), cabeca=(4 - inclina * .9, 0, 0), ombros=(4, 0) if lado == "L" else (0, 4),
          joelho_fora=.16, **{lado: braco, ("R" if lado == "L" else "L"): outro})


def cena01(A, C, h):
    A.__init_pos__(-.52, .12, 48); C.__init_pos__(.30, .02, -42)
    H = h("halter", .21, -.28, -18)
    alvo_h = lambda f: H.ob.matrix_world.translation
    # Caxinho desafia
    C.pose("apontando_alto", 0, esp=True); C.emo("bravo", 0); C.olhar(A, 0, 0)
    for f in (6, 20, 34):
        C.tronco(f, f + 4, 0, 5); C.tronco(f + 5, f + 11, 0, 0)
    C.pose("parado", 58); C.olhar(H_(H), 88, 5); C.olhar(A, 106)
    A.pose("parado", 0); A.emo("surpreso", 0, forca=.5); A.olhar(C, 0, 0); A.emo("feliz", 28)
    A.pose("bracos_cruzados", 53, 11)
    A.cabeca(54, 60, 0, 0, 5); A.cabeca(82, 90, 0, 0, -3)
    A.olhar(H_(H), 86, 5); A.olhar(C, 112)
    # tenta erguer
    C.vira(108, 120, -18)
    C.pose("pegando", 126, 13); C.olhar(H_(H), 118, 6); H.pegar(C, 127, 2)
    C.emo("bravo", 122)
    C.pose("forcando", 138, 6); C.treme.append((134, 149, 2.6)); C.pose("erguendo_mal", 147, 7)
    C.pose("caindo", 153, 2); C.emo("surpreso", 152, 4)
    H.soltar(152, 158, .20, -.36, -12, .035, 25, 9)
    C.vai(150, 157, .46, .30)
    C.pose("caido", 156, 4); C.olhar("camera", 156, 5, .3)
    C.tronco(153, 157, 0, -10); C.tronco(157, 162, 0, 6); C.tronco(162, 169, 0, 0)
    C.cabeca(155, 158, 0, 12); C.cabeca(158, 164, 0, -8); C.cabeca(164, 172, 0, 0)
    A.emo("surpreso", 157, 4); A.pose("parado", 166, 8); A.olhar(C, 156)
    C.emo("triste", 172, 7); C.cabeca(172, 180, 0, 6, 8); C.olhar(A, 200); C.cabeca(200, 208, 0, 0, 0)
    # ajuda
    A.anda(190, 2, 8, -.20, .36); A.vira(190, 206, 42); A.emo("feliz", 212, 8)
    mao_no_ombro(A, C, 216, nome="ampara", inclina=26, baixa=.22, ponto=C.ponto((-.125, -.17, .53), 216))
    A.pose("ampara", 216, 9)
    mao_no_ombro(A.em(-.20, .36, 42), C.em(.46, .14, -34), 262, nome="de_pe"); A.volta(); C.volta()
    C.emo("neutro", 226); C.pose("parado", 256, 14); A.pose("de_pe", 257, 12); C.vai(243, 256, .46, .14); C.vira(243, 256, -34)
    C.emo("bravo", 264)
    C.pose("flexao_biceps", 268, 8); A.pose("parado", 270, 9); C.olhar("camera", 272, 5, .5); C.olhar(A, 296)
    A.cabeca(272, 280, 0, 0, 6); A.pose("bracos_cruzados", 296, 11); A.cabeca(296, 304, 0, -4, -4)
    C.tronco(276, 280, 0, -5); C.tronco(281, 290, 0, 0)
    A.pisca(40, 98, 178, 236, 284); C.pisca(66, 100, 190, 232, 302)
    return dict(tomadas=[(0, 1.0, .5, .5, 1.03)], rapidos=[(144, 166)])


def cena02(A, C, h):
    A.__init_pos__(-.46, .10, 48); C.__init_pos__(.56, .02, -46)
    H = h("halter", *A.em(-.42, .12, 30).ponto((0, .37, 0), 0)[:2], 30); A.volta()
    A.pose("falando_a", 0); A.emo("feliz", 0); A.olhar(C, 0, 0); A.pose("falando_b", 36, 10); A.pose("parado", 72)
    C.pose("parado", 0); C.emo("neutro", 0); C.olhar(A, 0, 0); C.cabeca(30, 38, 0, -4, 5)
    C.emo("surpreso", 46, 6, .6); C.emo("surpreso", 72, 6, .85); C.pose("falando_b", 76, 9); C.pose("falando_a", 104, 8); C.pose("parado", 132)
    A.emo("neutro", 84, 10); A.cabeca(84, 92, 0, 0, 6); A.emo("feliz", 122, 8); A.cabeca(124, 132)
    # mão no ombro
    A.vai(122, 134, -.10, .18); A.pose("andando_a", 128, 6)
    mao_no_ombro(A.em(-.10, .18, 48), C, 136); A.volta()
    A.pose("mao_ombro", 136, 7); C.emo("feliz", 140, 8, .6); C.olhar(A.ombro_de(C), 146); C.olhar(A, 160)
    A.vai(172, 184, -.46, .10); A.pose("parado", 182, 10)
    # o truque
    C.olhar("camera", 172, 4, .25); C.emo("malicioso", 176, 7); C.olhar(A, 184)
    C.pose("apontando_alto", 192, 8, True); C.olhar(H_(H), 200); C.olhar(A, 214)
    C.pose("falando_b", 222, 9); C.pose("bracos_cruzados", 252, 11)
    A.olhar(H_(H), 204); A.olhar(C, 220)
    A.emo("surpreso", 244, 6); A.emo("feliz", 262, 6)
    # ergue
    A.vira(258, 270, 30); A.vai(258, 270, -.42, .12); A.olhar(H_(H), 264); A.pose("pegando", 282, 16); H.pegar(A, 284, 2)
    A.emo("bravo", 296, 5, .6); A.pose("coxa", 297, 6); A.pose("peito", 303, 6); A.pose("alto", 311, 7); A.emo("feliz", 312, 5)
    A.olhar("camera", 314, 8, .3); A.treme.append((311, 327, .5))
    C.olhar("camera", 318, 5, .35)
    A.pisca(30, 96, 152, 212, 270); C.pisca(22, 62, 118, 168, 236, 290)
    return dict(tomadas=[(0, 1.0, .5, .5, 1.03)], rapidos=[(288, 314)])


def cena03(A, C, h):
    A.__init_pos__(-.42, .12, 30); C.__init_pos__(.56, .02, -46)
    H = h("halter", -.24, -.2, 30); H.pegar(A, -5, 1)
    A.pose("peito", 0); A.emo("bravo", 0, forca=.7); A.olhar("camera", 0, 0, .3)
    A.pose("alto", 11, 10); A.pose("peito", 24, 10); A.pose("alto", 38, 12); A.treme.append((0, 44, 1.4)); A.pose("coxa", 47, 7)
    H.soltar(46, 51, -.22, -.24, 28, .03, 40, 7)
    C.pose("bracos_cruzados", 0); C.emo("malicioso", 0); C.olhar(A, 0, 0); C.cabeca(8, 12, 0, 5); C.cabeca(20, 26); C.cabeca(34, 38, 0, 5); C.cabeca(42, 48)
    A.pose("cansado", 62, 10); A.emo("triste", 58, 7); A.arfa.append((60, 128, 3.0, 22)); A.olhar((.1, -2, .6), 64); A.olhar(C, 104, 6)
    C.emo("surpreso", 56, 5, .5); C.emo("feliz", 98, 7); C.pose("falando_a", 106, 9); C.pose("falando_b", 128, 9); C.pose("parado", 164)
    A.vira(128, 142, 46); A.pose("parado", 142, 12); A.emo("feliz", 158, 8, .8); A.tronco(142, 152, 0, 7)
    mao_no_ombro(A.em(-.08, .20, 50), C, 172)
    A.volta()
    A.vai(158, 170, -.08, .20); A.vira(158, 170, 50); A.pose("andando_a", 165, 6); A.pose("mao_ombro", 173, 7)
    C.emo("feliz", 176, 6, .8); C.cabeca(186, 192, 0, 6); C.cabeca(194, 200)
    # sai pela esquerda, cansado
    A.vira(201, 213, -88); A.olhar((-4, -.6, 1.4), 212, 8); A.emo("triste", 214, 8, .5); A.pose("parado", 204, 6)
    A.anda(204, 6, 9, -2.55, .22); A.tronco(204, 214, 0, 12)
    C.olhar(lambda f: Vector((A.onde(f)[0], .1, 1.4)), 200); C.pose("falando_a", 216, 9, True); C.tronco(218, 222, 0, 0, 5); C.tronco(224, 230, 0, 0, -5); C.tronco(231, 238)
    C.pose("parado", 244, 10); C.emo("malicioso", 246, 7)
    C.vira(240, 252, -12); C.vai(240, 254, .22, .16); C.olhar("camera", 252, 5, .5)
    C.pose("falando_b", 258, 9); C.cabeca(256, 264, 0, 0, 7); C.cabeca(276, 282)
    C.pose("apontando", 288, 9, True); C.olhar(H_(H), 288); C.olhar("camera", 304)
    C.pose("bracos_cruzados", 318, 9)
    pisa(C, H, 346); C.pose("pisa", 347, 7); C.cabeca(322, 328, 0, 0, -6); C.emo("feliz", 326, 6, .8); C.emo("malicioso", 349, 6)
    A.pisca(20, 84, 136, 186); C.pisca(30, 74, 122, 160, 210, 244, 282, 312, 340)
    return dict(tomadas=[(0, 1.0, .5, .5, 1.02), (256, 1.62, .62, .50, 1.70), (321, 1.0, .5, .5, 1.03)], rapidos=[(42, 54), (204, 258)])


def _rua(A, C, h):
    A.__init_pos__(-.60, .18, 38); C.__init_pos__(.60, -.16, -38)
    HA = h("halter_a", *A.ponto((0, .37, 0), 0)[:2], 38)
    HC = h("halter_c", *C.ponto((0, .31, 0), 0)[:2], -38)
    return HA, HC


def cena04(A, C, h):
    HA, HC = _rua(A, C, h)
    C.pose("falando_a", 0); C.emo("feliz", 0); C.olhar(A, 0, 0); C.pose("falando_b", 28, 9); C.olhar(H_(HA), 28); C.olhar(H_(HC), 38); C.pose("parado", 60); C.olhar(A, 52)
    A.pose("parado", 0); A.emo("neutro", 0); A.olhar(C, 0, 0); A.olhar(H_(HA), 30); A.olhar(C, 48); A.emo("feliz", 48)
    mao_no_ombro(A.em(-.08, .20, 50), C, 62); A.volta()
    A.vai(48, 60, -.08, .20); A.vira(48, 60, 50); A.pose("andando_a", 55, 6); A.pose("mao_ombro", 63, 7)
    C.emo("neutro", 70); C.emo("feliz", 88, 8, .6)
    A.vai(100, 112, -.60, .18); A.vira(100, 112, 38); A.pose("falando_a", 112, 10, True); A.pose("parado", 134)
    C.olhar("camera", 122, 4, .25); C.emo("malicioso", 124, 6); C.olhar(A, 134); C.pose("falando_a", 136, 9); C.pose("bracos_cruzados", 162, 10)
    # Abacaxão não ergue
    A.pose("pegando", 156, 14); A.olhar(H_(HA), 146); A.emo("neutro", 148); HA.pegar(A, 158, 2)
    A.pose("forcando", 170, 8); A.emo("bravo", 169, 6); A.treme.append((168, 184, 2.4))
    A.pose("pegando", 188, 7); A.emo("surpreso", 189, 6); A.olhar(H_(HA), 188)
    A.pose("forcando", 214, 7); A.emo("bravo", 213, 5); A.treme.append((212, 229, 2.8)); A.pose("pegando", 234, 7); A.emo("surpreso", 234, 6)
    A.olhar("camera", 240, 5, .4)
    HA.soltar(258, 259, *HA.est[0][2].translation[:2], 38, 0)
    C.olhar("camera", 200, 4, .3); C.olhar(A, 216); C.emo("feliz", 236, 6, .7); C.cabeca(236, 242, 0, 4, 5)
    # Caxinho ergue fácil
    C.pose("parado", 256, 8); C.olhar(H_(HC), 264); C.emo("feliz", 262); C.pose("pegando", 280, 14); C.olhar(A, 274, 4, .4)
    HC.pegar(C, 281, 2); C.olhar("camera", 292, 5, .3); C.cabeca(262, 270)
    C.pose("peito", 293, 5); C.pose("alto", 298, 5); C.pose("peito", 307, 6); C.pose("alto", 313, 5); C.emo("malicioso", 316)
    A.pose("cansado", 268, 10); A.olhar(C, 272); A.emo("neutro", 266); A.emo("surpreso", 295, 4); A.pose("parado", 308, 9); A.tronco(300, 308, 0, -4)
    A.pisca(20, 82, 130, 200, 262); C.pisca(44, 98, 148, 192, 228, 270)
    return dict(tomadas=[(0, 1.0, .5, .5, 1.03)], rapidos=[(286, 316)])


def cena05(A, C, h):
    HA, HC = _rua(A, C, h)
    HC.pegar(C, -5, 1)
    C.pose("alto", 0); C.emo("feliz", 0); C.olhar("camera", 0, 0, .4)
    C.pose("peito", 12, 6); C.pose("alto", 20, 6); C.pose("alto", 40)
    A.pose("parado", 0); A.tronco(-1, 0, 0, -4); A.emo("surpreso", 0); A.olhar(C, 0, 0)
    HC.soltar(45, 58, .41, -.42, -34, .10, 200, 16)
    C.pose("comemorando", 52, 7); C.emo("feliz", 40)
    for f in (26, 62):
        C.tronco(f, f + 4, 0, 0, 7); C.tronco(f + 5, f + 10, 0, 0, -7); C.tronco(f + 11, f + 16)
    # percebe
    A.olhar(H_(HC), 52, 5); A.tronco(56, 64, 0, 8); A.emo("neutro", 64, 6); A.emo("bravo", 74, 7); A.vira(56, 68, 50)
    A.pose("aponta_chao", 80, 9); A.olhar(C, 104, 5); A.tronco(100, 108, 0, 3)
    A.pose("aponta_reto", 110, 8)
    for f in (112, 126):
        A.tronco(f, f + 3, 0, 8); A.tronco(f + 4, f + 10, 0, 2)
    C.olhar(H_(HC), 78, 5); C.pose("parado", 84, 10); C.emo("neutro", 82); C.olhar("camera", 98, 4, .15); C.olhar(A, 112); C.emo("surpreso", 106, 5, .5)
    A.pose("parado", 152, 9)
    # confessa
    C.emo("malicioso", 146, 7); C.cabeca(146, 152, 0, 5); C.cabeca(154, 162); C.pose("falando_b", 152, 8); C.pose("flexao_biceps", 176, 8); C.olhar("camera", 178, 5, .5); C.olhar(A, 204)
    C.tronco(180, 184, 0, -5); C.tronco(188, 196)
    # a notícia
    A.emo("neutro", 176, 9); A.pose("bracos_cruzados", 204, 12); A.tronco(196, 206); A.cabeca(200, 208, 0, 4); A.cabeca(236, 242, 0, -6); A.cabeca(244, 252)
    A.emo("malicioso", 282, 8, .6)
    C.pose("parado", 236, 12); C.emo("feliz", 212, 6, .6); C.emo("neutro", 252, 10); C.emo("surpreso", 286, 5)
    C.olhar((-.2, -4, 2.2), 298, 5); C.olhar(A, 310, 4); C.olhar("camera", 331, 3, .7)
    C.tronco(329, 332, 0, -9); C.cabeca(329, 332, 0, 3)
    A.pisca(30, 92, 140, 190, 232, 272); C.pisca(36, 90, 130, 168, 222, 262, 304)
    return dict(tomadas=[(0, 1.0, .5, .5, 1.03), (286, 1.75, .74, .515, 1.80), (328, 1.95, .76, .50, 2.15)], rapidos=[(43, 74), (326, 336)])


def pisa(C, H, f):
    """pé direito do Caxinho em cima da lata"""
    w = H.fim() @ Vector((BW / 2 - BL / 2, 0, 0))
    x, fr, _ = C.local(w, f)
    k, E = .615 / .795, C.rig["_E"]
    lado = "L" if x > 0 else "R"
    sg = 1 if x > 0 else -1
    t = E["tornoz"]
    e = dict(o=(abs(x) - t[0]) / k, f=(fr + t[1] - .03) / k, sobe=(2 * BR + .012) / k, yaw=4)
    b = P._d(P.tabela("caxinho")["bracos_cruzados"])
    b["pes"] = {lado: e}
    b["q"] = dict(loc=(-sg * .03, 0, -.02), rot=(-3, 0, 0))
    P.EXTRAS[("caxinho", "pisa")] = b


def H_(h):
    return lambda f: h.ob.matrix_world.translation.copy()


# ganchos usados pelas cenas
def _init_pos(s, x, y, rz):
    s.r, s.rz = [(-99, -99, (x, y, 0))], [(-99, -99, (rz, 0, 0))]


def _em(s, x, y, rz):
    s._g = (s.r, s.rz); s.r, s.rz = [(-99, -99, (x, y, 0))], [(-99, -99, (rz, 0, 0))]
    return s


def _volta(s):
    s.r, s.rz = s._g


Ator.__init_pos__, Ator.em, Ator.volta = _init_pos, _em, _volta
Ator.ombro_de = lambda s, C: (lambda f: C.ponto((.12, .1, 1.05), f))
Halter.fim = lambda s: s.est[-1][3] if s.est[-1][0] == "solta" else s.est[-1][2]


# ============================================================ montagem
class Cena:
    def __init__(s, id_):
        s.id, r, s.t = id_, ROTEIRO[id_], TEMPOS[id_]
        s.n = s.t["quadros"]
        s.nome = f'{r["cenario"]}_{r["luz"]}'
        s.placa = os.path.join(CAP, "cenarios", s.nome + "_placa.exr")
        c = s.c = cenarios.criar(r["cenario"], r["luz"], limpar=True)
        cenarios.modo_placa(c)
        for o in list(c["colecao"].objects):                             # fora do passe da frente: apaga (memória e BVH)
            if o.type == "MESH" and (o.hide_render or o in (c["objetos"]["halter"], c["objetos"]["halter_falso"])):
                bpy.data.objects.remove(o)
        global CAMERA
        CAMERA = c["camera"].location.copy()
        poses_extras()
        s.A, s.C = Ator("abacaxao", 0, 0, 0), Ator("caxinho", 0, 0, 0)
        s.H = []

        def h(*a):
            s.H.append(Halter(*a)); return s.H[-1]
        for f in s.t["falas"]:
            (s.A if f["personagem"] == "abacaxao" else s.C).bocas.append((f["inicio"], f["boca"]))
        s.info = globals()[id_](s.A, s.C, h)
        s.A.fechar(); s.C.fechar()
        P.modo_rapido(True)
        s.C.rig["objetos"]["camiseta"].modifiers["rig"].use_deform_preserve_volume = False   # manga não estufa com o braço erguido
        for o in s.H:
            o.preparar(s._atores)
        cam = c["camera"].data
        cam.dof.use_dof = False
        s.lente, s.shift = cam.lens, cam.shift_y
        s.cache = {}

    def _atores(s, f):
        sc, vl = bpy.context.scene, bpy.context.view_layer
        for a in (s.A, s.C):
            a.quadro0(f)
        sc.frame_set(f); vl.update()
        for a in (s.A, s.C):
            a.cab_mundo()

    def quadro(s, f):
        s._atores(f)
        for h in s.H:
            h.quadro(f)
        bpy.context.view_layer.update()
        for a in (s.A, s.C):
            a.quadro1(f)
        bpy.context.view_layer.update()

    def tomada(s, f):
        """(retângulo renderizado, retângulo final) como (zoom, cx, cy)"""
        L = s.info["tomadas"]
        i = max(k for k, t in enumerate(L) if t[0] <= f)
        f0, z0, cx, cy, z1 = L[i]
        f1 = L[i + 1][0] if i + 1 < len(L) else s.n
        z = z0 + (z1 - z0) * (f - f0) / max(f1 - f0 - 1, 1)
        lim = lambda c, z: max(.5 / z, min(1 - .5 / z, c))
        return (z0, lim(cx, z0), lim(cy, z0)), (z, lim(cx, z), lim(cy, z))

    def pose_de(s, f):
        """quadro que é realmente renderizado para mostrar em f"""
        if s.info.get("um") or any(a <= f < b for a, b in s.info["rapidos"]):
            return f
        ini = max(t[0] for t in s.info["tomadas"] if t[0] <= f)
        return max(f - f % 2, ini)

    def quadros(s):
        return sorted({s.pose_de(f) for f in range(s.n)})

    def camera(s, r):
        z, cx, cy = r
        cam = s.c["camera"].data
        cam.lens = s.lente * z
        cam.shift_x = (cx - .5) * 9 / 16 * z
        cam.shift_y = (s.shift + (.5 - cy)) * z

    def recorte(s, W, H, sombra):
        """caixa (px) que contém personagens, halteres e suas sombras no chão."""
        from bpy_extras.object_utils import world_to_camera_view as w2c
        sc, cam = bpy.context.scene, s.c["camera"]
        dg = bpy.context.evaluated_depsgraph_get()
        L = -(s.c["objetos"]["sol"].matrix_world.to_3x3() @ Vector((0, 0, 1)))
        X = []
        for a in (s.A, s.C):
            for o in a.rig["objetos"].values():
                e = o.evaluated_get(dg)
                X += [e.matrix_world @ Vector(b) for b in e.bound_box]
        for h in s.H:
            X += [h.ob.matrix_world @ Vector(b) for b in h.ob.bound_box]
        Y = [p + L * min(max(p.z, 0) / max(-L.z, .05), 3.6 / max(abs(L.y), .05)) for p in X]
        U = [w2c(sc, cam, p) for p in (X + Y if sombra else X)]
        x0, x1 = min(u.x for u in U) - .02, max(u.x for u in U) + .02
        y0, y1 = min(u.y for u in U) - .012, max(u.y for u in U) + .012
        q = lambda v, n: max(0, min(n, int(round(v * n))))
        return q(x0, W), q(y0, H), q(x1, W), q(y1, H)


def ajustar(esc, am, fios):
    cenarios.configurar_render(am, round(1080 * esc), round(1920 * esc), fios)
    sc = bpy.context.scene
    c = sc.cycles
    c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transmission_bounces = 3, 1, 1, 1
    c.adaptive_threshold, c.adaptive_min_samples = .05, 4
    c.seed, c.use_animated_seed = 0, False
    c.denoising_prefilter, c.denoising_input_passes = "FAST", "RGB_ALBEDO_NORMAL"
    c.sample_clamp_direct, c.sample_clamp_indirect = 8, 2
    sc.render.use_persistent_data = True
    sc.render.use_border = sc.render.use_crop_to_border = True
    cenarios.formato_exr()


def render_frente(cena, f, arq):
    """Dois passes: (1) personagens e halteres; (2) só as sombras no cenário, em resolução menor (custam o triplo por pixel)."""
    sc = bpy.context.scene
    rd = sc.render
    cena.quadro(f)
    cena.camera(cena.tomada(f)[0])
    if not hasattr(cena, "fundo"):
        cena.fundo = [o for o in cena.c["colecao"].objects if o.type == "MESH" and o.is_shadow_catcher]
        cena.vivos = [o for a in (cena.A, cena.C) for o in a.rig["objetos"].values()] + [h.ob for h in cena.H]
    cx = {}
    for passe in ("", ".sombra"):
        so = passe != ""
        for o in cena.fundo:
            o.is_shadow_catcher, o.visible_camera = so, so
        for o in cena.vivos:
            o.visible_camera = not so
        rd.resolution_percentage = SOMBRA if so else 100
        bpy.context.view_layer.update()
        W, H = rd.resolution_x * rd.resolution_percentage // 100, rd.resolution_y * rd.resolution_percentage // 100
        x0, y0, x1, y1 = cena.recorte(W, H, so)
        rd.border_min_x, rd.border_max_x, rd.border_min_y, rd.border_max_y = (x0 + .01) / W, (x1 + .01) / W, (y0 + .01) / H, (y1 + .01) / H
        rd.filepath = arq + ".parte.exr"
        bpy.ops.render.render(write_still=True)
        os.replace(arq + ".parte.exr", arq[:-4] + passe + ".exr" if so else arq + ".ok")
        cx[passe] = [x0, y0, x1, y1, W, H]
    rd.resolution_percentage = 100
    json.dump(cx, open(arq + ".json", "w"))
    os.replace(arq + ".ok", arq)


# ============================================================ composição
def ler(arq):
    a = bpy.data.images.load(arq)
    W, H = a.size
    A = np.empty(W * H * 4, np.float32); a.pixels.foreach_get(A)
    bpy.data.images.remove(a)
    return A.reshape(H, W, 4)


def pesos(n_ent, ini, fim, n_sai):
    """matriz de reamostragem Catmull-Rom: amostras de saída cobrindo [ini, fim] (em px de entrada)."""
    e = (fim - ini) / n_sai
    c = ini + (np.arange(n_sai) + .5) * e - .5
    k = max(1.0, e)
    M = np.zeros((n_sai, n_ent), np.float32)
    r = int(math.ceil(2 * k)) + 1
    b = np.floor(c).astype(int)
    for d in range(-r, r + 1):
        j = b + d
        x = np.abs(c - j) / k
        w = np.where(x < 1, 1.5 * x ** 3 - 2.5 * x ** 2 + 1, np.where(x < 2, -.5 * x ** 3 + 2.5 * x ** 2 - 4 * x + 2, 0))
        np.add.at(M, (np.arange(n_sai), np.clip(j, 0, n_ent - 1)), w.astype(np.float32))
    return M / M.sum(1, keepdims=True)


def reamostra(I, ry, rx, H, W):
    My, Mx = pesos(I.shape[0], *ry, H), pesos(I.shape[1], *rx, W)
    T = np.tensordot(My, I, (1, 0))
    return np.einsum("wj,hjc->hwc", Mx, T, optimize=True).astype(np.float32)


def compor(cena, f, frente, saida, W=1080, H=1920):
    if not hasattr(cena, "P"):
        cena.P = ler(cena.placa)[..., :3]
    ph, pw = cena.P.shape[:2]
    r0, r1 = cena.tomada(f)
    lado = lambda r, i: ((r[i] - .5 / r[0]), (r[i] + .5 / r[0]))
    (xa, xb), (ya, yb) = lado(r1, 1), lado(r1, 2)
    ya, yb = 1 - yb, 1 - ya                                               # imagens do Blender: linha 0 = embaixo
    ch = tuple(round(v, 6) for v in (xa, xb, ya, yb))
    if cena.cache.get("ch") != ch:
        cena.cache = {"ch": ch, "B": np.maximum(reamostra(cena.P, (ya * ph, yb * ph), (xa * pw, xb * pw), H, W), 0)}
    B = cena.cache["B"]
    O = np.ones((H, W, 4), np.float32)
    O[..., :3] = B
    for passe, (x0, y0, x1, y1, FW, FH) in sorted(json.load(open(frente + ".json")).items(), reverse=True):   # sombra, depois personagens
        F = np.zeros((FH, FW, 4), np.float32)
        I = ler(frente[:-4] + passe + ".exr")
        m = np.ones(I.shape[:2], np.float32)
        if passe:                                                         # some com qualquer degrau na borda do recorte
            for lim, eixo, pos in ((x0 > 0, 1, 0), (x1 < FW, 1, 1), (y0 > 0, 0, 0), (y1 < FH, 0, 1)):
                if lim:
                    n = I.shape[eixo]; r = np.clip((np.arange(n)[::-1] if pos else np.arange(n)) / 6, 0, 1)
                    m = np.minimum(m, r[:, None] if eixo == 0 else r[None, :])
        F[y0:y0 + I.shape[0], x0:x0 + I.shape[1]] = I * m[..., None]
        F[..., :3] = np.minimum(F[..., :3], 6)
        (Xa, Xb), (Ya, Yb) = lado(r0, 1), lado(r0, 2)
        Ya, Yb = 1 - Yb, 1 - Ya
        gx, gy = (lambda v: (v - Xa) / (Xb - Xa) * FW), (lambda v: (v - Ya) / (Yb - Ya) * FH)
        F = reamostra(F, (gy(ya), gy(yb)), (gx(xa), gx(xb)), H, W)
        O[..., :3] = np.maximum(F[..., :3], 0) + O[..., :3] * (1 - np.clip(F[..., 3:], 0, 1))
    im = bpy.data.images.new("comp", W, H, float_buffer=True)
    im.pixels.foreach_set(O.ravel())
    cenarios.formato_png()
    im.save_render(saida + ".parte.png")
    bpy.data.images.remove(im)
    os.replace(saida + ".parte.png", saida)


# ============================================================ linha de comando
def pasta(*p):
    d = os.path.join(TMP, *p)
    os.makedirs(d, exist_ok=True)
    return d


def parte(L, k):
    i, n = map(int, k.get("parte", "0/1").split("/"))
    return L[i::n]


def main():
    a = sys.argv[1:]
    k = dict(x.split("=") for x in a if "=" in x)
    ids = [x for x in a[1:] if "=" not in x] or sorted(TEMPOS)
    esc, am, fios = float(k.get("esc", .667)), int(k.get("am", 12)), int(k.get("fios", 0)) or None
    if a[0] == "tudo":
        return tudo(ids, k)
    for id_ in ids:
        t0 = time.time()
        if a[0] == "fechar":
            fechar(id_); continue
        cena = Cena(id_)
        print(f"{id_} montada em {time.time() - t0:.0f}s", flush=True)
        if a[0] == "folha":
            ajustar(esc, am, fios)
            d = pasta("folha")
            q = range(*map(int, k["q"].split(":"))) if ":" in k["q"] else [int(x) for x in k["q"].split(",")]
            for f in parte(list(q), k):
                t = time.time(); fr = os.path.join(d, f"{id_}_{f:04d}.exr")
                render_frente(cena, f, fr); t1 = time.time()
                ajuste_png = os.path.join(d, f"{id_}_{f:04d}.png")
                compor(cena, f, fr, ajuste_png, *((1080, 1920) if k.get("cheio") else (432, 768))); cenarios.formato_exr()
                print(f"{id_} {f} frente={t1 - t:.1f}s compor={time.time() - t1:.1f}s falta={ {n: a.rig['_falta'] for n, a in (('A', cena.A), ('C', cena.C))} }", flush=True)
        elif a[0] == "frente":
            ajustar(esc, am, fios)
            d = pasta("frente", id_)
            for f in parte(cena.quadros(), k):
                arq = os.path.join(d, f"{f:04d}.exr")
                if os.path.exists(arq) and os.path.exists(arq + ".json"):
                    continue
                t = time.time(); render_frente(cena, f, arq)
                print(f"{id_} {f} {time.time() - t:.1f}s", flush=True)
        elif a[0] == "compor":
            d, e = pasta("frente", id_), pasta("final", id_)
            for f in parte(list(range(cena.n)), k):
                s = os.path.join(e, f"{f:04d}.png")
                if not os.path.exists(s):
                    compor(cena, f, os.path.join(d, f"{cena.pose_de(f):04d}.exr"), s)
            print(id_, "composta", flush=True)


def fechar(id_):
    t = TEMPOS[id_]
    d = pasta("final", id_)
    falta = [f for f in range(t["quadros"]) if not os.path.exists(os.path.join(d, f"{f:04d}.png"))]
    assert not falta, (id_, "faltam quadros", falta[:10])
    os.makedirs(os.path.join(CAP, "cenas"), exist_ok=True)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-framerate", "24", "-i", os.path.join(d, "%04d.png"), "-i", os.path.join(CAP, "audio", t["mix"]),
                    "-frames:v", str(t["quadros"]), "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", "slow", "-crf", "16",
                    "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-color_range", "tv", "-af", "apad", "-t", f'{t["quadros"] / 24:.6f}',
                    "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-movflags", "+faststart", os.path.join(CAP, "cenas", id_ + ".mp4")], check=True)
    print(id_, "pronto", flush=True)


def tudo(ids, k):
    """4 processos de 1 linha: os quadros têm muita etapa sequencial, então rende mais que 1 processo com 4 linhas."""
    n = int(k.get("n", 4))
    op = [f"{x}={k[x]}" for x in ("esc", "am") if x in k]
    for et, ex in (("frente", op + ["fios=1"]), ("compor", [])):
        t = time.time()
        ps = [subprocess.Popen([sys.executable, "-B", os.path.abspath(__file__), et, *ids, f"parte={i}/{n}", *ex],
                               stdout=open(os.path.join(pasta("log"), f"{et}_{i}.log"), "a"), stderr=subprocess.STDOUT) for i in range(n)]
        r = [p.wait() for p in ps]
        print(et, r, f"{time.time() - t:.0f}s", flush=True)
        assert not any(r), (et, r)
    for i in ids:
        fechar(i)


if __name__ == "__main__":
    main()
