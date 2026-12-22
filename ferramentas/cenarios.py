"""Cenários 3D originais da série "Irmãos Abacaxi" (Blender 5.3 como módulo).

    import cenarios
    c = cenarios.criar("laje", "entardecer")   # nomes: laje, rua | luz: dia, entardecer
    c["camera"], c["marcas"]["esq"], c["objetos"]["halter"]

Tudo é feito por código: nenhuma imagem ou modelo externo. Unidades em metros, chão em z=0,
a câmera fica no lado -Y olhando para +Y, os personagens ficam em y=0 virados para -Y.
Linha de comando: python cenarios.py <nome> <luz> saida.png [largura altura amostras] [--bonecos] [--blend x.blend]
"""
import math, random, sys, os
import numpy as np
import bpy
from mathutils import Matrix, Vector

# ------------------------------------------------------------------ câmera
DIST, ALT_QUADRO = 5.5, 3.35
# altura da câmera e posição do horizonte (fração a partir do topo); os pés ficam sempre em ~0,89
CAM = {"laje": (2.4, 0.175), "rua": (1.5, 0.4425)}
SOL_RUA = {"dia": (-0.34, -0.80, 0.60), "entardecer": (-0.42, -0.85, 0.30)}
LUZ = {
    "dia": dict(sol=(-0.66, -0.50, 0.62), forca=6.4, cor=(1.0, 0.75, 0.46), ang=0.8,
                ceu=[(0.0, (0.98, 0.93, 0.80)), (0.05, (0.86, 0.92, 0.90)), (0.16, (0.46, 0.72, 0.92)), (0.6, (0.16, 0.36, 0.68))],
                ceu_luz=0.75, nevoa=(0.86, 0.84, 0.74), dens=430.0, fill=16, fill_cor=(1.0, 0.93, 0.85), exp=0.18),
    "entardecer": dict(sol=(-0.90, -0.40, 0.30), forca=5.2, cor=(1.0, 0.60, 0.29), ang=1.0,
                ceu=[(0.0, (1.0, 0.62, 0.30)), (0.05, (0.98, 0.66, 0.40)), (0.16, (0.72, 0.60, 0.60)), (0.6, (0.20, 0.27, 0.48))],
                ceu_luz=0.62, nevoa=(0.93, 0.62, 0.40), dens=300.0, fill=20, fill_cor=(1.0, 0.80, 0.62), exp=0.10),
}
_L = LUZ["dia"]          # luz corrente
_M = {}                  # cache de materiais
_COL = None


# ------------------------------------------------------------------ ruído em numpy
def _vnoise(x, y, seed):
    r = np.random.default_rng(seed).random((256, 256))
    xi, yi = np.floor(x).astype(int), np.floor(y).astype(int)
    fx, fy = x - xi, y - yi
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    a, b = r[xi & 255, yi & 255], r[(xi + 1) & 255, yi & 255]
    c, d = r[xi & 255, (yi + 1) & 255], r[(xi + 1) & 255, (yi + 1) & 255]
    return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy


def fbm(x, y, seed=0, oit=5):
    x, y = np.asarray(x, float), np.asarray(y, float)
    s, amp, tot = 0.0, 1.0, 0.0
    for i in range(oit):
        s = s + amp * _vnoise(x * 2 ** i + 17.3 * i, y * 2 ** i + 9.1 * i, seed + i)
        tot += amp
        amp *= 0.5
    return s / tot


# ------------------------------------------------------------------ nós
class G:
    def __init__(self, nt):
        self.nt = nt

    def n(self, tipo, ins=None, **props):
        nd = self.nt.nodes.new("ShaderNode" + tipo)
        for k, v in props.items():
            setattr(nd, k, v)
        for k, v in (ins or {}).items():
            self.liga(nd.inputs[k], v)
        return nd

    def liga(self, sock, v):
        if isinstance(v, bpy.types.Node):
            v = v.outputs[0]
        if isinstance(v, bpy.types.NodeSocket):
            self.nt.links.new(v, sock)
        else:
            if sock.type == "RGBA" and len(v) == 3:
                v = (*v, 1)
            sock.default_value = v

    def ruido(self, vec, esc, det=5, rug=0.55, dist=0.0):
        return self.n("TexNoise", {"Vector": vec, "Scale": esc, "Detail": det, "Roughness": rug, "Distortion": dist}).outputs[0]

    def m(self, op, a, b=0.0, c=None):
        ins = {0: a, 1: b}
        if c is not None:
            ins[2] = c
        return self.n("Math", ins, operation=op).outputs[0]

    def faixa(self, v, a, b, c=0.0, d=1.0):
        return self.n("MapRange", {"Value": v, "From Min": a, "From Max": b, "To Min": c, "To Max": d},
                      interpolation_type="SMOOTHSTEP").outputs[0]

    def mix(self, f, a, b, modo="MIX"):
        return self.n("Mix", {0: f, 6: a, 7: b}, data_type="RGBA", blend_type=modo).outputs[2]

    def rampa(self, f, pontos):
        nd = self.n("ValToRGB", {0: f})
        el = nd.color_ramp.elements
        while len(el) < len(pontos):
            el.new(0.5)
        for e, (p, c) in zip(el, pontos):
            e.position = p
            e.color = (*c, 1)
        return nd.outputs[0]

    def escala(self, vec, s):
        return self.n("VectorMath", {0: vec, 1: s}, operation="MULTIPLY").outputs[0]

    def uv(self, aleatorio=True):
        uv = self.n("TexCoord").outputs["UV"]
        if not aleatorio:
            return uv
        r = self.m("MULTIPLY", self.n("ObjectInfo").outputs["Random"], 61.0)
        return self.n("VectorMath", {0: uv, 1: self.n("CombineXYZ", {0: 0.0, 1: 0.0, 2: r})}, operation="ADD").outputs[0]

    def pos(self):
        return self.n("NewGeometry").outputs["Position"]

    def bump(self, h, forca, dist, normal=None):
        ins = {"Height": h, "Strength": forca, "Distance": dist}
        if normal is not None:
            ins["Normal"] = normal
        return self.n("Bump", ins).outputs[0]


def _nevoa():
    g = bpy.data.node_groups.get("Nevoa")
    if g:
        return g
    g = bpy.data.node_groups.new("Nevoa", "ShaderNodeTree")
    g.interface.new_socket("S", in_out="INPUT", socket_type="NodeSocketShader")
    g.interface.new_socket("Max", in_out="INPUT", socket_type="NodeSocketFloat")
    g.interface.new_socket("S", in_out="OUTPUT", socket_type="NodeSocketShader")
    a, b = g.nodes.new("NodeGroupInput"), g.nodes.new("NodeGroupOutput")
    q = G(g)
    d = q.n("CameraData").outputs["View Distance"]
    f = q.m("SUBTRACT", 1.0, q.m("EXPONENT", q.m("DIVIDE", q.m("SUBTRACT", d, 9.0), -_L["dens"])))
    f = q.m("MULTIPLY", q.m("MAXIMUM", f, 0.0), q.n("LightPath").outputs["Is Camera Ray"])
    f = q.m("MULTIPLY", f, a.outputs[1])
    e = q.n("Emission", {"Color": _L["nevoa"], "Strength": 1.0})
    mx = q.n("MixShader", {0: f, 1: a.outputs[0], 2: e})
    g.links.new(mx.outputs[0], b.inputs[0])
    return g


def _cor_media(q, nome, a):
    k = lambda c, f: tuple(min(1, x * f) for x in c)
    fixas = {"tijolo_real": (.40, .15, .075), "argamassa": (.33, .28, .21), "pedra": (.26, .22, .17), "terra": (.08, .09, .03), "mata": (.05, .09, .02)}
    if nome in fixas:
        return fixas[nome]
    if nome == "parede_casa":
        o = q.n("ObjectInfo")
        return q.mix(o.outputs["Alpha"], (.42, .20, .11), o.outputs["Color"])
    if nome == "concreto":
        return k((.36, .29, .21), a[0] if a else 1.0)
    if nome == "telha":
        return (.33, .13, .07) if not a or a[0] == "barro" else (.26, .21, .16)
    if nome in ("reboco_real", "tinta", "madeira", "plastico_azul"):
        c = a[0] if a else {"reboco_real": (.62, .52, .36), "madeira": (.30, .17, .085), "plastico_azul": (.035, .2, .45)}.get(nome, (.4, .2, .1))
        return k(c, .75)
    return None


def material(nome):
    """Decorador: função(q) devolve dict do Principled, ou um shader pronto."""
    def deco(fn):
        def pega(*a):
            ch = (nome,) + a
            if ch in _M:
                return _M[ch]
            mt = bpy.data.materials.new(nome if not a else nome + "_" + "_".join(str(x)[:12] for x in a))
            if not mt.node_tree:
                mt.use_nodes = True
            nt = mt.node_tree
            nt.nodes.clear()
            q = G(nt)
            r = fn(q, *a)
            if isinstance(r, dict):
                r = q.n("BsdfPrincipled", r)
            med = _cor_media(q, nome, a)
            if isinstance(med, tuple):
                mt["media"] = med
            if med is not None:                       # luz indireta usa cor média: não calcula a textura pesada
                r = q.n("MixShader", {0: q.n("LightPath").outputs["Is Camera Ray"], 1: q.n("BsdfDiffuse", {"Color": med}), 2: r})
            f = nt.nodes.new("ShaderNodeGroup")
            f.node_tree = _nevoa()
            q.liga(f.inputs[0], r)
            f.inputs[1].default_value = {"mar": .50, "mata": .74, "predio": .72}.get(nome, .93)
            q.n("OutputMaterial", {"Surface": f})
            _M[ch] = mt
            return mt
        return pega
    return deco


# ------------------------------------------------------------------ materiais
def _cor_tijolo(q, uv, larg=0.24, alt=0.105):
    b = q.n("TexBrick", {"Vector": uv, "Color1": (0.36, 0.105, 0.042), "Color2": (0.56, 0.20, 0.085), "Mortar": (0.40, 0.34, 0.27),
                         "Scale": 1.0, "Mortar Size": 0.009, "Mortar Smooth": 0.25, "Bias": -0.1, "Brick Width": larg, "Row Height": alt})
    n = q.ruido(uv, 3.0, 6)
    c = q.mix(q.faixa(n, 0.35, 0.72), b.outputs[0], (0.23, 0.085, 0.05), "MIX")
    c = q.mix(0.65, b.outputs[0], c)
    c = q.mix(q.faixa(q.ruido(uv, 1.1, 5), 0.52, 0.75, 0, 0.45), c, (0.42, 0.36, 0.30))
    h = q.m("SUBTRACT", q.m("MULTIPLY", q.ruido(uv, 60, 3), 0.25), b.outputs[1])
    return c, h


@material("parede_casa")
def mat_casa(q):
    """Cor do reboco = cor do objeto; alfa do objeto = quanto de reboco sobrou (0 = só tijolo)."""
    uv = q.uv()
    oi = q.n("ObjectInfo")
    ct, ht = _cor_tijolo(q, uv, 0.30, 0.17)
    n = q.ruido(uv, 0.75, 8, 0.62, 0.3)
    lim = q.m("SUBTRACT", 0.72, q.m("MULTIPLY", oi.outputs["Alpha"], 0.44))
    masc = q.faixa(q.m("SUBTRACT", n, lim), -0.006, 0.006)
    listra = q.ruido(q.escala(uv, (3.2, 0.35, 1)), 2.0, 5)
    reb = q.mix(q.faixa(listra, 0.45, 0.75, 0, 0.55), oi.outputs["Color"], (0.13, 0.105, 0.08))
    reb = q.mix(q.faixa(q.ruido(uv, 2.6, 7, 0.65), 0.56, 0.64, 0, 0.7), reb, (0.47, 0.41, 0.33))
    c = q.mix(masc, ct, reb)
    h = q.m("ADD", q.m("MULTIPLY", masc, 2.2), q.m("MULTIPLY", ht, q.m("SUBTRACT", 1.0, masc)))
    return {"Base Color": c, "Roughness": 0.9, "Normal": q.bump(h, 0.8, 0.018)}


@material("tijolo_real")
def mat_tijolo(q):
    p = q.n("TexCoord").outputs["Object"]
    ilha = q.n("NewGeometry").outputs["Random Per Island"]
    c = q.rampa(ilha, [(0, (0.29, 0.075, 0.03)), (0.35, (0.46, 0.135, 0.052)), (0.7, (0.56, 0.20, 0.08)), (1, (0.38, 0.13, 0.065))])
    c = q.mix(q.faixa(q.ruido(p, 5, 7, 0.65), 0.48, 0.75, 0, 0.55), c, (0.46, 0.37, 0.29))
    c = q.mix(q.faixa(q.ruido(p, 38, 4), 0.55, 0.75, 0, 0.6), c, (0.13, 0.05, 0.03))
    h = q.m("ADD", q.ruido(p, 45, 5, 0.65), q.m("MULTIPLY", q.ruido(p, 9, 3), 1.2))
    return {"Base Color": c, "Roughness": 0.92, "Normal": q.bump(h, 0.55, 0.006)}


@material("argamassa")
def mat_argamassa(q):
    p = q.n("TexCoord").outputs["Object"]
    c = q.mix(q.ruido(p, 4, 6), (0.20, 0.165, 0.125), (0.46, 0.39, 0.30))
    return {"Base Color": c, "Roughness": 0.95, "Normal": q.bump(q.ruido(p, 40, 5, 0.7), 0.7, 0.008)}


def _rachadura(q, p, esc, larg=0.012):
    pd = q.n("VectorMath", {0: p, 1: q.escala(q.n("TexNoise", {"Vector": p, "Scale": esc * 1.6, "Detail": 6.0}).outputs[1], (0.45 / esc,) * 3)}, operation="ADD").outputs[0]
    v = q.n("TexVoronoi", {"Vector": pd, "Scale": esc}, feature="DISTANCE_TO_EDGE").outputs[0]
    f = q.faixa(v, 0.0, larg, 1.0, 0.0)
    return q.m("MULTIPLY", f, q.faixa(q.ruido(p, esc * 0.9, 2), 0.47, 0.56))


