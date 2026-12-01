"""Testes automáticos: cada módulo é conferido contra força bruta (tabela-verdade).

Rodar:  python3 -m unittest discover -s tests -v
"""
import os
import random
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from logica.algebra import (clausulas, derivar_fnc, derivar_fnd,
                            equivalencia_algebrica, termos)
from logica.consequencia import teorema1, teorema2
from logica.deducao import derivar
from logica.formulas import And, Iff, Imp, Not, Or, Var, avaliar, mostrar, variaveis
from logica.parser import ErroDeSintaxe, ler
from logica.sat import dpll, resolver
from logica.tabela_verdade import (equivalentes_por_tabela, satisfazivel_por_tabela,
                                   valoracoes)
from logica.traducao import traduzir


def aleatoria(rnd, prof, vs="PQRS"):
    if prof == 0 or rnd.random() < 0.2:
        return Var(rnd.choice(vs))
    t = rnd.choice(["not", "and", "or", "imp", "iff"])
    if t == "not":
        return Not(aleatoria(rnd, prof - 1, vs))
    a, b = aleatoria(rnd, prof - 1, vs), aleatoria(rnd, prof - 1, vs)
    return {"and": And((a, b)), "or": Or((a, b)), "imp": Imp(a, b), "iff": Iff(a, b)}[t]


class TestParser(unittest.TestCase):
    def test_precedencia(self):
        self.assertEqual(ler("~P & Q v R -> S"), Imp(Or((And((Not(Var("P")), Var("Q"))), Var("R"))), Var("S")))

    def test_simbolos_equivalentes(self):
        self.assertEqual(ler("P ® Q"), ler("P -> Q"))
        self.assertEqual(ler("¬P ∧ Q ∨ R"), ler("~P & Q v R"))

    def test_erros(self):
        for ruim in ["", "P &", "(P v Q", "p -> q", "P Q"]:
            with self.assertRaises(ErroDeSintaxe):
                ler(ruim)

    def test_ida_e_volta(self):
        rnd = random.Random(1)
        for _ in range(200):
            f = aleatoria(rnd, 4)
            self.assertTrue(equivalentes_por_tabela(f, ler(mostrar(f)))[0])


class TestAlgebra(unittest.TestCase):
    def test_fnc_fnd_equivalentes_e_no_formato(self):
        rnd = random.Random(2)
        for _ in range(300):
            f = aleatoria(rnd, 4)
            c, _ = derivar_fnc(f)
            d, _ = derivar_fnd(f)
            self.assertTrue(equivalentes_por_tabela(f, c)[0], mostrar(f))
            self.assertTrue(equivalentes_por_tabela(f, d)[0], mostrar(f))
            clausulas(c)   # não pode levantar erro: só ∧ de ∨ de literais
            termos(d)

    def test_equivalencia_algebrica_igual_a_tabela(self):
        rnd = random.Random(3)
        for _ in range(300):
            a, b = aleatoria(rnd, 3, "PQR"), aleatoria(rnd, 3, "PQR")
            esperado = equivalentes_por_tabela(a, b)[0]
            obtido, _ = equivalencia_algebrica(a, b)
            self.assertEqual(obtido, esperado, f"{mostrar(a)}  vs  {mostrar(b)}")

    def test_leis_classicas(self):
        pares = [("P -> Q", "~Q -> ~P"), ("~(P & Q)", "~P v ~Q"), ("P <-> Q", "(P -> Q) & (Q -> P)"),
                 ("P & (Q v R)", "(P & Q) v (P & R)"), ("P -> (Q -> R)", "(P & Q) -> R")]
        for a, b in pares:
            self.assertTrue(equivalencia_algebrica(ler(a), ler(b))[0], (a, b))


class TestSat(unittest.TestCase):
    def test_dpll_contra_forca_bruta(self):
        rnd = random.Random(4)
        for _ in range(400):
            f = aleatoria(rnd, 4)
            ok, modelo, fnc, _ = resolver(f)
            self.assertEqual(ok, satisfazivel_por_tabela(f), mostrar(f))
            if ok:   # o modelo parcial vale para qualquer completação
                livres = [v for v in variaveis(f) if v not in modelo]
                for extra in valoracoes(livres):
                    self.assertTrue(avaliar(f, {**modelo, **extra}))

    def test_vazio(self):
        self.assertEqual(dpll([])[0], True)
        self.assertEqual(dpll([frozenset()])[0], False)


class TestArgumentos(unittest.TestCase):
    def traduz(self, txt):
        _, _, ps, c, _ = traduzir(txt)
        return ps, c

    def test_traducao(self):
        ps, c = self.traduz("Se chove, então a rua molha.\nChove.\nLogo, a rua molha.")
        self.assertEqual([mostrar(p) for p in ps] + [mostrar(c)], ["P → Q", "P", "Q"])
        ps, c = self.traduz("A rua molha se chove.\nA rua não molha.\nLogo, não chove.")
        self.assertEqual([mostrar(p) for p in ps] + [mostrar(c)], ["P → Q", "¬Q", "¬P"])
        ps, c = self.traduz("Chove ou neva, e faz frio.\nLogo, faz frio.")
        self.assertEqual(mostrar(ps[0]), "(P ∨ Q) ∧ R")
        ps, c = self.traduz("Nem chove nem neva.\nLogo, não chove.")
        self.assertEqual(mostrar(ps[0]), "¬P ∧ ¬Q")

    def test_negacao_reusa_proposicao(self):
        _, _, ps, c, dic = traduzir("Se o mercado cai, o dólar sobe.\nO dólar não sobe.\nLogo, o mercado não cai.")
        self.assertEqual(len(dic), 2)
        self.assertEqual(mostrar(ps[1]), "¬Q")

    def test_dedução_correta_e_teoremas_concordam(self):
        rnd = random.Random(5)
        for _ in range(400):
            ps = [aleatoria(rnd, 2, "PQR") for _ in range(rnd.randint(1, 3))]
            c = aleatoria(rnd, 2, "PQR")
            v1, _ = teorema1(ps, c)
            v2, _ = teorema2(ps, c)
            self.assertEqual(v1, v2)
            provado, _ = derivar(ps, c)
            if provado:
                self.assertTrue(v1, "a dedução provou algo inválido (correção violada)")

    def test_regras(self):
        casos = {"P -> Q, P": "Q", "P -> Q, ~Q": "~P", "P -> Q, Q -> R": "P -> R",
                 "P v Q, ~P": "Q", "P, Q": "P & Q", "P & Q": "Q"}
        for ps, c in casos.items():
            ok, _ = derivar([ler(x) for x in ps.split(", ")], ler(c))
            self.assertTrue(ok, (ps, c))

    def test_incompletude_conhecida(self):
        ps = [ler("P v Q"), ler("P -> R"), ler("Q -> R")]
        self.assertTrue(teorema1(ps, ler("R"))[0])
        self.assertFalse(derivar(ps, ler("R"))[0])


if __name__ == "__main__":
    unittest.main()
