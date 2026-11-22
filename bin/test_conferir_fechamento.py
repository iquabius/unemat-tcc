#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Josias Duarte Busiquia
# SPDX-License-Identifier: MIT
"""Testes do bin/conferir-fechamento.py, num repositório temporário e com um
bd de mentira:

    python3 -m unittest discover -s bin -p 'test_*.py'
"""
import contextlib
import importlib.util
import io
import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import git_isolado  # noqa: F401, tira do ambiente o repositório herdado

SCRIPT = Path(__file__).with_name("conferir-fechamento.py")
spec = importlib.util.spec_from_file_location("conferir_fechamento", SCRIPT)
cf = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cf)

import tarefas_jsonl  # noqa: E402, ao lado do script, no sys.path do discover


def git(raiz, *args):
    subprocess.run(["git", "-C", str(raiz), *args], check=True, capture_output=True)


def resultado(id_, texto):
    return {"type": "user", "message": {"content": [
        {"type": "tool_result", "tool_use_id": id_, "content": texto}]}}


def fala(texto):
    return {"type": "assistant", "message": {"content": [{"type": "text", "text": texto}]}}


class Base(unittest.TestCase):
    def setUp(self):
        self.pasta = tempfile.TemporaryDirectory()
        self.raiz = Path(self.pasta.name).resolve() / "repo"
        self.raiz.mkdir()
        git(self.raiz, "init", "-q")
        git(self.raiz, "config", "user.email", "t@t")
        git(self.raiz, "config", "user.name", "t")
        git(self.raiz, "config", "core.hooksPath", "/dev/null")
        (self.raiz / "AGENTS.md").write_text("a\n")
        (self.raiz / "texto").mkdir()
        (self.raiz / "texto" / "AGENTS.md").write_text("b\n")
        (self.raiz / ".beads").mkdir()
        (self.raiz / ".beads" / "issues.jsonl").write_text(
            json.dumps({"id": "tcc-aaa", "title": "Velha", "dependent_count": 1,
                        "updated_at": "2026-10-04T15:57:37Z"}) + "\n")
        git(self.raiz, "add", "-A")
        git(self.raiz, "commit", "-q", "-m", "início")
        self.transcricao = Path(self.pasta.name) / "sessao.jsonl"
        self.eventos = []
        self.banco = {}

    def tearDown(self):
        self.pasta.cleanup()

    def uso(self, nome, entrada, id_="t1", cwd=None):
        return {"type": "assistant", "cwd": str(cwd or self.raiz), "message": {"content": [
            {"type": "tool_use", "id": id_, "name": nome, "input": entrada}]}}

    def bash(self, comando, id_="t1", cwd=None):
        self.eventos.append(self.uso("Bash", {"command": comando}, id_, cwd))

    def mudar(self, caminho, texto="mudou\n"):
        (self.raiz / caminho).write_text(texto)

    def rodar(self, ativo=False, **extra):
        self.transcricao.write_text(
            "".join(json.dumps(e) + "\n" for e in self.eventos))
        dados = {"session_id": "s1", "transcript_path": str(self.transcricao),
                 "cwd": str(self.raiz), "stop_hook_active": ativo, **extra}

        def banco_e_head(raiz):
            head = cf.por_id(cf.ler("HEAD:.beads/issues.jsonl", cwd=raiz))
            export = "\n".join(json.dumps(d) for d in self.banco.values())
            return cf.por_id(tarefas_jsonl.linhas(export, "banco")), head

        with mock.patch.object(cf, "banco_e_head", banco_e_head):
            return cf.hook(dados)