@material("reboco_real")
def mat_reboco(q, cor=(0.62, 0.52, 0.36), grafite=False):
    p = q.n("TexCoord").outputs["Object"]
    cor = tuple(cor)
    c = q.mix(q.ruido(p, 1.3, 7, 0.6), tuple(x * 0.72 for x in cor), tuple(min(1, x * 1.15) for x in cor))
    lista = q.ruido(q.escala(p, (4, 4, 0.45)), 1.6, 6)
    c = q.mix(q.faixa(lista, 0.47, 0.78, 0, 0.6), c, (0.15, 0.11, 0.075))
    desc = q.faixa(q.ruido(p, 2.7, 9, 0.66), 0.545, 0.56)
    c = q.mix(q.m("MULTIPLY", desc, 0.85), c, q.mix(q.ruido(p, 12, 5), (0.33, 0.29, 0.24), (0.52, 0.46, 0.38)))
    if grafite:
        t = q.n("TexImage", {"Vector": q.n("TexCoord").outputs["UV"]}, image=_img_grafite(), extension="CLIP")
        gasto = q.faixa(q.ruido(p, 3.3, 9, 0.7), 0.56, 0.60, 1.0, 0.12)
        c = q.mix(q.m("MULTIPLY", t.outputs[1], gasto), c, q.mix(q.faixa(lista, 0.4, 0.9, 0, 0.35), t.outputs[0], (0.2, 0.16, 0.12)))
    r = _rachadura(q, p, 0.9)
    c = q.mix(q.m("MULTIPLY", r, 0.85), c, (0.05, 0.035, 0.025))
    z = q.n("SeparateXYZ", {0: q.pos()}).outputs[2]
    c = q.mix(q.faixa(q.m("ADD", z, q.m("MULTIPLY", q.ruido(p, 3, 5), 0.5)), 0.15, 0.8, 0.6, 0), c, (0.10, 0.075, 0.05))
    h = q.m("ADD", q.m("MULTIPLY", q.ruido(p, 26, 7, 0.7), 0.5), q.m("ADD", q.m("MULTIPLY", desc, -0.35), q.m("MULTIPLY", r, -1.2)))
    return {"Base Color": c, "Roughness": 0.88, "Normal": q.bump(h, 0.6, 0.01)}


@material("concreto")
def mat_concreto(q, claro=1.0, piso=False):
    p = q.n("VectorMath", {0: q.pos(), 1: (3.7, 1.9, 0)}, operation="ADD").outputs[0] if piso else q.n("VectorMath", {0: q.n("TexCoord").outputs["Object"], 1: q.n("ObjectInfo").outputs["Location"]}, operation="ADD").outputs[0]
    g = q.ruido(p, 0.9, 8, 0.62, 0.4)
    c = q.rampa(g, [(0.25, (0.18 * claro, 0.14 * claro, 0.10 * claro)), (0.48, (0.35 * claro, 0.28 * claro, 0.20 * claro)),
                    (0.62, (0.45 * claro, 0.365 * claro, 0.265 * claro)), (0.8, (0.55 * claro, 0.45 * claro, 0.33 * claro))])
    c = q.mix(q.faixa(q.ruido(p, 3.6, 8, 0.7), 0.52, 0.70, 0, 0.42), c, (0.14, 0.105, 0.07))
    c = q.mix(q.faixa(q.ruido(p, 70, 3), 0.6, 0.72, 0, 0.45), c, (0.60, 0.54, 0.45))
    if not piso:
        s = q.ruido(q.escala(p, (5, 5, 0.4)), 1.5, 5)
        c = q.mix(q.faixa(s, 0.5, 0.75, 0, 0.6), c, (0.08, 0.065, 0.05))
    r = _rachadura(q, p, 0.5 if piso else 1.1, 0.004 if piso else 0.012)
    c = q.mix(q.m("MULTIPLY", r, 0.8), c, (0.04, 0.03, 0.022))
    h = q.m("ADD", q.m("MULTIPLY", q.ruido(p, 22, 8, 0.72), 0.6), q.m("MULTIPLY", r, -1.0))
    h = q.m("ADD", h, q.m("MULTIPLY", g, 1.5))
    rg = q.faixa(q.ruido(p, 1.7, 4), 0.35, 0.65, 0.62, 0.92)
    return {"Base Color": c, "Roughness": rg, "Normal": q.bump(h, 0.5, 0.012)}


@material("pedra")
def mat_pedra(q):
    p = q.pos()
    i = q.n("NewGeometry").outputs["Random Per Island"]
    c = q.rampa(i, [(0, (0.15, 0.125, 0.10)), (0.4, (0.27, 0.23, 0.185)), (0.75, (0.37, 0.315, 0.25)), (1, (0.24, 0.215, 0.19))])
    c = q.mix(q.faixa(q.ruido(p, 6, 8, 0.7), 0.5, 0.72, 0, 0.6), c, (0.46, 0.39, 0.30))
    c = q.mix(q.faixa(q.ruido(p, 28, 5), 0.56, 0.7, 0, 0.6), c, (0.08, 0.065, 0.05))
    h = q.m("ADD", q.ruido(p, 24, 7, 0.68), q.m("MULTIPLY", q.ruido(p, 7, 3), 1.5))
    return {"Base Color": c, "Roughness": q.faixa(q.ruido(p, 9, 3), 0.3, 0.7, 0.5, 0.85), "Normal": q.bump(h, 0.65, 0.014)}


@material("terra")
def mat_terra(q):
    p = q.pos()
    c = q.mix(q.faixa(q.ruido(p, 0.35, 8, 0.65), 0.42, 0.58), (0.065, 0.10, 0.022), (0.17, 0.115, 0.06))
    c = q.mix(q.ruido(p, 3, 8), c, (0.045, 0.07, 0.016))
    return {"Base Color": c, "Roughness": 1.0, "Normal": q.bump(q.ruido(p, 2.5, 8, 0.7), 0.8, 0.3)}


@material("telha")
def mat_telha(q, tipo="barro"):
    p = q.uv()
    a, b = ((0.44, 0.17, 0.08), (0.24, 0.085, 0.045)) if tipo == "barro" else ((0.36, 0.31, 0.25), (0.17, 0.14, 0.11))
    c = q.mix(q.ruido(p, 1.6, 8, 0.65), a, b)
    c = q.mix(q.faixa(q.ruido(q.escala(p, (3, 0.5, 1)), 1.7, 6), 0.52, 0.7, 0, 0.75), c, (0.23, 0.10, 0.045) if tipo != "barro" else (0.09, 0.06, 0.045))
    return {"Base Color": c, "Roughness": 0.8, "Normal": q.bump(q.ruido(p, 20, 5), 0.3, 0.01)}


@material("plastico_azul")
def mat_azul(q, cor=(0.028, 0.17, 0.42)):
    p = q.n("TexCoord").outputs["Object"]
    c = q.mix(q.faixa(q.ruido(p, 2.2, 6), 0.4, 0.75), tuple(cor), tuple(min(1, x * 1.6 + 0.02) for x in cor))
    c = q.mix(q.faixa(q.ruido(q.escala(p, (4, 4, 0.5)), 2.0, 7), 0.52, 0.75, 0, 0.55), c, (0.36, 0.33, 0.28))
    nz = q.n("SeparateXYZ", {0: q.n("NewGeometry").outputs["Normal"]}).outputs[2]
    c = q.mix(q.m("MULTIPLY", q.faixa(nz, 0.3, 1.0, 0, 0.4), q.ruido(p, 6, 6)), c, (0.45, 0.40, 0.33))
    return {"Base Color": c, "Roughness": 0.42, "Normal": q.bump(q.ruido(p, 30, 4), 0.12, 0.004)}


@material("metal")
def mat_metal(q, cor=(0.20, 0.19, 0.18), ferrugem=0.5):
    p = q.n("TexCoord").outputs["Object"]
    f = q.faixa(q.ruido(p, 7, 8, 0.7), 0.68 - 0.4 * ferrugem, 0.74 - 0.4 * ferrugem)
    c = q.mix(f, tuple(cor), q.mix(q.ruido(p, 25, 5), (0.075, 0.028, 0.012), (0.33, 0.12, 0.04)))
    return {"Base Color": c, "Metallic": q.m("SUBTRACT", 0.85, q.m("MULTIPLY", f, 0.8)), "Roughness": q.m("ADD", 0.33, q.m("MULTIPLY", f, 0.5)),
            "Normal": q.bump(q.m("ADD", f, q.ruido(p, 60, 4)), 0.25, 0.003)}


@material("tinta")
def mat_tinta(q, cor=(0.5, 0.1, 0.05), gasto=0.4):
    p = q.n("VectorMath", {0: q.n("TexCoord").outputs["Object"], 1: q.n("ObjectInfo").outputs["Location"]}, operation="ADD").outputs[0]
    f = q.faixa(q.ruido(p, 6, 9, 0.72), 0.72 - 0.32 * gasto, 0.74 - 0.32 * gasto)
    c = q.mix(q.faixa(q.ruido(p, 2.5, 6), 0.4, 0.8, 0, 0.45), tuple(cor), tuple(x * 0.4 for x in cor))
    c = q.mix(f, c, (0.25, 0.19, 0.13))
    return {"Base Color": c, "Roughness": 0.6, "Normal": q.bump(q.m("SUBTRACT", q.m("MULTIPLY", q.ruido(p, 30, 5), 0.4), f), 0.35, 0.004)}


@material("madeira")
def mat_madeira(q, cor=(0.30, 0.17, 0.085)):
    p = q.n("TexCoord").outputs["Object"]
    v = q.ruido(q.escala(p, (1.2, 14, 14)), 2.2, 8, 0.65, 0.5)
    c = q.mix(q.faixa(v, 0.3, 0.7), tuple(x * 0.45 for x in cor), tuple(min(1, x * 1.35) for x in cor))
    c = q.mix(q.faixa(q.ruido(p, 5, 6), 0.55, 0.75, 0, 0.6), c, (0.34, 0.29, 0.23))
    return {"Base Color": c, "Roughness": 0.75, "Normal": q.bump(v, 0.5, 0.004)}


@material("vidro")
def mat_vidro(q, aceso=False):
    e = 0.75 if (aceso and _L is LUZ["entardecer"]) else 0.0
    return {"Base Color": (0.035, 0.05, 0.06), "Roughness": 0.12, "Specular IOR Level": 0.8,
            "Emission Color": (1.0, 0.50, 0.14), "Emission Strength": e}


@material("cortina")
def mat_cortina(q):
    return {"Base Color": (0.55, 0.50, 0.42), "Roughness": 0.9}


@material("preto")
def mat_preto(q):
    return {"Base Color": (0.018, 0.017, 0.016), "Roughness": 0.55}


@material("tecido")
def mat_tecido(q, cor=(0.7, 0.2, 0.3), listras=None):
    p = q.uv()
    c = q.mix(q.faixa(q.ruido(p, 3, 5), 0.35, 0.8, 0, 0.35), tuple(cor), tuple(x * 0.6 for x in cor))
    if listras:
        s = q.n("SeparateXYZ", {0: p}).outputs[1]
        f = q.faixa(q.m("SINE", q.m("MULTIPLY", s, 48.0)), 0.25, 0.35)
        c = q.mix(f, c, tuple(listras))
    d = q.n("BsdfPrincipled", {"Base Color": c, "Roughness": 0.95, "Sheen Weight": 0.2, "Normal": q.bump(q.ruido(p, 160, 2), 0.25, 0.002)})
    t = q.n("BsdfTranslucent", {"Color": c})
    return q.n("MixShader", {0: 0.35, 1: d, 2: t})


@material("folha")
def mat_folha(q, cor=(0.075, 0.17, 0.022), escuro=0.45):
    r = q.n("NewGeometry").outputs["Random Per Island"]
    o = q.n("ObjectInfo").outputs["Random"]
    uv = q.n("TexCoord").outputs["UV"]
    c = q.mix(r, tuple(x * escuro for x in cor), tuple(min(1, x * 1.5) for x in cor))
    c = q.mix(q.m("MULTIPLY", o, 0.35), c, (0.17, 0.17, 0.03))
    ner = q.m("ABSOLUTE", q.m("SUBTRACT", q.n("SeparateXYZ", {0: uv}).outputs[0], 0.5))
    c = q.mix(q.faixa(ner, 0.0, 0.035, 0.6, 0), c, tuple(min(1, x * 2.2 + 0.05) for x in cor))
    veia = q.m("SINE", q.m("ADD", q.m("MULTIPLY", q.n("SeparateXYZ", {0: uv}).outputs[1], 130.0), q.m("MULTIPLY", ner, -40.0)))
    d = q.n("BsdfPrincipled", {"Base Color": c, "Roughness": 0.42, "Normal": q.bump(veia, 0.12, 0.002)})
    t = q.n("BsdfTranslucent", {"Color": q.mix(0.5, c, (0.30, 0.42, 0.03))})
    return q.n("MixShader", {0: 0.32, 1: d, 2: t})


@material("mar")
def mat_mar(q):
    p = q.pos()
    cor = (0.045, 0.19, 0.27) if _L is LUZ["dia"] else (0.16, 0.13, 0.14)
    return {"Base Color": cor, "Roughness": 0.35, "Normal": q.bump(q.ruido(q.escala(p, (0.02, 0.1, 1)), 1.0, 6), 0.5, 3.0)}


@material("predio")
def mat_predio(q):
    uv = q.uv()
    b = q.n("TexBrick", {"Vector": uv, "Color1": (0.12, 0.14, 0.16), "Color2": (0.2, 0.22, 0.23), "Mortar": (0.70, 0.66, 0.60),
                         "Scale": 1.0, "Mortar Size": 0.9, "Mortar Smooth": 0.1, "Brick Width": 5.0, "Row Height": 3.4}, offset=0.0)
    return {"Base Color": b.outputs[0], "Roughness": 0.7}


@material("mata")
def mat_mata(q):
    p = q.pos()
    n = q.ruido(p, 0.09, 9, 0.7)
    c = q.mix(q.faixa(n, 0.38, 0.62), (0.018, 0.045, 0.010), (0.085, 0.14, 0.03))
    return {"Base Color": c, "Roughness": 1.0, "Normal": q.bump(n, 1.0, 8.0)}


