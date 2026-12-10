#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Josias Duarte Busiquia
# SPDX-License-Identifier: MIT
"""Testes do bin/listagens-do-nucleo.py, que copia o módulo principal de
cada implementação do núcleo e o domínio do Placar ao Vivo, da Reserva
de Passagem e da Planilha para
texto/codigo/nucleo/<interface>-<tecnologia>.ts(x) e
<interface>-dominio.ts, sem os import, com o caminho no repositório na
primeira linha do trecho.

    python3 -m unittest discover -s bin -p 'test_listagens_do_nucleo.py'
"""
import importlib.util
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import git_isolado  # noqa: F401, tira do ambiente o repositório herdado

SCRIPT = Path(__file__).resolve().parent / "listagens-do-nucleo.py"
RAIZ = SCRIPT.parent.parent
# O script tira os import pelo parser do TypeScript de interfaces-graficas/.
TYPESCRIPT = RAIZ / "interfaces-graficas" / "node_modules" / "typescript"

MAIN = """\
import { useState } from "react";
import {
  JOGOS,
  formatarPlacar,
  type Lote,
} from "../../../dominio";
import "../../../estilo.css";

function Painel() {
  const [pausado, setPausado] = useState(false);
  return <p>{pausado}</p>;
}
"""

DOMINIO = """\
// O domínio do placar.

export const JOGOS = [];
"""


class Base(unittest.TestCase):
    def setUp(self):
        if not TYPESCRIPT.is_dir():
            self.skipTest("falta interfaces-graficas/node_modules: "
                          "rode npm ci em interfaces-graficas/")
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.raiz = Path(tmp.name)
        self.escrever("interfaces-graficas/placar/nucleo/react/src/main.tsx",
                      MAIN)
        self.escrever("interfaces-graficas/placar/nucleo/lit/src/main.ts",
                      "class A {}\n")
        self.escrever("interfaces-graficas/placar/dominio.ts", DOMINIO)
        # Fora do módulo principal: o entorno e o teste não se copiam.
        self.escrever("interfaces-graficas/placar/entorno/react/src/main.tsx",
                      "x\n")
        self.escrever(
            "interfaces-graficas/placar/nucleo/react/src/main.test.tsx", "x\n")
        (self.raiz / "texto" / "codigo").mkdir(parents=True)

    def escrever(self, caminho, conteudo):
        f = self.raiz / caminho
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(conteudo)

    def rodar(self, *args, env=None):
        return subprocess.run(
            [sys.executable, str(SCRIPT), "--raiz", str(self.raiz), *args],
            capture_output=True, text=True, env=env)

    def copia(self, nome):
        """O conteúdo da cópia, ou "" se ela não existe, para a asserção
        dizer o esperado e o obtido."""
        f = self.raiz / "texto" / "codigo" / "nucleo" / nome
        return f.read_text() if f.is_file() else ""

    def trecho(self, nome):
        texto = self.copia(nome)
        if "// #region listagem\n" not in texto:
            return ""
        return texto.split("// #region listagem\n", 1)[1].split(
            "// #endregion listagem\n", 1)[0]

    def cabecalho(self, nome):
        return self.copia(nome).split("// #region listagem", 1)[0]


