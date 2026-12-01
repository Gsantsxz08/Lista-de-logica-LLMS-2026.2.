# Lista 2 de Lógica (AB2, 2026.2): sistemas em Python

Implementação das duas questões da lista do prof. Evandro Costa, feita com apoio de LLM
(ver `docs/INTERACOES_LLM.md`). Só biblioteca padrão do Python 3.10+ (testado no 3.13).

## Como rodar

```
python3 main.py                  # menu interativo
python3 main.py demo             # roda todos os exemplos (saída em docs/exemplos_de_execucao.txt)
python3 main.py equiv "P -> Q" "~Q -> ~P"
python3 main.py fnc  "P <-> Q"
python3 main.py fnd  "P <-> Q"
python3 main.py sat  "(P v Q) & (~P v R)" --dimacs saida.cnf
python3 main.py argumento exemplos/argumentos.txt
python3 -m unittest discover -s tests -v     # 14 testes automáticos
```

Símbolos: `~` não, `&` e, `v` ou, `->` implica (também `→` e `®`), `<->` se e somente se.
Variáveis em MAIÚSCULAS. Precedência: ¬ > ∧ > ∨ > → > ↔.

## O que cada questão faz e onde está

| Item | O que faz | Arquivo |
|---|---|---|
| 1(i) | Equivalência de duas sentenças, por **álgebra** (leis nomeadas, passo a passo) e por **tabela-verdade**; compara os dois métodos | `logica/algebra.py`, `logica/tabela_verdade.py` |
| 1(ii) | FNC por reescrita: elimina ↔ e →, De Morgan, dupla negação, distributividade, simplificações | `logica/algebra.py` |
| 1(iii) | FND pelo mesmo motor, com a distributividade dual | `logica/algebra.py` |
| 1(iv) | Satisfatibilidade da FNC de 1(ii) com **DPLL** (propagação unitária, literal puro, decisão, backtracking) | `logica/sat.py` |
| 2(i) | Tradução de argumento em português para lógica proposicional (tradutor por regras) | `logica/traducao.py` |
| 2(ii) | Dedução natural com MP, MT, SH, SD, ∧I e ∧E | `logica/deducao.py` |
| 2(iii) | Consequência lógica pelos dois teoremas (condicional é tautologia; premissas ∧ ¬conclusão é insatisfatível) | `logica/consequencia.py` |

## Ideias principais (para explicar)

1. **Fórmulas** são uma árvore imutável; `And`/`Or` guardam uma tupla de argumentos (n-ários).
2. **Álgebra**: cada passo aplica **uma** lei da tabela de equivalências e é impresso com o nome da lei.
   O motor procura o primeiro lugar da fórmula onde alguma regra casa, aplica e repete.
   Ordem: eliminar ↔/→, empurrar ¬ para os átomos (De Morgan), simplificar, distribuir.
3. **Equivalência algébrica**: leva A e B à FNC. Se as FNC são iguais, A ≡ B. Se diferem, expande cada
   cláusula a todas as variáveis (FNC plena, que é única por função booleana). Se ainda diferem,
   as sentenças não são equivalentes e a cláusula que sobra dá a valoração que as separa.
4. **DPLL** é o mesmo algoritmo do seminário de SAT, agora sobre a FNC gerada em 1(ii).
   `--dimacs` exporta a FNC para o solver em C (conferido nos exemplos: os dois respondem igual).
5. **Dedução natural**: fecho por rodadas. A cada rodada aplica as 6 regras a todas as linhas; no fim
   mantém só as linhas usadas na conclusão. Só vale o que está na lista (sem dupla negação implícita).
6. **Incompletude**: com só essas 6 regras, argumentos válidos podem ficar sem prova (ex.: prova por casos,
   `P ∨ Q, P → R, Q → R ⊢ R`). O sistema avisa e usa os teoremas de 2(iii) para decidir.

## Frases com conjugação diferente e dupla negação

- Antes das premissas, uma linha `= eu estudar | estudarei` declara que as duas frases são a **mesma proposição**
  (veja `exemplos/meus_argumentos.txt`). Sem isso, "estudar" e "estudarei" viram letras diferentes.
- Se um argumento não sai só com as 6 regras, o sistema tenta de novo com a regra extra **Dupla negação**
  (¬¬A ≡ A) e avisa claramente que ela foi usada (ela não está entre as 6 da lista).

## Limitações assumidas

- O tradutor de 2(i) cobre um subconjunto controlado do português (lista no topo de `logica/traducao.py`).
  Frases com "e"/"ou" dentro de um nome precisam de `[colchetes]`. "Não molha" e "a rua molha" são
  proposições diferentes, a menos que a frase repita o mesmo texto ("a rua não molha").
- A FNC plena (passo 3 da equivalência) é limitada a 10 variáveis; acima disso, use a tabela-verdade.
- Não há LLM em tempo de execução: o "assistente" aparece só no desenvolvimento (documentado em `docs/`).