@material("cor_viva")
def mat_viva(q, cor=(0.8, 0.1, 0.1)):
    return {"Base Color": tuple(cor), "Roughness": 0.55}


# ------------------------------------------------------------------ grafite original (numpy)
def _img_grafite():
    im = bpy.data.images.get("grafite_forca")
    if im:
        return im
    W, H = 2048, 768                             # 5,33 x 2 (o muro mapeia 0..1)
    X, Y = np.meshgrid(np.linspace(0, W / H, W), np.linspace(0, 1, H))
    wx = X + 0.05 * (fbm(X * 3, Y * 3, 5, 3) - 0.5)
    wy = Y + 0.05 * (fbm(X * 3, Y * 3, 9, 3) - 0.5)
    img = np.zeros((H, W, 4))

    def pinta(masc, cor, a=1.0, jan=(slice(None), slice(None))):
        m = np.clip(masc, 0, 1)[..., None] * a
        im_ = img[jan]
        im_[..., :3] = im_[..., :3] * (1 - m) + np.asarray(cor) * m
        im_[..., 3:] = np.maximum(im_[..., 3:], m)

    def janela(cx, cy, rx, ry):
        a, b, c, d = int((cx - rx) * H), int((cx + rx) * H), int((cy - ry) * H), int((cy + ry) * H)
        return slice(max(0, c), max(1, d)), slice(max(0, a), max(1, b))

    s = lambda d, k=220: 1 / (1 + np.exp(np.clip(d * k, -40, 40)))
    circ = lambda cx, cy, r: np.hypot(wx - cx, wy - cy) - r

    def cap(ax, ay, bx, by, r):
        px, py, dx, dy = wx - ax, wy - ay, bx - ax, by - ay
        t = np.clip((px * dx + py * dy) / (dx * dx + dy * dy), 0, 1)
        return np.hypot(px - dx * t, py - dy * t) - r
    # nuvem de spray ao fundo
    fundo = 0.30 + 0.10 * np.sin(wx * 4) + 0.12 * fbm(X * 4, Y * 4, 3) - np.abs(wy - 0.52)
    pinta(s(-fundo, 60), (0.02, 0.22, 0.26), 0.95)
    pinta(s(-(fundo - 0.09 + 0.05 * np.sin(wx * 9)), 60), (0.80, 0.24, 0.03), 0.9)
    # formas bolha entrelaçadas, sem letra legível
    rnd = random.Random(8)
    pal = [(0.90, 0.55, 0.02), (0.03, 0.40, 0.42), (0.75, 0.04, 0.12), (0.30, 0.07, 0.42), (0.92, 0.80, 0.55), (0.08, 0.45, 0.10)]
    for i in range(9):
        cx = 0.18 + i * 0.29
        cy = 0.50 + 0.07 * (-1) ** i
        d = cap(cx - 0.05, cy - 0.20, cx + 0.05, cy + 0.20, 0.085)
        d = np.minimum(d, cap(cx - 0.05, cy + 0.14 * (-1) ** i, cx + 0.15, cy + 0.05, 0.07))
        d = np.minimum(d, circ(cx + 0.09, cy - 0.15, 0.085))
        pinta(s(d - 0.045), (0.93, 0.88, 0.76))
        pinta(s(d - 0.028), (0.015, 0.012, 0.02))
        c = np.array(pal[i % 6])
        f = np.clip((Y - 0.2) / 0.6, 0, 1)[..., None]
        cor = c * (1 - f) + (c * 0.45 + np.array([0.45, 0.32, 0.12]) * 0.55) * f
        pinta(s(d), cor)
        pinta(s(np.abs(d + 0.030) - 0.004) * (wx < cx + 0.02), (1, 0.97, 0.9), 0.9)
    # setas, estrelas, raios e respingos
    for cx, cy, a in ((0.45, 0.86, 0.3), (1.5, 0.12, 0.1), (2.35, 0.86, -0.25)):
        ex, ey = cx + 0.30 * math.cos(a), cy + 0.30 * math.sin(a)
        d = cap(cx, cy, ex, ey, 0.018)
        for g in (2.5, -2.5):
            d = np.minimum(d, cap(ex, ey, ex + 0.10 * math.cos(a + g), ey + 0.10 * math.sin(a + g), 0.018))
        pinta(s(d - 0.012), (0.01, 0.01, 0.015))
        pinta(s(d), (0.95, 0.75, 0.05))
    for _ in range(9):
        cx, cy, r = rnd.uniform(0, 2.66), rnd.choice((0.1, 0.9)) + rnd.uniform(-0.06, 0.06), rnd.uniform(0.03, 0.06)
        an = np.arctan2(wy - cy, wx - cx)
        pinta(s(circ(cx, cy, 0) - r * (0.62 + 0.38 * np.cos(5 * an))), rnd.choice(pal))
    for _ in range(150):
        cx, cy = rnd.uniform(0, 2.66), rnd.gauss(0.5, 0.25)
        j = janela(cx, cy, .05, .05)
        pinta(s(np.hypot(wx[j] - cx, wy[j] - cy) - rnd.uniform(0.002, 0.009), 500), rnd.choice(pal), 1.0, j)
    for _ in range(26):
        cx, y0 = rnd.uniform(0.1, 2.6), rnd.uniform(0.2, 0.4)
        j = janela(cx, y0 - .12, .02, .18)
        pinta(s(np.maximum(np.abs(X[j] - cx) - 0.005, np.maximum(Y[j] - y0, y0 - rnd.uniform(0.08, 0.28) - Y[j])), 500), rnd.choice(pal), 0.9, j)
    im = bpy.data.images.new("grafite_forca", W, H, alpha=True, float_buffer=False)
    im.colorspace_settings.name = "sRGB"
    rgb = np.clip(img[..., :3], 0, 1)
    img[..., :3] = np.where(rgb < 0.0031308, rgb * 12.92, 1.055 * rgb ** (1 / 2.4) - 0.055)
    im.alpha_mode = "CHANNEL_PACKED"
    im.pixels.foreach_set(img.astype(np.float32).ravel())
    im.pack()
    return im


# ------------------------------------------------------------------ construtor de malhas
class Malha:
    def __init__(self):
        self.v, self.f, self.mi, self.uv, self.sm, self.mats = [], [], [], [], [], []

    def _mat(self, m):
        if m not in self.mats:
            self.mats.append(m)
        return self.mats.index(m)

    def face(self, pts, mat, uv=None, suave=False):
        b = len(self.v)
        self.v += [tuple(p) for p in pts]
        self.f.append(tuple(range(b, b + len(pts))))
        self.mi.append(self._mat(mat))
        self.sm.append(suave)
        if uv is None:
            n = (Vector(pts[1]) - Vector(pts[0])).cross(Vector(pts[2]) - Vector(pts[0]))
            a = [abs(x) for x in n]
            if a[2] >= max(a[0], a[1]):
                uv = [(p[0], p[1]) for p in pts]
            elif a[1] >= a[0]:
                uv = [(p[0], p[2]) for p in pts]
            else:
                uv = [(p[1], p[2]) for p in pts]
        self.uv += uv

    def grade(self, P, mat, UV=None, suave=True, manter=None, fecha=False):
        """P[i][j] = pontos (numpy ni x nj x 3)."""
        P = np.asarray(P, float)
        ni, nj = P.shape[:2]
        b = len(self.v)
        self.v += [tuple(p) for p in P.reshape(-1, 3)]
        k = self._mat(mat)
        for i in range(ni - (0 if fecha else 1)):
            i2 = (i + 1) % ni
            for j in range(nj - 1):
                if manter is not None and not manter[i][j]:
                    continue
                self.f.append((b + i * nj + j, b + i2 * nj + j, b + i2 * nj + j + 1, b + i * nj + j + 1))
                self.mi.append(k)
                self.sm.append(suave)
                for a, c in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)):
                    self.uv.append((a / max(1, ni - 1), c / (nj - 1)) if UV is None else tuple(UV[a % ni][c]))

    def caixa(self, c, t, mat, rz=0.0, rx=0.0, tampa=None):
        x, y, z = (k / 2 for k in t)
        cs = [(-x, -y, -z), (x, -y, -z), (x, y, -z), (-x, y, -z), (-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)]
        R = Matrix.Rotation(rz, 3, "Z") @ Matrix.Rotation(rx, 3, "X")
        pts = [R @ Vector(p) + Vector(c) for p in cs]
        b = len(self.v)
        self.v += [tuple(p) for p in pts]
        for k, f in enumerate(((0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7), (3, 2, 1, 0))):
            self.f.append(tuple(b + i for i in f))
            self.mi.append(self._mat(tampa if (tampa and k == 4) else mat))
            self.sm.append(False)
            ax = (0, 2) if k in (0, 2) else (1, 2) if k in (1, 3) else (0, 1)
            self.uv += [(cs[i][ax[0]] + c[0], cs[i][ax[1]] + c[2]) for i in f]

    def torno(self, perfil, mat, n=32, c=(0, 0, 0), eixo="Z", ond=None):
        """perfil = [(raio, altura)...]"""
        P = np.zeros((n, len(perfil), 3))
        for i in range(n):
            a = 2 * math.pi * i / n
            for j, (r, h) in enumerate(perfil):
                rr = r * (1 + (ond(a, j) if ond else 0))
                x, y, z = rr * math.cos(a), rr * math.sin(a), h
                P[i, j] = (x, y, z) if eixo == "Z" else (z, x, y)
        P += np.array(c)
        self.grade(P, mat, fecha=True)

    def tubo(self, pts, r, mat, n=8):
        pts = [Vector(p) for p in pts]
        m = len(pts)
        P = np.zeros((n, m, 3))
        up = Vector((0, 0, 1))
        for j in range(m):
            t = (pts[min(j + 1, m - 1)] - pts[max(j - 1, 0)]).normalized()
            a = t.cross(up if abs(t.z) < 0.9 else Vector((1, 0, 0))).normalized()
            b = t.cross(a)
            rj = r[j] if isinstance(r, (list, tuple)) else r
            for i in range(n):
                w = 2 * math.pi * i / n
                P[i, j] = pts[j] + (a * math.cos(w) + b * math.sin(w)) * rj
        self.grade(P, mat, fecha=True)

    def obj(self, nome, loc=(0, 0, 0), rz=0.0, bisel=0.0, cor=None, col=None):
        me = bpy.data.meshes.new(nome)
        me.from_pydata(self.v, [], self.f)
        for m in self.mats:
            me.materials.append(m)
        me.polygons.foreach_set("material_index", self.mi)
        me.polygons.foreach_set("use_smooth", self.sm)
        u = me.uv_layers.new(name="UV")
        u.data.foreach_set("uv", np.asarray(self.uv, np.float32).ravel())
        me.update()
        return inst(nome, me, loc, rz, 1.0, cor, bisel, col)


def inst(nome, me, loc=(0, 0, 0), rz=0.0, esc=1.0, cor=None, bisel=0.0, col=None):
    o = bpy.data.objects.new(nome, me)
    o.location = loc
    o.rotation_euler = (0, 0, rz)
    o.scale = (esc,) * 3 if not isinstance(esc, tuple) else esc
    if cor:
        o.color = cor
    if bisel:
        b = o.modifiers.new("bisel", "BEVEL")
        b.width, b.segments, b.limit_method, b.angle_limit = bisel, 2, "ANGLE", math.radians(50)
    (col or _COL).objects.link(o)
    return o


# ------------------------------------------------------------------ paredes com relevo de verdade
def parede_real(nome, larg, alt, seed, cob, mat, loc, rz=0.0, vaos=(), cel=0.02, tj=(0.24, 0.105), topo=True, forma=None):
    """Tijolos modelados um a um + casca de reboco quebrada em relevo. Face visível em y=0 (local), olhando -Y."""
    rnd = random.Random(seed)
    M = Malha()
    T, A = mat_tijolo(), mat_argamassa()
    dentro = lambda x, z, m=0.0: any(a - m < x < b + m and c - m < z < d + m for a, b, c, d in vaos)
    nx, nz = int(larg / cel) + 1, int(alt / cel) + 1
    xs, zs = np.linspace(0, larg, nx), np.linspace(0, alt, nz)
    X, Z = np.meshgrid(xs, zs, indexing="ij")
    n = fbm(X * 1.15 + 3, Z * 1.35 + 5, seed, 7)
    bordas = 0.10 * np.exp(-Z / 0.22) + 0.07 * np.exp(-(alt - Z) / 0.15) + 0.06 * np.exp(-X / 0.12)
    masc = (n - bordas) > np.quantile(n, 1 - cob)
    for a, b, c, d in vaos:
        masc |= (X > a - 0.10) & (X < b + 0.10) & (Z > c - 0.10) & (Z < d + 0.10)
    # tijolos (só onde aparecem)
    lin = int(alt / tj[1])
    for j in range(lin):
        z = (j + 0.5) * alt / lin
        x = -tj[0] * (0.5 if j % 2 else 0.0)
        while x < larg:
            a, b = max(x, 0) + 0.006, min(x + tj[0], larg) - 0.006
            x += tj[0]
            if b - a < 0.03:
                continue
            m = (a + b) / 2
            if dentro(m, z, 0.0):
                continue
            i0, i1 = int(a / cel), min(nx - 1, int(b / cel) + 1)
            k0, k1 = max(0, int((z - 0.06) / cel)), min(nz - 1, int((z + 0.06) / cel) + 1)
            if masc[i0:i1 + 1, k0:k1 + 1].all():
                continue
            M.caixa((m, 0.05 + rnd.uniform(-0.005, 0.006), z), (b - a, 0.10, alt / lin - 0.013 - rnd.random() * 0.003), T, rnd.uniform(-0.012, 0.012), rnd.uniform(-0.02, 0.02))
    # argamassa e miolo
    cx, cz = sorted({0, larg, *[v for w in vaos for v in w[:2]]}), sorted({0, alt, *[v for w in vaos for v in w[2:]]})
    for i in range(len(cx) - 1):
        for k in range(len(cz) - 1):
            if not dentro((cx[i] + cx[i + 1]) / 2, (cz[k] + cz[k + 1]) / 2):
                M.caixa(((cx[i] + cx[i + 1]) / 2, 0.071, (cz[k] + cz[k + 1]) / 2), (cx[i + 1] - cx[i], 0.12, cz[k + 1] - cz[k]), A)
    if topo:
        M.caixa((larg / 2, 0.06, alt + 0.02), (larg + 0.05, 0.20, 0.05), mat_concreto(1.0, False))
    # reboco
    Yp = np.where(masc, -0.018 - 0.010 * fbm(X * 2, Z * 2, seed + 50, 4) - 0.004 * fbm(X * 14, Z * 14, seed + 60, 3), 0.03)
    P = np.stack([X, Yp, Z], -1)
    mant = np.ones((nx, nz), bool)
    for a, b, c, d in vaos:
        mant &= ~((X >= a - cel * 0.5) & (X < b - cel * 0.5) & (Z >= c - cel * 0.5) & (Z < d - cel * 0.5))
    viz = masc.copy()
    viz[:-1] |= masc[1:]; viz[:, :-1] |= masc[:, 1:]; viz[:-1, :-1] |= masc[1:, 1:]
    UV = np.stack([X / larg, Z / alt], -1)
    M.grade(P, mat, UV, True, mant & viz)
    return M.obj(nome, loc, rz, 0.005)


