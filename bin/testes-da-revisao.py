#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Josias Duarte Busiquia
# SPDX-License-Identifier: MIT
"""testes-da-revisao.py — o teste que o git revisao pronto roda antes de
marcar a ponta (a linha "teste:" do .config/revisao): a conferência das
mensagens da série e, escolhidos pelos arquivos que mudam de
GIT_REVISAO_BASE a GIT_REVISAO_PONTA nos caminhos de código da lista da
base ou da ponta e na especificação (interfaces-graficas/openspec/, que a
lista deixa de fora por ser .md), os testes do que mudou.

    uso: bin/testes-da-revisao.py [--mostrar]
         --mostrar: diz o que rodaria, sem rodar

Sem GIT_REVISAO_PONTA, como quando se roda à mão antes do commit, contam
os arquivos que mudam da base até a árvore de trabalho, com os novos.
Com ela, como no pronto, recusa a especificação mudada fora do commit
quando o plano a confere: o git-revisao confere só os caminhos de
código, e a conferência da especificação leria a árvore de trabalho, e
não a ponta. Com --mostrar, o plano sai assim mesmo, e a recusa vira
aviso.

O que muda escolhe o que roda:

- com base, sempre, antes do resto: as mensagens da série
  (bin/conferir-commit.py --serie base..ponta), porque o rebase que
  condensa o ramo troca os shas que elas citam e reescreve mensagens
  sem passar pelo hook que as confere no git commit; isso vale também
  no ramo que não muda código;
- um arquivo de uma pasta que tem test_*.py, como bin/: a unittest da
  pasta;
- um arquivo de scripts/ com uma pasta tests/ ao lado, como os da skill
  escrita-academica: a unittest de tests/, e, quando um script de outra
  pasta o importa (IMPORTADO_POR, como o paragrafos_org.py, que o
  bin/conferir-fontes.py importa), também a unittest dessa pasta;
- interfaces-graficas/<interface>/: o teste de conformidade e as capturas
  (--conferir) dela, a especificação, a formatação, o lint e os termos
  nos comentários (npm run conferir-termos);
- interfaces-graficas/openspec/: a especificação;
- interfaces-graficas/ast-grep/ e o sgconfig.yml: as regras do ast-grep
  (o ast-grep test), a especificação, que as usa, a formatação e o lint,
  que roda sempre com ela (interfaces-graficas/AGENTS.md, "Formatação"),
  e os termos nos comentários, que são regras do ast-grep;
- interfaces-graficas/autorais/: nada, porque o código dali está
  congelado;
- o resto de interfaces-graficas/ (package.json, capturar.mts...): o teste
  de conformidade e as capturas de todas as interfaces, as regras do
  ast-grep, a especificação, a formatação, o lint e os termos nos
  comentários;
- .dir-locals.el: a unittest de bin/;
- .config/revisao, .tool-versions, ou nenhuma base: tudo.

Roda na worktree em que se marca. A que não tem
interfaces-graficas/node_modules, ou em que mudam o package.json ou o
package-lock.json, ganha um npm ci.
Para no primeiro comando que falha, com a saída dele.
"""
import os
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
IMPL = "interfaces-graficas"
OPENSPEC = f"{IMPL}/openspec"
TUDO = {".config/revisao", ".tool-versions"}
DEPENDENCIAS = {f"{IMPL}/package.json", f"{IMPL}/package-lock.json"}
AST_GREP = f"{IMPL}/ast-grep"
SGCONFIG = f"{IMPL}/sgconfig.yml"
# O módulo de uma skill que um script de outra pasta importa, e a pasta
# cujos testes rodam também quando ele muda. O test_testes_da_revisao.py
# confere a lista contra os .py de bin/ que nomeiam, entre aspas, a pasta
# scripts de uma skill: cada linha que é só `import x`, com ou sem
# comentário depois, cujo x.py está nessa pasta; `import x as y`,
# `import x, a`, `from x import` e o import recuado ficam fora da
# conferência.
IMPORTADO_POR = {
    ".claude/skills/escrita-academica/scripts/paragrafos_org.py": "bin",
}