class Arquivos(Base):
    def test_editado_e_mudado_segura(self):
        self.mudar("AGENTS.md")
        self.eventos.append(self.uso("Edit", {"file_path": str(self.raiz / "AGENTS.md")}))
        razao = self.rodar()
        self.assertIn("`AGENTS.md`: mudado", razao)
        self.assertNotIn("texto/AGENTS.md", razao)

    def test_caderno_editado_segura(self):
        self.mudar("analise.ipynb", "{}\n")
        self.eventos.append(self.uso("NotebookEdit", {
            "notebook_path": str(self.raiz / "analise.ipynb"), "new_source": "x"}))
        self.assertIn("`analise.ipynb`", self.rodar() or "")

    def test_escrito_e_fora_do_git(self):
        self.mudar("nota.md", "x\n")
        self.eventos.append(self.uso("Write", {"file_path": str(self.raiz / "nota.md")}))
        self.assertIn("`nota.md`: novo, fora do git", self.rodar())

    def test_commitado_passa(self):
        self.mudar("AGENTS.md")
        git(self.raiz, "commit", "-q", "-am", "x")
        self.eventos.append(self.uso("Edit", {"file_path": str(self.raiz / "AGENTS.md")}))
        self.assertIsNone(self.rodar())

    def test_mudado_por_outra_sessao_passa(self):
        self.mudar("AGENTS.md")
        self.assertIsNone(self.rodar())

    def test_redirecao_conta(self):
        self.mudar("AGENTS.md")
        self.bash("echo x >> AGENTS.md")
        self.assertIn("`AGENTS.md`", self.rodar())

    def test_destino_do_cp_conta_e_origem_nao(self):
        self.mudar("AGENTS.md")
        self.mudar("nota.md", "x\n")
        self.bash("cp AGENTS.md nota.md")
        razao = self.rodar()
        self.assertIn("`nota.md`", razao)
        self.assertNotIn("`AGENTS.md`", razao)

    def test_comando_que_so_le_nao_conta(self):
        self.mudar("AGENTS.md")
        self.bash("git diff HEAD -- AGENTS.md 2>/dev/null | python3 -I x.py AGENTS.md")
        self.assertIsNone(self.rodar())

    def test_caminho_inteiro(self):
        self.mudar("AGENTS.md")
        self.bash("sed -i s/a/b/ texto/AGENTS.md")
        self.assertIsNone(self.rodar())

    def test_cd_no_comando(self):
        self.mudar("texto/AGENTS.md")
        self.bash("cd texto && sed -i s/a/b/ AGENTS.md")
        razao = self.rodar()
        self.assertIn("`texto/AGENTS.md`", razao)
        self.assertNotIn("`AGENTS.md`", razao)

    def test_cwd_da_entrada(self):
        self.mudar("texto/AGENTS.md")
        self.bash("echo x > AGENTS.md", cwd=self.raiz / "texto")
        self.assertIn("`texto/AGENTS.md`", self.rodar())

    def test_caminho_absoluto_no_comando(self):
        self.mudar("AGENTS.md")
        self.bash(f"echo x >> {self.raiz}/AGENTS.md")
        self.assertIn("`AGENTS.md`", self.rodar())

    def test_corpo_do_heredoc_nao_conta(self):
        self.mudar("AGENTS.md")
        self.mudar("nota.md", "x\n")
        self.bash("cat > nota.md <<'EOF'\nrm AGENTS.md\nEOF")
        razao = self.rodar()
        self.assertIn("`nota.md`", razao)
        self.assertNotIn("`AGENTS.md`", razao)

    def test_jsonl_nao_conta_como_arquivo(self):
        self.mudar(".beads/issues.jsonl", "{}\n")
        self.bash("git checkout HEAD -- .beads/issues.jsonl")
        self.assertIsNone(self.rodar())

    def test_arquivo_de_worktree_nao_conta(self):
        wt = self.raiz / ".claude" / "worktrees" / "x"
        wt.mkdir(parents=True)
        (wt / "a.md").write_text("x\n")
        self.eventos.append(self.uso("Write", {"file_path": str(wt / "a.md")}))
        self.assertIsNone(self.rodar())


