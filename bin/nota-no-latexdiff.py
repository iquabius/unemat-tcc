#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Josias Duarte Busiquia
# SPDX-License-Identifier: MIT
"""nota-no-latexdiff.py — tira do caminho do latexdiff o argumento opcional
das notas para o orientador (\\notamudou e \\notapergunta, no
texto/latex/tcc.tex), para a nota cuja opção mudou ([acima=...], [inline])
sair com as marcas dentro dela.

    bin/nota-no-latexdiff.py antes VELHO NOVO   reescreve os .tex das duas pastas
    latexdiff --append-safecmd='TCC[a-z]+|pergunta' \\
        --append-context2cmd='nota(?:mudou|pergunta)(?:TCC[a-z]+)?' ... |
        bin/nota-no-latexdiff.py depois >latexdiff.tex

O latexdiff 1.4.0 divide a nota mudada na abertura, até a chave do
argumento, nas palavras e na chave que fecha. Com a opção dentro da
abertura, a opção mudada faz duas aberturas diferentes: a velha vai para um
comentário %DIFDELCMD, e o bloco acrescentado abre fora da nota nova e fecha
dentro dela. Com as notas desligadas (o [disable] da versão entregue), o
\\DIFaddend some com o argumento, e o bin/anotar-latexdiff.py não fecha a
mudança.

O passo "antes" leva a opção para o começo do argumento, num comando
seguro: \\notamudou[acima=1cm]{X} vira \\notamudou{\\TCCnotaopc{acima=1cm}X}.
Os espaços e os comentários que o TeX pula antes da chave saem, e a abertura
fica igual nos dois lados: o cruzamento da opção não tem de onde sair.

A chave que fecha tem outro: o latexdiff pode juntar o trecho igual de menos
de três palavras ou sinais à última mudança antes dele (MINWORDSBLOCK), que
pode ser a nota, e a palavra igual colada à chave a faz diferente da do outro
lado. O passo "antes" põe depois da chave o \\NOTAfim{..}, um comando que o
latexdiff não conhece e por isso não junta, e o "depois" o tira.

Na reescrita pesada, o latexdiff pode casar outros trechos e deixar as duas
aberturas sem par. Para esse caso, o passo "depois" parte, na chave da nota,
o bloco que a cruza (\\DIFaddend antes dela e \\DIFaddbegin depois): as
marcas de bloco não são grupos, e cada nota fica com as suas fechadas.

Num trecho mudado, o latexdiff casa as notas apagadas com as acrescentadas
pelo nome do comando, sem olhar o argumento: a nota apagada perto de outra
mudada ou nova, como a colada a ela, casava com ela, e as palavras da
apagada saíam apagadas dentro da outra. O passo "antes" lê as notas dos dois
lados e dá a cada nota um nome que só ela, as cópias dela e o par dela têm,
\\notamudouTCCab, o mesmo do \\NOTAfim{ab}: \\notamudou[acima=1cm]{X} vira
\\notamudouTCCab{\\TCCnotaopc{acima=1cm}X}\\NOTAfim{ab}. Ele lê todo .tex das
duas pastas, também o que o documento não inclui, cuja nota pode tomar o
par de outra; no texto/latex, todo .tex versionado entra no tcc.tex. As
cópias de uma nota (o mesmo comando e o mesmo argumento, sem contar a
opção, os comentários e os espaços repetidos) têm o nome dela nos dois
lados. As cópias que sobram de um lado (todas, se a nota só está nele)
podem formar par com as que sobram do outro, do mesmo comando, quando pelo
menos metade das palavras da mais curta está na outra, na mesma ordem (a
maior subsequência comum); entre dois pares, vence o de mais palavras
iguais e, depois, o das notas mais perto na ordem dos arquivos, e o par que
juntaria pelo nome duas notas de lados opostos sem nada em comum fica de
fora (o parear()). A velha sem par nem cópia no lado novo tem um nome que o
lado novo não tem: o latexdiff não a casa com nada e, sem sigla, a deixa
inteira no comentário. A nova sem par sai inteira acrescentada; a nota
reescrita quase por inteiro sai assim, com a velha no comentário. O
"depois" tira os nomes.

O passo "depois" devolve a opção nova à nota: tirado o que é apagado, o
\\TCCnotaopc vem logo depois da abertura da nota dele, e o velho, num bloco
apagado, some; a opção que mudou não sai marcada. Na nota que o latexdiff
comentou inteira, a opção volta dentro do comentário.
"""
import re
import sys
from pathlib import Path

