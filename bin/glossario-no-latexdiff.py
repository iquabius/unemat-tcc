#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Josias Duarte Busiquia
# SPDX-License-Identifier: MIT
"""glossario-no-latexdiff.py — marca no latexdiff os verbetes do glossário
pós-textual e da lista de siglas cuja descrição mudou.

    uso: latexdiff ... | bin/glossario-no-latexdiff.py VELHO.tex NOVO.tex \\
             [VELHO.tex NOVO.tex ...]

Cada par é o mesmo arquivo de verbetes dos dois lados (o de VELHO pode não
existir), o glossario.tex e o siglas.tex, e o nome do de NOVO, sem o .tex,
diz a linha que ele troca: \\loadglsentries{glossario} e
\\loadglsentries{siglas}. Os dois entram no tcc.tex pelo \\loadglsentries do
preâmbulo (ADR 0027 e ADR 0047), que o latexdiff --flatten não expande, e o
latexdiff não marca o preâmbulo: o TeX lia os arquivos do diretório em que
compila, e o verbete que mudou saía no PDF com o texto novo e sem marca,
como a sigla nova na lista de siglas.

Este filtro troca a linha de cada \\loadglsentries da saída do latexdiff
pelos verbetes do NOVO.tex dela, e a descrição que mudou sai inteira
duas vezes, a velha e depois a nova. No LuaLaTeX, como na comparação do
Cursor (escolha do autor de 2026-11-12, entre o \\hl do soul e o
\\highLight do lua-ul, num protótipo): a velha no fundo vermelho claro, a
nova no verde claro, e em cada uma, no tom forte, as palavras que o
difflib não casa com as da outra. Um comando com os argumentos (\\cites[p.
1]{a}[p. 2]{b}) conta como uma palavra só, e o \\highLight aceita o
comando dentro. A descrição com um comando fora dos que a marca sabe
dividir (marcavel()), como um ambiente ou uma declaração, sai inteira no
tom forte, dos dois lados. No pdflatex, que compila o latexdiff dos marcos
de antes de 2026-11-12 (bin/gerar-versao.sh), a velha sai em vermelho e a
nova em azul, só na cor, como antes: o \\hl do soul não aceita o \\cite
dentro, e o \\sout e o \\uwave por palavra não se testaram. O verbete novo
sai com a descrição no tom forte do verde, ou em azul, e o que saiu
continua definido, com ela no vermelho forte, ou em vermelho, para o
\\DELgls do texto apagado achar o rótulo. Ele aparece na lista quando o
texto apagado o usa, com a página dele: o \\DELgls de um rótulo que saiu
registra o uso (\\DIFglssaiu e \\DIFglsusou, nas MACROS), e o de um rótulo
que ficou, não. O rótulo que sai de um arquivo e entra no outro (da
lista de siglas para o glossário) muda de lista e se define uma vez só,
como novo no arquivo em que entrou. Os tons e o \\ifLuaTeX vêm do bloco
que o bin/latexdiff-tcc.sh põe no fim do preâmbulo.
No verbete que muda, só a description se marca: no text e no plural, a
marca iria aos usos no texto que imprimem o campo, e no sort, à ordem. O
verbete que
entrou ou saiu inteiro leva marcado também o name, no tom forte, o título
dele na lista (a sigla, na lista de siglas), para se ver de longe que o
verbete inteiro é novo ou saiu (pedido do autor de 2026-11-26): com o text
e o sort no verbete, o name só sai na lista, e o sort guarda a ordem; sem
um deles, o glossaries usa o name no lugar, e o título fica sem marca.
Descrições que diferem só nos espaços contam como iguais. A nova começa
noutra linha; no glossário, uma lista, recuada da largura do título do
verbete (\\DIFglsrecuo), e na lista de siglas, uma tabela, na mesma célula, e
quebra as linhas onde o PDF sem marcas as quebra: com o título antes só da
velha, as duas quebravam em lugares diferentes mesmo com as mesmas
palavras (escolha do autor de 2026-11-12). A marca chama o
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
latexdiff sair mesmo assim, com o glossário sem marca. Cada par se trata
sozinho, e as macros saem uma vez, antes do primeiro bloco do preâmbulo,
porque o glossaries guarda a chamada delas ao definir o verbete.
"""
import difflib
import re
import sys
from collections import namedtuple
from pathlib import Path

