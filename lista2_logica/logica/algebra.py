"""Manipulação algébrica: cada passo aplica UMA lei de equivalência nomeada.

As leis estão em LEIS (nome -> enunciado). Os nomes são os usuais: o slide da
disciplina traz as equivalências sem nomeá-las, e o aluno conferiu que todas estão cobertas.

Funções principais:
    derivar_fnc(f) / derivar_fnd(f) -> (resultado, passos)
    equivalencia_algebrica(a, b)    -> (equivalentes?, linhas de texto)
"""
from itertools import product

from .formulas import (And, Const, F, Iff, Imp, Not, Or, Var, conj, disj,
                       mostrar, variaveis)
from .tabela_verdade import equivalentes_por_tabela

LEIS = {
    "bicondicional": "Bicondicional: A↔B ≡ (A→B)∧(B→A)",
    "implicação": "Implicação material: A→B ≡ ¬A∨B",
    "dupla negação": "Dupla negação: ¬¬A ≡ A",
    "de morgan": "De Morgan: ¬(A∧B) ≡ ¬A∨¬B  e  ¬(A∨B) ≡ ¬A∧¬B",
    "negação de constante": "Negação de constante: ¬⊤ ≡ ⊥  e  ¬⊥ ≡ ⊤",
    "associatividade": "Associatividade: A∧(B∧C) ≡ A∧B∧C  e  A∨(B∨C) ≡ A∨B∨C",
    "idempotência": "Idempotência: A∧A ≡ A  e  A∨A ≡ A",
    "complemento": "Complemento: A∨¬A ≡ ⊤  e  A∧¬A ≡ ⊥",
    "identidade": "Identidade: A∧⊤ ≡ A  e  A∨⊥ ≡ A",
    "dominação": "Dominação: A∨⊤ ≡ ⊤  e  A∧⊥ ≡ ⊥",
    "absorção": "Absorção: A∧(A∨B) ≡ A  e  A∨(A∧B) ≡ A",
    "comutatividade": "Comutatividade: A∧B ≡ B∧A  e  A∨B ≡ B∨A",
    "distributividade": "Distributividade: A∨(B∧C) ≡ (A∨B)∧(A∨C)  e  A∧(B∨C) ≡ (A∧B)∨(A∧C)",
    "expansão": "Expansão (complemento + distributividade + identidade): A ≡ (A∨X)∧(A∨¬X)",
}


def _filhos(f):
    if isinstance(f, Not):
        return (f.arg,)
    if isinstance(f, (And, Or)):
        return f.args
    if isinstance(f, (Imp, Iff)):
        return (f.esq, f.dir)
    return ()


def _refazer(f, novos):
    if isinstance(f, Not):
        return Not(novos[0])
    if isinstance(f, And):
        return And(tuple(novos))
    if isinstance(f, Or):
        return Or(tuple(novos))
    return type(f)(novos[0], novos[1])


# ------------------------------------------------------------------- regras
# Cada regra recebe um nó e devolve (nó novo, chave da lei) ou None.
def r_bicond(f):
    if isinstance(f, Iff):
        return And((Imp(f.esq, f.dir), Imp(f.dir, f.esq))), "bicondicional"


def r_impl(f):
    if isinstance(f, Imp):
        return Or((Not(f.esq), f.dir)), "implicação"


def r_dupla(f):
    if isinstance(f, Not) and isinstance(f.arg, Not):
        return f.arg.arg, "dupla negação"


def r_morgan(f):
    if isinstance(f, Not) and isinstance(f.arg, And):
        return Or(tuple(Not(a) for a in f.arg.args)), "de morgan"
    if isinstance(f, Not) and isinstance(f.arg, Or):
        return And(tuple(Not(a) for a in f.arg.args)), "de morgan"


def r_negconst(f):
    if isinstance(f, Not) and isinstance(f.arg, Const):
        return Const(not f.arg.valor), "negação de constante"


def r_assoc(f):
    if isinstance(f, (And, Or)) and any(type(a) is type(f) for a in f.args):
        novos = []
        for a in f.args:
            novos.extend(a.args if type(a) is type(f) else (a,))
        return type(f)(tuple(novos)), "associatividade"