def janela_real(nome, w, h, loc, rz, cor=(0.10, 0.20, 0.22), grade=True):
    M = Malha()
    q, v, g = mat_tinta(tuple(cor), 0.5), mat_vidro(), mat_metal((0.05, 0.045, 0.04), 0.5)
    for x in (0.02, w - 0.02, w / 2):
        M.caixa((x, 0.06, h / 2), (0.045, 0.06, h), q)
    for z in (0.02, h - 0.02, h * 0.62):
        M.caixa((w / 2, 0.055, z), (w, 0.05, 0.045), q)
    M.face([(0, 0.09, 0), (w, 0.09, 0), (w, 0.09, h), (0, 0.09, h)], v)
    M.caixa((w / 2, -0.03, -0.03), (w + 0.16, 0.16, 0.06), mat_concreto(1.0, False))
    if grade:
        k = max(3, int(w / 0.11))
        for i in range(k + 1):
            M.tubo([(w * i / k, -0.035, 0), (w * i / k, -0.035, h)], 0.006, g, 6)
        for z in (0.08, h / 2, h - 0.08):
            M.tubo([(0, -0.035, z), (w, -0.035, z)], 0.006, g, 6)
    return M.obj(nome, loc, rz, 0.003)


# ------------------------------------------------------------------ casas do morro
CORES = [(0.50, 0.42, 0.31), (0.06, 0.31, 0.36), (0.60, 0.33, 0.07), (0.20, 0.36, 0.20), (0.56, 0.23, 0.14), (0.62, 0.56, 0.45),
         (0.09, 0.25, 0.42), (0.52, 0.17, 0.12), (0.58, 0.44, 0.14), (0.34, 0.31, 0.27)]


def cor_casa(rnd, tijolo=0.42):
    c = rnd.choice(CORES)
    k = rnd.uniform(0.8, 1.15)
    a = rnd.uniform(0.0, 0.25) if rnd.random() < tijolo else rnd.uniform(0.62, 1.0)
    return (*[min(1, x * k) for x in c], a)


def _fachada(M, larg, z0, h, vaos, f):
    """Parede com vãos recuados. f(u, prof, z) -> ponto 3D."""
    p, c = mat_casa(), mat_concreto(1.0, False)
    us, zs = sorted({0, larg, *[a for w in vaos for a in w[:2]]}), sorted({0, h, *[a for w in vaos for a in w[2:4]]})
    for i in range(len(us) - 1):
        for k in range(len(zs) - 1):
            um, zm = (us[i] + us[i + 1]) / 2, (zs[k] + zs[k + 1]) / 2
            if any(a < um < b and d < zm < e for a, b, d, e, *_ in vaos):
                continue
            q = [(us[i], zs[k]), (us[i + 1], zs[k]), (us[i + 1], zs[k + 1]), (us[i], zs[k + 1])]
            M.face([f(u, 0, z0 + z) for u, z in q], p, [(u + z0 * 0.37, z + z0) for u, z in q])
    for a, b, d, e, tipo, cor in vaos:
        d, e = z0 + d, z0 + e
        r = 0.13
        for q in ([(a, 0, d), (b, 0, d), (b, r, d), (a, r, d)], [(a, r, e), (b, r, e), (b, 0, e), (a, 0, e)],
                  [(a, 0, d), (a, r, d), (a, r, e), (a, 0, e)], [(b, r, d), (b, 0, d), (b, 0, e), (b, r, e)]):
            M.face([f(*x) for x in q], c)
        tq = mat_tinta(cor, 0.4)
        if tipo == "porta":
            M.face([f(a, 0.09, d), f(b, 0.09, d), f(b, 0.09, e), f(a, 0.09, e)], tq)
            for t in (0.25, 0.7):
                zz = d + (e - d) * t
                M.face([f(a + .12, 0.085, zz - .2), f(b - .12, 0.085, zz - .2), f(b - .12, 0.085, zz + .2), f(a + .12, 0.085, zz + .2)], mat_tinta(tuple(x * .6 for x in cor), .4))
        else:
            M.face([f(a, r, d), f(b, r, d), f(b, r, e), f(a, r, e)], mat_vidro(tipo == "acesa"))
            if tipo == "cortina":
                M.face([f(a, r - .01, d), f((a * .6 + b * .4), r - .01, d), f((a * .6 + b * .4), r - .01, e), f(a, r - .01, e)], mat_cortina())
            e2 = 0.05
            barras = [(a, a + e2, d, e), (b - e2, b, d, e), ((a + b) / 2 - e2 / 2, (a + b) / 2 + e2 / 2, d, e), (a, b, d, d + e2), (a, b, e - e2, e)]
            for x0, x1, y0, y1 in barras:
                M.face([f(x0, 0.07, y0), f(x1, 0.07, y0), f(x1, 0.07, y1), f(x0, 0.07, y1)], tq)
            q = [(a - .08, d - .07), (b + .08, d - .07), (b + .08, d), (a - .08, d)]
            M.face([f(u, -0.07, z) for u, z in q], c)
            M.face([f(a - .08, -.07, d), f(b + .08, -.07, d), f(b + .08, 0, d), f(a - .08, 0, d)], c)


def telhado(M, x0, x1, y0, y1, z0, z1, mat, onda=0.17, amp=0.028):
    """Telha ondulada caindo de y1 (z1) para y0 (z0)."""
    nx = max(8, int((x1 - x0) / onda * 6))
    xs = np.linspace(x0, x1, nx)
    P = np.zeros((nx, 5, 3))
    for j, t in enumerate(np.linspace(0, 1, 5)):
        P[:, j, 0], P[:, j, 1] = xs, y0 + (y1 - y0) * t
        P[:, j, 2] = z0 + (z1 - z0) * t + amp * np.sin((xs - x0) / onda * 2 * math.pi) + 0.02 * math.sin(t * 9)
    UV = np.stack([P[..., 0], P[..., 1]], -1)
    M.grade(P, mat, UV)
    P2 = P.copy(); P2[..., 2] -= 0.018
    M.grade(P2[::-1], mat, UV)
    M.grade(np.stack([P2[:, 0], P[:, 0]], 1), mat)


def caixa_dagua(M, c, r=0.6, h=0.75, n=36):
    a = mat_azul()
    x, y, z = c
    M.torno([(r * .82, 0), (r * .86, h * .04), (r * .90, h * .3), (r * .925, h * .32), (r * .925, h * .36), (r * .91, h * .38), (r * .96, h * .72), (r * .99, h * .74),
             (r * .99, h * .79), (r * .97, h * .81), (r, h * .97), (r * 1.06, h * .97), (r * 1.06, h * 1.03), (r * 1.0, h * 1.07)], a, n, c)
    M.torno([(r * 1.0, h * 1.07), (r * .93, h * 1.09), (r * .5, h * 1.2), (r * .22, h * 1.25), (r * .2, h * 1.29), (0.001, h * 1.29)], a, n, c,
            ond=lambda w, j: 0)
    for i in range(12):
        w = 2 * math.pi * i / 12
        p = [(x + math.cos(w) * r * k, y + math.sin(w) * r * k, z + h * hh) for k, hh in ((.93, 1.095), (.5, 1.205), (.23, 1.255))]
        M.tubo(p, 0.016 * r / .6, a, 6)


def casa(seed, andares=None, w=None, d=None, fund=4.0):
    rnd = random.Random(seed)
    andares = andares or rnd.choice((1, 2, 2, 3))
    w, d = w or rnd.uniform(3.2, 5.0), d or rnd.uniform(3.0, 4.2)
    M = Malha()
    c, p = mat_concreto(1.0, False), mat_casa()
    M.caixa((0, 0, -fund / 2), (w, d, fund), p)
    H, z = 2.55, 0.0
    esq = [(0.06, 0.13, 0.16), (0.34, 0.30, 0.24), (0.20, 0.08, 0.04), (0.45, 0.42, 0.36), (0.05, 0.16, 0.09)]
    x_off = 0.0
    for a in range(andares):
        ww, dd = (w, d) if a == 0 else (w * rnd.uniform(.86, 1.05), d * rnd.uniform(.88, 1.0))
        x_off = 0 if a == 0 else rnd.uniform(-.15, .15)
        cor = rnd.choice(esq)

        def vaos(L, porta):
            r, u = [], 0.45
            while u + 0.75 < L - 0.3:
                if porta and rnd.random() < 0.45:
                    r.append((u, u + .8, 0.02, 2.05, "porta", rnd.choice(esq))); porta = False; u += 1.3
                elif rnd.random() < 0.78:
                    l = min(rnd.uniform(.8, 1.35), L - .35 - u)
                    r.append((u, u + l, 1.0, 2.0, rnd.choice(("vidro", "cortina", "acesa", "vidro")), cor)); u += l + rnd.uniform(.4, .8)
                else:
                    u += rnd.uniform(.5, 1)
            return r
        x0, x1, y0, y1 = x_off - ww / 2, x_off + ww / 2, -dd / 2, dd / 2
        zz = z
        _fachada(M, ww, zz, H, vaos(ww, True), lambda u, r, k: (x0 + u, y0 + r, k))
        _fachada(M, dd, zz, H, vaos(dd, False), lambda u, r, k: (x0 + r, y1 - u, k))
        _fachada(M, dd, zz, H, vaos(dd, False), lambda u, r, k: (x1 - r, y0 + u, k))
        M.face([(x1, y1, zz), (x0, y1, zz), (x0, y1, zz + H), (x1, y1, zz + H)], p)
        av = rnd.uniform(.06, .22)
        M.caixa((x_off, -av / 2, z + H + .07), (ww + .16, dd + .1 + av, .15), c)
        for x in (x0 + .09, x1 - .09):
            M.caixa((x, y0 + .06, z + H / 2), (.2, .16, H), c)
        if rnd.random() < .5:
            t = rnd.uniform(x0 + .3, x1 - .3)
            M.tubo([(t, y0 - .05, z), (t, y0 - .05, z + H)], .035, mat_cortina(), 6)
        z += H + .145
    x0, x1, y0, y1 = x_off - ww / 2, x_off + ww / 2, -dd / 2, dd / 2
    tipo = rnd.random()
    if tipo < .5:                                   # telhado ondulado
        telhado(M, x0 - .3, x1 + .3, y0 - .45, y1 + .1, z + .12, z + .75, mat_telha("barro" if rnd.random() < .5 else "zinco"))
        M.face([(x0, y1, z), (x0, y0, z), (x0, y0, z + .15), (x0, y1, z + .68)], p)
        M.face([(x1, y0, z), (x1, y1, z), (x1, y1, z + .68), (x1, y0, z + .15)], p)
        M.face([(x0, y0, z), (x1, y0, z), (x1, y0, z + .15), (x0, y0, z + .15)], p)
    else:                                           # laje com mureta, vergalhão e caixa d'água
        h = rnd.choice((.25, .7, .9))
        for cc, t in (((x_off, y0 + .07, z + h / 2), (ww, .14, h)), ((x0 + .07, 0, z + h / 2), (.14, dd, h)), ((x1 - .07, 0, z + h / 2), (.14, dd, h)), ((x_off, y1 - .07, z + h / 2), (ww, .14, h))):
            M.caixa(cc, t, p)
        for x in (x0 + .1, x1 - .1):
            for y in (y0 + .1, y1 - .1):
                hh = h + rnd.uniform(.1, .7)
                M.caixa((x, y, z + hh / 2), (.2, .2, hh), c)
                for k in range(4):
                    a, b = x + (.05 if k & 1 else -.05), y + (.05 if k & 2 else -.05)
                    M.tubo([(a, b, z + hh), (a + rnd.uniform(-.06, .06), b, z + hh + rnd.uniform(.35, .7))], .010, mat_metal((.05, .045, .04), .7), 4)
        if rnd.random() < .8:
            M.caixa((x_off + ww * .22, dd * .15, z + .35), (1.1, 1.1, .7), c)
            caixa_dagua(M, (x_off + ww * .22, dd * .15, z + .7), rnd.uniform(.5, .65), .75, 20)
    if rnd.random() < .5:                           # antena
        ax, ay = x_off - ww * .25, y0 + .3
        M.tubo([(ax, ay, z), (ax, ay, z + 1.1)], .02, mat_metal((.3, .3, .3), .3), 5)
        P = np.zeros((14, 4, 3))
        for i in range(14):
            for j, r in enumerate((.01, .14, .27, .38)):
                t = 2 * math.pi * i / 14
                P[i, j] = (ax + r * math.cos(t), ay - .1 - r * r * .9, z + 1.15 + r * math.sin(t) + r * r * .5)
        M.grade(P, mat_cortina(), fecha=True)
    me_o = M.obj(f"casa_{seed}")
    me = me_o.data
    bpy.data.objects.remove(me_o)
    me["w"], me["d"], me["h"] = w, d, z
    return me