def linha(nome):
    """A linha do \\loadglsentries{nome}, com o comentário até o fim."""
    return re.compile(r"^[ \t]*\\loadglsentries\{%s\}.*\n?" % re.escape(nome),
                      re.M)


def com_tipo(nome):
    """A linha do \\loadglsentries[tipo]{nome}, que fica como está."""
    return re.compile(r"^[ \t]*\\loadglsentries\[[^\]]*\]\{%s\}"
                      % re.escape(nome), re.M)


ENTRADA = re.compile(r"\\newglossaryentry\s*\{([^{}]*)\}\s*\{")
DESCRICAO = re.compile(r"(?<![\w-])description\s*=\s*\{")
NOME = re.compile(r"(?<![\w-])name\s*=\s*\{")
TEXTO = re.compile(r"(?<![\w-])text\s*=\s*\{")
ORDEM = re.compile(r"(?<![\w-])sort\s*=\s*\{")
# As barras pares antes do % ficam; do % ao fim da linha é o comentário.
COMENTARIO = re.compile(r"(?<!\\)((?:\\\\)*)(%[^\n]*)")
# O comando de letras no fim do que fica antes de um comentário (lido()).
FIM_EM_COMANDO = re.compile(r"(?<!\\)(?:\\\\)*\\[A-Za-z]+\*?$")
# Os espaços que o TeX junta, e não o espaço não separável, e o comando de
# um símbolo, que guarda o espaço do \ (barra e espaço).
ESPACOS = re.compile(r"\\.|[ \t]+", re.S)

# Robustos, para o glossaries guardar a chamada e não a expansão dela. O
# \dif@abre e o \dif@fecha se chamam pelo nome inteiro, que a busca acha,
# e pelo \csname, porque o @ fora do \makeatletter não é letra. O
# \leavevmode abre o parágrafo antes da marca: na lista de siglas, a
# descrição começa a célula p{} da longtable em modo vertical, e a cor do
# pdflatex ou a escrita do \dif@abre, postas ali, fazem a célula descer
# uma linha.
MACROS = (
    "%DIF GLOSSARIO (bin/glossario-no-latexdiff.py)\n"
    "\\DeclareRobustCommand{\\DIFglsabre}{\\leavevmode"
    "\\ifcsname dif@abre\\endcsname"
    "\\csname dif@abre\\endcsname\\fi}\n"
    "\\DeclareRobustCommand{\\DIFglsfecha}{\\ifcsname dif@fecha\\endcsname"
    "\\csname dif@fecha\\endcsname\\fi}\n"
    "\\DeclareRobustCommand{\\DIFglsdel}[1]{\\DIFglsabre"
    "{\\ifLuaTeX\\else\\color{red}\\fi#1}\\DIFglsfecha}\n"
    "\\DeclareRobustCommand{\\DIFglsadd}[1]{\\DIFglsabre"
    "{\\ifLuaTeX\\else\\color{blue}\\fi#1}\\DIFglsfecha}\n"
    # O trecho que o difflib casa nos dois lados (claro) e o que ele não
    # casa (forte), no \DIFfundo do bin/latexdiff-tcc.sh.
    "\\DeclareRobustCommand{\\DIFglsdeligual}[1]{\\ifLuaTeX"
    "\\DIFfundo{DIFdelclaro}{#1}\\else#1\\fi}\n"
    "\\DeclareRobustCommand{\\DIFglsdelmudou}[1]{\\ifLuaTeX"
    "\\DIFfundo{DIFdelforte}{#1}\\else#1\\fi}\n"
    "\\DeclareRobustCommand{\\DIFglsaddigual}[1]{\\ifLuaTeX"
    "\\DIFfundo{DIFaddclaro}{#1}\\else#1\\fi}\n"
    "\\DeclareRobustCommand{\\DIFglsaddmudou}[1]{\\ifLuaTeX"
    "\\DIFfundo{DIFaddforte}{#1}\\else#1\\fi}\n"
    # A nova começa noutra linha, recuada da largura do rótulo do verbete
    # na lista do glossário (\itemindent mais o \makelabel, como no \item),
    # para as duas quebrarem as linhas nos mesmos lugares quando têm as
    # mesmas palavras. Fora do glossário, como no \glsdesc do texto, só um
    # espaço: o \makelabel existe sempre (o do kernel é o erro "Lonely
    # \item"), e por isso a marca é o \DIFglsnalista, que o gancho do
    # ambiente theglossary define só dentro dele. A lista de siglas é uma
    # longtable, fora de lista (\@listdepth zero), e a nova só desce de
    # linha na célula da descrição, que já começa alinhada.
    "\\newlength{\\DIFglsrecuolargura}\n"
    "\\AddToHook{env/theglossary/begin}{\\def\\DIFglsnalista{}}\n"
    "\\DeclareRobustCommand{\\DIFglsrecuo}[1]{\\ifdefined\\DIFglsnalista"
    "\\par\\noindent\\ifnum\\csname @listdepth\\endcsname>0 "
    "\\settowidth{\\DIFglsrecuolargura}"
    "{\\makelabel{\\glossentryname{#1}}}"
    "\\hspace*{\\dimexpr\\itemindent+\\DIFglsrecuolargura\\relax}\\fi"
    "\\else\\space\\fi}\n"
    # As listas imprimem só o verbete usado, e o \DELgls do texto apagado
    # lê o campo sem registrar o uso: o verbete que saiu inteiro sumia da
    # lista com a marca. O \DIFglssaiu guarda o rótulo que saiu, e o
    # \DIFglsusou, que o \DELgls... do bin/latexdiff-tcc.sh chama, registra
    # o uso só dele, com a página do texto apagado; o verbete que ficou não
    # ganha a página do uso apagado.
    "\\newcommand{\\DIFglssaiu}[1]{\\expandafter\\def"
    "\\csname DIFglssaiu@#1\\endcsname{}}\n"
    "\\DeclareRobustCommand{\\DIFglsusou}[1]{\\ifcsname DIFglssaiu@#1"
    "\\endcsname\\glsadd{#1}\\fi}\n"
)


