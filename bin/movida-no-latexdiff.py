#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Josias Duarte Busiquia
# SPDX-License-Identifier: MIT
"""movida-no-latexdiff.py — dá a aba "movida" e, no lugar velho, a legenda
numerada e o espaço de um float à ilustração que mudou de lugar.

    latexdiff ... | bin/movida-no-latexdiff.py PICTUREENV >latexdiff.tex

A figura, a listagem ou a tabela que muda de lugar no texto sai do
latexdiff como um float apagado num lugar e um float novo noutro, e os
filtros das três (bin/figura-no-latexdiff.py,
bin/listagem-no-latexdiff.py, bin/tabela-no-latexdiff.py) a mostram como
duas: a velha na moldura vermelha, "figura apagada", e a nova na verde,
"figura nova". Este filtro reconhece o par e troca o rótulo da aba das
duas, que abre com o tipo, em letra menor ("figura", "listagem",
"tabela"): no lugar velho, "figura / movida / p/ a p. N", com N a página
do lugar novo, e no novo, "figura / movida / da p. N", com N a do velho;
quando os dois lugares caem na mesma página, "figura / movida / nesta
p.". O texto que o leitor de PDF extrai da aba é uma linha só, "figura
movida p/ a p. N", e a busca por "figura movida" a acha (o ActualText da
MOLDURA). Com o hyperref, cada aba leva um link ao outro lugar: o Evince
mostra a prévia ao passar o mouse e vai à página no clique. As cores da
moldura e da aba continuam as da apagada e da nova, o texto da aba no
semi-negrito, e o "p. N", em negrito (escolhas do autor em 2026-11-16,
sobre o protótipo de tmp/prototipos/2026-11-16-rotulo-movida/ do
checkout principal, fora do git).

O par é a ilustração apagada sem par e a nova sem par, do mesmo tipo,
cujos floats levam o mesmo \\label, um só de cada lado. A ilustração se
acha pela marca que o filtro dela deixa: o estilo DIFdelfigura=figura
apagada ou DIFaddfigura=figura nova do tikzpicture, o \\DIFlstapagada ou
o \\DIFlstnova da listagem, o \\DIFmolduradatabela com a cor
DIFmolduraapagada ou DIFmolduranova da tabela. O float dela é o
\\begin{figure}, {table} ou {listing} (com ou sem a estrela) mais
próximo antes da marca cujo \\end vem depois dela, e o \\label é o único
rótulo que há entre os dois; o float com duas marcas, sem \\label ou com
dois rótulos diferentes fica de fora. Contam a marca que é código e o
\\begin, o \\end e o \\label que são código ou código apagado (o
comentário %DIFDELCMD < do latexdiff), fora de um comentário comum e de
um trecho literal (o código em linha, os ambientes do PICTUREENV menos o
tikzpicture e os literais do bin/marcar-quebras.py, pelo literais() do
filtro das figuras); o rótulo vai num nome de \\label e de âncora, e só
conta o que tem letras e algarismos ASCII e os sinais :._/+-. A apagada
e a nova que o filtro delas mostra uma logo depois da outra, sem nada
do texto de antes entre os dois floats, fora dos blocos que o latexdiff
marca como mudados, não mudaram de lugar (a listagem do par que não
se compara, a tabela trocada inteira, também com a frase ao lado
reescrita) e ficam como estão. O filtro põe antes de cada marca do par o
\\DIFmovida{velha}{tipo}{rótulo} ou o \\DIFmovida{nova}{tipo}{rótulo},
que a MOLDURA do bin/figura-no-latexdiff.py define: a aba grava a página
de cada lugar num \\label próprio (DIFmovida-velha-<rótulo> e
DIFmovida-nova-<rótulo>), e o \\DIFmovida lê a do outro lugar pelo
\\getpagerefnumber do refcount; na primeira passada, sem o .aux, os dois
lugares dizem "nesta p.".

A ilustração apagada sai do float, e o latexdiff deixa o \\caption dela
num comentário e o texto da legenda num grupo solto, que emendava na
última linha do parágrafo de antes, sem o "Código N –". No lugar velho,
o filtro põe o \\DIFmovidalegenda{float}{rótulo} antes desse grupo, que
vira o argumento do texto: a legenda sai num parágrafo próprio, depois
do \\intextsep, com o nome e o número que a ilustração tem no lugar novo
("Código 3 – ", o \\getrefnumber do rótulo) e o texto apagado pintado
(pedido do autor de 2026-11-16). Com o pacote caption, é o \\caption*
do tipo do float, na forma das outras legendas; sem ele, um parágrafo
centrado. A legenda em outra forma (a com o título curto do
\\caption[...], por exemplo) fica como o latexdiff a deixou. Depois do
\\end comentado do float, o \\DIFmovidafim fecha a ilustração com o
mesmo \\intextsep da legenda, o espaço de um float no meio do texto,
para o parágrafo seguinte não vir logo depois da "Fonte:". Ele vai
antes do texto que segue a ilustração, depois das linhas sem texto
(os comentários, o ¶ da quebra removida ou acrescentada, as marcas de
bloco): o ¶ só sai em modo horizontal, depois da "Fonte:", e o \\par
do \\DIFmovidafim o apagaria. Ele entra também quando a legenda fica
como o latexdiff a deixou, e o texto que continua o parágrafo da
ilustração segue sem recuo, como depois de uma lista. O parágrafo
novo leva o recuo: quando a versão nova tem uma linha em branco ali,
fora do bloco apagado que leva a ilustração (antes do \\DIFdelbegin
ou depois do \\DIFdelend), o filtro põe um \\par: depois do
\\DIFmovidafim, quando ela vem antes do \\DIFdelbegin, e no começo
dela, quando vem depois do \\DIFdelend, para o texto apagado que fica
entre a ilustração e o \\DIFdelend, que na versão velha continuava o
parágrafo dela, sair sem recuo. A linha em branco de dentro do bloco,
o %DIFDELCMD < sozinho, é da versão velha e não conta: aparece tanto
quando as duas versões têm a quebra quanto quando só a velha a tinha.
O mesmo vale para os outros blocos apagados em volta, cujo texto e
cujas linhas em branco só a versão velha tem.

O conteúdo da ilustração movida não se compara: a que mudou de lugar e
de conteúdo sai inteira nos dois, como o filtro dela a deixou, sem as
palavras mudadas pintadas (escolha do autor em 2026-11-16); na tabela,
as células seguem com a marca de tabela inteira apagada ou nova que o
latexdiff lhes dá. A figura apagada que o filtro dela deixou no
comentário, por não compilar, não tem marca, e a nova sai "figura nova",
como sem este filtro. O \\label que se repete num dos lados (o mesmo
rótulo em dois floats apagados) não forma par.

O custo: o filtro lê as marcas dos outros três e vem depois deles no
pipe do bin/latexdiff-tcc.sh; a marca que mudar de forma deixa a
ilustração sem o rótulo de movida, sem erro. Ele lê também o ¶ do
bin/marcar-quebras.py, pelas formas que aquele script define (o
QUEBRA dele), e não por uma cópia, para pulá-lo ao procurar a linha em
branco em volta do bloco apagado e ao pôr o \\DIFmovidafim depois da
ilustração. Ele não compila o .tex: o que ele põe é o \\DIFmovida e o
\\DIFmovidalegenda, com um rótulo que o .tex já define num \\label, e
o \\DIFmovidafim, às vezes com um \\par, e a MOLDURA define os três
sempre que há marca. Na primeira passada, sem o .aux, a legenda diz o
número 0, o padrão do refcount.
"""
import importlib.util
import re
import sys
from pathlib import Path