class Codex(Base):
    def item(self, tipo, **campos):
        self.eventos.append({"type": "event_msg", "payload": {"type": "item_completed",
                             "item": {"type": tipo, **campos}}})

    def test_patch_e_comando_de_uma_worktree(self):
        wt = Path(self.pasta.name) / "outra árvore"
        git(self.raiz, "worktree", "add", "-b", "tarefa", str(wt))
        novo, shell = wt / "novo.md", wt / "shell.md"
        atalho = self.raiz / "atalho"
        atalho.symlink_to(wt / "texto", target_is_directory=True)
        novo.write_text("a")
        shell.write_text("b")
        self.mudar("nota.md")
        self.item("FileChange", status="completed", changes={str(wt / "antes.md"): {
            "type": "update", "move_path": str(novo), "unified_diff": ""}})
        self.item("CommandExecution", status="completed", exit_code=0, cwd=atalho.as_uri(),
                  command=["/usr/bin/bash", "-lc", "touch ../shell.md"], aggregated_output="")
        self.item("FileChange", status="failed", changes={str(self.raiz / "nota.md"): {
            "type": "update", "move_path": None}})
        self.item("CommandExecution", status="declined", exit_code=None, cwd=self.raiz.as_uri(),
                  command=["bash", "-lc", "touch nota.md"])
        self.item("AgentMessage", phase="commentary", content=[{"text": str(novo)}])
        bloqueio = self.rodar(turn_id="turno")
        self.assertIn(str(novo), bloqueio)
        self.assertIn(str(shell), bloqueio)
        self.assertNotIn("nota.md", bloqueio)
        self.item("AgentMessage", phase="final_answer", content=[{
            "type": "Text", "text": f"Ficam {novo} e {shell}, que eu commito amanhã."}])
        self.assertIsNone(self.rodar(turn_id="turno"))
        git(wt, "add", "novo.md", "shell.md")
        git(wt, "commit", "-qm", "registra os arquivos")
        self.assertIsNone(self.rodar(turn_id="turno", last_assistant_message="pronto"))

    def test_ignora_campos_invalidos_e_confere_o_evento_seguinte(self):
        self.eventos += [{"type": "event_msg", "payload": []},
                         {"type": "event_msg", "payload": {"type": "item_completed", "item": [1]}}]
        self.item("FileChange", status="completed", changes=["a.md"])
        self.item("FileChange", status="completed", changes={"a.md": [1]})
        self.mudar("nosso.md")
        self.item("FileChange", status="completed", changes={str(self.raiz / "nosso.md"): {
            "type": "add"}})
        self.assertIn("`nosso.md`", self.rodar(turn_id="turno"))

    def test_tarefa_criada_pelo_executor(self):
        self.banco = {"tcc-bbb": {"id": "tcc-bbb", "title": "Nova"}}
        self.item("CommandExecution", status="completed", exit_code=0, cwd=str(self.raiz),
                  command=["bd", "create", "Nova"], aggregated_output="Created tcc-bbb")
        self.assertIn("tarefa tcc-bbb", self.rodar(turn_id="turno"))

    def test_cd_logico_volta_ao_diretorio_anterior_ao_link(self):
        (self.raiz / "texto" / "subpasta").mkdir()
        (self.raiz / "entrada").symlink_to(self.raiz / "texto" / "subpasta")
        argv = ["bash", "-c", "cd entrada && cd .. && touch ata.md"]
        subprocess.run(argv, cwd=self.raiz, check=True)
        self.item("CommandExecution", status="completed", exit_code=0,
                  cwd=self.raiz.as_uri(), command=argv)
        self.assertIn("`ata.md`", self.rodar(turn_id="turno") or "")

    def test_comando_com_erro_deixa_um_dos_arquivos(self):
        argv = ["touch", "primeiro.md", "pasta-ausente/segundo.md"]
        r = subprocess.run(argv, cwd=self.raiz, capture_output=True, text=True)
        self.assertNotEqual(r.returncode, 0)
        self.item("CommandExecution", status="failed", exit_code=r.returncode,
                  cwd=self.raiz.as_uri(), command=argv, aggregated_output=r.stderr)
        razao = self.rodar(turn_id="turno")
        self.assertIn("`primeiro.md`", razao)
        self.assertNotIn("segundo.md", razao)
        git(self.raiz, "add", "primeiro.md")
        git(self.raiz, "commit", "-qm", "registra o primeiro")
        self.assertIsNone(self.rodar(turn_id="turno"))

    def test_falha_sem_efeito_nao_atribui_tarefa_pela_mensagem_de_erro(self):
        self.banco = {"tcc-bbb": {"id": "tcc-bbb", "title": "De outra sessão"}}
        self.item("CommandExecution", status="failed", exit_code=1, cwd=self.raiz.as_uri(),
                  command=["bd", "create", "Inválida"], aggregated_output="Erro: tcc-bbb")
        self.assertIsNone(self.rodar(turn_id="turno"))

    def test_tarefa_gravada_antes_do_passo_que_falha(self):
        self.banco = {"tcc-aaa": {"id": "tcc-aaa", "title": "Nova"}}
        self.item("CommandExecution", status="failed", exit_code=1, cwd=self.raiz.as_uri(),
                  command=["bash", "-lc", "bd update tcc-aaa --title Nova && false"],
                  aggregated_output="Updated tcc-aaa")
        self.assertIn("tarefa tcc-aaa: difere do HEAD", self.rodar(turn_id="turno") or "")

    def test_tarefa_comparada_com_o_head_da_worktree_do_comando(self):
        wt = Path(self.pasta.name) / "outra árvore"
        git(self.raiz, "worktree", "add", "-b", "tarefa", str(wt))
        self.banco = {"tcc-aaa": {"id": "tcc-aaa", "title": "Outra"}}
        retrato = json.dumps(self.banco["tcc-aaa"]) + "\n"
        self.mudar(cf.JSONL, retrato)
        git(self.raiz, "commit", "-qam", "registra no principal")
        atalho = self.raiz / "atalho"
        atalho.symlink_to(wt / "texto", target_is_directory=True)
        self.item("CommandExecution", status="completed", exit_code=0,
                  cwd=(atalho / "..").as_uri(), command=["bd", "update", "tcc-aaa",
                  "--title", "Outra"], aggregated_output="")
        self.assertIn("tarefa tcc-aaa: difere do HEAD", self.rodar(turn_id="turno"))
        (wt / cf.JSONL).write_text(retrato)
        git(wt, "commit", "-qam", "registra na worktree")
        self.assertIsNone(self.rodar(turn_id="turno"))


