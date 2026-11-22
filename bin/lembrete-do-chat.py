#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Josias Duarte Busiquia
# SPDX-License-Identifier: MIT
"""lembrete-do-chat.py — lembra o agente, a cada mensagem do autor, das
duas regras de chat que o contexto não segura sozinho: a estimativa de
páginas e a citação de cada ADR pelo número e pelo nome.

    uso: bin/lembrete-do-chat.py [--raiz DIR] < json-do-hook
         à mão: bin/lembrete-do-chat.py < /dev/null
         padrão: a raiz do checkout em que o script está (bin/..)

O Claude Code e o Codex Desktop o chamam pelo UserPromptSubmit, em
.claude/settings.json e .codex/hooks.json. O stdout entra no contexto
antes de o modelo ler a mensagem (saída 0). Saem dois blocos, e
o que chega a toda mensagem é curto:

- "Páginas": sem a menção, só a regra, em uma linha: ao tratar do
  assunto, o agente lê o Resumo em docs/processo/estimativa-de-paginas.md
  e o mostra, como o AGENTS.md pede; o bloco inteiro pesa 0,6 KB, e 1,3
  KB com os detalhes. Quando a mensagem do autor (o campo prompt do JSON)
  fala de "página", "delineamento", "rodada" ou do tamanho do texto, do
  TCC, do PDF, de um capítulo ou da análise, em qualquer caixa, com acento
  ou sem, e no plural, sai o bloco "Resumo" da nota (as páginas do PDF sem
  o anexo, da análise, do anexo de código e do PDF com o anexo e, quando
  houver, o que fica fora da conta, com a data da conta), um item por
  linha, como está na nota; quando ela fala do delineamento, do entorno
  do núcleo ou das rodadas da avaliação, ou diz "detalhes" sem "de",
  "do" ou "da" de outra coisa logo depois ("mostre os detalhes", "os
  detalhes da conta"), sai também o "Resumo, detalhes" da nota (o que
  qualifica a análise e o anexo, o delineamento e as decisões em
  aberto), mesmo sem as outras menções;
  depois o "Resumo curto" da nota, de um ou dois itens, para a sessão com a
  skill i-have-adhd ligada; e quando mostrá-los. Um item começa com "- ";
  a linha que não começa assim continua o item anterior, que a nota
  quebrou em 72 colunas, e volta a uma linha só, para o agente o copiar
  sem rejuntar. Com a menção, a regra volta no lugar do bloco quando a
  nota não se lê ou o Resumo ou os itens dele não existem, e as partes dos
  detalhes e do curto somem sozinhas quando só elas faltam: o hook
  não pode travar a mensagem.
- "ADR": a forma da citação, com o exemplo do AGENTS.md ("Onde cada
  coisa vive"). Quando a mensagem do autor (o campo prompt do JSON)
  menciona um ADR ("ADR", "ADRs" ou "ADR0029", em qualquer caixa, e não
  "adrenalina"), a linha traz também os ADRs de docs/adr/, pelo nome do
  arquivo sem o .md, NNNN-slug, que é o que o link pede; o nome em
  palavras é o slug com os acentos. Sem a menção, só a regra e o
  exemplo: a lista pesa 1,7 KB, e o agente que traz um ADR à conversa
  lista docs/adr/ ele mesmo, como o AGENTS.md pede. O título de cada
  ADR fica sempre de fora: pesa mais que o dobro do nome do arquivo e
  repete o que o slug já diz.

Nada sai quando o JSON da entrada traz agent_id ou agent_type, que o
Claude Code põe nos hooks que rodam num subagente: o lembrete é do chat
com o autor, e num subagente só pesaria. A entrada padrão se lê sempre,
até o fim: vazia (/dev/null) ou sem JSON, conta como a sessão principal.
"""
import argparse
import json
import re
import sys
import unicodedata
from pathlib import Path

NOTA = Path("docs/processo/estimativa-de-paginas.md")
ADRS = Path("docs/adr")
ARQUIVO_DE_ADR = re.compile(r"^\d{4}-.+\.md$")
# A linha de abertura de cada bloco; o grupo "resto" é o que sobra dela
# depois do rótulo, e vira o primeiro item quando não está vazio.
RESUMO = re.compile(
    r"^\*\*Resumo \((?P<data>\d{4}-\d{2}-\d{2})\):\*\*\s*(?P<resto>.*)$")