class Copiar(Base):
    def test_copia_o_modulo_sem_os_import_com_o_caminho_inteiro_em_cima(self):
        r = self.rodar()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(
            self.trecho("placar-react.tsx"),
            "// interfaces-graficas/placar/nucleo/react/src/main.tsx\n"
            "function Painel() {\n"
            "  const [pausado, setPausado] = useState(false);\n"
            "  return <p>{pausado}</p>;\n"
            "}\n")

    def test_cabecalho_diz_de_onde_veio_e_como_se_confere_sem_data(self):
        self.rodar()
        cabecalho = self.cabecalho("placar-react.tsx")
        self.assertIn("interfaces-graficas/placar/nucleo/react/src/main.tsx",
                      cabecalho)
        self.assertIn("interfaces-graficas/placar/conformidade.test.ts",
                      cabecalho)
        self.assertIn("bin/listagens-do-nucleo.py --conferir", cabecalho)
        self.assertIsNone(
            re.search(r"\d{4}-\d{2}-\d{2}|\d{2}/\d{2}/\d{4}", cabecalho))

    def test_modulo_sem_import_fica_inteiro(self):
        self.rodar()
        self.assertEqual(
            self.trecho("placar-lit.ts"),
            "// interfaces-graficas/placar/nucleo/lit/src/main.ts\n"
            "class A {}\n")

    def test_copia_o_dominio_da_interface(self):
        self.rodar()
        self.assertEqual(self.trecho("placar-dominio.ts"),
                         "// interfaces-graficas/placar/dominio.ts\n" + DOMINIO)

    def test_nome_da_copia_e_o_do_rotulo_sem_o_entorno_e_os_testes(self):
        self.rodar()
        nucleo = self.raiz / "texto" / "codigo" / "nucleo"
        self.assertEqual(
            sorted(str(f.relative_to(nucleo)) for f in nucleo.rglob("*")),
            ["placar-dominio.ts", "placar-lit.ts", "placar-react.tsx"])

    def test_tira_o_import_que_vem_depois_de_um_comentario(self):
        self.escrever("interfaces-graficas/placar/nucleo/lit/src/main.ts",
                      "// Estilos.\n"
                      'import "../../../estilo.css";\n'
                      "\n"
                      "class A {}\n")
        r = self.rodar()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertNotIn("import", self.trecho("placar-lit.ts"))
        self.assertIn("// Estilos.\n", self.trecho("placar-lit.ts"))

    def test_fonte_com_erro_de_sintaxe_falha_com_o_nome_do_arquivo(self):
        self.escrever("interfaces-graficas/placar/nucleo/lit/src/main.ts",
                      'import { a from "b";\n\nclass A {}\n')
        r = self.rodar()
        self.assertEqual(r.returncode, 2, self.copia("placar-lit.ts"))
        self.assertIn("placar/nucleo/lit/src/main.ts", r.stderr)
        self.assertNotIn("Traceback", r.stderr)

    def test_import_sem_ponto_e_virgula_sai_sem_levar_o_codigo(self):
        # O código seguinte não é import e não pode sumir da cópia.
        self.escrever("interfaces-graficas/placar/nucleo/lit/src/main.ts",
                      'import "./x.css"\nconst a = 1;\n\nclass A {}\n')
        r = self.rodar()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(
            self.trecho("placar-lit.ts"),
            "// interfaces-graficas/placar/nucleo/lit/src/main.ts\n"
            "const a = 1;\n\nclass A {}\n")

    def test_import_dentro_de_template_literal_fica(self):
        self.escrever("interfaces-graficas/placar/nucleo/lit/src/main.ts",
                      "const s = `\n"
                      'import { a } from "b";\n'
                      "`;\n")
        r = self.rodar()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(
            self.trecho("placar-lit.ts"),
            "// interfaces-graficas/placar/nucleo/lit/src/main.ts\n"
            "const s = `\n"
            'import { a } from "b";\n'
            "`;\n")

    def test_comentario_com_from_nao_fecha_o_import(self):
        self.escrever("interfaces-graficas/placar/nucleo/lit/src/main.ts",
                      "import {\n"
                      '  a, // from "y";\n'
                      "  c,\n"
                      '} from "d";\n'
                      "\n"
                      "class A {}\n")
        r = self.rodar()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(
            self.trecho("placar-lit.ts"),
            "// interfaces-graficas/placar/nucleo/lit/src/main.ts\n"
            "class A {}\n")

    def test_codigo_na_linha_do_import_falha_com_o_nome_do_arquivo(self):
        # A cópia corta linhas inteiras; o código na linha do import
        # sairia com ele.
        self.escrever("interfaces-graficas/placar/nucleo/lit/src/main.ts",
                      'import "a"; const b = 1;\n\nclass A {}\n')
        r = self.rodar()
        self.assertEqual(r.returncode, 2, self.copia("placar-lit.ts"))
        self.assertIn("placar/nucleo/lit/src/main.ts", r.stderr)
        self.assertNotIn("Traceback", r.stderr)

    def test_so_copia_os_nomes_exatos_do_modulo_principal(self):
        self.escrever(
            "interfaces-graficas/placar/nucleo/lit/src/main.ts.backup.ts",
            "class Velha {}\n")
        r = self.rodar()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(
            self.trecho("placar-lit.ts"),
            "// interfaces-graficas/placar/nucleo/lit/src/main.ts\n"
            "class A {}\n")

    def test_comentario_com_ponto_e_virgula_nao_fecha_o_import(self):
        self.escrever("interfaces-graficas/placar/nucleo/lit/src/main.ts",
                      "import {\n  a, // b;\n  c,\n} from \"d\";\n\n"
                      "class A {}\n")
        r = self.rodar()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(
            self.trecho("placar-lit.ts"),
            "// interfaces-graficas/placar/nucleo/lit/src/main.ts\n"
            "class A {}\n")

    def test_fonte_sem_quebra_no_fim_nao_perde_a_ultima_linha(self):
        # O :trecho do #+INCLUDE deixa de fora a linha da marca de fim;
        # a última linha do código não pode ficar nela.
        self.escrever("interfaces-graficas/placar/nucleo/lit/src/main.ts",
                      "class A {}")
        r = self.rodar()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(
            self.trecho("placar-lit.ts"),
            "// interfaces-graficas/placar/nucleo/lit/src/main.ts\n"
            "class A {}\n")

    def test_nao_sobrescreve_o_arquivo_que_nao_e_copia(self):
        self.escrever("texto/codigo/nucleo/placar-lit.ts", "// à mão\n")
        r = self.rodar()
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("texto/codigo/nucleo/placar-lit.ts", r.stderr)
        self.assertEqual(self.copia("placar-lit.ts"), "// à mão\n")

    def test_arquivo_que_nao_e_utf8_fica_de_fora(self):
        f = self.raiz / "texto/codigo/nucleo/binario.ts"
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_bytes(b"\xff\xfe\x00")
        r = self.rodar()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(f.read_bytes(), b"\xff\xfe\x00")

    def test_apaga_a_copia_cuja_fonte_saiu(self):
        self.rodar()
        (self.raiz / "interfaces-graficas/placar/nucleo/lit/src/main.ts"
         ).unlink()
        self.rodar()
        self.assertFalse(
            (self.raiz / "texto/codigo/nucleo/placar-lit.ts").exists())

    def test_nao_apaga_o_arquivo_que_nao_e_copia(self):
        self.escrever("texto/codigo/nucleo/nota.ts", "// à mão\n")
        r = self.rodar()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.copia("nota.ts"), "// à mão\n")

    def alvo_que_nao_e_arquivo(self, criar):
        """Roda depois de pôr no lugar da cópia do Lit o que criar faz,
        com uma cópia órfã a apagar (a do React) e uma desatualizada a
        reescrever (a do domínio), e confere que nada mudou."""
        self.rodar()
        nucleo = self.raiz / "texto" / "codigo" / "nucleo"
        lit = nucleo / "placar-lit.ts"
        conteudo = lit.read_text()
        lit.unlink()
        criar(lit, conteudo)
        (self.raiz / "interfaces-graficas/placar/nucleo/react/src/main.tsx"
         ).unlink()
        dominio = self.copia("placar-dominio.ts")
        self.escrever("interfaces-graficas/placar/dominio.ts", "// outro\n")
        r = self.rodar()
        self.assertEqual(r.returncode, 2, r.stderr)
        self.assertIn("texto/codigo/nucleo/placar-lit.ts", r.stderr)
        self.assertNotIn("Traceback", r.stderr)
        self.assertTrue((nucleo / "placar-react.tsx").is_file())
        self.assertEqual(self.copia("placar-dominio.ts"), dominio)
        return conteudo

    def test_link_simbolico_no_nome_de_uma_copia_para_antes_de_escrever(self):
        fora = self.raiz / "fora.ts"

        def criar(lit, conteudo):
            fora.write_text(conteudo.replace("class A {}", "class Fora {}"))
            lit.symlink_to(fora)

        conteudo = self.alvo_que_nao_e_arquivo(criar)
        self.assertEqual(fora.read_text(),
                         conteudo.replace("class A {}", "class Fora {}"))

    def test_pasta_no_nome_de_uma_copia_para_antes_de_escrever(self):
        self.alvo_que_nao_e_arquivo(lambda lit, conteudo: lit.mkdir())

    def test_sem_interfaces_graficas_falha_sem_apagar(self):
        self.rodar()
        (self.raiz / "interfaces-graficas").rename(self.raiz / "outra")
        r = self.rodar()
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("interfaces-graficas", r.stderr)
        self.assertIn("class A {}", self.copia("placar-lit.ts"))

    def test_r_solto_fica_na_linha_da_copia(self):
        # A leitura que trocasse o "\r" solto por "\n" partiria a linha
        # "// a\rb" em duas na cópia.
        f = self.raiz / "interfaces-graficas/placar/nucleo/lit/src/main.ts"
        f.write_bytes(b'// a\rb\nimport "x";\n\nclass A {}\n')
        r = self.rodar()
        self.assertEqual(r.returncode, 0, r.stderr)
        copia = (self.raiz / "texto/codigo/nucleo/placar-lit.ts").read_bytes()
        self.assertEqual(
            copia.split(b"// #region listagem\n", 1)[1],
            b"// interfaces-graficas/placar/nucleo/lit/src/main.ts\n"
            b"// a\rb\nclass A {}\n// #endregion listagem\n")

    def test_pasta_com_o_nome_do_modulo_principal_nao_se_copia(self):
        (self.raiz / "interfaces-graficas/placar/nucleo/solid/src/main.ts"
         ).mkdir(parents=True)
        r = self.rodar()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertFalse(
            (self.raiz / "texto/codigo/nucleo/placar-solid.ts").exists())
        self.assertIn("class A {}", self.copia("placar-lit.ts"))

    def test_link_orfao_com_o_cabecalho_nao_conta_como_copia(self):
        # O link para um arquivo que abre pelo cabeçalho não é cópia: o
        # script não o apaga nem o dá como sobra.
        self.rodar()
        fora = self.raiz / "fora.ts"
        fora.write_bytes(
            (self.raiz / "texto/codigo/nucleo/placar-lit.ts").read_bytes())
        link = self.raiz / "texto/codigo/nucleo/placar-velho.ts"
        link.symlink_to(fora)
        for args in ((), ("--conferir",)):
            with self.subTest(args=args):
                r = self.rodar(*args)
                self.assertEqual(r.returncode, 0, r.stderr)
                self.assertTrue(link.is_symlink())

    def test_r_n_da_fonte_fica_na_copia(self):
        f = self.raiz / "interfaces-graficas/placar/nucleo/lit/src/main.ts"
        f.write_bytes(b'import "x";\r\n\r\nclass A {}\r\n')
        r = self.rodar()
        self.assertEqual(r.returncode, 0, r.stderr)
        copia = (self.raiz / "texto/codigo/nucleo/placar-lit.ts").read_bytes()
        self.assertEqual(
            copia.split(b"// #region listagem\n", 1)[1],
            b"// interfaces-graficas/placar/nucleo/lit/src/main.ts\n"
            b"class A {}\r\n// #endregion listagem\n")

    def test_pasta_das_copias_que_nao_e_pasta_para_antes_de_ler(self):
        # O link simbólico levaria a leitura, o apagamento e a escrita
        # para fora da pasta das cópias; o arquivo faria o --conferir
        # pular a enumeração e a escrita estourar no mkdir.
        fora = self.raiz / "fora"
        fora.mkdir()
        criar = {"link": lambda p: p.symlink_to(fora),
                 "arquivo": lambda p: p.write_text("x\n")}
        for caminho in ("texto/codigo/nucleo", "texto/codigo"):
            for tipo, args in ((t, a) for t in criar
                               for a in ((), ("--conferir",))):
                with self.subTest(caminho=caminho, tipo=tipo, args=args):
                    codigo = self.raiz / "texto" / "codigo"
                    if codigo.is_symlink() or codigo.is_file():
                        codigo.unlink()
                    elif codigo.is_dir():
                        shutil.rmtree(codigo)
                    alvo = self.raiz / caminho
                    alvo.parent.mkdir(parents=True, exist_ok=True)
                    criar[tipo](alvo)
                    r = self.rodar(*args)
                    self.assertEqual(r.returncode, 2, r.stderr)
                    self.assertIn(caminho, r.stderr)
                    self.assertNotIn("Traceback", r.stderr)
                    self.assertEqual(list(fora.iterdir()), [])

    def test_fonte_que_nao_e_utf8_sai_com_2_e_o_nome(self):
        f = self.raiz / "interfaces-graficas/placar/nucleo/lit/src/main.ts"
        f.write_bytes(b'const s = "\xff";\n')
        for args in ((), ("--conferir",)):
            with self.subTest(args=args):
                r = self.rodar(*args)
                self.assertEqual(r.returncode, 2, r.stderr)
                self.assertIn("placar/nucleo/lit/src/main.ts", r.stderr)
                self.assertNotIn("Traceback", r.stderr)

    def test_sem_node_no_path_sai_com_2_e_diz_o_node(self):
        vazio = self.raiz / "path-vazio"
        vazio.mkdir()
        r = self.rodar(env=dict(os.environ, PATH=str(vazio)))
        self.assertEqual(r.returncode, 2, r.stderr)
        self.assertIn("node", r.stderr)
        self.assertNotIn("Traceback", r.stderr)

    def test_comentario_na_linha_do_import_falha_dizendo_outro_texto(self):
        # O corte por linhas inteiras levaria o comentário junto com o
        # import; o script o recusa como recusa o código ali.
        self.escrever("interfaces-graficas/placar/nucleo/lit/src/main.ts",
                      'import "a"; // estilos\n\nclass A {}\n')
        r = self.rodar()
        self.assertEqual(r.returncode, 2, self.copia("placar-lit.ts"))
        self.assertIn("main.ts:1: import com outro texto na mesma linha",
                      r.stderr)

    def test_rotulo_repetido_sai_com_2_sem_escrever(self):
        # Duas fontes com o mesmo rótulo: a cópia de uma sobrescreveria a
        # da outra, ou o texto teria dois arquivos para um rótulo só.
        casos = {
            "tecnologia dominio": (
                "interfaces-graficas/placar/nucleo/dominio/src/main.ts",
                ["placar/dominio.ts", "placar/nucleo/dominio/src/main.ts"]),
            "main.ts e main.tsx": (
                "interfaces-graficas/placar/nucleo/lit/src/main.tsx",
                ["lit/src/main.ts", "lit/src/main.tsx"]),
        }
        for caso, (extra, nomes) in casos.items():
            with self.subTest(caso=caso):
                self.escrever(extra, "class B {}\n")
                for args in ((), ("--conferir",)):
                    r = self.rodar(*args)
                    self.assertEqual(r.returncode, 2, r.stderr)
                    for nome in nomes:
                        self.assertIn(nome, r.stderr)
                self.assertFalse(
                    (self.raiz / "texto/codigo/nucleo").exists())
                (self.raiz / extra).unlink()


