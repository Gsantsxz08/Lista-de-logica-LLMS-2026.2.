# Documentação das interações com LLM (exigida na Obs1 da lista)

**Ferramenta:** Claude (Anthropic), modelo Claude Sonnet 5.5, via Claude Code.
**Estilo:** o aluno delegou a maior parte da implementação ao LLM e ficou com uma parte pequena
(conferência com o caderno, exemplos próprios e esta documentação). Esta página registra isso como foi.

## Interação 1: pedido inicial (30/11/2026)

**Prompt do aluno (resumo fiel):** anexou o PDF da lista e pediu que o Claude fizesse o trabalho, explicasse
o que fez e deixasse uma parte para o aluno (cerca de 95% LLM e 5% aluno, por falta de tempo), em Java ou
Python à escolha do Claude. Informou que o professor exige o uso de LLMs.

**Decisões do Claude (o aluno não participou delas):**

| Decisão | Motivo |
|---|---|
| Python, só biblioteca padrão | roda em qualquer máquina sem instalar nada |
| Fórmulas como árvore imutável com `And`/`Or` n-ários | simplifica associatividade e as regras de reescrita |
| Álgebra por reescrita, uma lei nomeada por passo | a lista pede verificação "algebricamente, usando a tabela de equivalências" |
| Equivalência algébrica: FNC das duas e, se diferirem, FNC plena | a FNC simplificada não é única; a FNC plena é, então o método decide de verdade |
| DPLL em Python para 1(iv), com exportação DIMACS | mesma ideia do seminário de SAT; o solver em C do seminário serve de conferência |
| Dedução natural por fecho em rodadas, só com as 6 regras | prova curta e sem regras fora da lista |
| Tradutor por regras (sem IA em execução) | resultado previsível e explicável; limitações documentadas no README |
| Os "2 teoremas" de 2(iii) assumidos como condicional-tautologia e premissas∧¬conclusão-insatisfatível | são os enunciados usuais; conferido pelo aluno com o caderno |
| Testes automáticos contra força bruta (14 testes) | confirmar que FNC, FND, DPLL, equivalência e dedução estão corretos |

**Resultado:** código em `logica/`, `main.py`, `tests/`, `exemplos/` e a documentação em `README.md` e `docs/`.

**Verificações feitas pelo Claude:** os 14 testes passam; as saídas do DPLL em Python coincidiram com as do
solver em C (`sat.c`) nos dois exemplos conferidos; a dedução natural nunca provou um argumento inválido nos
testes aleatórios (correção); os dois teoremas sempre concordaram.

**Limitação encontrada e documentada:** com só as 6 regras, o argumento `P ∨ Q, P → R, Q → R ⊢ R` é válido mas
não tem prova (sistema incompleto). O sistema mostra isso em vez de falhar.

## Interação 2: execução dos argumentos do aluno (30/11/2026, noite)

**Prompt do aluno (resumo fiel):** informou que conferiu a tabela de leis e os dois teoremas (corretos), enviou 3
argumentos escritos por ele e pediu que o Claude rodasse os testes e os argumentos, porque o terminal dele não
reconhecia o comando do Python.

**O que o Claude fez:** rodou os 14 testes (todos passaram) e os 3 argumentos do aluno. A primeira execução os
classificou como inválidos porque o tradutor tratava "estudar" e "estudarei" como proposições diferentes. O
Claude corrigiu isso com linhas `= frase A | frase B` (mesma proposição), fez o tradutor ignorar "Mas" no início da
frase e acrescentou a regra extra de dupla negação (sinalizada como fora das 6) à dedução. Depois dessas mudanças
os 3 argumentos saíram válidos. A saída está em `docs/saida_argumentos_do_aluno.txt`.

## Contribuição do aluno

- Pedido feito ao Claude: Pedi ao Claude que verificasse o documento e a permissão de seu uso, e pedi que fizesse 95% do trabalho (código, casos testes, etc) e deixasse as conferências e execuções para mim.

- Conferência da tabela de equivalências: De acordo com o slide da parte 1 do curso, fornecido no classroom da turma, nada mudou e está tudo correto, exceto que no slide fornecido não há a nomeação exata das equivalências, ainda assim, consegui identificar todas.

- Conferência dos 2 teoremas de consequência lógica: Os teoremas estão corretos, entretanto, não lembrava da forma de escrita utilizada e tive de reaprendê-las.

- Argumentos escritos por mim (as linhas `= frase A | frase B` do arquivo `exemplos/meus_argumentos.txt` foram acrescentadas depois pelo Claude, para o tradutor entender que conjugações diferentes são a mesma proposição; as frases são minhas):

Se eu estudar, então não serei reprovado em álgebra.
Se eu não jogar tênis de mesa, então estudarei.
Mas fui reprovado em álgebra.
Logo, joguei tênis de mesa.

Se eu treino, fico forte.
Treinei.
Logo, Fiquei forte.

Se o programa falhar, a compilação está errada.
O programa falhou.
Logo, a compilação está errada.

- Testes que rodei no meu computador: Não consegui rodar, porque o meu terminal Linux não reconhecia o comando do Python (o projeto não tem outras dependências). Pedi ao Claude que rodasse os testes e os meus argumentos: 14 testes, todos OK, e os 3 argumentos saíram válidos (resultados em `docs/resultado_dos_testes.txt` e `docs/saida_argumentos_do_aluno.txt`).

- O que aprendi / o que ficou difícil: Aprendi algumas implementações de Python e sua estrutura que é diferente de c, e reaprendi a forma como o claude escreveu os teoremas, visto que no slide estava por ex: (P v 1) é uma tautologia. / a única dificuldade foi não conseguir rodar no meu terminal, pois o comando do Python não era reconhecido.

## Resumo de contribuições

| Parte | Claude | Aluno |
|---|---|---|
| Projeto, código, testes, README | tudo | revisão e conferência |
| Tabela de leis e enunciados dos teoremas | primeira versão | conferência com o caderno |
| Exemplos de argumentos | 7 exemplos em `exemplos/argumentos.txt` | 3 argumentos próprios |
| Este documento | estrutura e registro das interações 1 e 2 | seção "Contribuição do aluno" |