RESUMO_CURTO = re.compile(r"^\*\*Resumo curto:\*\*\s*(?P<resto>.*)$")
RESUMO_DETALHES = re.compile(r"^\*\*Resumo, detalhes:\*\*\s*(?P<resto>.*)$")

SKILL_DO_CURTO = "i-have-adhd"
CABECALHO_DO_CURTO = f"Resumo curto, para a skill {SKILL_DO_CURTO} ligada:"
CABECALHO_DOS_DETALHES = "Resumo, detalhes, porque a mensagem fala deles:"
ASSUNTO = ("ao tratar do delineamento, das rodadas da avaliação ou do tamanho "
           "do texto")
QUANDO = f"Mostre o Resumo, um item por linha, {ASSUNTO}"
QUANDO_O_CURTO = f", e o curto quando a skill {SKILL_DO_CURTO} estiver ligada"
QUANDO_OS_DETALHES = ("; os detalhes, só quando a mensagem falar deles, do "
                      "delineamento, do entorno ou das rodadas da avaliação")
QUEM_REFAZ = "; quem refizer a conta troca os blocos e a data da nota."
REGRA_DAS_PAGINAS = (
    f"Páginas: {ASSUNTO}, leia o Resumo em {NOTA} e mostre-o, um item por "
    f"linha, e o curto quando a skill {SKILL_DO_CURTO} estiver ligada; a nota "
    "diz quando vêm os detalhes.")
# Casa com a mensagem sem os acentos: "páginas", "pagina", "rodadas",
# "tamanho do TCC", "tamanho de um capítulo", "tamanhos dos capítulos";
# não "paginação" nem "tamanho do botão". O objeto vem na mesma frase de
# "tamanho", a qualquer distância: o falso disparo custa só o peso do bloco.
# A busca a partir de um "tamanho" para no seguinte, que também antecede o
# objeto; sem isso, o custo é quadrático e "tamanho " repetido passa do
# timeout do hook.
MENCAO_DE_PAGINAS = re.compile(
    r"\b(?:paginas?|rodadas?"
    r"|tamanhos?\b(?:(?!tamanho)[^.?!])*?"
    r"\b(?:textos?|tccs?|pdfs?|capitulos?|analises?))\b",
    re.IGNORECASE)
# Casa com a mensagem sem os acentos e com os espaços normalizados: "o
# entorno", "as rodadas da avaliação", "mostre os detalhes", "o Resumo com
# detalhes", "detalhes da conta"; não "a 2.ª rodada" nem "rodada de revisão",
# que trazem só o Resumo, nem "os detalhes da figura" e "em detalhes". É uma
# busca por palavras, e não por sentido: "detalhes sobre a figura" dispara, e
# o falso disparo custa só o peso do bloco.
MENCAO_DOS_DETALHES = re.compile(
    r"\b(?:delineamentos?|entornos?|rodadas? d[ea] avaliacao"
    r"|(?<!\bem )detalhes(?! d(?:[eoa]s?|ess[ea]s?|est[ea]s?) )"
    r"|detalhes? d(?:[eoa]s?|ess[ea]s?|est[ea]s?) "
    r"(?:resumo|estimativas?|paginas?|contas?))\b",
    re.IGNORECASE)
REGRA_DOS_ADRS = (
    "ADR: cite pelo número e pelo nome, num link para o arquivo, "
    "\"[ADR 0023: o texto não aprovado fica na árvore de trabalho até a "
    "revisão](docs/adr/0023-texto-nao-aprovado-fica-na-arvore-de-"
    "trabalho-ate-a-revisao.md)\", nunca só \"ADR 0023\".")
# "ADR", "ADRs", "ADR0029" e "ADR-0029"; não "adrenalina" nem "madrasta".
MENCAO_DE_ADR = re.compile(r"\bADR(?:s?\b|\d)", re.IGNORECASE)


def itens(linhas, i, primeira):
    """Os itens do bloco que abre em linhas[i], um por linha de saída.

    `primeira` é o que sobra da linha de abertura depois do rótulo; o
    bloco vai até a linha em branco. A linha que começa com "- " abre um
    item; qualquer outra continua o anterior, que a nota quebrou em 72
    colunas, com recuo ou sem (o parágrafo corrido vira um item só).
    """
    resultado = [primeira.strip()] if primeira.strip() else []
    for linha in linhas[i + 1:]:
        if not linha.strip():
            break
        if linha.startswith("- ") or not resultado:
            resultado.append(linha.strip())
        else:
            resultado[-1] += " " + linha.strip()
    return resultado