# A marca de cada ilustração nova ou apagada sem par, com o lado.
MARCA = re.compile(
    r"\\begin\{tikzpicture\}\[DIF(?:(?P<fdel>del)figura=figura apagada"
    r"|addfigura=figura nova)"
    r"|\\DIFlst(?:(?P<ldel>apagada)|nova)\{"
    r"|\\DIFmolduradatabela\{DIFmoldura(?:(?P<tdel>apagada)|nova)\}")
FLOAT = re.compile(r"\\(begin|end)\{(figure|table|listing)(\*?)\}")
# O rótulo que vai, como está, no nome de um \label e de uma âncora do
# PDF: sem caractere ativo nem letra fora do ASCII.
ROTULO = re.compile(r"\\label\{([A-Za-z0-9:._/+-]+)\}")
# A legenda do float apagado, como o latexdiff 1.4.0 a deixa: o \caption
# comentado e o argumento num grupo que ele abre fora do comentário, o
# "grupo", que vira o argumento do \DIFmovidalegenda. O que vai dentro
# (o \label comentado, onde estiver, e o texto) não importa: o número sai
# do rótulo do par.
LEGENDA = re.compile(r"%DIFDELCMD < \\caption\{%\n(?P<grupo>)\{%DIFAUXCMD\n")
# O float de cada tipo, que o \captionsetup{type=...} e o nome da legenda
# (o \DIFmovidanome da MOLDURA) pedem.
AMBIENTE = {"figura": "figure", "listagem": "listing", "tabela": "table"}
# As marcas de bloco do latexdiff: tudo o que mudou, o texto e a casca
# dos comandos, fica entre um \DIF...begin e o \DIF...end do mesmo lado,
# e o texto que ficou, fora.
BLOCO = re.compile(r"\\DIF(add|del)(begin|end)(?:FL)?(?![A-Za-z])")
# O que pode sobrar fora dos blocos entre a apagada e a nova que ficaram
# no mesmo lugar: os comentários e os espaços (o ¶ do
# bin/marcar-quebras.py fica dentro dos blocos).
MARCACAO = re.compile(r"%[^\n]*|\s+")