REGRAS = ("regras do ast-grep", IMPL, ["npm", "run", "-s", "testar-regras"])
ESPECIFICACAO = ("especificação", IMPL, ["npm", "run", "-s", "conferir-especificacao"])
FORMATACAO = ("formatação", IMPL, ["npm", "run", "-s", "conferir-formatacao"])
LINT = ("lint", IMPL, ["npm", "run", "-s", "lint"])
TERMOS = ("termos nos comentários", IMPL, ["npm", "run", "-s", "conferir-termos"])


def git(*args):
    return subprocess.run(["git", *args], cwd=RAIZ, check=True,
                          capture_output=True, text=True).stdout


def nomes(saida):
    return [a for a in saida.split("\0") if a]


def caminhos_de_codigo(rev=None):
    """Os pathspecs do .config/revisao de `rev`, sem comentários nem a
    linha teste:. Sem `rev`, o da árvore de trabalho; sem o arquivo, falha."""
    if rev:
        texto = git("show", f"{rev}:.config/revisao")
    else:
        texto = (RAIZ / ".config" / "revisao").read_text()
    linhas = [l.strip() for l in texto.splitlines()]
    return [l for l in linhas if l and not l.startswith(("#", "teste:"))]


def mudados(base, ponta=None):
    """Os arquivos de código e de especificação que mudam de base a ponta.

    Sem ponta, até a árvore de trabalho, com os arquivos novos. Cada
    lista de pathspecs vale sozinha, e o arquivo de qualquer uma conta: a
    da base, a da ponta e a da especificação. Num pathspec só, a exclusão
    de uma valeria para as outras: o :!*.md da lista tiraria a
    especificação, e o :!x que o ramo acrescenta tiraria o x que a lista
    da base conta.
    """
    listas = [caminhos_de_codigo(base), caminhos_de_codigo(ponta), [OPENSPEC]]
    # A lista vazia sai: o git diff sem pathspec daria todos os arquivos. A
    # repetida também, porque daria os mesmos.
    listas = [s for i, s in enumerate(listas) if s and s not in listas[:i]]
    arquivos = []
    for specs in listas:
        if ponta:
            arquivos += nomes(git("diff", "--name-only", "-z", base, ponta, "--", *specs))
        else:
            arquivos += nomes(git("diff", "--name-only", "-z", base, "--", *specs))
            arquivos += nomes(git("ls-files", "-z", "--others", "--exclude-standard",
                                  "--", *specs))
    return sorted(set(arquivos))


def especificacao_solta():
    """A especificação mudada ou nova fora do commit, uma linha por arquivo.

    Com -z, o git status dá o renomeado ou copiado em dois campos, o destino
    e depois a origem; a linha junta os dois como o git status sem -z, sem
    as aspas dele.
    """
    campos = nomes(git("status", "--porcelain", "-z", "--untracked-files=all",
                       "--", OPENSPEC))
    linhas = []
    while campos:
        linha = campos.pop(0)
        if linha[0] in "RC" or linha[1] in "RC":
            linha = f"{linha[:3]}{campos.pop(0)} -> {linha[3:]}"
        linhas.append(linha)
    return linhas


def pastas_de_teste():
    """As pastas versionadas que têm test_*.py."""
    saida = git("ls-files", "-z", "--", "test_*.py", "*/test_*.py")
    return sorted({str(Path(a).parent) for a in nomes(saida)})


def interfaces():
    """As interfaces: as pastas com especificação em openspec/specs/."""
    specs = RAIZ / OPENSPEC / "specs"
    return sorted(p.name for p in specs.iterdir() if p.is_dir()) if specs.is_dir() else []


def unittest(pasta):
    # As classes repartidas entre processos: a de bin/ leva 10 minutos em série.
    return (f"unittest {pasta}", ".", [sys.executable, "-B", "bin/testes-paralelos.py",
                                         "-s", pasta, "-p", "test_*.py"])


def quais(guis):
    return ", ".join(guis) if guis else "todas as interfaces"


def conformidade(guis):
    return (f"teste de conformidade de {quais(guis)}", IMPL,
            ["npm", "run", "-s", "conformidade", "--", *guis])


def capturas(guis):
    return (f"capturas de {quais(guis)}", IMPL,
            ["npm", "run", "-s", "capturas", "--", "--conferir", *guis])


