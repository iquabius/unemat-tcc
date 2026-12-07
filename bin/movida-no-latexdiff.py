#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Josias Duarte Busiquia
# SPDX-License-Identifier: MIT
"""movida-no-latexdiff.py — dá a aba "movida" à ilustração que mudou de
lugar e, no lugar velho que é um float apagado inteiro, a legenda
numerada e o espaço de um float.

    latexdiff ... | bin/movida-no-latexdiff.py PICTUREENV >latexdiff.tex

A figura, a listagem ou a tabela que muda de lugar no texto sai do
latexdiff como um float apagado num lugar e um float novo noutro, e os
filtros das três (bin/figura-no-latexdiff.py,
bin/listagem-no-latexdiff.py, bin/tabela-no-latexdiff.py) a mostram como
duas: a velha na moldura vermelha, "figura apagada", e a nova na verde,
"figura nova". Este filtro reconhece o par e troca o rótulo da aba das
duas, que abre com o tipo ("figura", "listagem", "tabela"): no lugar
velho, "figura / movida / p/ a p. N", com N a página do lugar novo, e no
novo, "figura / movida / da p. N", com N a do velho; quando os dois
lugares caem na mesma página, "figura / movida / nesta p.". O texto que
o leitor de PDF extrai da aba é uma linha só, "figura movida p/ a p. N",
e a busca por "figura movida" a acha (o ActualText da MOLDURA). Com o
hyperref, cada aba leva um link ao outro lugar: o Evince mostra a prévia
ao passar o mouse e vai à página no clique. As cores da moldura e da aba
continuam as da apagada e da nova, o texto da aba no semi-negrito, e o
"p. N", em negrito (escolhas do autor em 2026-11-16, sobre o protótipo
de tmp/prototipos/2026-11-16-rotulo-movida/ do checkout principal, fora
do git).

O par é a ilustração apagada sem par e a nova sem par, do mesmo tipo,
que levam o mesmo rótulo, um só de cada lado. A ilustração se acha pela
marca que o filtro dela deixa: o estilo DIFdelfigura=figura apagada ou
DIFaddfigura=figura nova do tikzpicture, o \\DIFlstapagada ou o
\\DIFlstnova da listagem, o \\DIFmolduradatabela com a cor
DIFmolduraapagada ou DIFmolduranova da tabela. O float dela é o
\\begin{figure}, {table} ou {listing} (com ou sem a estrela) que vem
primeiro no texto entre os que a contêm. O rótulo é o do lado
da marca, o da versão velha na apagada e o da nova na nova: o \\label do
float, quando os \\label do float desse lado dão um rótulo só e a marca
é a única dele desse lado fora de uma coluna; a marca do float sem
\\label do lado, com dois rótulos diferentes, ou com outra marca do lado
fora de coluna fica de fora. A listagem que é uma coluna de um Código
lado a lado (a marca dentro de um ambiente ladoalado cujo \\begin e cujo
\\end são do lado dela, depois de um \\colunadecodigo do mesmo lado)
leva o rótulo da coluna, o argumento opcional do último \\colunadecodigo
do lado antes dela, que o texto/latex/src_code.sty define num \\label, e
não o \\label do float, que é o do Código inteiro: a listagem que sai de
um float próprio e entra como coluna, longe dali, ou o contrário, com o
mesmo rótulo, forma par; a coluna sem rótulo fica de fora. A legenda e
o fim do lugar velho, abaixo, só entram quando a marca apagada é a de um
float apagado inteiro, fora de coluna: quando o lugar velho é uma
coluna, a legenda e o fim são do Código inteiro, e quando o float
continua, com a ilustração trocada dentro dele, são do float vivo; nos
dois casos, o filtro só troca as abas. São da versão velha o código e o
código apagado (o comentário %DIFDELCMD < do latexdiff) fora de um bloco
acrescentado, e da nova, o código fora de um bloco apagado. Contam o
\\begin e o \\end do código ou do código apagado, a marca só do código,
e o \\label e o \\colunadecodigo, todos pela barra que o TeX lê como
comando, e não a segunda de um \\\\, fora de um comentário comum e de um
trecho literal (o código em linha e os ambientes literais, como o minted
e o verbatim, pela leitura do bin/saida_do_latexdiff.py); o rótulo vai
num nome de \\label e de âncora, e só conta o que tem letras e
algarismos ASCII e os sinais :._/+-. A apagada e a nova que o filtro
delas mostra uma logo depois da outra, sem nada do texto de antes entre
os dois floats, fora dos blocos que o latexdiff marca como mudados, não
mudaram de lugar (a listagem do par que não se compara, a tabela trocada
inteira, também com a frase ao lado reescrita) e ficam como estão. O
filtro põe antes de cada marca do par o \\DIFmovida{velha}{tipo}{rótulo}
ou o \\DIFmovida{nova}{tipo}{rótulo}, que a MOLDURA do
bin/figura-no-latexdiff.py define: a aba grava a página de cada lugar
num \\label próprio (DIFmovida-velha-<rótulo> e
DIFmovida-nova-<rótulo>), e o \\DIFmovida lê a do outro lugar pelo
\\getpagerefnumber do refcount; na primeira passada, sem o .aux, os dois
lugares dizem "nesta p.".

No float apagado inteiro, o latexdiff deixa o \\caption da ilustração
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
como sem este filtro. O rótulo que se repete entre as marcas do mesmo
tipo de um lado (duas figuras apagadas, por exemplo) não forma par.

O custo: o filtro lê as marcas dos outros três e vem depois deles no
pipe do bin/latexdiff-tcc.sh; a marca que mudar de forma deixa a
ilustração sem o rótulo de movida, sem erro. Ele lê também as marcas
do bin/marcar-quebras.py, pelas formas que aquele script define, e não
por uma cópia: o ¶ do QUEBRA, e o ANTES e o FIM com que ele leva a
quebra mantida para depois dos parágrafos apagados inteiros, o ANTES no
lugar da linha em branco mantida, fora dos blocos, e o FIM no do ¶ da
última quebra apagada, dentro do bloco. Ele as pula ao procurar a linha
em branco em volta do bloco apagado, ao pôr o \\DIFmovidafim depois da
ilustração e ao decidir se a ilustração apagada e a nova são vizinhas.
Ele não compila o .tex: o que ele põe é o \\DIFmovida e o
\\DIFmovidalegenda, com um rótulo que o .tex já define num \\label ou
num \\colunadecodigo, e o \\DIFmovidafim, às vezes com um \\par, e a
MOLDURA define os três sempre que há marca. Na primeira passada, sem o
.aux, a legenda diz o número 0, o padrão do refcount.
"""
import re
import sys

