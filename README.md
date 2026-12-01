# Propositional Logic Toolkit

[Português](README.pt-BR.md)

A command-line toolkit, written in pure Python, that works with propositional logic. It checks equivalence of
formulas, converts them to normal forms, decides satisfiability with a DPLL SAT solver, translates simple
Portuguese arguments into formulas, and verifies argument validity by natural deduction and by logical
consequence.

It was built for a university logic course (Lista 2, AB2, 2026.2). Every step it prints is meant to be readable,
so the output can be checked by hand.

## Features

| Task | What it does | Module |
|---|---|---|
| Equivalence | Decides whether two formulas are equivalent, algebraically (named equivalence laws, step by step) and with a truth table, then cross-checks the two methods | `logica/algebra.py`, `logica/tabela_verdade.py` |
| CNF | Converts any formula to Conjunctive Normal Form by rewriting | `logica/algebra.py` |
| DNF | Converts any formula to Disjunctive Normal Form with the dual distribution rule | `logica/algebra.py` |
| SAT | Checks satisfiability of the CNF with DPLL (unit propagation, pure literals, branching, backtracking); can export DIMACS | `logica/sat.py` |
| Translation | Translates arguments written in Portuguese into propositional logic (rule-based, controlled subset of the language) | `logica/traducao.py` |
| Natural deduction | Proves validity with Modus Ponens, Modus Tollens, Hypothetical Syllogism, Disjunctive Syllogism, ∧-Introduction and ∧-Elimination | `logica/deducao.py` |
| Logical consequence | Checks validity with both theorems: the conditional is a tautology, and premises ∧ ¬conclusion is unsatisfiable | `logica/consequencia.py` |

## Requirements

Python 3.10 or newer. No third-party packages.

## Quick start

```
python main.py                      # interactive menu
python main.py demo                 # run every example
python main.py equiv "P -> Q" "~Q -> ~P"
python main.py fnc "P <-> Q"
python main.py fnd "P <-> Q"
python main.py sat "(P v Q) & (~P v R)" --dimacs out.cnf
python main.py argumento exemplos/argumentos.txt
```

On Windows use `py` or `python` instead of `python3`.

Syntax: `~` not, `&` and, `v` or, `->` implies, `<->` if and only if. Variables are uppercase letters.
Precedence: ¬ > ∧ > ∨ > → > ↔.

## Example output

Equivalence of a conditional and its contrapositive, showing the algebraic derivation:

```
1) Levando A à FNC:
   P → Q
   ≡ ¬P ∨ Q                      [Implicação material]
2) Levando B à FNC:
   ¬Q → ¬P
   ≡ ¬¬Q ∨ ¬P                    [Implicação material]
   ≡ Q ∨ ¬P                      [Dupla negação]
   ≡ ¬P ∨ Q                      [Comutatividade]
3) As duas FNC são idênticas. Logo  A ≡ FNC ≡ B.
```

A natural deduction proof for the argument *If it rains, the street gets wet. It rains. Therefore the street
gets wet.* (written in Portuguese in `exemplos/argumentos.txt`):

```
    1. P → Q          Premissa
    2. P              Premissa
    3. Q              MP 1, 2
```

The program output is in Portuguese, since the course was taught in Portuguese.

## How it works

- **Formulas** are an immutable syntax tree. Conjunction and disjunction are n-ary, which makes associativity
  trivial and keeps the rewrite rules short.
- **Algebraic engine.** Each step applies exactly one named equivalence law at the first matching position of the
  formula and prints it. The order is: eliminate ↔ and →, push negations inward (De Morgan, double negation),
  simplify (idempotence, complement, identity, domination, absorption), then distribute.
- **Algebraic equivalence.** Both formulas are reduced to simplified CNF. If these are equal the formulas are
  equivalent. If not, each clause is expanded to all variables (the full CNF, which is unique for a Boolean
  function). If those still differ, the formulas are not equivalent, and the leftover clause yields a valuation
  that tells them apart.
- **DPLL.** Unit propagation, pure-literal elimination and branching with backtracking over the CNF clauses.
  The DIMACS export lets the same formula be run on any external solver; results were cross-checked against a
  separate solver written in C.
- **Natural deduction** is a round-based closure: each round applies all six rules to every known line, and the
  final proof keeps only the lines that lead to the conclusion. The system is intentionally incomplete (these six
  rules cannot prove, for example, a proof by cases), and it says so when that happens. If an argument needs
  double negation, which is not among the six rules, the program retries with it and flags that it did so.

## Testing

```
python -m unittest discover -s tests -v
```

14 tests. Most compare the implementation against brute force on randomly generated formulas: CNF and DNF are
equivalent to the input, DPLL agrees with a truth table, the algebraic equivalence verdict matches the truth
table, the two logical consequence theorems always agree, and natural deduction never proves an invalid argument.

## Limitations

- The Portuguese translator covers a controlled subset of the language. Different conjugations of the same idea
  (for example "estudar" and "estudarei") are separate propositions unless declared the same with a line such as
  `= eu estudar | estudarei`. Text in `[brackets]` is treated as one atomic proposition.
- The full-CNF step of the algebraic equivalence check is limited to 10 variables. Use the truth table beyond that.
- The DPLL solver is a teaching implementation, not a competitive solver: it has no clause learning and uses a
  fixed branching order.

## Project layout

```
main.py                 command-line interface and interactive menu
logica/                 formulas, parser, truth tables, algebra, SAT, translation, deduction, consequence
tests/                  automated tests
exemplos/               example arguments
docs/                   run outputs and the log of LLM interactions
```

## Development note

This project was developed with the assistance of a large language model (Claude, by Anthropic), as the course
assignment required and asked to be documented. The LLM wrote most of the code. The student reviewed the
results, checked the equivalence-law table and the two consequence theorems against the course notes, and wrote
the sample arguments in `exemplos/meus_argumentos.txt`. The full record of the interactions and of who did what
is in [`docs/INTERACOES_LLM.md`](docs/INTERACOES_LLM.md).