def modulo(nome):
    """O script bin/<nome>.py, carregado como módulo."""
    caminho = Path(__file__).resolve().with_name(nome + ".py")
    spec = importlib.util.spec_from_file_location(nome.replace("-", "_"), caminho)
    carregado = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(carregado)
    return carregado


def figura():
    """O bin/figura-no-latexdiff.py, de que este filtro usa o
    reconhecimento do código e dos trechos literais."""
    return modulo("figura-no-latexdiff")


def quebras():
    """O ¶ que o bin/marcar-quebras.py põe onde a quebra entrou ou saiu,
    como ele o escreve, sem o fim da linha."""
    return [antes.strip() for antes, _ in modulo("marcar-quebras").QUEBRA.values()]


def movidas(tex, picturenv):
    """O .tex com o \\DIFmovida antes da marca de cada ilustração movida
    e o \\DIFmovidalegenda antes da legenda dela e o \\DIFmovidafim
    depois do \\end do float no lugar velho; picturenv é a regex do
    PICTUREENV do bin/latexdiff-tcc.sh."""
    inicio = re.search(r"(?m)^\\begin\{document\}", tex)
    if not inicio:
        return tex
    fig = figura()
    pilcrows = quebras()
    k0 = inicio.end()
    literais = fig.literais(tex[k0:], fig.ambientes_literais(picturenv))

    def ativo(k, apagado=True):
        """Se a posição k é código, fora de um trecho literal: no código
        apagado que o latexdiff comenta com %DIFDELCMD <, só se apagado."""
        if any(a <= k - k0 < b for a, b in literais):
            return False
        return fig.executavel(tex, k) if apagado else not fig.comentado(tex, k)

    floats = []  # (início, fim) de cada float, do \begin ao fim do \end
    aberto = None
    for m in FLOAT.finditer(tex, k0):
        if not ativo(m.start()):
            continue
        if m[1] == "begin":
            aberto = m
        elif aberto and (m[2], m[3]) == (aberto[2], aberto[3]):
            floats.append((aberto.start(), m.end()))
            aberto = None
    blocos = []  # (início, fim) de cada bloco mudado, das marcas inclusive
    aberto = None
    for m in BLOCO.finditer(tex, k0):
        if not ativo(m.start(), apagado=False):
            continue
        if m[2] == "begin":
            aberto = m
        elif aberto and m[1] == aberto[1]:
            blocos.append((aberto.start(), m.end()))
            aberto = None
    por_float = {}
    for m in MARCA.finditer(tex, k0):
        if not ativo(m.start(), apagado=False):
            continue
        trecho = next(((a, b) for a, b in floats if a < m.start() < b), None)
        if trecho is not None:
            por_float.setdefault(trecho, []).append(m)
    lados = {"velha": {}, "nova": {}}
    for (a, b), ms in por_float.items():
        rotulos = {r[1] for r in ROTULO.finditer(tex, a, b) if ativo(r.start())}
        if len(ms) != 1 or len(rotulos) != 1:
            continue
        m = ms[0]
        lado = "velha" if m["fdel"] or m["ldel"] or m["tdel"] else "nova"
        lados[lado].setdefault((rotulos.pop(), tipo(m)), []).append(((a, b), m.start()))
    inicios = [a for a, _ in floats]
    insercoes = []
    for (rotulo, tipo_), velhas in lados["velha"].items():
        novas = lados["nova"].get((rotulo, tipo_), [])
        if len(velhas) == len(novas) == 1 and not vizinhos(
                tex, blocos, velhas[0][0], novas[0][0]):
            insercoes += [(velhas[0][1], "\\DIFmovida{velha}{%s}{%s}" % (tipo_, rotulo)),
                          (novas[0][1], "\\DIFmovida{nova}{%s}{%s}" % (tipo_, rotulo))]
            (a, b), _ = velhas[0]
            legenda = next((m for m in LEGENDA.finditer(tex, a, b)
                            if ativo(m.start("grupo"), apagado=False)), None)
            if legenda:
                insercoes.append((legenda.start("grupo"), "\\DIFmovidalegenda{%s}{%s}"
                                  % (AMBIENTE[tipo_], rotulo)))
            # O \end do float apagado está num %DIFDELCMD <: o fim vai
            # na linha seguinte, fora do comentário. O \end{document}
            # vem sempre depois, e a quebra sempre existe; sem ela, não
            # haveria linha fora do comentário onde pô-lo.
            fim = tex.find("\n", b)
            bloco = next(((x, y) for x, y in blocos if x < b < y), None)
            if fim >= 0:
                k = antes_do_texto(tex, fim + 1, inicios, pilcrows)
                par = paragrafo_novo(tex, bloco, blocos, pilcrows) if bloco else None
                if par is None:
                    insercoes.append((k, "\\DIFmovidafim\n"))
                elif par <= k:
                    insercoes.append((k, "\\DIFmovidafim\\par\n"))
                else:
                    insercoes += [(k, "\\DIFmovidafim\n"), (par, "\\par\n")]
    for k, comando in sorted(insercoes, reverse=True):
        tex = tex[:k] + comando + tex[k:]
    return tex