import saida_do_latexdiff as sd

# A marca de cada ilustração nova ou apagada sem par, com o lado.
MARCA = re.compile(
    r"\\begin\{tikzpicture\}\[DIF(?:(?P<fdel>del)figura=figura apagada"
    r"|addfigura=figura nova)"
    r"|\\DIFlst(?:(?P<ldel>apagada)|nova)\{"
    r"|\\DIFmolduradatabela\{DIFmoldura(?:(?P<tdel>apagada)|nova)\}")
# O nome do ambiente de cada float, com ou sem a estrela.
FLOAT = r"(?:figure|table|listing)\*?"
# O rótulo que vai, como está, no nome de um \label e de uma âncora do
# PDF: sem caractere ativo nem letra fora do ASCII.
ROTULO = re.compile(r"\\label\{([A-Za-z0-9:._/+-]+)\}")
# A coluna de um Código lado a lado (o \colunadecodigo do
# texto/latex/src_code.sty), com o rótulo que o argumento opcional
# define num \label, na mesma forma do ROTULO; sem ele, ou com outra
# forma, o grupo fica vazio.
COLUNA = re.compile(r"\\colunadecodigo(?![A-Za-z@])(?:\[([A-Za-z0-9:._/+-]+)\])?")
# O ambiente do Código lado a lado, em que cada \colunadecodigo abre uma coluna.
LADOALADO = r"ladoalado"
# A legenda do float apagado, como o latexdiff 1.4.0 a deixa: o \caption
# comentado e o argumento num grupo que ele abre fora do comentário, o
# "grupo", que vira o argumento do \DIFmovidalegenda. O que vai dentro
# (o \label comentado, onde estiver, e o texto) não importa: o número sai
# do rótulo do par.
LEGENDA = re.compile(r"%DIFDELCMD < \\caption\{%\n(?P<grupo>)\{%DIFAUXCMD\n")
# O float de cada tipo, que o \captionsetup{type=...} e o nome da legenda
# (o \DIFmovidanome da MOLDURA) pedem.
AMBIENTE = {"figura": "figure", "listagem": "listing", "tabela": "table"}