def fecho(nome):
    """A linha que fecha o bloco dos verbetes de nome.tex."""
    if nome == "glossario":
        return "%DIF FIM DO GLOSSARIO\n"
    return "%%DIF FIM DE %s.tex\n" % nome

# Onde fica cada verbete no texto: [ini, fim) do \newglossaryentry inteiro,
# desc, o [ini, fim) do valor da description, e nome, o do name, ou None.
# O nome só vale com o text e o sort no verbete: sem eles, o glossaries
# usa o name no texto e na ordem, e a marca iria junto.
Verbete = namedtuple("Verbete", "ini fim desc nome")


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


def descricao(texto, ini, fim, campo=DESCRICAO):
    """O (início, fim) do valor do campo (a description, ou o name com
    NOME) no nível de cima de texto[ini:fim], ou None."""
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
            m = campo.match(texto, i)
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
            m.start(), fim + 1, descricao(limpo, m.end(), fim),
            descricao(limpo, m.end(), fim, NOME)
            if descricao(limpo, m.end(), fim, TEXTO)
            and descricao(limpo, m.end(), fim, ORDEM) else None)
        pos = fim + 1


def valor(texto, v):
    """O valor da description do verbete v em texto, ou None sem ela."""
    return texto[v.desc[0]:v.desc[1]] if v.desc else None


def mesmo(a, b):
    """Se a e b dizem o mesmo, lidos como o TeX os lê (lido())."""
    return lido(a) == lido(b)


def lido(texto):
    """O texto como o TeX o lê, linha a linha: cada linha perde o recuo e
    os espaços do fim, e o fim dela vale um espaço, salvo depois de um
    comentário, que o tira ("inter%" com "face" embaixo é "interface"); a
    linha vazia no meio é um \\par, que fica no verbete marcado; o comando
    de letras antes do comentário ganha um espaço, que o TeX pula, para não
    se emendar à palavra seguinte (\\par% e "Outro" embaixo dão \\par
    Outro). Só os espaços e as tabulações se juntam, e o \\ (barra e
    espaço) guarda o dele: sem ele, no fim, a barra escaparia a chave que
    fecha a marca."""
    linhas = texto.split("\n")
    partes = []
    for k, linha in enumerate(linhas):
        m = COMENTARIO.search(linha)
        if m:
            linha = linha[:m.start(2)]
        if 0 < k:
            linha = linha.lstrip(" \t")
        if 0 < k < len(linhas) - 1 and not m and not linha.strip(" \t"):
            if not partes or partes[-1] != " \\par ":
                partes.append(" \\par ")
            continue
        if m:
            if FIM_EM_COMANDO.search(linha):
                linha += " "
        elif k < len(linhas) - 1:
            linha = linha.rstrip(" \t") + " "
        partes.append(linha)
    texto = ESPACOS.sub(lambda e: e.group() if e.group()[0] == "\\" else " ",
                        "".join(partes)).lstrip(" ")
    fim = texto.rstrip(" ")
    if (len(fim) - len(fim.rstrip("\\"))) % 2:
        fim += " "
    return fim


