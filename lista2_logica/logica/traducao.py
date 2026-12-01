"""Tradução de argumentos em português para a lógica proposicional.

É um tradutor por regras (sem IA em tempo de execução) para um subconjunto
controlado do português. Reconhece:
    se A, então B | se A, B | B, se A | B se A | A somente se B | A implica B
    A se e somente se B
    A e B | A mas B | A, porém B
    A ou B | ou A ou B (ou exclusivo) | nem A nem B
    não A | não é verdade que A | é falso que A
Conclusão: frase iniciada por "logo", "portanto", "assim", "∴"... (senão, a última).
Dica: texto entre [colchetes] vira uma proposição atômica inteira.
Frases com conjugação diferente (estudar / estudarei) são proposições diferentes, a menos que
você declare, antes das premissas, uma linha "= eu estudar | estudarei" (mesma proposição).
"""
import re

from .formulas import And, Iff, Imp, Not, Or, Var

LETRAS = "PQRSTUWXYZ"
_MARCA = re.compile(r"^(?:logo|portanto|assim|consequentemente|por conseguinte|por isso|"
                    r"conclui-se que|conclusão:?|∴)\s*,?\s*(.+)$", re.I)
_NEG_PREF = re.compile(r"^(?:não é verdade que|não é o caso que|é falso que|não ocorre que)\s+(.+)$", re.I)


class Tradutor:
    def __init__(self):
        self.atomos = {}      # chave normalizada -> (letra, texto de exibição)
        self.protegidos = []
        self.alias = {}       # chave de uma frase -> chave da frase "canônica" (linhas "= A | B")

    @staticmethod
    def _chave(txt):
        return " ".join(p for p in txt.strip(" ,;.").lower().split() if p not in ("não", "nao"))

    def _registrar_alias(self, linha):
        frases = [f for f in linha.lstrip("=").split("|") if f.strip()]
        canonica = self._chave(frases[0])
        for f in frases[1:]:
            self.alias[self._chave(f)] = canonica

    # ---- proposições atômicas
    def _letra(self):
        n = len(self.atomos)
        return LETRAS[n] if n < len(LETRAS) else f"P{n - len(LETRAS) + 1}"

    def _atomo(self, txt):
        txt = txt.strip(" ,;.")
        txt = re.sub(r"§(\d+)§", lambda m: self.protegidos[int(m.group(1))], txt)
        palavras = txt.split()
        nao = sum(1 for p in palavras if p.lower() in ("não", "nao"))
        base = [p for p in palavras if p.lower() not in ("não", "nao")]
        chave = self.alias.get(" ".join(base).lower(), " ".join(base).lower())
        if chave not in self.atomos:
            self.atomos[chave] = (self._letra(), " ".join(base))
        v = Var(self.atomos[chave][0])
        return Not(v) if nao % 2 else v

    # ---- gramática
    def frase(self, s):
        s = re.sub(r"\[([^\]]+)\]", lambda m: self._proteger(m.group(1)), s.strip().strip(".;!? "))
        s = re.sub(r"^(?:mas|porém|contudo|todavia|e)\s+", "", s, flags=re.I)   # conectivo solto no início da frase
        return self._p(s)

    def _proteger(self, t):
        self.protegidos.append(t)
        return f"§{len(self.protegidos) - 1}§"

    def _p(self, s):
        s = s.strip(" ,;")
        fl = re.I
        if (p := re.split(r"\s+(?:se e somente se|sse)\s+", s, flags=fl)) and len(p) == 2:
            return Iff(self._p(p[0]), self._p(p[1]))
        if m := re.match(r"^(?:se|caso)\s+(.+?),?\s+então\s+(.+)$", s, fl):
            return Imp(self._p(m[1]), self._p(m[2]))
        if m := re.match(r"^(?:se|caso|quando|sempre que)\s+(.+?),\s+(.+)$", s, fl):
            return Imp(self._p(m[1]), self._p(m[2]))
        if m := re.match(r"^(.+?),?\s+(?:somente se|apenas se|só se)\s+(.+)$", s, fl):
            return Imp(self._p(m[1]), self._p(m[2]))
        if m := re.match(r"^(.+?),?\s+(?:se|quando|sempre que|caso)\s+(.+)$", s, fl):
            return Imp(self._p(m[2]), self._p(m[1]))
        if m := re.match(r"^(.+?)\s+implica(?:\s+que)?\s+(.+)$", s, fl):
            return Imp(self._p(m[1]), self._p(m[2]))
        if m := re.match(r"^ou\s+(.+?),?\s+ou\s+(.+)$", s, fl):
            a, b = self._p(m[1]), self._p(m[2])
            return And((Or((a, b)), Not(And((a, b)))))
        for sep, op in ((r",\s+ou\s+", Or), (r",\s+(?:e|mas|porém|contudo|todavia)\s+", And),
                        (r"\s+ou\s+", Or), (r"\s+(?:e|mas|porém|contudo|todavia)\s+", And)):
            partes = re.split(sep, s, flags=fl)
            if len(partes) > 1:
                return op(tuple(self._p(x) for x in partes))
        if m := re.match(r"^nem\s+(.+?),?\s+nem\s+(.+)$", s, fl):
            return And((Not(self._p(m[1])), Not(self._p(m[2]))))
        if m := _NEG_PREF.match(s):
            return Not(self._p(m[1]))
        return self._atomo(s)

    # ---- argumento completo
    def argumento(self, texto):
        frases = []
        for linha in texto.splitlines():
            if linha.strip().startswith("="):       # "= frase A | frase B": mesma proposição
                self._registrar_alias(linha)
                continue
            for f in re.split(r"(?<=[.!?;])\s+", linha.strip()):
                if f.strip():
                    frases.append(f.strip())
        if len(frases) < 2:
            raise ValueError("Informe ao menos uma premissa e uma conclusão.")
        marcada = [i for i, f in enumerate(frases) if _MARCA.match(f)]
        ic = marcada[0] if marcada else len(frases) - 1
        concl = _MARCA.match(frases[ic])
        concl_txt = concl[1] if concl else frases[ic]
        premissas = [f for i, f in enumerate(frases) if i != ic]
        ps = [self.frase(p) for p in premissas]
        c = self.frase(concl_txt)
        return premissas, concl_txt, ps, c

    def dicionario(self):
        return {letra: txt for letra, txt in self.atomos.values()}


def traduzir(texto):
    """Devolve (premissas_texto, conclusao_texto, premissas, conclusao, dicionario)."""
    t = Tradutor()
    pt, ct, ps, c = t.argumento(texto)
    return pt, ct, ps, c, t.dicionario()