def antes_do_texto(tex, k, inicios, pilcrows):
    """Onde vai o \\DIFmovidafim, a partir da linha k, a seguinte ao
    \\end do float velho: no começo da primeira linha com texto, da
    linha em branco ou da linha do float seguinte (inicios, o \\begin
    de cada float). As linhas sem texto que ficam antes (os
    comentários, o ¶ da quebra removida ou acrescentada do
    bin/marcar-quebras.py, as marcas de bloco) só têm o que não sai no
    PDF ou o que sai em modo horizontal, como o ¶, que o \\par do
    \\DIFmovidafim apagaria."""
    while (fim := tex.find("\n", k)) >= 0:
        linha = tex[k:fim]
        if (not linha.strip() or not marcacao(linha, pilcrows)
                or any(k <= a < fim for a in inicios)):
            break
        k = fim + 1
    return k


def paragrafo_novo(tex, bloco, blocos, pilcrows):
    """Onde vai o \\par do parágrafo novo que a versão nova tem no lugar
    do bloco apagado (início, fim) que leva a ilustração, ou None, se
    ela continua o parágrafo. O parágrafo novo é uma linha em branco
    fora do bloco: entre o texto de antes e o \\DIFdelbegin, e a função
    devolve o início do bloco, o que leva o \\par para logo depois do
    \\DIFmovidafim, ou entre o \\DIFdelend e o texto de depois, e ela
    devolve o começo dessa linha. O texto apagado que fica entre a
    ilustração e o \\DIFdelend continua, na versão velha, o parágrafo
    dela, e sai sem recuo. O que está dentro de um bloco apagado
    (blocos, os mudados), deste ou de outro, é da versão velha: a linha
    em branco dali não conta, nem o texto. Os comentários, o ¶ do
    bin/marcar-quebras.py (pilcrows, as formas dele) e as marcas de
    bloco do latexdiff não contam como texto."""
    inicio, fim = bloco
    apagados = [(x, y) for x, y in blocos if BLOCO.match(tex, x)[1] == "del"]
    antes, _ = versao_nova(tex, 0, inicio, apagados)
    if lado_com_linha_em_branco(antes.split("\n")[::-1], pilcrows) is not None:
        return inicio
    depois, no_tex = versao_nova(tex, fim, len(tex), apagados)
    linhas = depois.split("\n")
    i = lado_com_linha_em_branco(linhas, pilcrows)
    return None if i is None else no_tex(sum(len(linha) + 1 for linha in linhas[:i]))