# ------------------------------------------------------------------ vegetação
def _folha_plana(M, base, dir_, comp, larg, mat, queda=0.3, rasgos=0, rnd=random, n=7, dobra=0.25):
    dir_ = Vector(dir_).normalized()
    lado = dir_.cross(Vector((0, 0, 1)))
    lado = (lado if lado.length > .05 else Vector((1, 0, 0))).normalized()
    P = np.zeros((5, n + 1, 3))
    pt = Vector(base)
    d = dir_.copy()
    for j in range(n + 1):
        t = j / n
        lw = larg * (math.sin(math.pi * min(1, (t * .93 + .05)) ** .75) ** .8)
        if rasgos and j % 3 == 1:
            lw *= rnd.uniform(.5, .85)
        cima = lado.cross(d).normalized()
        for i, s in enumerate((-1, -.5, 0, .5, 1)):
            P[i, j] = pt + lado * (s * lw / 2) + cima * (abs(s) * lw * dobra)
        pt = pt + d * (comp / n)
        d = (d + Vector((0, 0, -queda / n * (1 + t)))).normalized()
    M.grade(P, mat)


def arvore(seed, r=1.6, folhas=2600, tam=0.17, cor=(0.075, 0.17, 0.022)):
    rnd = random.Random(seed)
    M = Malha()
    mt, md = mat_folha(cor, .4), mat_madeira((.16, .11, .07))
    M.tubo([(0, 0, -1), (.08, 0, r * .6), (-.05, .05, r * 1.4)], [.16, .12, .05], md, 7)
    nuc = [(Vector((rnd.gauss(0, r * .42), rnd.gauss(0, r * .42), r * 1.3 + rnd.gauss(0, r * .33))), rnd.uniform(.35, .62) * r) for _ in range(12)]
    for i in range(folhas):
        c, rr = nuc[i % 12]
        v = Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(.25, 1))).normalized()
        p = c + v * rr * rnd.uniform(.75, 1.05)
        t = v.cross(Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1)))).normalized()
        n = (v + Vector((rnd.gauss(0, .5), rnd.gauss(0, .5), rnd.gauss(.3, .5)))).normalized()
        b = n.cross(t).normalized()
        s = tam * rnd.uniform(.7, 1.3)
        M.face([p, p + t * s * .5 + b * s * .32, p + t * s, p + t * s * .5 - b * s * .32], mt, [(.5, 0), (1, .5), (.5, 1), (0, .5)])
    o = M.obj(f"arvore_{seed}")
    me = o.data
    bpy.data.objects.remove(o)
    return me


def palmeira(seed, h=4.5):
    rnd = random.Random(seed)
    M = Malha()
    mt = mat_folha((.085, .19, .025), .45)
    curva = [(.5 * (k / 8) ** 2, 0, h * k / 8) for k in range(9)]
    M.tubo([(0, 0, -2)] + curva, [.17] + [.15 - .006 * k + .012 * (k % 2) for k in range(9)], mat_madeira((.27, .21, .15)), 9)
    top = Vector(curva[-1])
    for i in range(16):
        a = 2 * math.pi * i / 16 + rnd.uniform(-.15, .15)
        d = Vector((math.cos(a), math.sin(a), rnd.uniform(.25, 1.1))).normalized()
        p, pts = top.copy(), [top.copy()]
        for k in range(14):
            p = p + d * .155
            pts.append(p.copy())
            d = (d + Vector((0, 0, -.13))).normalized()
        M.tubo(pts, .014, mt, 4)
        for k in range(2, 15):
            t = (pts[k] - pts[k - 1]).normalized()
            lado = t.cross(Vector((0, 0, 1))).normalized()
            for s in (-1, 1):
                L = .55 * math.sin(math.pi * (k / 15) ** .7) + .1
                for e in (0, .5):
                    b = pts[k] - t * .155 * e
                    q = b + (lado * s * .8 + t * .5 + Vector((0, 0, -.45))).normalized() * L
                    M.face([b - t * .022, b + t * .022, q], mt, [(.3, 0), (.7, 0), (.5, 1)])
    o = M.obj(f"palmeira_{seed}")
    me = o.data
    bpy.data.objects.remove(o)
    return me


def bananeira(nome, loc, seed=1, h=1.5, folhas=9, comp=1.5):
    rnd = random.Random(seed)
    M = Malha()
    mt = mat_folha((.12, .26, .03), .55)
    M.tubo([(0, 0, -.1), (.02, 0, h * .5), (0, .02, h)], [.09, .075, .045], mat_folha((.16, .20, .06), .7), 10)
    for i in range(folhas):
        a = i * 2.4 + rnd.uniform(-.3, .3)
        el = rnd.uniform(.5, 1.9)
        d = Vector((math.cos(a), math.sin(a), el)).normalized()
        b = Vector((0, 0, h * rnd.uniform(.85, 1)))
        M.tubo([b, b + d * .25], .02, mt, 6)
        _folha_plana(M, b + d * .22, d, comp * rnd.uniform(.75, 1.1), rnd.uniform(.32, .44), mt, 1.15, 1, rnd, 22, .16)
    return M.obj(nome, loc)


def vaso(nome, loc, seed=0, r=.15, h=.24, tipo="folhagem", alt=.45, balde=None):
    rnd = random.Random(seed)
    M = Malha()
    mt = mat_tinta(balde, .3) if balde else mat_tinta((.42, .15, .065), .25)
    M.torno([(r * .68, 0), (r * .72, .005), (r * .95, h * .8), (r * 1.1, h * .81), (r * 1.12, h), (r * .98, h), (r * .92, h * .86), (.001, h * .86)], mt, 28)
    fo = mat_folha(rnd.choice([(.07, .19, .025), (.10, .22, .03), (.05, .15, .035)]), .5)
    for i in range(34 if tipo == "folhagem" else 16):
        a = rnd.uniform(0, 6.28)
        if tipo == "folhagem":
            d = Vector((math.cos(a) * .55, math.sin(a) * .55, rnd.uniform(.5, 1.6))).normalized()
            p0 = Vector((math.cos(a) * r * .3, math.sin(a) * r * .3, h * .85))
            p1 = p0 + d * alt * rnd.uniform(.35, 1)
            M.tubo([p0, p1], .004, fo, 4)
            for _ in range(2):
                b = a + rnd.uniform(-1.2, 1.2)
                _folha_plana(M, p1, (math.cos(b), math.sin(b), rnd.uniform(-.1, .6)), rnd.uniform(.10, .17), rnd.uniform(.06, .1), fo, .8, 0, rnd, 6, .2)
        else:                                      # espada-de-são-jorge
            d = Vector((math.cos(a) * .22, math.sin(a) * .22, 1)).normalized()
            _folha_plana(M, (math.cos(a) * r * .4, math.sin(a) * r * .4, h * .8), d, alt * rnd.uniform(.7, 1.2), .055, fo, .1, 0, rnd, 8, .3)
    return M.obj(nome, loc)


def capim(nome, pontos, seed=3, alt=.16):
    rnd = random.Random(seed)
    M = Malha()
    fo = mat_folha((.10, .19, .03), .5)
    for x, y, z in pontos:
        for _ in range(rnd.randint(9, 18)):
            a = rnd.uniform(0, 6.28)
            _folha_plana(M, (x + rnd.gauss(0, .035), y + rnd.gauss(0, .035), z), (math.cos(a) * .5, math.sin(a) * .5, 1), alt * rnd.uniform(.5, 1.2), .012, fo, 1.0, 0, rnd, 4, .1)
    return M.obj(nome)


# ------------------------------------------------------------------ postes, fios, roupas
def catenaria(a, b, folga, n=22):
    a, b = Vector(a), Vector(b)
    return [a.lerp(b, i / n) + Vector((0, 0, -folga * 4 * (i / n) * (1 - i / n))) for i in range(n + 1)]


def fios(nome, lista, r=.009):
    M = Malha()
    for a, b, f in lista:
        M.tubo(catenaria(a, b, f), r, mat_preto(), 5)
    return M.obj(nome)


def poste(nome, loc, h, rz=0.0, trafo=True, base=0.0):
    M = Malha()
    c, f, m = mat_concreto(1.0, False), mat_preto(), mat_metal((.22, .21, .2), .45)
    M.caixa((0, 0, (h + base) / 2), (.20, .16, h - base), c)
    for z, L in ((h - .22, 1.5), (h - .85, 1.1)):
        M.caixa((0, -.12, z), (L, .09, .10), mat_madeira((.23, .17, .11)))
        for x in np.linspace(-L / 2 + .08, L / 2 - .08, 4):
            M.torno([(.012, 0), (.03, .03), (.022, .05), (.034, .08), (.022, .1), (.03, .13), (.001, .15)], mat_tinta((.25, .12, .07), .1), 10, (x, -.12, z + .05))
    if trafo:
        M.torno([(.001, 0), (.15, 0), (.16, .02), (.16, .44), (.17, .45), (.13, .5), (.001, .5)], m, 18, (.24, -.16, h - 1.75))
    for z in (h - 1.95, h - 2.2, h - 1.1):
        M.caixa((0, 0, z), (.24, .2, .035), m)
    for k in range(3):                              # rolos de cabo
        M.tubo([(-.16 + .015 * k + .12 * math.cos(t), -.14, h - 1.55 - .2 * k + .16 * math.sin(t)) for t in np.linspace(0, 6.3, 20)], .009, f, 5)
    return M.obj(nome, loc, rz, .008)


def roupa(M, x0, z, larg, alt, mat, rnd, tipo="toalha", y=0.0):
    ni, nj = 22, 18
    f1, f2, a1 = rnd.uniform(9, 15), rnd.uniform(0, 6), rnd.uniform(.012, .028)
    P, man = np.zeros((ni, nj, 3)), np.ones((ni, nj), bool)
    for i in range(ni):
        for j in range(nj):
            u, v = i / (ni - 1) * 2 - 1, j / (nj - 1)
            hw = larg / 2
            if tipo == "camiseta":
                hw *= 1.0 if v < .32 else .66
            if tipo == "camiseta" and v < .32:
                queda = .10 * abs(u) ** 2 * alt
            else:
                queda = .02 * math.sin(u * 3.1 + f2)
            if tipo == "bermuda" and v > .42 and abs(u) < .10 * (v + .3):
                man[i, j] = False
            P[i, j] = (x0 + u * hw * (1 + .05 * v), y + a1 * (0.3 + v) * math.sin(u * hw * f1 * 2.4 + f2) + .05 * v * math.sin(f2), z - v * alt - queda)
    UV = np.stack([P[..., 0], P[..., 2]], -1)
    M.grade(P, mat, UV, True, man)


def varal(nome, a, b, folga, seed, pecas, escala=1.0):
    rnd = random.Random(seed)
    cam = catenaria(a, b, folga, 40)
    M = Malha()
    M.tubo(cam, .004, mat_cortina(), 5)
    cs = [(.62, .06, .12), (.75, .52, .06), (.12, .30, .52), (.72, .66, .55), (.10, .36, .30), (.55, .20, .38), (.14, .15, .20)]
    ang = math.atan2(b[1] - a[1], b[0] - a[0])
    n = len(pecas)
    R = Malha()
    L = math.hypot(b[0] - a[0], b[1] - a[1])
    for k, tp in enumerate(pecas):
        t = (k + .5) / n
        p = cam[int(t * 40)]
        larg, alt = {"camiseta": (.50, .55), "toalha": (.40, .62), "bermuda": (.34, .42)}[tp]
        s = escala * rnd.uniform(.9, 1.08)
        roupa(R, t * L, p.z - a[2] + .005, larg * s, alt * s, mat_tecido(cs[(k + seed) % 7], (.8, .75, .65) if (k + seed) % 3 == 0 else None), rnd, tp)
        for s2 in (-.3, .3):
            q = t * L + s2 * larg * s
            M.caixa((a[0] + q * math.cos(ang), a[1] + q * math.sin(ang), p.z + .01), (.012, .02, .06), mat_madeira((.5, .34, .18)), ang)
    M.obj(nome + "_corda")
    return R.obj(nome, a, ang)


# ------------------------------------------------------------------ halter de latas com cimento
def _malha_halter(nome, comp=1.12, r=.165, l=.23, cores=((.55, .07, .04), (.75, .45, .04))):
    M = Malha()
    aço, cim = mat_metal((.33, .31, .29), .35), mat_concreto(1.15, False)
    M.tubo([(-comp / 2 - .05, 0, 0), (comp / 2 + .05, 0, 0)], .019, aço, 16)
    for z in (-.21, .21):                           # fita na pegada
        M.tubo([(z - .075, 0, 0), (z + .075, 0, 0)], .0235, mat_preto(), 16)
    for s, cor in zip((-1, 1), cores):
        c = (s * (comp / 2 - l / 2), 0, 0)
        tinta = mat_tinta(cor, .35)
        p = [(r * .985, -l / 2), (r * 1.03, -l / 2), (r * 1.03, -l / 2 + .012), (r, -l / 2 + .016)]
        for k in range(1, 4):
            h = -l / 2 + l * k / 4
            p += [(r, h - .010), (r * 1.022, h), (r, h + .010)]
        p += [(r, l / 2 - .016), (r * 1.03, l / 2 - .012), (r * 1.03, l / 2), (r * .985, l / 2)]
        M.torno(p[:4], aço, 40, c, "X")
        M.torno(p[3:7], tinta, 40, c, "X")
        M.torno(p[6:10], mat_tinta((.70, .62, .48), .4), 40, c, "X")
        M.torno(p[9:-3], tinta, 40, c, "X")
        M.torno(p[-4:], aço, 40, c, "X")
        for q in (-1, 1):                           # cimento irregular nas duas bocas
            n = 40
            P = np.zeros((n, 6, 3))
            for i in range(n):
                t = 2 * math.pi * i / n
                for j, rr in enumerate((r * .99, r * .93, r * .7, r * .45, r * .2, .002)):
                    alt = (0, .010, .017, .020, .024, .026)[j] + (.007 * math.sin(3 * t + j) + .005 * math.sin(7 * t + 2 * j)) * (0 < j < 5)
                    P[i, j] = (c[0] + q * (l / 2 - .006 + alt), rr * math.cos(t), rr * math.sin(t))
            M.grade(P if q > 0 else P[::-1], cim, fecha=True)
    # número pintado na faixa: "100"
    o = M.obj(nome)
    return o