def mensagens(base, ponta):
    return ("mensagens da série", ".", [sys.executable, "bin/conferir-commit.py",
                                        "--serie", f"{base}..{ponta or 'HEAD'}"])


def escolher(arquivos, testes, guis, tudo=False):
    """[(rótulo, pasta, argv)] que conferem `arquivos`, na ordem de rodar.

    `testes` são as pastas com test_*.py, `guis` as interfaces; com `tudo`,
    ou quando um arquivo muda o que todos usam, roda tudo.
    """
    pastas, guis_mudadas = set(), set()
    spec = regras = impl = todas = False
    for a in arquivos:
        pasta_impl = a.split("/")[1] if a.startswith(f"{IMPL}/") and a.count("/") > 1 else None
        if a in TUDO:
            tudo = True
        elif a == ".dir-locals.el":  # liga o formatador, testado em bin/
            pastas.add("bin")
        elif a.startswith(f"{OPENSPEC}/"):
            spec = True
        elif a == SGCONFIG or a.startswith(f"{AST_GREP}/"):
            regras = True
        elif pasta_impl == "autorais":
            pass  # congelado: não compila, não se testa nem se captura
        elif pasta_impl in guis:
            impl = True
            guis_mudadas.add(pasta_impl)
        elif a.startswith(f"{IMPL}/"):
            impl = todas = True
        elif str(Path(a).parent) in testes:
            pastas.add(str(Path(a).parent))
        elif Path(a).parent.name == "scripts" and str(Path(a).parent.parent / "tests") in testes:
            pastas.add(str(Path(a).parent.parent / "tests"))
        if a in IMPORTADO_POR:
            pastas.add(IMPORTADO_POR[a])
    if tudo:
        pastas, impl, todas = set(testes), True, True
    plano = [unittest(p) for p in sorted(pastas)]
    if regras or todas:
        plano.append(REGRAS)
    if impl or spec or regras:
        plano.append(ESPECIFICACAO)
    if impl or regras:
        plano.append(FORMATACAO)
        plano.append(LINT)
        plano.append(TERMOS)
    if impl:
        escolhidas = [] if todas else sorted(guis_mudadas)
        plano.append(conformidade(escolhidas))
        plano.append(capturas(escolhidas))
    return plano


def preparar(arquivos):
    """Dá à worktree os node_modules, que o git não guarda."""
    if not (RAIZ / IMPL / "node_modules").is_dir() or DEPENDENCIAS & set(arquivos):
        print("testes da revisão: npm ci em interfaces-graficas/", file=sys.stderr, flush=True)
        subprocess.run(["npm", "ci", "--no-audit", "--no-fund"], cwd=RAIZ / IMPL, check=True)


def main():
    mostrar = "--mostrar" in sys.argv[1:]
    base = os.environ.get("GIT_REVISAO_BASE", "")
    ponta = os.environ.get("GIT_REVISAO_PONTA") or None
    arquivos = mudados(base, ponta) if base else []
    plano = escolher(arquivos, pastas_de_teste(), interfaces(), tudo=not base)
    if base:
        plano.insert(0, mensagens(base, ponta))
    if not plano:
        print("testes da revisão: nenhum teste confere o que mudou", file=sys.stderr)
        return 0
    # Só a conferência da especificação lê a de fora do commit.
    soltos = especificacao_solta() if ponta and ESPECIFICACAO in plano else []
    if soltos:
        print("testes da revisão: especificação mudada fora do commit; a conferência "
              "não veria a ponta:", file=sys.stderr)
        for linha in soltos[:10]:
            print(f"  {linha}", file=sys.stderr)
    if mostrar:
        for rotulo, pasta, argv in plano:
            print(f"{rotulo}: (cd {pasta} && {' '.join(argv)})")
        return 0
    if soltos:
        return 1
    if any(pasta == IMPL for _, pasta, _ in plano):
        preparar(arquivos)
    for rotulo, pasta, argv in plano:
        print(f"testes da revisão: {rotulo}", file=sys.stderr, flush=True)
        feito = subprocess.run(argv, cwd=RAIZ / pasta)
        if feito.returncode != 0:
            print(f"testes da revisão: falhou: {rotulo}", file=sys.stderr)
            return feito.returncode
    return 0


if __name__ == "__main__":
    sys.exit(main())