def palavras(texto):
    """As palavras de um texto já lido: o que fica entre espaços fora das
    chaves, e um comando leva junto os argumentos entre colchetes, que podem
    ter espaço dentro (\\cites[p.~1, 4]{a}), também no meio da palavra
    ((\\cite[p. 1]{a}), interfaces~\\cite[p. 1]{a}), e a fórmula ($x + y$,
    \\(x + y\\)) não se divide."""
    out = []
    i, n = 0, len(texto)
    while i < n:
        if texto[i] == " ":
            i += 1
            continue
        ini = i
        while i < n and texto[i] != " ":
            c = texto[i]
            if c == "$" or texto.startswith(("\\(", "\\["), i):
                # A fórmula é uma palavra só: o realce que fechasse o grupo
                # no meio dela deixaria a matemática aberta.
                i = fim_da_formula(texto, i)
            elif c == "\\":
                i = fim_do_comando(texto, i)
            elif c == "{":
                i = fecha(texto, i + 1) + 1
            else:
                i += 1
        out.append(texto[ini:i])
    return out


# Os comandos que a marca por palavra sabe dividir: os que levam o
# argumento entre chaves e não mudam nada além dele, os sem argumento que
# só imprimem e os de um símbolo de UM_SIMBOLO. Fora deles, a descrição sai
# marcada inteira (marcavel()).
COM_ARGUMENTO = {
    "cite", "cites", "textcite", "textcites", "parencite", "parencites",
    "autocite", "autocites", "citeauthor", "citeyear",
    "gls", "glspl", "Gls", "Glspl",
    "emph", "textbf", "textit", "texttt", "textsc", "textsf", "textrm",
    "textup", "enquote", "mbox", "url", "href", "ref", "autoref",
}
SEM_ARGUMENTO = {"par", "ldots", "dots", "LaTeX", "TeX"}
# Os comandos de um símbolo que imprimem o símbolo ou o espaço fino (\,),
# ou que abrem e fecham a fórmula, que palavras() não divide. Os outros de
# um símbolo ficam fora, e alguns levam o que vem depois, mesmo depois de
# espaço: o acento leva a letra (\' a), e a quebra de linha, a distância
# entre colchetes (\\ [2pt]).
UM_SIMBOLO = set("%&#_${},()[]")
# Os de COM_ARGUMENTO com mais de um argumento obrigatório entre chaves.
CHAVES = {"href": 2}
COMANDO = re.compile(r"\\(?:([A-Za-z]+)\*?|(.))", re.S)


def marcavel(texto):
    """Se a marca por palavra divide o texto já lido sem mudar o que ele
    imprime: cada comando é dos de COM_ARGUMENTO, terminado no argumento
    entre chaves e com os obrigatórios (CHAVES) entre chaves, ou dos de
    SEM_ARGUMENTO ou UM_SIMBOLO. Um ambiente (\\begin) ou uma declaração
    (\\itshape, \\color{red}) partidos entre duas marcas deixariam a
    matemática aberta ou perderiam o efeito depois da primeira, e o
    comando com o argumento sem chaves (\\emph a, \\cite[p. 1] a,
    \\href{u} a, o acento \\' a, o \\\\ [2pt]) teria o argumento separado
    dele."""
    for m in COMANDO.finditer(texto):
        if m.group(2) is not None:
            if m.group(2) in UM_SIMBOLO:
                continue
            return False
        nome = m.group(1)
        if nome in SEM_ARGUMENTO:
            continue
        fim, chaves = argumentos(texto, m.start())
        if (nome not in COM_ARGUMENTO or texto[fim - 1] != "}"
                or chaves < CHAVES.get(nome, 1)):
            return False
    return True


def fim_do_comando(texto, i):
    """O índice logo depois do comando que começa em texto[i], com os
    argumentos entre chaves e colchetes que vêm colados a ele ou depois de
    espaços, que o TeX aceita (\\emph {x}, \\cites[p.~1]{a}[p. 2]{b}). O
    comando de um símbolo só (\\%, \\') termina no símbolo; o que leva
    argumento sem chaves (o acento, o \\\\ [2pt]) o marcavel() recusa."""
    return argumentos(texto, i)[0]