def r_unitario(f):
    if isinstance(f, (And, Or)):
        if len(f.args) == 1:
            return f.args[0], "identidade"
        if not f.args:
            return Const(isinstance(f, And)), "identidade"


def r_idem(f):
    if isinstance(f, (And, Or)):
        vistos = []
        for a in f.args:
            if a not in vistos:
                vistos.append(a)
        if len(vistos) < len(f.args):
            return type(f)(tuple(vistos)), "idempotência"


def r_compl(f):
    if isinstance(f, (And, Or)):
        for a in f.args:
            if Not(a) in f.args:
                return Const(isinstance(f, Or)), "complemento"


def r_ident(f):
    if isinstance(f, (And, Or)):
        neutro = isinstance(f, And)
        resto = tuple(a for a in f.args if a != Const(neutro))
        if len(resto) < len(f.args):
            return type(f)(resto), "identidade"


def r_domin(f):
    if isinstance(f, (And, Or)):
        absorvente = isinstance(f, Or)
        if Const(absorvente) in f.args:
            return Const(absorvente), "dominação"


def _itens(x, dual):
    """Conjunto de componentes de x quando x é do tipo dual (ex.: cláusula = Or)."""
    return set(x.args) if isinstance(x, dual) else {x}


def r_absorcao(f):
    """Em A∧B∧..., remove um fator y se outro fator x tem componentes ⊆ aos de y."""
    if not isinstance(f, (And, Or)) or len(f.args) < 2:
        return None
    dual = Or if isinstance(f, And) else And
    for i, y in enumerate(f.args):
        for j, x in enumerate(f.args):
            if i == j:
                continue
            ix, iy = _itens(x, dual), _itens(y, dual)
            if ix <= iy and (ix < iy or j < i):
                resto = tuple(a for k, a in enumerate(f.args) if k != i)
                lei = "absorção" if ix < iy else "comutatividade"
                return type(f)(resto), lei
    return None


def r_distrib_fnc(f):
    if isinstance(f, Or):
        for i, a in enumerate(f.args):
            if isinstance(a, And):
                resto = f.args[:i] + f.args[i + 1:]
                return And(tuple(Or(resto[:i] + (c,) + resto[i:]) for c in a.args)), "distributividade"


def r_distrib_fnd(f):
    if isinstance(f, And):
        for i, a in enumerate(f.args):
            if isinstance(a, Or):
                resto = f.args[:i] + f.args[i + 1:]
                return Or(tuple(And(resto[:i] + (c,) + resto[i:]) for c in a.args)), "distributividade"


SIMPLIFICAR = [r_assoc, r_unitario, r_domin, r_ident, r_compl, r_idem, r_absorcao]


def _um_passo(f, regras):
    for r in regras:
        res = r(f)
        if res:
            return res
    fs = _filhos(f)
    for i, c in enumerate(fs):
        sub = _um_passo(c, regras)
        if sub:
            novo, lei = sub
            return _refazer(f, fs[:i] + (novo,) + fs[i + 1:]), lei
    return None


def _ordenar(f):
    """Ordem canônica (só comutatividade): variáveis em ordem alfabética, ¬ logo após."""
    if isinstance(f, Var):
        return f
    if isinstance(f, Not):
        return Not(_ordenar(f.arg))
    if isinstance(f, (And, Or)):
        return type(f)(tuple(sorted((_ordenar(a) for a in f.args), key=_chave)))
    return f


def _chave(f):
    return (len(mostrar(f)) if isinstance(f, (And, Or)) else 0, mostrar(f).replace("¬", ""), mostrar(f))


def _rodar(f, regras, passos, limite=3000):
    while len(passos) < limite:
        r = _um_passo(f, regras)
        if not r:
            return f
        f, lei = r
        passos.append((lei, f))
    raise RuntimeError("derivação longa demais")


def _derivar(f, distrib):
    passos = []
    f = _rodar(f, [r_bicond, r_impl], passos)
    f = _rodar(f, [r_dupla, r_morgan, r_negconst], passos)
    while True:
        f = _rodar(f, SIMPLIFICAR, passos)
        r = _um_passo(f, [distrib])
        if not r:
            break
        f, lei = r
        passos.append((lei, f))
    o = _ordenar(f)
    if o != f:
        passos.append(("comutatividade", o))
    return o, passos