import saida_do_latexdiff as sd

OPCAO = r"\\TCCnotaopc(?=\{)"
# A nota, com o nome do par que o passo "antes" lhe dá.
NOTA = re.compile(r"\\nota(?:mudou|pergunta)(?:TCC[a-z]+)?(?![A-Za-z@])")
PAR = re.compile(r"(\\nota(?:mudou|pergunta))TCC[a-z]+")
# A fração das palavras da nota mais curta que a outra tem de ter, na mesma
# ordem, para as duas formarem par.
LIMIAR = 0.5
# A nota, com a opção colada à chave dela, ou a opção que uma marca do
# latexdiff separou da nota.
DEVOLVER = re.compile(rf"(?P<nota>{NOTA.pattern})(?P<colada>\{{{OPCAO})?|{OPCAO}")
# O que o TeX pula entre o nome, a opção e o argumento da nota: espaços, com
# uma quebra de linha, e comentários.
PULO = re.compile(r"(?:[ \t]*%[^\n]*\n)*[ \t]*(?:\n[ \t]*(?!\n))?(?:%[^\n]*\n[ \t]*)*")
FIM = re.compile(r"\\NOTAfim\{[a-z]*\}")
COMENTARIO = re.compile(r"(?<!\\)%[^\n]*\n[ \t]*")
# O comentário dentro do argumento, também o da última linha dele, com o fim
# da linha e os espaços da seguinte, que o TeX pula: des%..\nconto é uma
# palavra só. O % depois de \\ fica, como no COMENTARIO.
COMENTARIO_NO_FIM = re.compile(r"(?<!\\)%[^\n]*(?:\n[ \t]*|$)")
# O lugar de onde a opção saiu, para apagar a marca que só tinha ela, e o
# bloco que só tinha essa marca, com o espaço que o TeX pula depois dele.
VAGA = "\0"
BLOCO_VAGO = re.compile(
    r"\\DIF(add|del)begin(?:FL)? \\DIF\1(?:FL)?\{\0\}\\DIF\1end(?:FL)? ?"
    r"|\\DIF(?:add|del)(?:FL)?\{\0\}|\0")
# A parte vazia de um bloco partido, marcada pela VAGA.
BLOCO_PARTIDO = re.compile(r"\\DIF(add|del)begin(?:FL)? \0\0?\\DIF\1end(?:FL)? ?|\0")
# No bloco, o CUSTOMDIFCMD do bin/latexdiff-tcc.sh troca a sigla da opção.
SIGLA = re.compile(r"\\ADD(?=[gG]ls(?:pl)?(?![A-Za-z]))")


def trocar(texto, trocas):
    """O texto com cada (início, fim, o que entra) de trocas, que não se
    sobrepõem; as de mesmo início e fim saem na ordem da lista."""
    saida, pos = [], 0
    for inicio, fim, novo in sorted(trocas, key=lambda t: t[:2]):
        saida += [texto[pos:inicio], novo]
        pos = fim
    return "".join(saida) + texto[pos:]


def achar(texto):
    """Cada nota que o TeX lê: o achado do nome, o lugar da chave do
    argumento e o fim dele, a opção como \\TCCnotaopc{..} e a nota como o
    parear() a compara, o comando e o argumento sem os comentários e os
    espaços repetidos."""
    leitura = sd.ler(texto, desde=0)
    for m in NOTA.finditer(texto):
        if not leitura.comando(m.start()):
            continue
        chave = abre = PULO.match(texto, m.end()).end()
        opcao = ""
        if texto.startswith("[", abre):
            if (fim := leitura.fim_do_par(abre, "]")) is None:
                continue
            opcao = "\\TCCnotaopc{" + COMENTARIO.sub("", texto[abre + 1:fim - 1]) + "}"
            chave = PULO.match(texto, fim).end()
        if not texto.startswith("{", chave) or (fim := leitura.fim_do_par(chave)) is None:
            continue
        argumento = COMENTARIO_NO_FIM.sub("", texto[chave + 1:fim - 1])
        yield m, chave, fim, opcao, (m[0], " ".join(argumento.split()))


def notas(texto):
    """As notas do texto, na ordem, como o parear() as compara."""
    return [nota for *_, nota in achar(texto)]


