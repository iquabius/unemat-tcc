#!/usr/bin/env python3
"""glossario-no-latexdiff.py — marca no latexdiff os verbetes do glossário
pós-textual cuja descrição mudou.

    uso: latexdiff ... | bin/glossario-no-latexdiff.py VELHO.tex NOVO.tex

VELHO.tex e NOVO.tex são os glossario.tex dos dois lados (o de VELHO pode
não existir). O glossário entra no tcc.tex pelo \\loadglsentries{glossario}
do preâmbulo (ADR 0047), que o latexdiff --flatten não expande, e o latexdiff
não marca o preâmbulo: o pdflatex lia o glossario.tex do diretório em que
compila, e o verbete que mudou saía no PDF com o texto novo e sem marca.

Este filtro troca a linha do \\loadglsentries{glossario} da saída do
latexdiff pelos verbetes de NOVO.tex, e a descrição que mudou sai inteira
duas vezes: a velha em vermelho e a nova em azul, as cores do latexdiff,
só na cor, por escolha do autor: a marca por palavra poria o \\sout e o
\\uwave do estilo UNDERLINE em descrições com \\cite e \\enquote, o que
não se testou. O verbete novo sai com a descrição em azul, e o que saiu
continua definido, com ela em vermelho, para o \\DELgls do texto apagado
achar o rótulo; ele só aparece no glossário se o texto novo ainda o usar.
Só a description se marca: no name, a cor iria para o título do verbete,
no text e no plural, para cada uso no texto, e no sort, para a ordem.
Descrições que diferem só nos espaços contam como iguais. A marca chama o
\\dif@abre e o \\dif@fecha do bin/anotar-latexdiff.py, quando eles
existem, para a página do glossário, e a seguinte quando a descrição
continua nela, entrarem no PDF só com as páginas alteradas.

Os verbetes e as chaves se procuram numa cópia do glossário com os
comentários trocados por espaços, da mesma largura, e o texto se corta do
original: o \\newglossaryentry comentado e a chave num comentário não
contam. A linha com o tipo do glossário (\\loadglsentries[tipo]{glossario})
fica como está, com um aviso no stderr, porque os verbetes iriam para o
glossário principal.

Sem a linha na entrada, a saída é a entrada; sem NOVO.tex ou com uma chave
sem par num dos glossários, também, com um aviso no stderr, para o
latexdiff sair mesmo assim, com o glossário sem marca.
"""
import re
import sys
from collections import namedtuple
from pathlib import Path

LINHA = re.compile(r"^[ \t]*\\loadglsentries\{glossario\}.*\n?", re.M)
COM_TIPO = re.compile(r"^[ \t]*\\loadglsentries\[[^\]]*\]\{glossario\}", re.M)
ENTRADA = re.compile(r"\\newglossaryentry\s*\{([^{}]*)\}\s*\{")
DESCRICAO = re.compile(r"(?<![\w-])description\s*=\s*\{")
# As barras pares antes do % ficam; do % ao fim da linha é o comentário.
COMENTARIO = re.compile(r"(?<!\\)((?:\\\\)*)(%[^\n]*)")
# Para comparar, como o TeX lê: o comentário leva junto a quebra da linha e
# o recuo da seguinte, e "inter%" com "face" na linha de baixo é "interface".
COMENTARIO_LIDO = re.compile(r"(?<!\\)((?:\\\\)*)%[^\n]*(?:\n[ \t]*)?")

# Robustos, para o glossaries guardar a chamada e não a expansão dela. O
# \dif@abre e o \dif@fecha se chamam pelo nome inteiro, que a busca acha,
# e pelo \csname, porque o @ fora do \makeatletter não é letra.
MACROS = (
    "%DIF GLOSSARIO (bin/glossario-no-latexdiff.py)\n"
    "\\DeclareRobustCommand{\\DIFglsabre}{\\ifcsname dif@abre\\endcsname"
    "\\csname dif@abre\\endcsname\\fi}\n"
    "\\DeclareRobustCommand{\\DIFglsfecha}{\\ifcsname dif@fecha\\endcsname"
    "\\csname dif@fecha\\endcsname\\fi}\n"
    "\\DeclareRobustCommand{\\DIFglsdel}[1]{\\DIFglsabre"
    "{\\color{red}#1}\\DIFglsfecha}\n"
    "\\DeclareRobustCommand{\\DIFglsadd}[1]{\\DIFglsabre"
    "{\\color{blue}#1}\\DIFglsfecha}\n"
)
FIM = "%DIF FIM DO GLOSSARIO\n"

# Onde fica cada verbete no texto: [ini, fim) do \newglossaryentry inteiro
# e desc, o [ini, fim) do valor da description, ou None.
Verbete = namedtuple("Verbete", "ini fim desc")