def quebras():
    """O ¶ que o bin/marcar-quebras.py põe onde a quebra entrou ou saiu,
    e o ANTES e o FIM com que ele leva a quebra mantida para a última
    apagada: o ANTES no lugar da linha em branco mantida, fora dos
    blocos, e o FIM no do ¶ da última quebra apagada, dentro do bloco.
    Como ele os escreve, sem o fim da linha."""
    quebras = sd.script("marcar-quebras")
    return ([antes.strip() for antes, _ in quebras.QUEBRA.values()]
            + [quebras.ANTES.strip(), quebras.FIM.strip()])


def movidas(tex, picturenv):
    """O .tex com o \\DIFmovida antes da marca de cada ilustração movida
    e, no lugar velho que é um float apagado inteiro, o
    \\DIFmovidalegenda antes da legenda dela e o \\DIFmovidafim depois
    do \\end do float; picturenv é a regex do
    PICTUREENV, que o bin/latexdiff-tcc.sh passa e a leitura do
    bin/saida_do_latexdiff.py dispensa."""
    leitura = sd.ler(tex)
    if leitura is None:
        return tex
    k0 = leitura.desde
    # As marcas do bin/marcar-quebras.py, em cada lugar em que estão
    pilcrows = [m.span() for p in quebras() for m in re.finditer(re.escape(p), tex)]

    def ativo(k, apagado=True):
        """Se a posição k é código, fora de um trecho literal: no código
        apagado que o latexdiff comenta com %DIFDELCMD <, só se apagado."""
        return not leitura.literal_em(k) and leitura.codigo(k, apagado=apagado)

    def do_lado(k, velha):
        """Se em k começa um comando da versão velha (velha) ou da nova: a
        barra que o TeX lê como comando, e não a segunda de um \\\\; na
        nova, no código que fica, fora de um bloco apagado; na velha, no
        código ou no código apagado, fora de um bloco acrescentado."""
        bloco = leitura.bloco_em(k)
        contra = "add" if velha else "del"
        return (leitura.comando(k, apagado=velha) and ativo(k, apagado=velha)
                and (bloco is None or bloco.lado != contra))

    # (início, fim) de cada float, do \begin ao fim do \end
    ambientes = leitura.ambientes(FLOAT)
    floats = [(a.inicio, a.fim) for a in ambientes]
    # Se cada float sai inteiro: o \begin e o \end são código apagado, e
    # nenhum float vivo fica por cima dele, como o listing que entra no
    # lugar de um listing*, cuja legenda e cujo lugar são os do vivo
    vivos = [a for a in ambientes if not a.apagado]
    apagados = {(a.inicio, a.fim): a.apagado and leitura.no_em(a.fim - 1).apagado
                and not any(v.inicio < a.fim and a.inicio < v.fim for v in vivos)
                for a in ambientes}
    # (início, fim) de cada Código lado a lado de cada lado (True, a versão
    # velha; False, a nova), cujas colunas são as listagens dele: o \begin
    # e o \end se emparelham entre os do lado, e o que não mudou vale nos
    # dois. Numa pilha só, o \end apagado fecharia o Código que continua
    # com um \end acrescentado adiante, e o \begin{ladoalado}[2] que a
    # exportação põe no lugar do [1] deixaria o [1] sem \end.
    ladoalados = {velha: [(p.inicio, p.fim) for p in leitura.ambientes(
        LADOALADO, filtro=lambda k, velha=velha: do_lado(k, velha))]
        for velha in (True, False)}
    por_float = {}
    for m in MARCA.finditer(tex, k0):
        if leitura.comeca(m.start(), "comando") is None:
            continue
        trecho = next(((a, b) for a, b in floats if a < m.start() < b), None)
        if trecho is not None:
            por_float.setdefault(trecho, []).append(m)
    # As marcas de cada lado (True, a apagada; False, a nova) por rótulo e tipo
    lados = {True: {}, False: {}}
    for (a, b), ms in por_float.items():
        # Cada marca casa pelo rótulo do lado dela: a listagem dentro de um
        # Código lado a lado do lado dela, pelo do último \colunadecodigo do
        # mesmo lado entre o \begin{ladoalado} e ela (a coluna sem rótulo fica
        # de fora); a figura e a tabela, e a listagem fora dele ou antes da
        # primeira coluna do lado, pelo \label do float do mesmo lado, quando os
        # \label do lado dão um rótulo só e a marca é a única do lado fora de
        # coluna. Cada uma leva o float cuja legenda e cujo fim são dela: o
        # float apagado inteiro, para a marca apagada fora de coluna; None para
        # a coluna, cuja legenda e cujo lugar são do Código inteiro, para a
        # marca nova e para a marca de um float que continua.
        soltas = {True: [], False: []}
        for m in ms:
            velha = bool(m["fdel"] or m["ldel"] or m["tdel"])
            t = tipo(m)
            abre = None
            if t == "listagem":
                abre = next((p for p, q in ladoalados[velha] if p < m.start() < q), None)
            colunas = [] if abre is None else [
                c for c in COLUNA.finditer(tex, abre, m.start()) if do_lado(c.start(), velha)]
            if not colunas:
                soltas[velha].append(m)
            elif rotulo := colunas[-1][1]:
                lados[velha].setdefault((rotulo, t), []).append(
                    ((a, b), m.start(), None))
        for velha, sem_coluna in soltas.items():
            rotulos = {r[1] for r in ROTULO.finditer(tex, a, b) if do_lado(r.start(), velha)}
            if len(sem_coluna) == 1 and len(rotulos) == 1:
                m = sem_coluna[0]
                lugar = (a, b) if velha and apagados[(a, b)] else None
                lados[velha].setdefault((rotulos.pop(), tipo(m)), []).append(
                    ((a, b), m.start(), lugar))
    inicios = [a for a, _ in floats]
    insercoes = []
    for (rotulo, tipo_), velhas in lados[True].items():
        novas = lados[False].get((rotulo, tipo_), [])
        if len(velhas) == len(novas) == 1 and not vizinhos(
                leitura, velhas[0][0], novas[0][0], pilcrows):
            insercoes += [(velhas[0][1], "\\DIFmovida{velha}{%s}{%s}" % (tipo_, rotulo)),
                          (novas[0][1], "\\DIFmovida{nova}{%s}{%s}" % (tipo_, rotulo))]
            lugar = velhas[0][2]
            if lugar is None:
                # Só a aba muda: a legenda e o lugar não são da marca.
                continue
            a, b = lugar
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
            bloco = leitura.bloco_em(b)
            if fim >= 0:
                k = antes_do_texto(leitura, fim + 1, inicios, pilcrows)
                par = paragrafo_novo(leitura, bloco, pilcrows) if bloco else None
                if par is None:
                    insercoes.append((k, "\\DIFmovidafim\n"))
                elif par <= k:
                    insercoes.append((k, "\\DIFmovidafim\\par\n"))
                else:
                    insercoes += [(k, "\\DIFmovidafim\n"), (par, "\\par\n")]
    for k, comando in sorted(insercoes, reverse=True):
        tex = tex[:k] + comando + tex[k:]
    return tex


