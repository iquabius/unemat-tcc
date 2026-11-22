#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Josias Duarte Busiquia
# SPDX-License-Identifier: MIT
"""testes-paralelos.py — roda a suíte unittest de uma pasta com as classes
repartidas entre processos, e soma o resultado como o unittest o diria.

    uso: bin/testes-paralelos.py [-s PASTA] [-p PADRAO] [-j N] [--duracoes]
         padrão: -s bin -p 'test_*.py' -j <núcleos da máquina>

Em série, a suíte de bin/ levou 621 s (1152 testes, 2026-11-22), quase
tudo nas compilações do LaTeX do test_latexdiff_tcc.py, que sozinho
levou 387 s sem contar os setUpClass: repartir por arquivo deixaria o
tempo preso nele, e o executor reparte por classe, a menor parte que
mantém o setUpClass, que em boa parte delas roda o latexdiff, uma vez
só, como na série. As medidas do executor estão na mensagem do commit
que o criou.

A ordem segue a duração de cada unidade (a classe, ou o módulo que vai
inteiro num processo) na rodada anterior, também com falha ou erro, as
mais demoradas primeiro, para a mais lenta não começar por último e
esticar o fim; a unidade sem duração registrada entra antes de todas,
e a que não terminou (o processo morreu, o pool quebrou antes dela ou a
descoberta divergiu) fica com a duração que tinha. As durações ficam em
<git-common-dir>/testes-paralelos.json, fora do git e comum às
worktrees, com a pasta de testes na chave; fora de um repositório, a
ordem é a da descoberta.

Cada processo faz a própria descoberta e roda a unidade pelo índice
dela, e por isso o que o discover monta roda aqui como lá: a classe que
um arquivo de teste importa de outro roda nos dois, e o módulo que não
importa vira o mesmo erro. Os testes seguidos do módulo com setUpModule
ou tearDownModule vão num processo só. Os testes que rodam juntos não
podem dividir um recurso fixo da máquina: o bin/latexdiff-ao-vivo.sh,
que mata o Emacs pelo nome, põe o PID no nome (tcc-exportar-$$). A saída
do próprio teste (o stderr de um script que ele chama) sai misturada
entre os processos; o resumo do fim, com as falhas, os erros e os sucessos
inesperados, sai inteiro, em ordem. O Ctrl-C mata os processos do pool
(no Python 3.14, que tem o terminate_workers), sem o addCleanup do teste
em curso, como o KeyboardInterrupt na série.

Sai com 0 quando tudo passa, 1 com falha, erro ou sucesso inesperado, e
5 sem nenhum teste rodado nem pulado, como o unittest.
"""

import argparse
import concurrent.futures
import fcntl
import json
import multiprocessing
import os
import subprocess
import sys
import time
import unittest
from pathlib import Path

ARQUIVO = "testes-paralelos.json"


def testes(suite):
    for teste in suite:
        if isinstance(teste, unittest.TestSuite):
            yield from testes(teste)
        else:
            yield teste


def unidades(suite):
    """[(chave, [teste, ...])]: as partes que rodam cada uma num processo,
    na ordem da descoberta.

    Os testes seguidos da mesma classe fazem uma unidade, com um
    setUpClass, também quando vêm de dois módulos seguidos que descobrem a
    mesma classe, como na série. Os testes seguidos do módulo que tem
    setUpModule ou tearDownModule fazem uma unidade, para esses rodarem
    as vezes que rodam na série. O teste que o carregador monta para o
    módulo que não importa ou que se pula inteiro tem a classe dele, do
    unittest.loader.
    """
    saida = []
    for teste in testes(suite):
        classe = type(teste)
        modulo = sys.modules.get(classe.__module__)
        if hasattr(modulo, "setUpModule") or hasattr(modulo, "tearDownModule"):
            chave = classe.__module__
        else:
            chave = f"{classe.__module__}.{classe.__qualname__}"
        if saida and saida[-1][0] == chave:
            saida[-1][1].append(teste)
        else:
            saida.append((chave, [teste]))
    return saida


def ordenar(indices, chaves, duracoes):
    """Os índices das unidades sem duração registrada primeiro, e depois os
    das mais demoradas na rodada anterior; o empate fica na ordem da
    descoberta."""
    return sorted(indices, key=lambda i: -duracoes.get(chaves[i], float("inf")))


