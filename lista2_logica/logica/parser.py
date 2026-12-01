"""Leitor de fórmulas.

Símbolos aceitos (os de aula e equivalentes de teclado):
    negação        ~  !  ¬
    conjunção      &  ∧  ^  /\\
    disjunção      |  ∨  \\/  v   (o "v" minúsculo isolado é o OU)
    condicional    ->  =>  →  ⇒  ®
    bicondicional  <->  <=>  ↔  ⇔
Variáveis: letras MAIÚSCULAS (P, Q, R, P1, CHOVE...).
Precedência: ¬ > ∧ > ∨ > → > ↔  (→ associa à direita).
"""
import re

from .formulas import And, Iff, Imp, Not, Or, Var, Const


class ErroDeSintaxe(ValueError):
    pass


_TOKENS = [
    ("IFF", r"<->|<=>|↔|⇔"),
    ("IMP", r"->|=>|→|⇒|®"),
    ("NOT", r"~|!|¬"),
    ("AND", r"&|∧|\^|/\\"),
    ("OR", r"\||∨|\\/|v(?![A-Za-z0-9_])"),
    ("LP", r"\("),
    ("RP", r"\)"),
    ("CONST", r"⊤|⊥"),
    ("VAR", r"[A-Z][A-Z0-9_]*"),
    ("ESP", r"\s+"),
]
_RE = re.compile("|".join(f"(?P<{n}>{p})" for n, p in _TOKENS))


def _tokenizar(texto):
    pos, saida = 0, []
    while pos < len(texto):
        m = _RE.match(texto, pos)
        if not m:
            dica = ""
            if texto[pos].isalpha() and texto[pos].islower():
                dica = " (use variáveis em MAIÚSCULAS, ex.: P, Q; o 'v' minúsculo é o OU)"
            raise ErroDeSintaxe(f"caractere inesperado {texto[pos]!r} na posição {pos}{dica}")
        if m.lastgroup != "ESP":
            saida.append((m.lastgroup, m.group()))
        pos = m.end()
    return saida


class _Leitor:
    def __init__(self, toks):
        self.t, self.i = toks, 0

    def ver(self):
        return self.t[self.i][0] if self.i < len(self.t) else None

    def pegar(self, tipo):
        if self.ver() != tipo:
            achou = self.t[self.i][1] if self.i < len(self.t) else "fim da entrada"
            raise ErroDeSintaxe(f"esperava {tipo} mas encontrei {achou!r}")
        self.i += 1
        return self.t[self.i - 1][1]

    def iff(self):
        e = self.imp()
        while self.ver() == "IFF":
            self.i += 1
            e = Iff(e, self.imp())
        return e

    def imp(self):
        e = self.ou()
        if self.ver() == "IMP":
            self.i += 1
            return Imp(e, self.imp())
        return e

    def ou(self):
        partes = [self.e()]
        while self.ver() == "OR":
            self.i += 1
            partes.append(self.e())
        return partes[0] if len(partes) == 1 else Or(tuple(partes))

    def e(self):
        partes = [self.nao()]
        while self.ver() == "AND":
            self.i += 1
            partes.append(self.nao())
        return partes[0] if len(partes) == 1 else And(tuple(partes))

    def nao(self):
        if self.ver() == "NOT":
            self.i += 1
            return Not(self.nao())
        return self.atomo()

    def atomo(self):
        v = self.ver()
        if v == "VAR":
            return Var(self.pegar("VAR"))
        if v == "CONST":
            return Const(self.pegar("CONST") == "⊤")
        if v == "LP":
            self.i += 1
            e = self.iff()
            self.pegar("RP")
            return e
        achou = self.t[self.i][1] if self.i < len(self.t) else "fim da entrada"
        raise ErroDeSintaxe(f"esperava variável ou '(' mas encontrei {achou!r}")


def ler(texto):
    """Converte texto em fórmula. Levanta ErroDeSintaxe se estiver malformado."""
    toks = _tokenizar(texto)
    if not toks:
        raise ErroDeSintaxe("fórmula vazia")
    r = _Leitor(toks)
    f = r.iff()
    if r.i != len(toks):
        raise ErroDeSintaxe(f"sobrou {toks[r.i][1]!r} depois do fim da fórmula")
    return f