def halteres(pos, rz=0.0, pos_falso=None, rz_falso=0.0, falso_visivel=False):
    """Origem no centro da barra (eixo X local). Raio das latas 0,17 m."""
    a = _malha_halter("halter")
    a.location, a.rotation_euler = pos, (0, 0, rz)
    b = inst("halter_falso", a.data.copy(), pos_falso or pos, rz_falso if pos_falso else rz)
    b.hide_render = b.hide_viewport = not falso_visivel
    a["peso_kg"], b["peso_kg"] = 100, 2
    return a, b


# ------------------------------------------------------------------ relevo, morro e fundo
def terreno(nome, f, x0, x1, y0, y1, nx, ny, mat):
    M = Malha()
    P = np.zeros((nx, ny, 3))
    for i, x in enumerate(np.linspace(x0, x1, nx)):
        for j, y in enumerate(np.linspace(y0, y1, ny)):
            P[i, j] = (x, y, f(x, y))
    M.grade(P, mat)
    return M.obj(nome)


def escadaria(nome, x, y0, z0, n, larg, esp=.33, alt=.16, patamar=10, comp_pat=1.4, muro=True, seed=0):
    """Sobe para +Y. Devolve lista (y, z) do caminho."""
    rnd = random.Random(seed)
    M = Malha()
    c, p = mat_concreto(1.1, False), mat_reboco((.50, .43, .32))
    y, z, cam = y0, z0, [(y0, z0)]
    for i in range(n):
        d = comp_pat if (i + 1) % patamar == 0 else esp
        z += alt
        M.caixa((x + rnd.uniform(-.01, .01), y + d / 2 + .02, z - .5), (larg, d + .05, 1.0), c, rnd.uniform(-.006, .006))
        if muro:
            for s in (-1, 1):
                M.caixa((x + s * (larg / 2 + .08), y + d / 2, z - .2), (.16, d + .002, 1.0), p)
        y += d
        cam.append((y, z))
    if muro:                                        # corrimão de ferro
        m = mat_metal((.06, .10, .14), .5)
        s = x + larg / 2 + .08
        M.tubo([(s, a, b + .85) for a, b in cam], .022, m, 6)
        for a, b in cam[::4]:
            M.tubo([(s, a, b), (s, a, b + .85)], .016, m, 6)
    M.obj(nome, bisel=.012)
    return cam


def fundo_mar(ceu_y=9000):
    M = Malha()
    M.face([(-6000, 700, -55), (6000, 700, -55), (6000, ceu_y, -55), (-6000, ceu_y, -55)], mat_mar())
    M.obj("mar")
    rnd = random.Random(4)

    def morro(nome, cx, cy, rx, ry, h, seed, base=-58):
        n = 60
        X, Y = np.meshgrid(np.linspace(-1.2, 1.2, n), np.linspace(-1.2, 1.2, n), indexing="ij")
        R = np.sqrt(X ** 2 + Y ** 2)
        Z = h * np.exp(-(R * 1.55) ** 2.4) * (.78 + .44 * fbm(X * 3 + 5, Y * 3 + 5, seed, 6)) + base
        Mm = Malha()
        Mm.grade(np.stack([X * rx + cx, Y * ry + cy, Z], -1), mat_mata())
        Mm.obj(nome)
    morro("morro_a", -345, 1350, 230, 230, 120, 2)
    morro("morro_b", -60, 2600, 260, 260, 125, 3)
    morro("morro_c", -560, 2500, 150, 240, 290, 7)
    morro("morro_d", 380, 2000, 420, 240, 280, 5)
    morro("morro_e", -112, 520, 90, 110, 56, 9)
    M = Malha()                                     # cidade no vale
    for _ in range(330):
        y = rnd.uniform(420, 1150)
        x = rnd.uniform(-.21, .10) * y
        h = rnd.choice((14, 20, 28, 36, 48)) * rnd.uniform(.8, 1.15)
        M.caixa((x, y, -58 + h / 2), (rnd.uniform(9, 17), rnd.uniform(9, 15), h), mat_predio(), rnd.uniform(-.5, .5))
    M.obj("cidade")
    M = Malha()
    M.face([(-900, 250, -57), (900, 250, -57), (900, 1250, -57), (-900, 1250, -57)], mat_mata())
    M.obj("planicie")


def povoar(f, seed, faixa_y, passo, livre=None, tijolo=.45, esc=1.0, margem=1.35, folga=0.0, arv=.5, meia=.171, lim_esq=None):
    """Espalha casas e árvores no campo de visão. f(x,y) = altura do terreno."""
    rnd = random.Random(seed)
    if "casas" not in _M:
        _M["casas"] = [casa(100 + i) for i in range(16)]
        _M["arvs"] = [arvore(i, 1.6, 2000, .19, c) for i, c in enumerate([(.075, .17, .022), (.05, .125, .025), (.12, .20, .03), (.06, .15, .02)])]
        _M["palms"] = [palmeira(i, 3.2 + i) for i in range(3)]
    y, n = faixa_y[0], 0
    while y < faixa_y[1]:
        hw = (y + DIST) * meia * margem + 3
        x = -hw + rnd.uniform(0, 2)
        while x < hw:
            me = rnd.choice(_M["casas"])
            w = me["w"] * esc
            cx, cy = x + w / 2, y + rnd.uniform(-.9, .9)
            x += w + (rnd.uniform(.1, .7) if rnd.random() < .7 else rnd.uniform(1.5, 3.4))
            if (livre and livre(cx, cy, w / 2 + .2)) or (lim_esq and rnd.random() < lim_esq(cx, cy)):
                if rnd.random() < .75:
                    inst("arv", rnd.choice(_M["arvs"]), (cx, cy, f(cx, cy) - .3), rnd.uniform(0, 6), rnd.uniform(.9, 1.7) * esc) if not (livre and livre(cx, cy, 1.5)) else None
                continue
            inst("casa", me, (cx, cy, f(cx, cy) + folga + rnd.uniform(-.3, .6)), rnd.gauss(0, .13), esc * rnd.uniform(.88, 1.04), cor_casa(rnd, tijolo))
            n += 1
            if rnd.random() < arv:
                p = rnd.choice(_M["arvs"] + _M["palms"])
                ax, ay = x + rnd.uniform(-.6, .4), cy - me["d"] * esc / 2 - rnd.uniform(.3, 1.2)
                if not (livre and livre(ax, ay, 1.2)):
                    inst("arv", p, (ax, ay, f(ax, ay) - .5), rnd.uniform(0, 6), rnd.uniform(.55, 1.0) * esc)
        y += passo * rnd.uniform(.9, 1.1)
    return n


def pipas(lista):
    for i, (x, y, z, s, cor) in enumerate(lista):
        M = Malha()
        M.face([(0, 0, -s), (s * .75, 0, .1 * s), (0, 0, s), (-s * .75, 0, .1 * s)], mat_tecido(cor))
        M.tubo([(0, 0, -s), (.3 * s, 0, -1.6 * s), (-.1 * s, 0, -2.4 * s), (.3 * s, 0, -3.3 * s)], .03 * s, mat_tecido(cor), 4)
        o = M.obj(f"pipa_{i}", (x, y, z))
        o.rotation_euler = (0.2, .5 - .4 * i, .3)


# ------------------------------------------------------------------ mundo, luz e câmera
def _mundo(nome_luz, cena):
    sc = bpy.context.scene
    w = bpy.data.worlds.new("Ceu_" + nome_luz)
    if not w.node_tree:
        w.use_nodes = True
    w.node_tree.nodes.clear()
    q = G(w.node_tree)
    d = q.n("TexCoord").outputs["Generated"]
    s = q.n("SeparateXYZ", {0: d})
    z = q.m("MAXIMUM", s.outputs[2], 0.0)
    c = q.rampa(z, _L["ceu"])
    quente = (1.0, .84, .60) if nome_luz == "dia" else (1.0, .50, .16)
    f = q.m("MULTIPLY", q.faixa(s.outputs[0], .05, -.35), q.faixa(z, .22, 0.0, 0, .55))
    c = q.mix(f, c, quente)
    pl = q.n("CombineXYZ", {0: q.m("DIVIDE", s.outputs[0], q.m("ADD", z, .10)), 1: q.m("DIVIDE", s.outputs[1], q.m("ADD", z, .10)), 2: 0.0})
    nv = q.ruido(q.escala(pl, (1.0, .35, 1)), 1.3, 9, .6, .5)
    nv = q.m("MULTIPLY", q.faixa(nv, .50, .74, 0, .8), q.faixa(z, .0, .06))
    c = q.mix(nv, c, (1.0, .95, .87) if nome_luz == "dia" else (1.0, .56, .36))
    cam = q.n("LightPath").outputs["Is Camera Ray"]
    b = q.n("Background", {"Color": c, "Strength": q.m("ADD", _L["ceu_luz"], q.m("MULTIPLY", cam, 1.0 - _L["ceu_luz"]))})
    q.n("OutputWorld", {"Surface": b})
    sc.world = w
    v = Vector(SOL_RUA[nome_luz] if cena == "rua" else _L["sol"]).normalized()
    sol = bpy.data.lights.new("Sol", "SUN")
    sol.energy, sol.color, sol.angle = _L["forca"], _L["cor"], math.radians(_L["ang"])
    o = bpy.data.objects.new("Sol", sol)
    o.rotation_euler = v.to_track_quat("Z", "Y").to_euler()
    _COL.objects.link(o)
    a = bpy.data.lights.new("Rebatedor", "AREA")    # preenchimento suave no rosto
    a.shape, a.size, a.energy, a.color = "DISK", 2.4, _L["fill"], _L["fill_cor"]
    r = bpy.data.objects.new("Rebatedor", a)
    r.location = (1.5, -4.2, 2.6)
    r.rotation_euler = (Vector(r.location) - Vector((0, 0, 1.2))).to_track_quat("Z", "Y").to_euler()
    r.visible_camera = r.visible_glossy = False
    _COL.objects.link(r)
    return o, r


def _camera(nome):
    ALT_CAM, HORIZONTE = CAM[nome]
    sc = bpy.context.scene
    c = bpy.data.cameras.new("Camera")
    c.sensor_fit, c.sensor_height = "VERTICAL", 36
    c.lens = 36 * DIST / ALT_QUADRO
    c.shift_y = HORIZONTE - .5                      # mantém as verticais retas
    c.clip_start, c.clip_end = .05, 12000
    c.dof.use_dof, c.dof.focus_distance, c.dof.aperture_fstop = True, DIST, 5.6
    o = bpy.data.objects.new("Camera", c)
    o.location, o.rotation_euler = (0, -DIST, ALT_CAM), (math.pi / 2, 0, 0)
    _COL.objects.link(o)
    sc.camera = o
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, 100
    sc.render.fps = 24
    sc.view_settings.look = "None"
    sc.view_settings.view_transform = "Khronos PBR Neutral"   # cor viva de animação; AgX lavava as frutas
    sc.view_settings.exposure = _L["exp"]
    return o