def comentarios_em_branco(texto):
    """O texto com cada comentário trocado por espaços da mesma largura, para
    as posições valerem no original. O sem_comentarios() do
    bin/figura-no-latexdiff.py corta o comentário e muda as posições."""
    return COMENTARIO.sub(lambda m: m.group(1) + " " * len(m.group(2)), texto)


def fecha(texto, i):
    """O índice da chave que fecha a aberta em texto[i - 1]."""
    nivel = 1
    while i < len(texto):
        c = texto[i]
        if c == "\\":
            i += 2
            continue
        if c == "{":
            nivel += 1
        elif c == "}":
            nivel -= 1
            if nivel == 0:
                return i
        i += 1
    raise ValueError("chave sem fechar no glossário")


def descricao(texto, ini, fim):
    """O (início, fim) do valor da description no nível de cima de
    texto[ini:fim], ou None."""
    nivel = 0
    i = ini
    while i < fim:
        c = texto[i]
        if c == "\\":
            i += 2
            continue
        if c == "{":
            nivel += 1
        elif c == "}":
            nivel -= 1
        elif nivel == 0:
            m = DESCRICAO.match(texto, i)
            if m:
                return m.end(), fecha(texto, m.end())
        i += 1
    return None


def verbetes(texto):
    """{rótulo: Verbete}, achados em texto sem os comentários."""
    limpo = comentarios_em_branco(texto)
    achados = {}
    pos = 0
    while True:
        m = ENTRADA.search(limpo, pos)
        if not m:
            return achados
        fim = fecha(limpo, m.end())
        achados[m.group(1).strip()] = Verbete(
            m.start(), fim + 1, descricao(limpo, m.end(), fim))
        pos = fim + 1


def valor(texto, v):
    """O valor da description do verbete v em texto, ou None sem ela."""
    return texto[v.desc[0]:v.desc[1]] if v.desc else None


def mesmo(a, b):
    """Se a e b dizem o mesmo, lidos como o TeX os lê (COMENTARIO_LIDO) e
    com os espaços juntos."""
    def lido(texto):
        return " ".join(COMENTARIO_LIDO.sub(r"\1", texto).split())
    return lido(a) == lido(b)


def marcar(velho, novo):
    """Os verbetes de novo, com as descrições mudadas marcadas, e depois os
    que só velho tem."""
    antigos = verbetes(velho)
    atuais = verbetes(novo)
    partes = []
    pos = 0
    for rotulo, v in sorted(atuais.items(), key=lambda kv: kv[1].ini):
        if not v.desc:
            continue
        nova = valor(novo, v)
        a = antigos.get(rotulo)
        velha = valor(velho, a) if a else None
        if velha is not None and mesmo(velha, nova):
            continue
        marcada = "\\DIFglsadd{" + nova + "}"
        if velha is not None:
            marcada = "\\DIFglsdel{" + velha + "} " + marcada
        partes.append(novo[pos:v.desc[0]])
        partes.append(marcada)
        pos = v.desc[1]
    partes.append(novo[pos:])
    saidos = [r for r in antigos if r not in atuais]
    for rotulo in sorted(saidos, key=lambda r: antigos[r].ini):
        a = antigos[rotulo]
        trecho = velho[a.ini:a.fim]
        if a.desc:
            ini, fim = a.desc[0] - a.ini, a.desc[1] - a.ini
            trecho = (trecho[:ini] + "\\DIFglsdel{" + trecho[ini:fim] + "}"
                      + trecho[fim:])
        partes.append("\n%DIF verbete que saiu\n" + trecho + "\n")
    return "".join(partes)


def avisar(motivo):
    print(f"glossario-no-latexdiff.py: {motivo}; os verbetes ficam sem marca",
          file=sys.stderr)


def filtrar(tex, velho, novo):
    if COM_TIPO.search(tex):
        avisar("\\loadglsentries com o tipo do glossário")
    m = LINHA.search(tex)
    if not m:
        return tex
    if novo is None:
        avisar("sem o glossario.tex do lado novo")
        return tex
    try:
        corpo = marcar(velho or "", novo)
    except ValueError as erro:
        avisar(erro)
        return tex
    if not corpo.endswith("\n"):
        corpo += "\n"
    bloco = MACROS + corpo + FIM
    return tex[:m.start()] + bloco + tex[m.end():]


def ler(caminho):
    p = Path(caminho)
    return p.read_text(encoding="utf-8") if p.is_file() else None


def main(argv):
    if len(argv) != 3:
        print("uso: glossario-no-latexdiff.py VELHO.tex NOVO.tex <entrada",
              file=sys.stderr)
        return 2
    # Em utf-8 fora do locale, como o bin/figura-no-latexdiff.py do mesmo pipe.
    tex = sys.stdin.buffer.read().decode("utf-8", "surrogateescape")
    saida = filtrar(tex, ler(argv[1]), ler(argv[2]))
    sys.stdout.buffer.write(saida.encode("utf-8", "surrogateescape"))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