class Resposta(Base):
    def setUp(self):
        super().setUp()
        self.mudar("AGENTS.md")
        self.mudar("nota.md", "x\n")
        self.eventos += [
            self.uso("Edit", {"file_path": str(self.raiz / "AGENTS.md")}),
            self.uso("Write", {"file_path": str(self.raiz / "nota.md")}, "t2")]

    def test_segura_de_novo_na_resposta_seguinte(self):
        self.assertIsNotNone(self.rodar())
        self.assertIsNotNone(self.rodar())

    def test_mensagem_que_nomeia_cada_item_passa(self):
        self.eventos.append(fala("Fica fora do HEAD: AGENTS.md e nota.md, que "
                                 "commito no próximo turno."))
        self.assertIsNone(self.rodar())

    def test_mensagem_que_nomeia_so_parte_segura(self):
        self.eventos.append(fala("Fica fora do HEAD: AGENTS.md."))
        self.assertIn("nota.md", self.rodar())

    def test_ultima_mensagem_da_entrada_prevalece(self):
        self.eventos.append(fala("Nada em aberto."))
        self.assertIsNone(self.rodar(last_assistant_message="AGENTS.md, nota.md"))

    def test_parada_ja_segurada_passa(self):
        self.assertIsNone(self.rodar(ativo=True))


