# Parte do aluno (≈ 5%): faça antes de entregar

São tarefas pequenas, mas só você pode fazê-las, porque dependem do seu caderno e das aulas.
Marque conforme for fazendo e registre em `docs/INTERACOES_LLM.md` o que realmente fez.

- [ ] **1. Conferir a tabela de equivalências (10 min).** Abra `logica/algebra.py`, dicionário `LEIS`
      (topo do arquivo). Compare com a tabela da aula: renomeie as leis para os nomes do professor
      e acrescente alguma que a aula tenha e falte aqui. Rode `python3 main.py fnc "P <-> Q"` e veja os nomes mudarem.
- [ ] **2. Conferir os dois teoremas de consequência lógica (5 min).** Eles estão no topo de
      `logica/consequencia.py`. Foram assumidos como "condicional é tautologia" e "premissas ∧ ¬conclusão é
      insatisfatível". Se o caderno enunciar diferente, corrija o texto (ou me peça a mudança).
- [ ] **3. Escrever 3 argumentos seus (15 min).** Use `exemplos/meus_argumentos.txt` como modelo. Pegue
      argumentos da aula ou da lista, em português, e rode `python3 main.py argumento <arquivo>`.
      Cole as saídas em `docs/exemplos_de_execucao.txt` (no fim do arquivo).
- [ ] **4. Preencher a seção "Contribuição do aluno" em `docs/INTERACOES_LLM.md` (10 min).**
      Escreva com suas palavras o que pediu, o que decidiu e o que aprendeu. O professor pediu que as
      contribuições fiquem claras, então registre só o que de fato fez.
- [ ] **5. Rodar tudo uma vez** (`python3 -m unittest discover -s tests` e `python3 main.py demo`) e
      conferir que funciona no seu computador.
- [ ] **6. Ler o README ("Ideias principais")** e ser capaz de explicar cada item em voz alta.
