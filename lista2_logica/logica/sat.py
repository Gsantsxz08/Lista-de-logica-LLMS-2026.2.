"""Satisfatibilidade de uma FNC com o algoritmo DPLL.

Mesma ideia do solver em C do seminário: propagação unitária, eliminação de
literais puros e divisão (decisão) com backtracking. Os literais são tuplas
(nome, positivo?) e as cláusulas são frozensets de literais.
"""
from .algebra import clausulas, derivar_fnc


def _atribuir(cls, lit):
    """Aplica lit=verdadeiro: remove cláusulas satisfeitas e o literal oposto das demais."""
    oposto = (lit[0], not lit[1])
    novo = []
    for c in cls:
        if lit in c:
            continue
        novo.append(c - {oposto})
    return novo


def dpll(cls, modelo=None, nivel=0, trace=None):
    """Devolve (satisfazível?, modelo parcial). `trace` recebe as linhas do raciocínio."""
    modelo = dict(modelo or {})
    pad = "  " * nivel
    log = trace.append if trace is not None else (lambda _: None)
    cls = list(cls)
    while True:
        if any(len(c) == 0 for c in cls):
            log(f"{pad}conflito: cláusula vazia, volta (backtracking)")
            return False, None
        if not cls:
            log(f"{pad}todas as cláusulas satisfeitas")
            return True, modelo
        unit = next((c for c in cls if len(c) == 1), None)
        if unit:
            (lit,) = unit
            log(f"{pad}propagação unitária: {_n(lit)}  (cláusula {{{_n(lit)}}})")
        else:
            lits = {l for c in cls for l in c}
            puro = next((l for l in sorted(lits) if (l[0], not l[1]) not in lits), None)
            if not puro:
                break
            lit = puro
            log(f"{pad}literal puro: {_n(lit)}")
        modelo[lit[0]] = lit[1]
        cls = _atribuir(cls, lit)
    var = sorted({l[0] for c in cls for l in c})[0]
    for val in (True, False):
        log(f"{pad}decisão: {var} = {'V' if val else 'F'}")
        ok, m = dpll(_atribuir(cls, (var, val)), {**modelo, var: val}, nivel + 1, trace)
        if ok:
            return True, m
    return False, None


def _n(lit):
    return ("" if lit[1] else "¬") + lit[0]


def resolver(f):
    """Leva f à FNC e roda o DPLL. Devolve (satisfazível?, modelo, FNC, passos do DPLL)."""
    fnc, _ = derivar_fnc(f)
    trace = []
    ok, modelo = dpll(clausulas(fnc), trace=trace)
    return ok, modelo, fnc, trace


def para_dimacs(cls, vs=None):
    """Texto DIMACS da FNC, para rodar em qualquer SAT solver (inclusive o sat.c do seminário)."""
    vs = vs or sorted({n for c in cls for n, _ in c})
    idx = {v: i + 1 for i, v in enumerate(vs)}
    out = [f"c variaveis: " + ", ".join(f"{i}={v}" for v, i in idx.items()), f"p cnf {len(vs)} {len(cls)}"]
    for c in sorted(cls, key=lambda c: sorted(c)):
        out.append(" ".join(str(idx[n] if s else -idx[n]) for n, s in sorted(c)) + " 0")
    return "\n".join(out) + "\n"