class Tarefas(Base):
    def test_criada_e_fora_do_head(self):
        self.banco = {"tcc-aaa": {"id": "tcc-aaa", "title": "Velha", "dependent_count": 1},
                      "tcc-bbb": {"id": "tcc-bbb", "title": "Nova"}}
        self.bash('bd create "Nova" -p 2')
        self.eventos.append(resultado("t1", "✓ Created issue: tcc-bbb"))
        self.assertIn("tarefa tcc-bbb: no banco e fora do HEAD", self.rodar())

    def test_contagem_derivada_nao_conta(self):
        self.banco = {"tcc-aaa": {"id": "tcc-aaa", "title": "Velha", "dependent_count": 2}}
        self.bash("bd update tcc-aaa --title Velha")
        self.assertIsNone(self.rodar())

    def test_mudada_difere(self):
        self.banco = {"tcc-aaa": {"id": "tcc-aaa", "title": "Outra"}}
        self.bash("bd update tcc-aaa --title Outra")
        self.assertIn("tarefa tcc-aaa: difere do HEAD", self.rodar())

    def test_so_o_carimbo_nao_conta(self):
        self.banco = {"tcc-aaa": {"id": "tcc-aaa", "title": "Velha",
                                  "updated_at": "2026-11-01T15:53:22Z"}}
        self.bash("bd update tcc-aaa --notes ''")
        self.assertIsNone(self.rodar())

    def test_conteudo_com_carimbo_difere(self):
        self.banco = {"tcc-aaa": {"id": "tcc-aaa", "title": "Outra",
                                  "updated_at": "2026-11-01T15:53:22Z"}}
        self.bash("bd update tcc-aaa --title Outra")
        self.assertIn("tarefa tcc-aaa: difere do HEAD", self.rodar())

    def test_comentario_difere(self):
        # O bd export leva o comentário no campo comments e conta-o no
        # comment_count; o comentário não muda o updated_at.
        comentario = {"id": "c1", "issue_id": "tcc-aaa", "author": "t",
                      "text": "Um comentário", "created_at": "2026-11-08T22:59:26Z"}
        self.banco = {"tcc-aaa": {"id": "tcc-aaa", "title": "Velha", "comment_count": 1,
                                  "comments": [comentario],
                                  "updated_at": "2026-10-04T15:57:37Z"}}
        self.bash("bd comments add tcc-aaa 'Um comentário'")
        self.assertIn("tarefa tcc-aaa: difere do HEAD", self.rodar())

    def test_epico_do_parent_nao_conta(self):
        self.banco = {"tcc-aaa": {"id": "tcc-aaa", "title": "Velha"},
                      "tcc-e2e": {"id": "tcc-e2e", "title": "Épico"}}
        self.bash("bd update tcc-aaa --parent tcc-e2e")
        self.eventos.append(resultado("t1", "✓ Updated issue: tcc-aaa (parent tcc-e2e)"))
        self.assertIsNone(self.rodar())

    def test_tarefa_so_lida_nao_conta(self):
        self.banco = {"tcc-aaa": {"id": "tcc-aaa", "title": "Outra"}}
        self.bash("bd show tcc-aaa")
        self.assertIsNone(self.rodar())

    def test_bd_que_falha_segura_sozinho(self):
        self.bash("bd close tcc-aaa")
        falha = mock.Mock(side_effect=subprocess.CalledProcessError(1, "bd"))
        with mock.patch.object(cf, "tarefas_fora", falha):
            razao = self.rodar()
            self.assertIn(cf.VERIFICAR, razao)
            self.assertNotIn("- tarefa", razao)
            self.eventos.append(fala(f"Rodei `{cf.VERIFICAR}`: nada fora."))
            self.assertIsNone(self.rodar())

    def test_banco_pelo_bd_export(self):
        bin_ = Path(self.pasta.name) / "bin"
        bin_.mkdir()
        bd = bin_ / "bd"
        linha = json.dumps({"id": "tcc-aaa", "title": "Velha", "dependent_count": 7})
        bd.write_text(f"#!/bin/sh\n[ \"$1 $2\" = 'export -o' ] && echo '{linha}' > \"$3\"\n")
        bd.chmod(0o755)
        caminho = f"{bin_}{os.pathsep}{os.environ['PATH']}"
        with mock.patch.dict(os.environ, {"PATH": caminho}):
            banco, head = cf.banco_e_head(self.raiz)
        self.assertEqual(banco, {"tcc-aaa": {"id": "tcc-aaa", "title": "Velha"}})
        self.assertEqual(banco, head)

    def test_export_ruim_segura_pelo_verificar(self):
        # A leitura estrita recusa o id repetido, e o hook pede o --tarefas.
        bin_ = Path(self.pasta.name) / "bin"
        bin_.mkdir()
        linha = json.dumps({"id": "tcc-aaa", "title": "Velha"})
        bd = bin_ / "bd"
        bd.write_text(f"#!/bin/sh\nprintf '%s\\n%s\\n' '{linha}' '{linha}' > \"$3\"\n")
        bd.chmod(0o755)
        caminho = f"{bin_}{os.pathsep}{os.environ['PATH']}"
        with mock.patch.dict(os.environ, {"PATH": caminho}):
            with self.assertRaises(ValueError):
                cf.banco_e_head(self.raiz)
            self.bash("bd close tcc-aaa")
            self.transcricao.write_text(
                "".join(json.dumps(e) + "\n" for e in self.eventos))
            razao = cf.hook({"session_id": "s1", "transcript_path": str(self.transcricao),
                             "cwd": str(self.raiz), "stop_hook_active": False})
        self.assertIn(cf.VERIFICAR, razao)