def antes_do_texto(leitura, k, inicios, pilcrows):
    """Onde vai o \\DIFmovidafim, a partir da linha k, a seguinte ao
    \\end do float velho: no começo da primeira linha com texto, da
    linha em branco ou da linha do float seguinte (inicios, o \\begin
    de cada float). As linhas sem texto que ficam antes (os
    comentários, o ¶ da quebra removida ou acrescentada do
    bin/marcar-quebras.py, as marcas de bloco) só têm o que não sai no
    PDF ou o que sai em modo horizontal, como o ¶, que o \\par do
    \\DIFmovidafim apagaria."""
    tex = leitura.tex
    while (fim := tex.find("\n", k)) >= 0:
        if (not tex[k:fim].strip() or leitura.tem_texto(k, fim, ignorar=pilcrows)
                or any(k <= a < fim for a in inicios)):
            break
        k = fim + 1
    return k


def paragrafo_novo(leitura, bloco, pilcrows):
    """Onde vai o \\par do parágrafo novo que a versão nova tem no lugar
    do bloco apagado que leva a ilustração, ou None, se ela continua o
    parágrafo. O parágrafo novo é uma linha em branco fora do bloco,
    nas linhas da versão nova (linhas_novas() da leitura): entre o
    texto de antes e o \\DIFdelbegin, e a função devolve o início do
    bloco, o que leva o \\par para logo depois do \\DIFmovidafim, ou
    entre o \\DIFdelend e o texto de depois, e ela devolve o começo
    dessa linha. O texto apagado que fica entre a ilustração e o
    \\DIFdelend continua, na versão velha, o parágrafo dela, e sai sem
    recuo. O que está dentro de um bloco apagado, deste ou de outro, é
    da versão velha: a linha em branco dali não conta, nem o texto. Os
    comentários, o ¶ do bin/marcar-quebras.py (pilcrows, onde ele
    está) e as marcas de bloco do latexdiff não contam como texto."""
    antes = leitura.linhas_novas(leitura.desde, bloco.inicio)[::-1]
    if lado_com_linha_em_branco(leitura, antes, pilcrows) is not None:
        return bloco.inicio
    depois = leitura.linhas_novas(bloco.fim, len(leitura.tex))
    i = lado_com_linha_em_branco(leitura, depois, pilcrows)
    return None if i is None else depois[i][0]


def lado_com_linha_em_branco(leitura, linhas, pilcrows):
    """O índice da linha em branco que, nas linhas da versão nova de um
    lado a partir do bloco da ilustração, vem antes do texto, ou None: a
    primeira é a do \\DIFdelbegin ou do \\DIFdelend, e o texto nela vem
    antes de qualquer linha em branco daquele lado. A linha com um bloco
    apagado não está em branco: as marcas dele ficam nela."""
    for i, (a, b) in enumerate(linhas):
        if i and not leitura.tex[a:b].strip():
            return i
        if leitura.tem_texto(a, b, pular=("del",), ignorar=pilcrows):
            return None
    return None


def vizinhos(leitura, um, outro, pilcrows):
    """Se entre os dois floats nada ficou do texto de antes: fora dos
    blocos mudados, só comentários, espaços e as marcas do
    bin/marcar-quebras.py (pilcrows). A ilustração que o filtro
    dela mostra apagada e nova no mesmo lugar, como a listagem do par que
    não se compara, não mudou de lugar, também com a frase ao lado
    reescrita."""
    (_, fim), (inicio, _) = sorted([um, outro])
    return not leitura.tem_texto(fim, inicio, pular=("add", "del"), ignorar=pilcrows)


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
