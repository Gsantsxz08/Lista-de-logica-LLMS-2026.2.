"""Representação de fórmulas da lógica proposicional (árvore sintática imutável).

And e Or são n-ários (guardam uma tupla de argumentos): isso torna a
associatividade natural e simplifica as regras de reescrita.
"""
from dataclasses import dataclass
from typing import Tuple


class F:
    """Classe base de toda fórmula."""

    def __str__(self):
        return mostrar(self)


@dataclass(frozen=True)
class Var(F):
    nome: str


@dataclass(frozen=True)
class Const(F):
    valor: bool


@dataclass(frozen=True)
class Not(F):
    arg: F


@dataclass(frozen=True)
class And(F):
    args: Tuple[F, ...]


@dataclass(frozen=True)
class Or(F):
    args: Tuple[F, ...]


@dataclass(frozen=True)
class Imp(F):
    esq: F
    dir: F


@dataclass(frozen=True)
class Iff(F):
    esq: F
    dir: F


VERDADEIRO = Const(True)
FALSO = Const(False)


def conj(fs):
    """Conjunção de uma lista (um elemento vira ele mesmo)."""
    fs = tuple(fs)
    return fs[0] if len(fs) == 1 else And(fs)


def disj(fs):
    fs = tuple(fs)
    return fs[0] if len(fs) == 1 else Or(fs)


# ---------------------------------------------------------------- impressão
_PREC = {Iff: 1, Imp: 2, Or: 3, And: 4, Not: 5}


def _prec(f):
    return _PREC.get(type(f), 6)


def mostrar(f):
    """Texto da fórmula com o mínimo de parênteses (¬ > ∧ > ∨ > → > ↔)."""

    def filho(c, minimo):
        s = mostrar(c)
        return f"({s})" if _prec(c) < minimo else s

    if isinstance(f, Var):
        return f.nome
    if isinstance(f, Const):
        return "⊤" if f.valor else "⊥"
    if isinstance(f, Not):
        return "¬" + filho(f.arg, 5)
    if isinstance(f, And):
        return " ∧ ".join(filho(a, 5) for a in f.args)
    if isinstance(f, Or):
        return " ∨ ".join(filho(a, 4) for a in f.args)
    if isinstance(f, Imp):
        return f"{filho(f.esq, 3)} → {filho(f.dir, 3)}"
    if isinstance(f, Iff):
        return f"{filho(f.esq, 3)} ↔ {filho(f.dir, 3)}"
    raise TypeError(f)


# ------------------------------------------------------------------ análise
def variaveis(f):
    """Variáveis em ordem alfabética (ordem fixa para as tabelas)."""
    achadas = set()

    def rec(g):
        if isinstance(g, Var):
            achadas.add(g.nome)
        elif isinstance(g, Not):
            rec(g.arg)
        elif isinstance(g, (And, Or)):
            for a in g.args:
                rec(a)
        elif isinstance(g, (Imp, Iff)):
            rec(g.esq)
            rec(g.dir)

    rec(f)
    return sorted(achadas)


def avaliar(f, v):
    """Valor de f sob a valoração v (dict nome -> bool)."""
    if isinstance(f, Var):
        return v[f.nome]
    if isinstance(f, Const):
        return f.valor
    if isinstance(f, Not):
        return not avaliar(f.arg, v)
    if isinstance(f, And):
        return all(avaliar(a, v) for a in f.args)
    if isinstance(f, Or):
        return any(avaliar(a, v) for a in f.args)
    if isinstance(f, Imp):
        return (not avaliar(f.esq, v)) or avaliar(f.dir, v)
    if isinstance(f, Iff):
        return avaliar(f.esq, v) == avaliar(f.dir, v)
    raise TypeError(f)


def subformulas(f):
    """Subfórmulas não atômicas, em ordem de avaliação (filhos antes do pai), sem repetir."""
    vistas, ordem = set(), []

    def rec(g):
        if isinstance(g, (Var, Const)):
            return
        filhos = (g.arg,) if isinstance(g, Not) else g.args if isinstance(g, (And, Or)) else (g.esq, g.dir)
        for c in filhos:
            rec(c)
        if g not in vistas:
            vistas.add(g)
            ordem.append(g)

    rec(f)
    return ordem