def git(pasta, *args):
    feito = subprocess.run(["git", *args], cwd=pasta, capture_output=True, text=True)
    return feito.stdout.strip() if feito.returncode == 0 else None


def ler_duracoes(caminho):
    try:
        duracoes = json.loads(caminho.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    if not isinstance(duracoes, dict):
        return {}
    # A duração que não é número (um null, um texto, de um arquivo editado
    # à mão) sai, e a unidade dela entra como a que nunca rodou.
    return {chave: valor for chave, valor in duracoes.items()
            if isinstance(valor, (int, float)) and not isinstance(valor, bool)}


def gravar_duracoes(caminho, novas):
    """Junta as durações novas às do arquivo, relido agora, e grava por um
    arquivo ao lado. A trava do .lock deixa uma rodada de cada vez entre a
    leitura e a gravação, para a rodada de outra worktree que termina junto
    não apagar as durações desta; o arquivo ao lado impede quem lê sem a
    trava, no começo da rodada, de pegar o JSON pela metade."""
    temporario = caminho.with_name(f"{caminho.name}.{os.getpid()}")
    try:
        with open(caminho.with_name(f"{caminho.name}.lock"), "w") as trava:
            fcntl.flock(trava, fcntl.LOCK_EX)
            duracoes = ler_duracoes(caminho)
            duracoes.update(novas)
            temporario.write_text(json.dumps(duracoes, indent=0, sort_keys=True),
                                  encoding="utf-8")
            os.replace(temporario, caminho)
    except OSError as erro:
        print(f"testes-paralelos: não gravei as durações em {caminho}: {erro}", file=sys.stderr)


# As unidades da descoberta feita em cada processo, que roda a unidade
# pelo índice: carregar o teste pelo nome falharia no que o carregador
# monta sem nome que se carregue (o módulo que não importa ou se pula, o
# load_tests); o rodar confere que o índice dá, nos dois lados, a mesma
# chave (a classe ou o módulo) e os mesmos testes.
UNIDADES = []


def preparar_processo(pasta, padrao):
    UNIDADES.extend(unidades(unittest.defaultTestLoader.discover(pasta, pattern=padrao)))


def rodar(indice, classe, ids):
    """Roda a unidade `indice` e devolve o que o resumo precisa, em texto."""
    if (indice >= len(UNIDADES) or UNIDADES[indice][0] != classe
            or [t.id() for t in UNIDADES[indice][1]] != ids):
        raise RuntimeError(f"a descoberta deste processo não tem {classe} na posição {indice}")
    inicio = time.monotonic()
    with open(os.devnull, "w", encoding="utf-8") as nada:
        resultado = unittest.TextTestResult(nada, True, 0)
        unittest.TestSuite(UNIDADES[indice][1])(resultado)
    return {
        "duracao": time.monotonic() - inicio,
        "rodados": resultado.testsRun,
        "falhas": [(str(t), texto) for t, texto in resultado.failures],
        "erros": [(str(t), texto) for t, texto in resultado.errors],
        "pulados": len(resultado.skipped),
        "falhas_esperadas": len(resultado.expectedFailures),
        "sucessos_inesperados": [str(t) for t in resultado.unexpectedSuccesses],
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("-s", "--start-directory", default="bin")
    parser.add_argument("-p", "--pattern", default="test_*.py")
    parser.add_argument("-j", "--processos", type=int, default=os.cpu_count() or 1)
    parser.add_argument("--duracoes", action="store_true",
                        help="diz a duração de cada unidade ao terminar")
    args = parser.parse_args(argv)

    pasta = Path(args.start_directory).resolve()
    inicio = time.monotonic()
    todas = unidades(unittest.defaultTestLoader.discover(str(pasta), pattern=args.pattern))
    # A chave leva a pasta, relativa à raiz do repositório, para o módulo
    # de mesmo nome noutra pasta de testes não tomar a duração deste.
    raiz, comum = git(pasta, "rev-parse", "--show-toplevel"), git(
        pasta, "rev-parse", "--path-format=absolute", "--git-common-dir")
    relativa = (os.path.relpath(pasta, Path(raiz).resolve()) if raiz else str(pasta))
    chaves = [f"{relativa}:{classe}" for classe, _ in todas]
    caminho = Path(comum) / ARQUIVO if comum else None
    duracoes = ler_duracoes(caminho) if caminho else {}

    resultados = {}
    processos = max(1, args.processos)
    with concurrent.futures.ProcessPoolExecutor(
            processos, initializer=preparar_processo,
            initargs=(str(pasta), args.pattern),
            # Cada processo importa os test_*.py por conta própria: no fork,
            # herdaria os do principal, com o estado de módulo dele (o
            # TemporaryDirectory do test_par_no_latexdiff.py, o mesmo nos dois).
            mp_context=multiprocessing.get_context("forkserver")) as ex:
        futuros = {}
        try:
            # O envio vai dentro do try: o Ctrl-C nele também mata os processos.
            for i in ordenar(range(len(todas)), chaves, duracoes):
                futuros[ex.submit(rodar, i, todas[i][0], [t.id() for t in todas[i][1]])] = i
            for futuro in concurrent.futures.as_completed(futuros):
                i = futuros[futuro]
                try:
                    resultados[i] = futuro.result()
                except Exception as erro:  # o processo morreu, o pool quebrou com ele ou a descoberta divergiu
                    resultados[i] = {
                        "parou": True, "duracao": 0.0, "rodados": 0, "falhas": [],
                        "erros": [(todas[i][0], f"a unidade não terminou: {erro!r}\n")],
                        "pulados": 0, "falhas_esperadas": 0, "sucessos_inesperados": []}
        except KeyboardInterrupt:
            # Sem isto, o fim do with esperaria a compilação em curso. O
            # terminate_workers, do Python 3.14, cancela o que falta e mata os
            # processos; o shutdown antes dele os esqueceria, e ele não
            # mataria nada. Antes do 3.14, só se cancela o que ainda não foi
            # aos processos, e a saída do Python espera o que roda; o cancel
            # de cada futuro, e não o cancel_futures do shutdown, que o
            # shutdown do fim do with pode desfazer.
            if hasattr(ex, "terminate_workers"):
                ex.terminate_workers()
            else:
                for futuro in futuros:
                    futuro.cancel()
                ex.shutdown(wait=False)
            raise
    total = time.monotonic() - inicio

    if caminho:
        # A unidade que não terminou fica de fora e mantém a duração que
        # tinha: quando um processo morre, o pool quebra e leva junto as
        # que nem começaram, e a duração delas ainda vale.
        gravar_duracoes(caminho, {chaves[i]: round(r["duracao"], 2)
                                  for i, r in resultados.items() if not r.get("parou")})

    em_ordem = [resultados[i] for i in sorted(resultados)]
    rodados = sum(r["rodados"] for r in em_ordem)
    pulados = sum(r["pulados"] for r in em_ordem)
    esperadas = sum(r["falhas_esperadas"] for r in em_ordem)
    falhas = [item for r in em_ordem for item in r["falhas"]]
    erros = [item for r in em_ordem for item in r["erros"]]
    inesperados = [item for r in em_ordem for item in r["sucessos_inesperados"]]

    if args.duracoes:
        for i in sorted(resultados, key=lambda i: -resultados[i]["duracao"]):
            r = resultados[i]
            print(f"{r['duracao']:7.1f}s {r['rodados']:4d} {todas[i][0]}", file=sys.stderr)
    for rotulo, itens in (("ERROR", erros), ("FAIL", falhas)):
        for nome, texto in itens:
            print("=" * 70, file=sys.stderr)
            print(f"{rotulo}: {nome}", file=sys.stderr)
            print("-" * 70, file=sys.stderr)
            print(texto, file=sys.stderr)
    if inesperados:
        print("=" * 70, file=sys.stderr)
        for nome in inesperados:
            print(f"UNEXPECTED SUCCESS: {nome}", file=sys.stderr)
    print("-" * 70, file=sys.stderr)
    print(f"Ran {rodados} test{'s' if rodados != 1 else ''} in {total:.3f}s "
          f"({len(todas)} unidades em até {processos} processos)\n", file=sys.stderr)
    partes = [f"{nome}={n}" for nome, n in (
        ("failures", len(falhas)), ("errors", len(erros)), ("skipped", pulados),
        ("expected failures", esperadas), ("unexpected successes", len(inesperados))) if n]
    if falhas or erros or inesperados:
        print(f"FAILED ({', '.join(partes)})", file=sys.stderr)
        return 1
    if rodados == 0 and not pulados:
        print("NO TESTS RAN", file=sys.stderr)
        return 5
    print(f"OK ({', '.join(partes)})" if partes else "OK", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
