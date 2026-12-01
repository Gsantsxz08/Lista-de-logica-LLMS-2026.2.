"""Tabelas-verdade, classificação e equivalência por força bruta."""
from itertools import product

from .formulas import Var, avaliar, mostrar, subformulas, variaveis


def valoracoes(vs):
    """Todas as valorações, começando por todas verdadeiras (ordem usual de aula)."""
    for bits in product([True, False], repeat=len(vs)):
        yield dict(zip(vs, bits))


def classificar(f):
    """'tautologia', 'contradição' ou 'contingência'."""
    vals = [avaliar(f, v) for v in valoracoes(variaveis(f))]
    if all(vals):
        return "tautologia"
    if not any(vals):
        return "contradição"
    return "contingência"


def satisfazivel_por_tabela(f):
    return any(avaliar(f, v) for v in valoracoes(variaveis(f)))


def equivalentes_por_tabela(a, b):
    """(equivalentes?, lista de valorações em que diferem)."""
    vs = sorted(set(variaveis(a)) | set(variaveis(b)))
    dif = [v for v in valoracoes(vs) if avaliar(a, v) != avaliar(b, v)]
    return (not dif), dif


def _vf(x):
    return "V" if x else "F"


def tabela(colunas, vs=None, destacar=None, limite=64):
    """Texto de uma tabela-verdade.

    colunas  : lista de fórmulas (cada uma vira uma coluna, depois das variáveis)
    destacar : fórmula(s) cujas colunas aparecem entre >< (resultado principal)
    """
    destacar = destacar or []
    if vs is None:
        vs = sorted({n for c in colunas for n in variaveis(c)})
    if 2 ** len(vs) > limite:
        return f"(tabela com {2 ** len(vs)} linhas omitida; use --linhas para ver tudo)"
    titulos = list(vs) + [mostrar(c) for c in colunas]
    larg = [max(len(t), 1) for t in titulos]
    cab = " | ".join(t.center(w) for t, w in zip(titulos, larg))
    linhas = [cab, "-+-".join("-" * w for w in larg)]
    for v in valoracoes(vs):
        cel = [_vf(v[n]) for n in vs] + [_vf(avaliar(c, v)) for c in colunas]
        linhas.append(" | ".join(c.center(w) for c, w in zip(cel, larg)))
    return "\n".join(linhas)


def tabela_completa(f, vs=None):
    """Tabela com uma coluna para cada subfórmula, como se faz no caderno."""
    cols = subformulas(f)
    if not cols:  # fórmula atômica
        cols = [f]
    return tabela(cols, vs)