def bloco(texto, abertura):
    """(o casamento da linha de abertura, itens) do primeiro bloco da nota
    cuja linha de abertura casa com `abertura`, ou None sem o bloco ou
    sem item nenhum nele: um bloco vazio não é bloco."""
    linhas = texto.splitlines()
    for i, linha in enumerate(linhas):
        m = abertura.match(linha)
        if m:
            lista = itens(linhas, i, m.group("resto"))
            return (m, lista) if lista else None
    return None


def resumo(texto):
    """(data, itens) do bloco "Resumo" da nota, ou None se não há."""
    achado = bloco(texto, RESUMO)
    if not achado:
        return None
    m, lista = achado
    return m.group("data"), lista


def resumo_curto(texto):
    """Os itens do bloco "Resumo curto" da nota, ou None se não há."""
    achado = bloco(texto, RESUMO_CURTO)
    return achado[1] if achado else None


def resumo_detalhes(texto):
    """Os itens do bloco "Resumo, detalhes" da nota, ou None se não há."""
    achado = bloco(texto, RESUMO_DETALHES)
    return achado[1] if achado else None


def bloco_das_paginas(raiz, com_detalhes):
    """As linhas do bloco "Páginas", ou None sem a nota ou sem o Resumo; os
    detalhes da nota vêm com com_detalhes."""
    try:
        texto = (raiz / NOTA).read_text(encoding="utf-8")
    except (OSError, UnicodeError):
        return None
    achado = resumo(texto)
    if not achado:
        return None
    data, lista = achado
    saida = [f"Páginas (Resumo de {data}, {NOTA}):", *lista]
    detalhes = resumo_detalhes(texto) if com_detalhes else None
    if detalhes:
        saida += [CABECALHO_DOS_DETALHES, *detalhes]
    curto = resumo_curto(texto)
    if curto:
        saida += [CABECALHO_DO_CURTO, *curto]
    saida.append(QUANDO + (QUANDO_O_CURTO if curto else "")
                 + (QUANDO_OS_DETALHES if detalhes else "") + QUEM_REFAZ)
    return saida


def adrs(raiz):
    """Os nomes dos arquivos de docs/adr/ sem o .md, em ordem."""
    try:
        return sorted(p.stem for p in (raiz / ADRS).iterdir()
                      if ARQUIVO_DE_ADR.match(p.name))
    except OSError:
        return []


def linha_dos_adrs(lista):
    """A regra da citação, com a lista dos ADRs quando ela vem."""
    if not lista:
        return REGRA_DOS_ADRS
    return f"{REGRA_DOS_ADRS} Existem ({ADRS}/<nome>.md): {'; '.join(lista)}."


def dados_do_hook(entrada):
    """O JSON do hook, ou {} quando a entrada está vazia ou não é JSON."""
    try:
        dados = json.loads(entrada.read() or "{}")
    except (ValueError, OSError, RecursionError):
        return {}
    return dados if isinstance(dados, dict) else {}


def sem_acentos(texto):
    """O texto sem os acentos: "página" vira "pagina"."""
    return "".join(c for c in unicodedata.normalize("NFD", texto)
                   if not unicodedata.combining(c))


def main(argv=None, entrada=None, saida=sys.stdout):
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--raiz", type=Path, help="a raiz do checkout a ler")
    args = ap.parse_args(argv)
    dados = dados_do_hook(sys.stdin if entrada is None else entrada)
    if dados.get("agent_id") or dados.get("agent_type"):
        return 0
    raiz = args.raiz or Path(__file__).resolve().parent.parent
    prompt = dados.get("prompt")
    if not isinstance(prompt, str):
        prompt = ""
    limpo = " ".join(sem_acentos(prompt).split())
    com_detalhes = bool(MENCAO_DOS_DETALHES.search(limpo))
    paginas = (bloco_das_paginas(raiz, com_detalhes)
               if com_detalhes or MENCAO_DE_PAGINAS.search(limpo) else None)
    print("\n".join(paginas or [REGRA_DAS_PAGINAS]), file=saida)
    mencionou = MENCAO_DE_ADR.search(prompt)
    print(linha_dos_adrs(adrs(raiz) if mencionou else []), file=saida)
    return 0


if __name__ == "__main__":
    sys.exit(main())