class Escrita(Base):
    def test_escrita_troca_o_arquivo_e_nao_escreve_dentro_dele(self):
        # A cópia nova entra no lugar da velha por um arquivo novo, e não
        # sobre os bytes dela: um hard link fora da pasta não muda, e uma
        # escrita interrompida não deixa a cópia pela metade.
        self.rodar()
        lit = self.raiz / "texto/codigo/nucleo/placar-lit.ts"
        fora = self.raiz / "fora.ts"
        os.link(lit, fora)
        antes = fora.read_bytes()
        self.escrever("interfaces-graficas/placar/nucleo/lit/src/main.ts",
                      "class B {}\n")
        r = self.rodar()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("class B {}", self.copia("placar-lit.ts"))
        self.assertEqual(fora.read_bytes(), antes)

    def test_troca_recusada_nao_deixa_o_arquivo_novo(self):
        # O os.replace de um arquivo sobre uma pasta falha; o arquivo novo,
        # com o nome começado por ponto, não fica na pasta das cópias.
        modulo = importlib.util.spec_from_file_location("copias", SCRIPT)
        copias = importlib.util.module_from_spec(modulo)
        modulo.loader.exec_module(copias)
        pasta = self.raiz / "copias"
        alvo = pasta / "placar-lit.ts"
        (alvo / "dentro").mkdir(parents=True)
        with self.assertRaises(OSError):
            copias.trocar(alvo, b"class A {}\n")
        self.assertEqual(sorted(p.name for p in pasta.iterdir()),
                         ["placar-lit.ts"])