def letras(n):
    """O nome de número n: a, b, ..., z, aa, ab..."""
    nome = ""
    while n >= 0:
        nome = chr(ord("a") + n % 26) + nome
        n = n // 26 - 1
    return nome


def palavras(argumento):
    """As palavras do argumento, sem os nomes de comando; as dos argumentos
    deles contam, como o rótulo do \\setanota, que diz qual é a nota."""
    return re.findall(r"\w+", re.sub(r"\\[A-Za-z@]+", " ", argumento))


def em_ordem(a, b):
    """Quantas palavras de a estão em b na mesma ordem: o tamanho da maior
    subsequência comum."""
    linha = [0] * (len(b) + 1)
    for x in a:
        antes = 0  # o valor da diagonal, da linha anterior
        for j, y in enumerate(b, 1):
            antes, linha[j] = linha[j], antes + 1 if x == y else max(linha[j], linha[j - 1])
    return linha[-1]


def parear(velhas, novas):
    """Os nomes das notas velhas e os das novas, das listas do notas(), por
    nota: as cópias de uma nota têm o nome dela nos dois lados. As cópias
    que sobram de um lado (todas, se a nota só está nele) podem formar par
    com as que sobram do outro, do mesmo comando, quando pelo menos LIMIAR
    das palavras da mais curta estão na outra, na mesma ordem; o par fica
    com um nome só. Entre dois pares, vence o de mais palavras iguais e,
    depois, o das notas mais perto na ordem. Uma nota forma vários pares só
    se nenhuma das outras do grupo forma outro nem tem cópia no lado dela,
    para o nome não juntar duas notas de lados opostos sem nada em comum."""
    conta = [{}, {}]
    for lado, lista in enumerate((velhas, novas)):
        for nota in lista:
            conta[lado][nota] = conta[lado].get(nota, 0) + 1
    sobra = [{nota: n - conta[1 - lado].get(nota, 0) for nota, n in conta[lado].items()
              if n > conta[1 - lado].get(nota, 0)} for lado in (0, 1)]
    ordem = [{nota: i for i, nota in reversed(list(enumerate(lista)))}
             for lista in (velhas, novas)]
    pares = []
    for velha in sobra[0]:
        for nova in sobra[1]:
            if velha[0] != nova[0]:
                continue
            a, b = palavras(velha[1]), palavras(nova[1])
            iguais = em_ordem(a, b)
            if iguais and iguais >= LIMIAR * min(len(a), len(b)):
                i, j = ordem[0][velha], ordem[1][nova]
                pares.append((-iguais, abs(i - j), i, j, velha, nova))
    grupo = {}  # a nota do outro lado com que cada uma formou par

    def pode_parear(pontas):
        """Se o par cabe: as duas notas têm cópia que sobra, e a que já tem
        par fica no centro de um grupo em que cada outra tem só ela de par
        e, com dois pares ou mais, nenhuma tem cópia no lado do centro, que
        ligaria pelo nome duas notas sem nada em comum. Só uma das duas pode
        já ter par: duas com par ligariam dois grupos."""
        if all(p in grupo for p in pontas):
            return False
        for (lado, nota), outra in zip(pontas, reversed(pontas)):
            ja = grupo.get((lado, nota), [])
            if not sobra[lado][nota] or any(len(grupo.get(o, ())) != 1 for o in ja):
                return False
            if ja and any(o[1] in conta[lado] for o in ja + [outra]):
                return False
        return True

    for *_, velha, nova in sorted(pares):
        pontas = ((0, velha), (1, nova))
        if pode_parear(pontas):
            for (lado, nota), outra in zip(pontas, reversed(pontas)):
                sobra[lado][nota] -= 1
                grupo.setdefault((lado, nota), []).append(outra)
    # O nome é o do grupo: as cópias da nota nos dois lados e os pares.
    pai = {}

    def raiz(x):
        while pai.get(x, x) != x:
            x = pai[x]
        return x

    for nota in conta[0].keys() & conta[1].keys():
        pai[raiz((0, nota))] = raiz((1, nota))
    for ponta, outras in grupo.items():
        for outra in outras:
            pai[raiz(ponta)] = raiz(outra)
    nomes, dos_lados = {}, ({}, {})
    for lado, lista in enumerate((velhas, novas)):
        for nota in lista:
            dos_lados[lado][nota] = nomes.setdefault(raiz((lado, nota)), letras(len(nomes)))
    return dos_lados