def derivar_fnc(f):
    """Passos algébricos até a Forma Normal Conjuntiva."""
    return _derivar(f, r_distrib_fnc)


def derivar_fnd(f):
    """Passos algébricos até a Forma Normal Disjuntiva."""
    return _derivar(f, r_distrib_fnd)


def texto_derivacao(f, passos):
    linhas = [f"   {mostrar(f)}"]
    for lei, g in passos:
        linhas.append(f"   ≡ {mostrar(g):<48} [{LEIS[lei].split(':')[0]}]")
    return "\n".join(linhas)


# ------------------------------------------------------- formas como conjuntos
def clausulas(f):
    """FNC -> conjunto de cláusulas; cada literal é (nome, positivo?)."""
    def lit(x):
        return (x.nome, True) if isinstance(x, Var) else (x.arg.nome, False)

    if isinstance(f, Const):
        return frozenset() if f.valor else frozenset([frozenset()])
    cs = f.args if isinstance(f, And) else (f,)
    return frozenset(frozenset(lit(l) for l in (c.args if isinstance(c, Or) else (c,))) for c in cs)


def termos(f):
    """FND -> conjunto de termos (mesma ideia, ∨ de ∧)."""
    if isinstance(f, Const):
        return frozenset([frozenset()]) if f.valor else frozenset()
    ts = f.args if isinstance(f, Or) else (f,)
    return frozenset(frozenset(_lit(l) for l in (t.args if isinstance(t, And) else (t,))) for t in ts)


def _lit(x):
    return (x.nome, True) if isinstance(x, Var) else (x.arg.nome, False)


def _maxtermos(cls, vs):
    """Expande cada cláusula a todas as variáveis de vs (FNC plena)."""
    plena = set()
    for c in cls:
        faltam = [v for v in vs if v not in {n for n, _ in c}]
        for sinais in product([True, False], repeat=len(faltam)):
            plena.add(frozenset(c | set(zip(faltam, sinais))))
    return plena


def _mostrar_clausula(c):
    return "(" + " ∨ ".join(("" if s else "¬") + n for n, s in sorted(c)) + ")"


def equivalencia_algebrica(a, b, max_vars=10):
    """Verifica A ≡ B só com leis de equivalência. Devolve (resultado, linhas)."""
    L = []
    fa, pa = derivar_fnc(a)
    fb, pb = derivar_fnc(b)
    L.append(f"1) Levando A à FNC:\n{texto_derivacao(a, pa)}")
    L.append(f"2) Levando B à FNC:\n{texto_derivacao(b, pb)}")
    ca, cb = clausulas(fa), clausulas(fb)
    if ca == cb:
        L.append("3) As duas FNC são idênticas. Logo  A ≡ FNC ≡ B.")
        return True, L
    vs = sorted(set(variaveis(a)) | set(variaveis(b)))
    if len(vs) > max_vars:
        L.append(f"3) FNC diferentes e há {len(vs)} variáveis: a FNC plena ficaria grande demais.")
        return None, L
    pa_, pb_ = _maxtermos(ca, vs), _maxtermos(cb, vs)
    L.append("3) As FNC simplificadas diferem. Para decidir, expande-se cada cláusula a todas as "
             f"variáveis ({', '.join(vs)}) pela lei da {LEIS['expansão'].split(':')[0]}:")
    for nome, cls, plena in (("A", ca, pa_), ("B", cb, pb_)):
        L.append(f"   FNC plena de {nome}: " + (" ∧ ".join(_mostrar_clausula(c) for c in sorted(plena, key=lambda c: sorted(c))) or "⊤"))
    if pa_ == pb_:
        L.append("4) As FNC plenas são idênticas (a forma canônica é única). Logo  A ≡ B.")
        return True, L
    so_a, so_b = pa_ - pb_, pb_ - pa_
    cx = sorted(so_a | so_b, key=lambda c: sorted(c))[0]
    val = {n: not s for n, s in cx}   # a valoração que falsifica a cláusula
    lado = "A" if cx in pa_ else "B"
    L.append(f"4) As FNC plenas diferem: a cláusula {_mostrar_clausula(cx)} aparece só em {lado}. "
             "Logo  A ≢ B.")
    L.append("   Valoração que os separa: " + ", ".join(f"{n}={'V' if v else 'F'}" for n, v in sorted(val.items())))
    return False, L