def argumentos(texto, i):
    """O fim_do_comando() e quantos argumentos entre chaves ele leu."""
    n = len(texto)
    fim = i + 1
    chaves = 0
    while fim < n and texto[fim].isalpha():
        fim += 1
    if fim == i + 1:
        return i + 2, 0
    if fim < n and texto[fim] == "*":
        fim += 1  # a forma estrelada: \cite*[p. 1]{a}
    while True:
        j = fim
        while j < n and texto[j] == " ":
            j += 1
        if j < n and texto[j] == "{":
            fim = fecha(texto, j + 1) + 1
            chaves += 1
        elif j < n and texto[j] == "[":
            # O \] não fecha o colchete, que o TeX procura como caractere.
            j += 1
            while j < n and texto[j] != "]":
                if texto[j] == "{":
                    j = fecha(texto, j + 1) + 1
                else:
                    j += 2 if texto[j] == "\\" else 1
            fim = min(j + 1, n)
        else:
            return fim, chaves


def fim_da_formula(texto, i):
    """O índice logo depois da fórmula que abre em texto[i] ($, $$, \\( ou
    \\[), ou o fim do texto, se ela não fechar."""
    if texto.startswith("$$", i):
        fim = "$$"
    elif texto[i] == "$":
        fim = "$"
    else:
        fim = "\\)" if texto[i + 1] == "(" else "\\]"
    j = i + len(fim)  # a abertura tem a largura do fecho
    while j < len(texto):
        if texto.startswith(fim, j):
            return j + len(fim)
        j += 2 if texto[j] == "\\" else 1
    return len(texto)


def por_palavra(texto, mudou, igual, forte):
    """O texto, como lista de palavras com a marca de mudança de cada uma,
    em corridas de \\<igual>{...} e \\<forte>{...}. O espaço entre duas
    corridas fica dentro da de tom claro, para o fundo não ter fresta e o
    tom forte ficar só nas palavras."""
    corridas = []
    for w, m in zip(texto, mudou):
        if corridas and corridas[-1][0] == m:
            corridas[-1][1].append(w)
        else:
            corridas.append((m, [w]))
    saida = []
    for k, (m, ws) in enumerate(corridas):
        corpo = " ".join(ws)
        if not m:
            corpo = ((" " if k else "") + corpo
                     + (" " if k + 1 < len(corridas) else ""))
        saida.append("\\%s{%s}" % (forte if m else igual, corpo))
    return "".join(saida)


def comparar(velha, nova):
    """As duas descrições marcadas por palavra: (velha, nova). Se uma delas
    não é marcavel(), as duas saem inteiras no tom forte."""
    velha, nova = lido(velha), lido(nova)
    if not (marcavel(velha) and marcavel(nova)):
        return "\\DIFglsdelmudou{%s}" % velha, "\\DIFglsaddmudou{%s}" % nova
    a, b = palavras(velha), palavras(nova)
    ma, mb = [True] * len(a), [True] * len(b)
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    for i, j, n in sm.get_matching_blocks():
        ma[i:i + n] = [False] * n
        mb[j:j + n] = [False] * n
    return (por_palavra(a, ma, "DIFglsdeligual", "DIFglsdelmudou"),
            por_palavra(b, mb, "DIFglsaddigual", "DIFglsaddmudou"))


def trocar(texto, trocas):
    """O texto com cada (ini, fim, novo) de trocas no lugar de
    texto[ini:fim]; as trocas não se sobrepõem."""
    partes = []
    pos = 0
    for ini, fim, novo in sorted(trocas):
        partes.append(texto[pos:ini])
        partes.append(novo)
        pos = fim
    partes.append(texto[pos:])
    return "".join(partes)


def inteiro(texto, span, lado):
    """A troca que marca texto[span] inteiro no tom forte do lado ("add" ou
    "del")."""
    ini, fim = span
    return (ini, fim, "\\DIFgls%s{\\DIFgls%smudou{%s}}"
            % (lado, lado, texto[ini:fim]))