class UmaLeitura(Base):
    """O parser acha os import no mesmo texto que o Python corta, e não
    numa segunda leitura do disco, que o editor pode ter mudado entre as
    duas."""

    def test_parser_le_o_texto_dado_e_nao_o_disco(self):
        modulo = importlib.util.spec_from_file_location("copias", SCRIPT)
        copias = importlib.util.module_from_spec(modulo)
        modulo.loader.exec_module(copias)
        fonte = self.raiz / "interfaces-graficas/placar/nucleo/lit/src/main.ts"
        linhas = copias.linhas_dos_imports(
            self.raiz, {fonte: 'import "x";\nclass A {}\n'})
        self.assertEqual(linhas, {fonte: [[0, 0]]})


class Conferir(Base):
    def test_sem_diferenca_sai_com_zero(self):
        self.rodar()
        r = self.rodar("--conferir")
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_copia_desatualizada_sai_com_um_e_diz_qual(self):
        self.rodar()
        self.escrever("interfaces-graficas/placar/dominio.ts", "// outro\n")
        r = self.rodar("--conferir")
        self.assertEqual(r.returncode, 1)
        self.assertIn("texto/codigo/nucleo/placar-dominio.ts", r.stderr)
        # Conferir não escreve.
        self.assertIn("O domínio do placar", self.copia("placar-dominio.ts"))

    def test_copia_que_falta_ou_que_sobra_sai_com_um(self):
        self.rodar()
        self.escrever("interfaces-graficas/placar/nucleo/solid/src/main.tsx",
                      "x\n")
        (self.raiz / "interfaces-graficas/placar/nucleo/lit/src/main.ts"
         ).unlink()
        r = self.rodar("--conferir")
        self.assertEqual(r.returncode, 1)
        self.assertIn("texto/codigo/nucleo/placar-solid.tsx", r.stderr)
        self.assertIn("texto/codigo/nucleo/placar-lit.ts", r.stderr)

    def test_arquivo_que_nao_e_utf8_no_lugar_de_uma_copia_sai_com_um(self):
        self.rodar()
        (self.raiz / "texto/codigo/nucleo/placar-lit.ts").write_bytes(
            b"\xff\xfe\x00")
        r = self.rodar("--conferir")
        self.assertEqual(r.returncode, 1, r.stderr)
        self.assertIn("texto/codigo/nucleo/placar-lit.ts", r.stderr)
        self.assertNotIn("Traceback", r.stderr)

    def test_link_simbolico_de_conteudo_igual_sai_com_um(self):
        # A escrita recusa o link no nome de uma cópia; o --conferir não
        # pode aprová-lo por ler o mesmo conteúdo através dele.
        self.rodar()
        lit = self.raiz / "texto/codigo/nucleo/placar-lit.ts"
        fora = self.raiz / "fora.ts"
        fora.write_bytes(lit.read_bytes())
        lit.unlink()
        lit.symlink_to(fora)
        r = self.rodar("--conferir")
        self.assertEqual(r.returncode, 1, r.stderr)
        self.assertIn("texto/codigo/nucleo/placar-lit.ts", r.stderr)

    def test_arquivo_que_nao_e_copia_nao_conta(self):
        self.rodar()
        self.escrever("texto/codigo/nucleo/nota.ts", "// à mão\n")
        r = self.rodar("--conferir")
        self.assertEqual(r.returncode, 0, r.stderr)


class ArvoreDoRepositorio(unittest.TestCase):
    """As cópias que o texto inclui conferem com o código das
    implementações. Antes de o texto as incluir, não há o que conferir."""

    def test_copias_do_repositorio_conferem_com_a_fonte(self):
        if not (RAIZ / "texto" / "codigo" / "nucleo").is_dir():
            self.skipTest("texto/codigo/nucleo/ ainda não existe")
        if not TYPESCRIPT.is_dir():
            self.skipTest("falta interfaces-graficas/node_modules: "
                          "rode npm ci em interfaces-graficas/")
        r = subprocess.run([sys.executable, str(SCRIPT), "--conferir"],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)


if __name__ == "__main__":
    unittest.main()
