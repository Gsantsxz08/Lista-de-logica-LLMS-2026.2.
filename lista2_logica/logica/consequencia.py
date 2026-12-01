"""Consequência lógica  P1, ..., Pn ⊨ Q  pelos dois teoremas.

ATENÇÃO (confirmar com o caderno): os enunciados abaixo são os teoremas usuais.

  Teorema 1:  P1,...,Pn ⊨ Q   sse   (P1 ∧ ... ∧ Pn) → Q  é uma tautologia.
  Teorema 2:  P1,...,Pn ⊨ Q   sse   P1 ∧ ... ∧ Pn ∧ ¬Q  é insatisfatível (contradição).
"""
from .formulas import And, Imp, Not, conj, mostrar, variaveis
from .sat import resolver
from .tabela_verdade import classificar, tabela


def _vars(premissas, conclusao):
    return sorted({n for f in list(premissas) + [conclusao] for n in variaveis(f)})


def teorema1(premissas, conclusao):
    """Devolve (válido?, linhas de texto)."""
    cond = Imp(conj(premissas), conclusao)
    vs = _vars(premissas, conclusao)
    classe = classificar(cond)
    L = [f"Teorema 1: o argumento é válido sse (P1 ∧ ... ∧ Pn) → Q é tautologia.",
         f"   (P1 ∧ ... ∧ Pn) → Q  =  {mostrar(cond)}",
         tabela(list(premissas) + [conclusao, cond], vs, limite=128),
         f"   Classificação do condicional: {classe}."]
    valido = classe == "tautologia"
    L.append("   Logo o argumento é " + ("VÁLIDO." if valido else "INVÁLIDO (o condicional tem linha F)."))
    return valido, L


def teorema2(premissas, conclusao):
    """Devolve (válido?, linhas de texto)."""
    conjunto = And(tuple(premissas) + (Not(conclusao),))
    vs = _vars(premissas, conclusao)
    classe = classificar(conjunto)
    L = [f"Teorema 2: o argumento é válido sse P1 ∧ ... ∧ Pn ∧ ¬Q é insatisfatível.",
         f"   P1 ∧ ... ∧ Pn ∧ ¬Q  =  {mostrar(conjunto)}",
         tabela(list(premissas) + [Not(conclusao), conjunto], vs, limite=128),
         f"   Classificação da conjunção: {classe}."]
    sat, modelo, fnc, _ = resolver(conjunto)
    L.append(f"   Conferência com o SAT solver (DPLL) sobre a FNC {mostrar(fnc)}: "
             + ("satisfazível" if sat else "insatisfazível") + ".")
    valido = not sat
    if sat:
        L.append("   Contraexemplo (premissas V e conclusão F): "
                 + ", ".join(f"{n}={'V' if v else 'F'}" for n, v in sorted(modelo.items())) + " (variáveis ausentes: qualquer valor).")
    L.append("   Logo o argumento é " + ("VÁLIDO." if valido else "INVÁLIDO."))
    return valido, L