def marcar(velho, novo, outros=frozenset()):
    """Os verbetes de novo, com as descrições mudadas marcadas, e depois os
    que só velho tem. O verbete que entrou ou saiu inteiro leva marcado
    também o name, o título dele na lista. O que saiu e leva um rótulo de
    outros, os rótulos dos outros arquivos de verbetes do lado novo, mudou
    de lista e não se define de novo: o TeX recusaria a segunda definição.
    Cada um que saiu ganha o \\DIFglssaiu, para o texto apagado que o usa o
    pôr na lista."""
    antigos = verbetes(velho)
    atuais = verbetes(novo)
    trocas = []
    for rotulo, v in atuais.items():
        if not v.desc:
            continue
        nova = valor(novo, v)
        a = antigos.get(rotulo)
        velha = valor(velho, a) if a else None
        if velha is not None and mesmo(velha, nova):
            continue
        if velha is None:
            trocas.append(inteiro(novo, v.desc, "add"))
            if a is None and v.nome:
                trocas.append(inteiro(novo, v.nome, "add"))
        else:
            antes, depois = comparar(velha, nova)
            trocas.append((v.desc[0], v.desc[1], "\\DIFglsdel{" + antes
                           + "}\\DIFglsrecuo{" + rotulo + "}\\DIFglsadd{"
                           + depois + "}"))
    partes = [trocar(novo, trocas)]
    saidos = [r for r in antigos if r not in atuais and r not in outros]
    for rotulo in sorted(saidos, key=lambda r: antigos[r].ini):
        a = antigos[rotulo]
        trecho = velho[a.ini:a.fim]
        campos = [a.desc, a.nome]
        trecho = trocar(trecho, [
            inteiro(trecho, (c[0] - a.ini, c[1] - a.ini), "del")
            for c in campos if c])
        partes.append("\n%DIF verbete que saiu\n" + trecho
                      + "\n\\DIFglssaiu{" + rotulo + "}\n")
    return "".join(partes)


def avisar(motivo, nome="glossario"):
    print(f"glossario-no-latexdiff.py: {motivo}; os verbetes de {nome}.tex "
          "ficam sem marca", file=sys.stderr)


def filtrar(tex, velho, novo, nome="glossario", macros=True,
            outros=frozenset()):
    """A saída do latexdiff com a linha do \\loadglsentries{nome} trocada
    pelos verbetes marcados, precedidos das MACROS se macros; outros, como
    no marcar()."""
    if com_tipo(nome).search(tex):
        avisar("\\loadglsentries com o tipo do glossário", nome)
    m = linha(nome).search(tex)
    if not m:
        return tex
    if novo is None:
        avisar(f"sem o {nome}.tex do lado novo", nome)
        return tex
    try:
        corpo = marcar(velho or "", novo, outros)
    except ValueError as erro:
        avisar(erro, nome)
        return tex
    if not corpo.endswith("\n"):
        corpo += "\n"
    bloco = (MACROS if macros else "") + corpo + fecho(nome)
    return tex[:m.start()] + bloco + tex[m.end():]


def filtrar_todos(tex, pares):
    """filtrar() de cada (nome, velho, novo), na ordem em que as linhas
    aparecem em tex, com as MACROS só no primeiro bloco trocado. Os
    rótulos do lado novo de cada arquivo vão aos outros, para o verbete
    que muda de lista não se definir duas vezes."""
    def onde(par):
        m = linha(par[0]).search(tex)
        return m.start() if m else len(tex)

    def rotulos(novo):
        # O arquivo que não se lê (a chave sem par) avisa no filtrar() dele.
        try:
            return set(verbetes(novo)) if novo else set()
        except ValueError:
            return set()
    novos = {nome: rotulos(novo) for nome, _, novo in pares}
    com_macros = True
    for nome, velho, novo in sorted(pares, key=onde):
        outros = set().union(*(r for n, r in novos.items() if n != nome))
        saida = filtrar(tex, velho, novo, nome, com_macros, outros)
        if saida != tex:
            com_macros = False
        tex = saida
    return tex


def ler(caminho):
    p = Path(caminho)
    return p.read_text(encoding="utf-8") if p.is_file() else None


def main(argv):
    if len(argv) < 3 or len(argv) % 2 == 0:
        print("uso: glossario-no-latexdiff.py VELHO.tex NOVO.tex "
              "[VELHO.tex NOVO.tex ...] <entrada", file=sys.stderr)
        return 2
    pares = [(Path(argv[k + 1]).stem, ler(argv[k]), ler(argv[k + 1]))
             for k in range(1, len(argv), 2)]
    # Em utf-8 fora do locale, como o bin/figura-no-latexdiff.py do mesmo pipe.
    tex = sys.stdin.buffer.read().decode("utf-8", "surrogateescape")
    saida = filtrar_todos(tex, pares)
    sys.stdout.buffer.write(saida.encode("utf-8", "surrogateescape"))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