# ------------------------------------------------------------------ cenário: laje
def _laje(objs):
    conc = mat_concreto(1.0, False)
    M = Malha()
    M.caixa((0, -1.6, -.15), (9, 10.2, .30), mat_concreto(1.12, True))
    M.obj("piso_laje", bisel=.01)
    # mureta: trecho alto à direita, baixo à esquerda
    parede_real("mureta_dir", 3.6, .92, 11, .34, mat_reboco((.55, .47, .35)), (-.62, 3.2, 0), 0, cel=.014)
    parede_real("mureta_esq", 3.0, .55, 23, .55, mat_reboco((.55, .47, .35)), (-3.9, 3.2, 0), 0, cel=.016)
    parede_real("mureta_lado", 5.5, .92, 31, .45, mat_reboco((.55, .47, .35)), (1.95, 3.2, 0), -math.pi / 2, cel=.02)
    M = Malha()
    M.caixa((0, 0, .86), (.25, .25, 1.72), conc)
    rnd = random.Random(2)
    for k in range(4):
        a, b = (.08 if k & 1 else -.08), (.08 if k & 2 else -.08)
        M.tubo([(a, b, 1.7), (a + rnd.uniform(-.02, .02), b, 2.0), (a + rnd.uniform(-.09, .09), b, 2.35 + rnd.uniform(-.1, .15))], .009, mat_metal((.06, .05, .045), .9), 6)
    M.obj("pilar", (-.76, 3.2, 0), 0, .014)
    # caixa d'água sobre base de tijolo
    M = Malha()
    caixa_dagua(M, (0, 0, 0), .53, .78, 56)
    objs["caixa_dagua"] = M.obj("caixa_dagua", (-1.16, 2.05, .10))
    M = Malha()
    for i in range(7):
        for j in range(5):
            M.caixa((-1.62 + i * .16, 1.66 + j * .2, .05), (.15, .19, .098), mat_tijolo(), rnd.uniform(-.04, .04))
    M.obj("base_tijolos", bisel=.006)
    # banco de supino improvisado
    M = Malha()
    md, fe = mat_madeira((.36, .20, .095)), mat_metal((.07, .075, .08), .55)
    M.caixa((0, 0, .44), (1.15, .30, .045), md)
    M.caixa((.05, 0, .475), (.95, .27, .035), mat_tecido((.05, .055, .07)))
    for x in (-.45, .45):
        M.caixa((x, 0, .21), (.05, .26, .42), md)
        M.caixa((x, 0, .02), (.07, .42, .04), md)
    for y in (-.36, .36):
        M.tubo([(-.52, y, 0), (-.52, y, .98)], .02, fe, 10)
        M.tubo([(-.52 + .05, y, 1.05), (-.52 + .01, y, .98), (-.52 - .05, y, 1.05)], .013, fe, 8)
        M.tubo([(-.75, y, .012), (-.2, y, .012)], .02, fe, 8)
    M.tubo([(-.52, -.36, .3), (-.52, .36, .3)], .016, fe, 8)
    objs["banco"] = M.obj("banco", (1.02, 2.15, 0), math.radians(62), .006)
    b = _malha_halter("halter_pequeno", .92, .095, .13, ((.04, .22, .36), (.04, .22, .36)))
    b.location = (1.02 - .52 * math.cos(math.radians(62)), 2.15 - .52 * math.sin(math.radians(62)), 1.035)
    b.rotation_euler = (0, 0, math.radians(152))
    objs["halter_pequeno"] = b
    for i, (x, y, r) in enumerate(((.62, 2.72, .3), (.86, 2.9, 1.2))):
        h = _malha_halter(f"peso_mao_{i}", .34, .062, .09, ((.6, .4, .05), (.6, .4, .05)))
        h.location, h.rotation_euler = (x, y, .066), (0, 0, r)
    # caixote, balde de cimento, colher, garrafa
    M = Malha()
    for z in (.05, .16, .27):
        for y in (-.17, .17):
            M.caixa((0, y, z), (.46, .018, .085), md)
        for x in (-.22, .22):
            M.caixa((x, 0, z), (.018, .34, .085), md)
    for x in (-.2, .2):
        for y in (-.15, .15):
            M.caixa((x, y, .16), (.035, .035, .32), md)
    for x in (-.15, 0, .15):
        M.caixa((x, 0, .318), (.13, .36, .016), md)
    M.obj("caixote", (.18, 2.86, 0), .25, .003)
    vaso("vaso_1", (.12, 2.84, .326), 5, .11, .17, "folhagem", .30)
    vaso("vaso_2", (-.42, 2.88, 0), 8, .15, .24, "folhagem", .46)
    vaso("vaso_3", (1.22, 3.02, .97), 9, .10, .17, "espada", .34, (.62, .56, .44))
    vaso("vaso_4", (.55, 3.27, .97), 12, .085, .14, "folhagem", .24, (.05, .25, .33))
    vaso("vaso_5", (-1.52, 1.0, 0), 14, .17, .27, "espada", .62)
    bananeira("bananeira", (-1.75, 4.3, -1.7), 3, 2.0, 11, 1.7)
    # mangueira/cabos no chão
    M = Malha()
    pts = []
    for t in np.linspace(0, 1, 170):
        a = t * 6.28 * 4.3
        r = .20 + .05 * math.sin(a * .7) + .03 * math.sin(a * 2.1)
        pts.append((.10 * t + r * 1.25 * math.cos(a), r * math.sin(a), .012 + .012 * t))
    pts += [(.10 + .25 + .9 * t, -.08 + .5 * t * t + .1 * math.sin(6 * t), .012) for t in np.linspace(.05, 1, 25)]
    M.tubo(pts, .010, mat_tinta((.05, .20, .10), .05), 7)
    M.obj("mangueira", (-.35, 2.25, 0))
    # varal além da mureta
    M = Malha()
    M.tubo([(1.78, 4.3, -2), (1.78, 4.3, 1.62)], .03, mat_metal((.2, .2, .2), .8), 10)
    M.obj("mastro_varal")
    objs["varal"] = varal("varal", (-.76, 3.33, 1.55), (1.78, 4.3, 1.52), .13, 3, ["camiseta", "toalha", "bermuda", "camiseta", "toalha"], .92)
    # casa vizinha à esquerda, com telhado e caixa d'água
    M = Malha()
    M.caixa((-2.95, 6.9, -2.62), (3.6, 3.0, 6.0), conc)
    telhado(M, -4.9, -.93, 5.0, 8.6, .42, .98, mat_telha("zinco"), .13, .026)
    M.caixa((-1.75, 7.6, .95), (1.1, 1.1, .5), conc)
    caixa_dagua(M, (-1.75, 7.6, 1.20), .47, .66, 40)
    M.obj("casa_vizinha", bisel=.008)
    parede_real("casa_vizinha_frente", 3.6, 2.6, 44, .72, mat_reboco((.60, .50, .30)), (-4.75, 5.35, -2.27), 0, topo=False)

    # vale e morro
    def f(x, y):
        d = y + DIST
        s = x / (d * .171)                          # -1..1 na largura do quadro
        k = .5 + .5 * math.tanh(1.5 * s + .15)
        t = -9.6 + (min(d, 78) - 16) * (.07 + .18 * k)
        if d > 78:
            t -= (d - 78) * .4
        return t + .5 * math.sin(x * .3 + y * .13)
    xe = lambda y: .9 + .035 * y
    terreno("terreno", f, -60, 60, 5, 190, 90, 110, mat_terra())
    livre = lambda x, y, m: (abs(x - xe(y)) < m + .75 and y < 62) or (y < 12 and abs(x) < 3.3)
    esq = lambda x, y: .85 if x / ((y + DIST) * .171) < -.4 and y > 45 else .10
    n = povoar(f, 5, (11.5, 80), 3.1, livre, .50, .68, 1.3, 0.0, .8, lim_esq=esq)
    M = Malha()                                      # escadaria longa do morro
    y, k, z, i = 9.0, mat_concreto(1.0, False), f(xe(9.0), 9.0), 0
    while y < 70:                                    # degraus de 20 cm com patamares acompanhando o terreno
        i += 1
        if f(xe(y), y) + .15 > z:
            z += .20
        M.caixa((xe(y), y + .25, z - .5), (1.25, .52, 1.0), k)
        M.caixa((xe(y), y - .012, z - .13), (1.25, .012, .14), mat_argamassa())
        for q in (-1, 1):
            M.caixa((xe(y) + q * .70, y + .25, z - .2), (.13, .50, 1.1), mat_reboco((.50, .43, .32)))
        y += .50
    M.obj("escadaria_morro")
    # segundo morro, mais longe, com casinhas pequenas
    def f2(x, y):
        return -58 + 98 * math.exp(-((x - 105) / 95) ** 2 - ((y - 330) / 120) ** 2) + 2 * math.sin(x * .1)
    terreno("morro_2", f2, -140, 260, 190, 480, 80, 60, mat_mata())
    n += povoar(f2, 9, (225, 330), 9.5, lambda x, y, m: x < 5, .5, 1.35, 1.25, 0, .35)
    fundo_mar()
    poste("poste", (1.62, 7.2, 0), 3.42, .12, True, -7)
    poste("poste_2", (3.0, 24, 0), 5.4, .1, False, -7)
    poste("poste_3", (-1.7, 33, 0), 3.6, .1, False, -8)
    L = []
    for i, x in enumerate((-.62, -.22, .22, .62)):
        L += [((1.62 + x, 7.08, 3.36), (3.0 + x, 24, 5.3), .7), ((1.62 + x, 7.08, 3.36), (5 + x, -6, 5.6 + .1 * i), .5),
              ((1.62 + x * .7, 7.08, 2.72), (-1.7 + x, 33, 3.4), .9 + .12 * i)]
    L += [((1.72, 7.0, 2.2), (-6, 9 + i, 1.2 + .5 * i), .35 + .1 * i) for i in range(2)]
    L += [((1.7, 7.0, 2.4 - .15 * i), (x, y, z), .8) for i, (x, y, z) in enumerate(((-2.5, 20, -.6), (.2, 17, -1.6), (4, 18, .5), (2.4, 14, -1.2)))]
    fios("fios", L, .010)
    pipas([(-4.6, 60, 9.4, .5, (.45, .10, .42)), (1.6, 75, 12.2, .5, (.75, .12, .06)), (-9, 95, 13.5, .5, (.08, .28, .5))])
    objs["halter"], objs["halter_falso"] = halteres((.12, 1.35, .17), .10)
    return n


# ------------------------------------------------------------------ cenário: rua
def _calcamento(x0, x1, y0, y1, seed=1):
    """Paralelepípedos irregulares modelados um a um; topo em z~0."""
    rnd = random.Random(seed)
    M = Malha()
    mt = mat_pedra()
    y, k = y0, 0
    prof = lambda t: (1 - abs(t) ** 5) ** .5
    while y < y1:
        ly = rnd.uniform(.17, .23)
        x = x0 - rnd.uniform(0, .2)
        while x < x1:
            lx = rnd.uniform(.20, .36)
            n, m = 7, 6
            h, tx, ty = rnd.uniform(-.012, .004), rnd.uniform(-.03, .03), rnd.uniform(-.03, .03)
            P = np.zeros((n, m, 3))
            js = [rnd.uniform(-.014, .014) for _ in range(4)]
            for i in range(n):
                for j in range(m):
                    u, v = i / (n - 1) * 2 - 1, j / (m - 1) * 2 - 1
                    u, v = math.sin(u * math.pi / 2), math.sin(v * math.pi / 2)
                    r = max(abs(u), abs(v))
                    q = 1 - .10 * (abs(u) * abs(v)) ** 2
                    P[i, j] = (x + lx / 2 + u * (lx / 2 - .008) * q + js[0] * v, y + ly / 2 + v * (ly / 2 - .008) * q + js[1] * u + .012 * math.sin(3 * x),
                               h - (.055 * max(0, (r - .72) / .28) ** 2.2) + tx * u * lx / 2 + ty * v * ly / 2)
            M.grade(P, mt)
            x += lx
        y += ly
        k += 1
    M.obj("calcamento")
    M = Malha()
    M.face([(x0 - 6, y0 - 4, -.022), (x1 + 6, y0 - 4, -.022), (x1 + 6, y1 + 1, -.022), (x0 - 6, y1 + 1, -.022)], mat_concreto(.55, True))
    M.obj("rejunte_rua")