def versao_nova(tex, a, b, apagados):
    """O trecho tex[a:b] com cada bloco apagado reduzido às marcas, numa
    linha só: sai o que só a versão velha tem, e a linha do bloco fica,
    sem texto e sem ser uma linha em branco. Junto, a função que leva
    uma posição do trecho, fora das marcas, à do tex."""
    partes, k, saltos = [], a, []
    for x, y in apagados:
        if a <= x and y <= b:
            partes += [tex[k:x], "\\DIFdelbegin\\DIFdelend"]
            saltos.append((sum(map(len, partes)), y - x - len(partes[-1])))
            k = y
    return ("".join(partes) + tex[k:b],
            lambda p: a + p + sum(d for q, d in saltos if q <= p))


def lado_com_linha_em_branco(linhas, pilcrows):
    """O índice da linha em branco que, nas linhas de um lado a partir
    do bloco da ilustração, vem antes do texto, ou None: a primeira é a
    do \\DIFdelbegin ou do \\DIFdelend, e o texto nela vem antes de
    qualquer linha em branco daquele lado."""
    if not marcacao(linhas[0], pilcrows):
        return None
    i = linha_em_branco(linhas[1:], pilcrows)
    return None if i is None else i + 1


def marcacao(linha, pilcrows):
    """Se a linha não tem texto: só espaço, comentário, ¶ ou marca de
    bloco."""
    for pilcrow in pilcrows:
        linha = linha.replace(pilcrow, "")
    resto = BLOCO.sub("", linha).strip()
    return not resto or resto.startswith("%")


def linha_em_branco(linhas, pilcrows):
    """O índice da linha em branco que, nas linhas dadas a partir do
    bloco, vem antes da primeira linha com texto, ou None."""
    for i, linha in enumerate(linhas):
        if not linha.strip():
            return i
        if not marcacao(linha, pilcrows):
            return None
    return None


def vizinhos(tex, blocos, um, outro):
    """Se entre os dois floats nada ficou do texto de antes: fora dos
    blocos mudados, só o que a MARCACAO tira. A ilustração que o filtro
    dela mostra apagada e nova no mesmo lugar, como a listagem do par que
    não se compara, não mudou de lugar, também com a frase ao lado
    reescrita."""
    (_, fim), (inicio, _) = sorted([um, outro])
    resto, k = [], fim
    for a, b in sorted(blocos):
        if b <= k or a >= inicio:
            continue
        resto.append(tex[k:max(a, k)])
        k = min(b, inicio)
    resto.append(tex[k:inicio])
    return not MARCACAO.sub("", "".join(resto))


def tipo(marca):
    """O tipo da ilustração da marca, que vai na primeira linha da aba."""
    if marca[0].startswith("\\begin{tikzpicture}"):
        return "figura"
    return "listagem" if marca[0].startswith("\\DIFlst") else "tabela"


def main():
    if len(sys.argv) != 2:
        sys.exit("uso: movida-no-latexdiff.py PICTUREENV <latexdiff.tex >saida.tex")
    tex = sys.stdin.buffer.read().decode("utf-8", "surrogateescape")
    try:
        saida = movidas(tex, sys.argv[1])
    except Exception as erro:  # o filtro com defeito não derruba o latexdiff
        print("movida-no-latexdiff.py: %r; o .tex sai sem as movidas" % erro,
              file=sys.stderr)
        saida = tex
    sys.stdout.buffer.write(saida.encode("utf-8", "surrogateescape"))


if __name__ == "__main__":
    main()