class Principal(unittest.TestCase):
    def test_transcricao_que_nao_existe_passa(self):
        saida = io.StringIO()
        entrada = io.StringIO(json.dumps({"session_id": "s", "transcript_path": "/nao/existe",
                                          "cwd": str(Path(__file__).parent)}))
        with mock.patch("sys.stdin", entrada), contextlib.redirect_stdout(saida):
            self.assertEqual(cf.main([]), 0)
        self.assertEqual(saida.getvalue(), "")

    def test_bloqueio_em_json(self):
        saida = io.StringIO()
        with mock.patch.object(cf, "hook", return_value="motivo"), \
                mock.patch("sys.stdin", io.StringIO("{}")), contextlib.redirect_stdout(saida):
            self.assertEqual(cf.main([]), 0)
        self.assertEqual(json.loads(saida.getvalue()),
                         {"decision": "block", "reason": "motivo"})

    def test_listar_tarefas(self):
        banco = {"tcc-a": {"id": "tcc-a", "title": "A"}, "tcc-b": {"id": "tcc-b", "title": "B"}}
        head = {"tcc-a": {"id": "tcc-a", "title": "A"}}
        saida = io.StringIO()
        with mock.patch.object(cf, "banco_e_head", return_value=(banco, head)), \
                contextlib.redirect_stdout(saida):
            self.assertEqual(cf.main(["--tarefas"]), 1)
        self.assertEqual(saida.getvalue(), "tcc-b\tno banco e fora do HEAD\tB\n")
        with mock.patch.object(cf, "banco_e_head", return_value=(banco, head)), \
                contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(cf.main(["--tarefas", "tcc-a"]), 0)
        saida = io.StringIO()
        with mock.patch.object(cf, "banco_e_head", return_value=(banco, head)), \
                contextlib.redirect_stdout(saida):
            self.assertEqual(cf.main(["--tarefas", "tcc-nenhuma"]), 0)
        self.assertEqual(saida.getvalue(), "")

    def test_listar_com_bd_que_falha(self):
        falha = mock.Mock(side_effect=subprocess.CalledProcessError(1, "bd"))
        with mock.patch.object(cf, "banco_e_head", falha), \
                contextlib.redirect_stderr(io.StringIO()) as erro:
            self.assertEqual(cf.main(["--tarefas"]), 2)
        self.assertIn("não se conferiram", erro.getvalue())


if __name__ == "__main__":
    unittest.main()