def _faixa(objs, a, b, alt=.80):
    a, b = Vector(a), Vector(b)
    L = (b - a).length
    onda = lambda u, v: (.035 * math.sin(u * 7 + 1) * (.4 + v) + .02 * math.sin(u * 17), -.13 * 4 * u * (1 - u))
    M = Malha()
    nu, nv = 80, 16
    P, UV = np.zeros((nu, nv, 3)), np.zeros((nu, nv, 2))
    for i in range(nu):
        for j in range(nv):
            u, v = i / (nu - 1), j / (nv - 1)
            y, z = onda(u, v)
            P[i, j] = (u * L, y, z - v * alt)
            UV[i, j] = (u * L, v)
    pano = mat_tecido((.80, .72, .55))
    M.grade(P, pano, UV)
    for v0, v1 in ((.03, .09), (.91, .97)):          # barras coloridas
        Q = np.zeros((nu, 2, 3))
        for i in range(nu):
            for j, v in enumerate((v0, v1)):
                y, z = onda(i / (nu - 1), v)
                Q[i, j] = (i / (nu - 1) * L, y - .004, z - v * alt)
        M.grade(Q, mat_tecido((.62, .06, .035)))
    for (u, v) in ((0, 0), (1, 0), (0, 1), (1, 1)):
        y, z = onda(u, v)
        q = Vector((u * L, y, z - v * alt))
        M.tubo([q, q + Vector((-.9 if u == 0 else .9, 0, .12 if v == 0 else -.10))], .006, mat_cortina(), 5)
    ang = math.atan2(b.y - a.y, b.x - a.x)
    o = M.obj("faixa_torneio", a, ang)
    objs["faixa"] = o
    fonte = None
    for cam in ("/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"):
        if os.path.exists(cam):
            fonte = bpy.data.fonts.load(cam)
            break
    for txt, yc, tam, cor in (("TORNEIO DO", .30, .25, (.05, .10, .28)), ("MAIS FORTE", .67, .385, (.62, .05, .03))):
        cu = bpy.data.curves.new("t", "FONT")
        cu.body, cu.align_x, cu.align_y, cu.size, cu.resolution_u = txt, "CENTER", "CENTER", tam, 6
        if fonte:
            cu.font = fonte
        t = bpy.data.objects.new("t", cu)
        _COL.objects.link(t)
        bpy.context.view_layer.update()
        me = bpy.data.meshes.new_from_object(t.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        bpy.data.objects.remove(t)
        larg = max(v.co.x for v in me.vertices) - min(v.co.x for v in me.vertices)
        k = min(1.0, L * .90 / larg)
        import bmesh
        bm = bmesh.new()
        bm.from_mesh(me)
        for _ in range(3):
            es = [e for e in bm.edges if e.calc_length() > .06]
            if es:
                bmesh.ops.subdivide_edges(bm, edges=es, cuts=1)
        for v in bm.verts:
            x, zz = v.co.x * k + L / 2, v.co.y * k
            vv = yc - zz / alt
            y, z = onda(x / L, vv)
            v.co = (x, y - .009, z - vv * alt)
        bm.to_mesh(me)
        bm.free()
        me.materials.clear()
        me.materials.append(mat_tinta(cor, .12))
        te = inst("faixa_texto_" + txt.split()[0].lower(), me, a, ang)
        te.parent = o
        te.matrix_parent_inverse = Matrix.Translation(a).to_4x4() @ Matrix.Rotation(ang, 4, "Z")
        te.matrix_parent_inverse.invert()


def _rua(objs):
    conc = mat_concreto(1.0, False)
    _calcamento(-2.6, 2.4, -3.4, 7.2)
    # muro grafitado em diagonal (esquerda)
    ax, ay, bx, by = -1.95, 1.2, -.62, 6.9
    L, ang = math.hypot(bx - ax, by - ay), math.atan2(by - ay, bx - ax)
    parede_real("muro_grafite", L, 1.95, 61, .86, mat_reboco((.62, .55, .42), True), (ax, ay, 0), ang, cel=.018)
    M = Malha()
    M.caixa((L / 2, -.2, .05), (L, .40, .13), conc)
    M.obj("calcada_esq", (ax, ay, 0), ang, .015)
    # prédio descascado à direita
    x0, y0 = 1.12, 2.1
    parede_real("predio_lado", 4.6, 5.2, 71, .66, mat_reboco((.66, .53, .34)), (x0, y0 + 4.6, .0), -math.pi / 2, vaos=[(4.6 - 1.95 - .5, 4.6 - 1.05 - .1, 1.05, 2.15)], cel=.02, topo=False)
    parede_real("predio_frente", 3.0, 5.2, 77, .55, mat_reboco((.66, .53, .34)), (x0, y0, 0), 0, cel=.02, topo=False)
    va = (4.6 - 2.45, 4.6 - 1.15)
    janela_real("janela_predio", va[1] - va[0], 1.10, (x0, y0 + 4.6 - va[0], 1.05), -math.pi / 2)
    M2 = Malha()
    M2.caixa((2.52, y0 + 2.2, 3.05), (2.98, 4.9, .16), conc)
    M2.caixa((.99, y0 + 2.4, .05), (.40, 4.8, .13), conc)
    M2.obj("predio_laje", bisel=.012)
    M = Malha()                                     # cano e medidor
    cz = mat_cortina()
    M.tubo([(1.05, 2.5, 0), (1.05, 2.5, 4.9)], .038, cz, 12)
    for z in (.6, 2.2, 3.6):
        M.tubo([(1.05, 2.5, z), (1.05, 2.5, z + .07)], .047, cz, 12)
    M.caixa((1.06, 2.95, 1.55), (.12, .28, .38), mat_metal((.22, .22, .2), .5))
    M.obj("cano_medidor", bisel=.004)
    vaso("vaso_r1", (.86, 2.45, .115), 21, .14, .23, "folhagem", .46)
    vaso("vaso_r2", (.84, 4.6, .115), 22, .13, .22, "espada", .55, (.55, .5, .4))
    vaso("vaso_r3", (.86, 5.35, .115), 26, .15, .25, "folhagem", .6)
    # tambor de lixo e caixote à esquerda
    M = Malha()
    M.torno([(.24, 0), (.25, .01), (.25, .27), (.262, .28), (.25, .29), (.25, .56), (.262, .57), (.25, .58), (.25, .84), (.262, .85), (.245, .86), (.235, .80), (.001, .78)], mat_tinta((.05, .20, .12), .5), 36)
    M.obj("tambor", (-.98, 4.9, 0))
    rnd = random.Random(5)
    capim("capim", [(-1.45 + .23 * i + rnd.uniform(-.05, .05) + .33, 2.2 + i * .95, .0) for i in range(5)] + [(.76, 2.2 + i * .62, .0) for i in range(8)] + [(-.95, 1.35, 0), (.98, .9, 0)], 3, .15)
    M = Malha()                                     # folhas secas
    fs = mat_folha((.32, .17, .04), .5)
    for _ in range(70):
        x, y, a = rnd.uniform(-1.6, 1.0), rnd.uniform(-1.2, 6), rnd.uniform(0, 6.28)
        _folha_plana(M, (x, y, .012), (math.cos(a), math.sin(a), .12), rnd.uniform(.04, .08), .035, fs, .4, 0, rnd, 4, .2)
    M.obj("folhas_secas")
    # escadaria central
    xs = .12
    cam = escadaria("escadaria", xs, 7.2, -.02, 24, 1.55, .34, .165, 8, 1.5, True, 3)
    ye, ze = cam[-1]

    def f(x, y):
        if y < 7.2:
            return -.1
        if y < ye:
            b = ze * (y - 7.2) / (ye - 7.2)
        else:
            b = ze + (min(y, 75) - ye) * .15
        s = x / ((y + DIST) * .171)
        return b - .15 - max(0, y - 14) * .03 * (1 - math.tanh(s * 1.6 + .3))
    terreno("terreno", f, -45, 45, 7.25, 120, 80, 100, mat_terra())
    # casas feitas à mão perto da escada
    for sd, nand, x, y, rz, cor, w, d in (
            (301, 1, -3.25, 10.6, .16, (.62, .36, .06, .86), 3.6, 3.4), (302, 1, 3.35, 10.4, -.12, (.05, .33, .38, .85), 3.6, 3.6),
            (303, 1, -3.3, 15.2, .10, (.52, .20, .13, .12), 3.8, 3.6), (304, 2, 3.5, 15.0, -.10, (.56, .22, .12, .80), 3.8, 3.6),
            (305, 2, -3.2, 20.2, .05, (.07, .28, .42, .85), 4.2, 3.6), (306, 2, 3.6, 20.2, -.05, (.60, .42, .12, .85), 4.0, 3.6)):
        inst("casa", casa(sd, nand, w, d), (x, y, f(x, y)), rz, 1.0, cor)
    livre = lambda x, y, m: y < 21.5 or (abs(x - .6) < m + .5 and y < 26)
    n = 6 + povoar(f, 12, (22.5, 80), 4.2, livre, .42, 1.0, 1.25, 0, .6)
    for i, (x, y, e) in enumerate(((-1.9, 13.0, .5), (1.75, 12.9, .42), (-2.0, 17.6, .6), (1.9, 17.6, .55))):
        inst("arv", _M["arvs"][i], (x, y, f(x, y)), i, e)
    inst("palma", _M["palms"][1], (-2.6, 18.0, f(-2.6, 18.0)), 1, .9)
    bananeira("bananeira", (-1.55, 6.3, 0), 6, 2.1, 11, 1.5)
    bananeira("bananeira_2", (-2.3, 5.0, 0), 7, 1.7, 9, 1.4)
    fundo_mar()
    poste("poste", (-1.28, 8.3, 0), 4.75, -.15, True)
    poste("poste_2", (1.65, 20.5, 0), 8.3, .1, False)
    P = [(-1.28 + x, 8.18, 4.68) for x in (-.62, -.22, .22, .62)]
    LF = [(p, (1.65 + x, 20.4, 8.2), .7) for p, x in zip(P, (-.6, -.2, .2, .6))]
    LF += [(p, (-3 + .5 * i, -6, 5.6 + .1 * i), .5) for i, p in enumerate(P)]
    LF += [((-1.28, 8.1, 3.4 - .1 * i), q, .4 + .1 * i) for i, q in enumerate(((1.14, 6.2, 3.7), (1.14, 4.3, 3.6), (3, 9, 4.9), (2.0, 13, 6.2), (-3, 12.5, 5.6)))]
    fios("fios", LF, .010)
    _faixa(objs, (-1.25, 4.25, 3.86), (1.03, 4.05, 3.86), .74)
    varal("varal", (-1.05, 13.2, 4.5), (1.5, 13.6, 4.55), .15, 2, ["toalha", "camiseta", "bermuda", "camiseta"], 1.0)
    objs["halter"], objs["halter_falso"] = halteres((-.58, 1.0, .17), math.radians(34), (.58, 1.0, .17), math.radians(-34), True)
    return n


# ------------------------------------------------------------------ API
def criar(nome, luz="dia", limpar=False):
    """Monta o cenário na cena atual. limpar=True apaga tudo antes."""
    global _L, _COL
    if nome not in ("laje", "rua") or luz not in LUZ:
        raise ValueError("cenário: laje|rua; luz: dia|entardecer")
    if limpar:
        bpy.ops.wm.read_factory_settings(use_empty=True)
    _L = LUZ[luz]
    _M.clear()
    g = bpy.data.node_groups.get("Nevoa")
    if g:
        g.name = "Nevoa_antiga"
    _COL = bpy.data.collections.new("Cenario_" + nome)
    bpy.context.scene.collection.children.link(_COL)
    objs = {}
    n = (_laje if nome == "laje" else _rua)(objs)
    sol, reb = _mundo(luz, nome)
    objs["sol"], objs["rebatedor"] = sol, reb
    cam = _camera(nome)
    bpy.context.view_layer.update()
    return {"camera": cam, "marcas": {"esq": (-.46, 0.0), "dir": (.46, 0.0), "centro": (0.0, 0.0)}, "objetos": objs, "colecao": _COL, "casas": n}


def configurar_render(amostras=96, largura=1080, altura=1920, processos=None):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    c = sc.cycles
    c.device, c.samples, c.use_denoising, c.denoiser = "CPU", amostras, True, "OPENIMAGEDENOISE"
    c.use_adaptive_sampling, c.adaptive_threshold = True, .02
    c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transmission_bounces, c.transparent_max_bounces = 4, 2, 2, 3, 4
    c.caustics_reflective = c.caustics_refractive = False
    c.sample_clamp_indirect = 4.0
    sc.render.use_persistent_data = True
    sc.render.resolution_x, sc.render.resolution_y = largura, altura
    if processos:
        sc.render.threads_mode, sc.render.threads = "FIXED", processos


def _leve(cor):
    nome = "leve_%.3f_%.3f_%.3f" % cor
    m = bpy.data.materials.get(nome)
    if not m:
        m = bpy.data.materials.new(nome)
        if not m.node_tree:
            m.use_nodes = True
        m.node_tree.nodes.clear()
        q = G(m.node_tree)
        q.n("OutputMaterial", {"Surface": q.n("BsdfDiffuse", {"Color": cor})})
    return m


def modo_placa(c, vivos=()):
    """Para animar rápido: some com o fundo e deixa o que está perto só recebendo sombra (fundo transparente).
    Renderize assim os personagens e componha sobre a placa pronta (*_placa.exr, linear) com placa_sob().
    `vivos` = objetos do cenário que continuam visíveis de verdade (ex.: o halter que vai ser erguido)."""
    vivos = set(vivos) | {c["objetos"]["halter"], c["objetos"]["halter_falso"]}
    for o in c["colecao"].objects:
        if o.type != "MESH" or o in vivos:
            continue
        ys = [(o.matrix_world @ Vector(b)).y for b in o.bound_box]
        if min(ys) > 5 or o.name.startswith(("casa", "arv", "palma", "fios", "mar", "morro", "cidade", "planicie", "terreno")):
            o.hide_render = True
        else:
            o.is_shadow_catcher = True
            for sl in o.material_slots:              # textura não aparece em quem só recebe sombra: material leve
                m0 = sl.material
                sl.link = "OBJECT"
                sl.material = _leve(tuple(m0.get("media", (.3, .25, .2))) if m0 else (.3, .25, .2))
    bpy.context.scene.render.film_transparent = True


def placa_sob(frente_exr, placa_exr, saida):
    """Compõe em luz linear e grava com a mesma transformação de cor do cenário."""
    a, b = (bpy.data.images.load(os.path.abspath(p), check_existing=(i == 1)) for i, p in enumerate((frente_exr, placa_exr)))
    W, H = a.size
    A, B = np.empty(W * H * 4, np.float32), np.empty(W * H * 4, np.float32)
    a.pixels.foreach_get(A)
    b.pixels.foreach_get(B)
    A, B = A.reshape(-1, 4), B.reshape(-1, 4)
    A[:, :3] += B[:, :3] * (1 - A[:, 3:])
    A[:, 3] = 1
    im = bpy.data.images.new("comp", W, H, float_buffer=True)
    im.pixels.foreach_set(A.ravel())
    im.save_render(os.path.abspath(saida))
    bpy.data.images.remove(im)
    bpy.data.images.remove(a)


def formato_exr():
    f = bpy.context.scene.render.image_settings
    f.file_format, f.color_mode, f.color_depth, f.exr_codec = "OPEN_EXR", "RGBA", "16", "DWAA"


def formato_png():
    f = bpy.context.scene.render.image_settings
    f.file_format, f.color_mode, f.color_depth = "PNG", "RGB", "8"


def entregar(nome, luz, pasta, amostras=40):
    """Gera <nome>_<luz>.blend, _placa.exr/_placa.png (sem halteres) e .png (com halteres)."""
    c = criar(nome, luz, limpar=True)
    configurar_render(amostras)
    sc, b = bpy.context.scene, os.path.join(os.path.abspath(pasta), f"{nome}_{luz}")
    bpy.ops.wm.save_as_mainfile(filepath=b + ".blend", compress=True)
    hs = [h for h in (c["objetos"]["halter"], c["objetos"]["halter_falso"]) if not h.hide_render]
    for h in hs:
        h.hide_render = True
    formato_exr()
    sc.render.filepath = b + "_placa.exr"
    bpy.ops.render.render(write_still=True)
    for h in hs:
        h.hide_render = False
    modo_placa(c)
    tmp = os.path.join(bpy.app.tempdir, f"{nome}_{luz}_frente.exr")
    sc.render.filepath = tmp
    bpy.ops.render.render(write_still=True)
    formato_png()
    placa_sob(tmp, b + "_placa.exr", b + ".png")
    im = bpy.data.images.load(b + "_placa.exr", check_existing=True)
    im.save_render(b + "_placa.png")


def bonecos():
    """Manequins de escala (1,90 m e 1,50 m) só para teste de enquadramento."""
    global _COL
    _COL = bpy.data.collections.new("Bonecos")
    bpy.context.scene.collection.children.link(_COL)
    for x, h, r, cor in ((-.46, 1.9, .24, (.75, .45, .06)), (.46, 1.5, .15, (.6, .05, .04))):
        M = Malha()
        m = mat_viva(cor)
        for s in (-1, 1):
            M.tubo([(s * r * .45, 0, 0), (s * r * .45, 0, h * .42)], r * .36, mat_viva((.07, .13, .25)), 14)
            M.tubo([(s * r * 1.05, 0, h * .72), (s * r * 1.35, -.03, h * .40)], r * .24, m, 12)
        M.torno([(r * .6, h * .4), (r * .75, h * .5), (r, h * .68), (r * .7, h * .74), (.01, h * .76)], m, 24)
        k = h * .13
        M.torno([(k * math.sin(t) + .001, h - k * 1.05 - k * 1.05 * math.cos(t)) for t in np.linspace(0, math.pi, 14)], m, 24)
        M.obj("boneco", (x, 0, 0))


if __name__ == "__main__":
    import time
    a = sys.argv[1:]
    if a[0] == "entregar":                            # python cenarios.py entregar laje dia pasta [amostras]
        t0 = time.time()
        entregar(a[1], a[2], a[3], int(a[4]) if len(a) > 4 else 40)
        print(f"PRONTO entrega {a[1]} {a[2]} {time.time() - t0:.0f}s")
        sys.exit()
    bl = a[a.index("--blend") + 1] if "--blend" in a else None
    nome, luz, saida = a[:3]
    num = [int(x) for x in a[3:6] if x.isdigit()]
    W, H, S = num if len(num) == 3 else (1080, 1920, 96)
    t0 = time.time()
    c = criar(nome, luz, limpar=True)
    configurar_render(S, W, H)
    if "--bonecos" in a:
        bonecos()
    t1 = time.time()
    if bl:
        bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(bl), compress=True)
    bpy.context.scene.render.filepath = os.path.abspath(saida)
    bpy.ops.render.render(write_still=True)
    print(f"PRONTO {nome} {luz} casas={c['casas']} montar={t1 - t0:.0f}s render={time.time() - t1:.0f}s")
