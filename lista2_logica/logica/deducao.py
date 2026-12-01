"""Dedução natural com as 6 regras da lista: MP, MT, SH, SD, ∧I e ∧E.

O método é um fecho por rodadas: a cada rodada aplica todas as regras às linhas
já obtidas. Assim a primeira prova encontrada tende a ser a mais curta.
Só entram regras da lista; nada de dupla negação implícita.
Observação: com só essas 6 regras o sistema é INCOMPLETO. Um argumento pode ser
válido e mesmo assim não ter prova aqui (ex.: prova por casos).
"""
from .formulas import And, Imp, Not, Or, conj, mostrar


def _sd(o, conhecidas):
    """Silogismo disjuntivo: de A∨B∨... e ¬A tira o que sobra."""
    for i, a in enumerate(o.args):
        if Not(a) in conhecidas:
            resto = o.args[:i] + o.args[i + 1:]
            yield conj(resto), (o, Not(a))


def derivar(premissas, conclusao, max_rodadas=30, dupla_neg=False):
    """Devolve (provado?, linhas) onde linhas = [(formula, regra, refs)] já só com o necessário.

    dupla_neg=True acrescenta a regra extra ¬¬A ≡ A (fora das 6 da lista), usada em MT/SD quando
    a negação cai sobre uma negação. O resultado deixa claro em que linhas ela foi usada."""
    info = {}   # fórmula -> (regra, refs)
    ordem = []

    def add(f, regra, refs=()):
        if f not in info:
            info[f] = (regra, tuple(refs))
            ordem.append(f)
            return True
        return False

    for p in premissas:
        add(p, "Premissa")

    def pode_construir(alvo):
        return alvo in info or (isinstance(alvo, And) and all(pode_construir(a) for a in alvo.args))

    def construir(alvo):
        if alvo in info:
            return
        for a in alvo.args:
            construir(a)
        add(alvo, "Introdução do ∧", alvo.args)

    for _ in range(max_rodadas):
        if conclusao in info:
            break
        antes = len(ordem)
        base = list(ordem)
        if dupla_neg:
            for f in base:
                if isinstance(f, Not) and isinstance(f.arg, Not):
                    add(f.arg.arg, "Dupla negação (regra extra)", (f,))
                if isinstance(f, Imp) and isinstance(f.dir, Not) and f.dir.arg in info:
                    add(Not(f.dir), "Dupla negação (regra extra)", (f.dir.arg,))   # A ⊢ ¬¬A
        for f in base:
            if isinstance(f, Imp):
                if f.esq in info:
                    add(f.dir, "MP", (f, f.esq))
                if Not(f.dir) in info:
                    add(Not(f.esq), "MT", (f, Not(f.dir)))
                for g in base:
                    if isinstance(g, Imp) and g.esq == f.dir and f.esq != g.dir:
                        add(Imp(f.esq, g.dir), "SH", (f, g))
            elif isinstance(f, Or):
                for novo, refs in _sd(f, info):
                    add(novo, "SD", refs)
            elif isinstance(f, And):
                for a in f.args:
                    add(a, "Eliminação do ∧", (f,))
        # ∧I: só quando serve de antecedente de um condicional ou é a própria conclusão
        alvos = [f.esq for f in ordem if isinstance(f, Imp) and isinstance(f.esq, And)]
        if isinstance(conclusao, And):
            alvos.append(conclusao)
        for alvo in alvos:
            if pode_construir(alvo):
                construir(alvo)
        if len(ordem) == antes:
            break

    if conclusao not in info:
        return False, [(f, *info[f]) for f in ordem]
    # mantém só as linhas usadas na prova da conclusão
    usadas, pilha = set(), [conclusao]
    while pilha:
        f = pilha.pop()
        if f in usadas:
            continue
        usadas.add(f)
        pilha.extend(info[f][1])
    return True, [(f, *info[f]) for f in ordem if f in usadas]


def texto_prova(linhas):
    num = {f: i + 1 for i, (f, _, _) in enumerate(linhas)}
    out = []
    for i, (f, regra, refs) in enumerate(linhas):
        just = regra + (" " + ", ".join(str(num[r]) for r in refs) if refs else "")
        out.append(f"   {i + 1:>2}. {mostrar(f):<34} {just}")
    return "\n".join(out)