def marcar(texto, nomes=None):
    """Leva a opção de cada nota que o TeX lê para o começo do argumento
    dela, sem os comentários de dentro da opção, que o TeX não lê e o
    latexdiff leria como código, tira o que o TeX pula antes da chave, põe
    o fim depois da que fecha e dá à nota o nome dela em nomes, um dos
    dicionários do parear(); a que não está ali fica sem nome."""
    trocas = []
    for m, chave, fim, opcao, nota in achar(texto):
        nome = (nomes or {}).get(nota, "")
        trocas += [(m.end(), chave + 1, f"{'TCC' if nome else ''}{nome}{{{opcao}"),
                   (fim, fim, f"\\NOTAfim{{{nome}}}")]
    return trocar(texto, trocas)


def devolver(texto):
    """Devolve a opção colada à chave da nota, também na comentada, e põe a
    que uma marca separou dela na nota viva de antes, se não está num bloco
    apagado; a apagada e o fim da nota somem."""
    leitura = sd.ler(texto) or sd.ler(texto, desde=0)
    trocas = []
    nota = None  # o fim do nome da última nota viva
    for m in DEVOLVER.finditer(texto):
        if m["nota"] and leitura.comando(m.start()):
            nota = m.end("nota")
        if m["nota"] and not m["colada"]:
            continue
        fim = leitura.fim_do_par(m.end())
        if fim is None:
            continue
        opcao = "[" + SIGLA.sub(r"\\", texto[m.end() + 1:fim - 1]) + "]"
        if m["colada"]:
            trocas.append((m.end("nota"), fim, opcao + "{"))
            continue
        bloco = leitura.bloco_em(m.start())
        if (nota is not None and leitura.comando(m.start())
                and (bloco is None or bloco.lado == "add")):
            trocas.append((nota, nota, opcao))
        trocas.append((m.start(), fim, VAGA))
    return partir(FIM.sub("", PAR.sub(r"\1", BLOCO_VAGO.sub("", trocar(texto, trocas)))))


def partir(texto):
    """Parte na chave da nota viva o bloco que a cruza; a parte que fica
    vazia some."""
    leitura = sd.ler(texto) or sd.ler(texto, desde=0)
    trocas = []
    for m in NOTA.finditer(texto):
        if not leitura.comando(m.start()):
            continue
        abre = m.end()
        if texto.startswith("[", abre):
            abre = leitura.fim_do_par(abre, "]", apagado=False) or abre
        if not texto.startswith("{", abre):
            continue
        fim = leitura.fim_do_par(abre, apagado=False)
        if fim is None or leitura.bloco_em(m.start()) == leitura.bloco_em(fim - 1):
            continue
        # Depois da marca, o TeX pula o fim da linha, que separa palavras:
        # ela vai para depois dele, salvo antes de uma linha em branco.
        volta = fim + bool(re.match(r"\n[ \t]*[^\s]", texto[fim:]))
        for antes, depois, k in ((m.start(), abre + 1, m.start()),
                                 (fim - 1, volta, fim - 1)):
            if (bloco := leitura.bloco_em(k)) is not None:
                fl = "FL" if bloco.fl else ""
                trocas += [(antes, antes, f"{VAGA}\\DIF{bloco.lado}end{fl} "),
                           (depois, depois, f"\\DIF{bloco.lado}begin{fl} {VAGA}")]
    return BLOCO_PARTIDO.sub("", trocar(texto, trocas))


def main():
    if len(sys.argv) == 4 and sys.argv[1] == "antes":
        lados = [{arq: arq.read_text(encoding="utf-8", errors="surrogateescape")
                  for arq in sorted(Path(pasta).rglob("*.tex"))} for pasta in sys.argv[2:]]
        nomes = parear(*([nota for texto in lado.values() for nota in notas(texto)]
                         for lado in lados))
        for lado, nomes_do_lado in zip(lados, nomes):
            for arq, texto in lado.items():
                novo = marcar(texto, nomes_do_lado)
                if novo != texto:
                    arq.write_text(novo, encoding="utf-8", errors="surrogateescape")
    elif sys.argv[1:] == ["depois"]:
        sys.stdout.write(devolver(sys.stdin.read()))
    else:
        sys.exit("uso: nota-no-latexdiff.py antes VELHO NOVO "
                 "| nota-no-latexdiff.py depois <latexdiff.tex")


if __name__ == "__main__":
    main()
