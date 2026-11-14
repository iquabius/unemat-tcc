# SPDX-FileCopyrightText: 2026 Josias Duarte Busiquia
# SPDX-License-Identifier: MIT
"""Testes sem rede dos scripts da medida: python3 -m unittest discover -s docs/plataformas/scripts-da-medida."""
import contextlib
import datetime as dt
import io
import json
import os
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import analisar  # noqa: E402
import coletar  # noqa: E402
import coletar_gh_code  # noqa: E402
import coletar_trends  # noqa: E402


class Janelas(unittest.TestCase):
    def test_reproduz_as_janelas_fixas_da_medida_de_2026_10_25(self):
        j = coletar.janelas(dt.date(2026, 10, 25))
        self.assertEqual(j["nova"], ("2026-09-25", "2026-10-24"))
        self.assertEqual(j["semanas"], [("2026-09-27", "2026-10-03"), ("2026-10-04", "2026-10-10"),
                                        ("2026-10-11", "2026-10-17"), ("2026-10-18", "2026-10-24")])
        self.assertEqual((j["cinco_anos"], j["um_ano"], j["dois_anos"]),
                         ("2021-10-25", "2025-10-25", "2024-10-25"))

    def test_janela_nova_tem_30_dias_e_termina_na_vespera(self):
        ini, fim = coletar.janelas(dt.date(2026, 11, 8))["nova"]
        self.assertEqual(fim, "2026-11-07")
        self.assertEqual((dt.date.fromisoformat(fim) - dt.date.fromisoformat(ini)).days, 29)

    def test_29_de_fevereiro_volta_a_28(self):
        self.assertEqual(coletar.ano_antes(dt.date(2028, 2, 29), 1), dt.date(2027, 2, 28))

    def test_definir_data_aponta_pasta_e_registro_para_a_data(self):
        coletar.definir_data(dt.date(2026, 11, 8))
        self.assertTrue(coletar.PASTA.endswith(os.path.join("scripts-da-medida", "2026-11-08")))
        self.assertEqual(coletar.LOG, os.path.join(coletar.PASTA, "consultas.tsv"))
        self.assertEqual(coletar.DADOS, os.path.join(coletar.PASTA, "dados"))


class Argumentos(unittest.TestCase):
    def test_tira_a_data_e_deixa_os_eixos(self):
        data, resto = coletar.ler_argumentos(["npm", "--data", "2026-11-08", "so"])
        self.assertEqual(data, dt.date(2026, 11, 8))
        self.assertEqual(resto, ["npm", "so"])

    def test_opcao_desconhecida_ou_data_sem_valor_param(self):
        for argv in (["--data=2026-10-25"], ["--data"]):
            with self.assertRaises(SystemExit):
                coletar.ler_argumentos(argv)
        with mock.patch.object(coletar, "definir_data") as definir, self.assertRaises(SystemExit):
            analisar.main(["--data", "2026-10-25", "npm"])
        definir.assert_not_called()

    def test_grupo_desconhecido_do_trends_para_antes_de_consultar(self):
        with self.assertRaises(SystemExit) as saida:
            coletar_trends.main(["--data", "2026-11-08", "formulario-reactt"])
        self.assertIn("formulario-reactt", str(saida.exception.code))

    def test_eixo_desconhecido_para_antes_de_consultar(self):
        with mock.patch.object(coletar, "baixar") as baixar, self.assertRaises(SystemExit):
            coletar.main(["--data", "2026-11-08", "trends"])
        baixar.assert_not_called()

    def test_padrao_deixa_de_fora_os_eixos_de_repetir(self):
        self.assertNotIn("repetir", coletar.PADRAO)
        self.assertIn("npm", coletar.PADRAO)


class Pacotes(unittest.TestCase):
    def test_todos_pacotes_sem_repeticao(self):
        p = coletar.todos_pacotes()
        self.assertEqual(len(p), len(set(p)))
        self.assertIn("react-hook-form", p)

    def test_slug(self):
        self.assertEqual(coletar.slug("@tanstack/react-form"), "tanstack_react-form")

    def test_buscar_literatura_existe_no_repositorio(self):
        self.assertTrue(os.path.isfile(coletar.BUSCAR_LITERATURA), coletar.BUSCAR_LITERATURA)

    def test_consulta_do_gh_casa_a_chave_de_dependencia(self):
        self.assertEqual(coletar_gh_code.consulta("xstate"), '"\\"xstate\\":" filename:package.json')

    def test_periodos_do_trends_terminam_na_vespera(self):
        coletar.definir_data(dt.date(2026, 11, 8))
        self.assertEqual(coletar_trends.periodos(),
                         {"5anos": "2021-11-08 2026-11-07", "12meses": "2025-11-08 2026-11-07"})


class Baixar(unittest.TestCase):
    def test_grava_a_resposta_e_registra_o_caminho_relativo_a_data(self):
        with tempfile.TemporaryDirectory() as tmp:
            with mock.patch.object(coletar, "AQUI", tmp):
                coletar.definir_data(dt.date(2026, 11, 8))
            resposta = mock.MagicMock()
            resposta.__enter__.return_value.status = 200
            resposta.__enter__.return_value.read.return_value = b'{"ok": 1}'
            with mock.patch("urllib.request.urlopen", return_value=resposta), \
                    contextlib.redirect_stderr(io.StringIO()):
                st, texto = coletar.baixar("npm", "https://exemplo/x", "x.json")
            self.assertEqual((st, texto), (200, '{"ok": 1}'))
            with open(os.path.join(tmp, "2026-11-08", "dados", "npm", "x.json")) as f:
                self.assertEqual(f.read(), '{"ok": 1}')
            with open(os.path.join(tmp, "2026-11-08", "consultas.tsv")) as f:
                campos = f.read().rstrip("\n").split("\t")
            self.assertEqual(campos[1:], ["npm", "https://exemplo/x", "dados/npm/x.json", "200"])

    def test_tenta_de_novo_o_429_e_registra_cada_tentativa(self):
        import urllib.error
        with tempfile.TemporaryDirectory() as tmp:
            with mock.patch.object(coletar, "AQUI", tmp):
                coletar.definir_data(dt.date(2026, 11, 8))
            ok = mock.MagicMock()
            ok.__enter__.return_value.status = 200
            ok.__enter__.return_value.read.return_value = b"[]"
            erro = urllib.error.HTTPError("https://exemplo/y", 429, "Too Many", {}, io.BytesIO(b"limite"))
            with mock.patch("urllib.request.urlopen", side_effect=[erro, ok]), \
                    mock.patch("time.sleep") as dormir, contextlib.redirect_stderr(io.StringIO()):
                st, _ = coletar.baixar("devto", "https://exemplo/y", "y.json")
            self.assertEqual(st, 200)
            dormir.assert_called_once_with(coletar.ESPERAS[0])
            with open(os.path.join(tmp, "2026-11-08", "consultas.tsv")) as f:
                self.assertEqual([l.split("\t")[4].strip() for l in f], ["429", "200"])

    def test_404_nao_tenta_de_novo(self):
        self.assertFalse(coletar.passageiro(404))
        self.assertTrue(coletar.passageiro(503))
        self.assertTrue(coletar.passageiro("erro:TimeoutError"))


class Repetir(unittest.TestCase):
    def test_pendentes_olha_a_ultima_tentativa_e_pula_os_eixos_proprios(self):
        linhas = [
            ["t", "repos", "u1", "dados/repos/a.json", "500"],
            ["t", "repos", "u1", "dados/repos/a.json", "200"],
            ["t", "repos", "u2", "dados/repos/b.json", "500"],
            ["t", "registry", "u3", "dados/registry/c.json", "erro:TimeoutError"],
            ["t", "cdn", "u4", "dados/cdn/d.json", "404"],
            ["t", "devto", "u5", "dados/devto/e.json", "429"],
        ]
        self.assertEqual(coletar.pendentes(linhas), [("repos", "u2", "dados/repos/b.json"),
                                                     ("registry", "u3", "dados/registry/c.json")])

    def repetir(self, linha, corpo, link=""):
        """Roda o eixo_repetir sobre um registro de uma linha; devolve o JSON lido pelo analisar."""
        with tempfile.TemporaryDirectory() as tmp:
            with mock.patch.object(coletar, "AQUI", tmp):
                coletar.definir_data(dt.date(2026, 11, 8))
            os.makedirs(coletar.PASTA)
            with open(coletar.LOG, "w") as f:
                f.write("\t".join(linha) + "\n")
            ok = mock.MagicMock()
            ok.__enter__.return_value.status = 200
            ok.__enter__.return_value.read.return_value = corpo
            ok.__enter__.return_value.headers = {"Link": link}
            with mock.patch("urllib.request.urlopen", return_value=ok), mock.patch("time.sleep"), \
                    contextlib.redirect_stderr(io.StringIO()):
                coletar.eixo_repetir()
            return analisar.ler(linha[1], os.path.basename(linha[3]))

    def test_repetir_contribuidores_grava_a_contagem(self):
        url = "https://api.github.com/repos/statelyai/xstate/contributors?per_page=1&anon=true"
        d = self.repetir(["t", "github-meta", url, "dados/github-meta/contributors-xstate.json", "503"],
                         b"[{}]", link='<https://x?per_page=1&page=412>; rel="last"')
        self.assertEqual(d, {"repo": "statelyai/xstate", "contributors": 412, "status": 200})

    def test_repetir_chromestatus_tira_o_prefixo(self):
        url = "https://chromestatus.com/data/timeline/featurepopularity?bucket_id=4672"
        d = self.repetir(["t", "plataforma", url, "dados/plataforma/usecounter-ObservableConstructor.json",
                          "503"], b")]}'\n[{\"day_percentage\": 0.1}]")
        self.assertEqual(d, [{"day_percentage": 0.1}])


class Analise(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        with mock.patch.object(coletar, "AQUI", self.tmp.name):
            coletar.definir_data(dt.date(2026, 10, 25))

    def tearDown(self):
        self.tmp.cleanup()

    def gravar(self, eixo, nome, conteudo):
        pasta = os.path.join(coletar.DADOS, eixo)
        os.makedirs(pasta, exist_ok=True)
        with open(os.path.join(pasta, nome), "w") as f:
            json.dump(conteudo, f)

    def test_downloads_soma_a_janela_e_acha_os_dias_zerados(self):
        dias = [{"day": f"2026-10-{d:02d}", "downloads": 0 if d == 20 else 10} for d in range(1, 25)]
        self.gravar("npm", "range-nova-xstate.json", {"downloads": dias})
        soma, mediana, zeros = analisar.downloads("xstate")
        self.assertEqual(soma, 230)
        self.assertEqual(zeros, ["2026-10-20"])
        # semanas de 2026-10: 04-10 (70), 11-17 (70), 18-24 (60), e 27/09-03/10 só com 3 dias (30)
        self.assertEqual(mediana, 65)

    def test_registro_conta_versoes_pela_data_da_medida(self):
        self.gravar("registry", "registro-xstate.json", {
            "dist-tags": {"latest": "5.0.0"},
            "time": {"created": "2020-01-01T00:00Z", "4.0.0": "2024-01-01T00:00Z",
                     "4.5.0": "2025-01-01T00:00Z", "5.0.0": "2026-01-01T00:00Z"},
            "versions": {"5.0.0": {"deprecated": "use outra"}},
        })
        r = analisar.registro("xstate")
        self.assertEqual((r["v12"], r["v24"]), (1, 2))
        self.assertTrue(r["deprecated"])

    def test_artigo_do_devto_repetido_entre_paginas_conta_uma_vez(self):
        self.gravar("devto", "artigos-xstate-p1.json", [{"id": 1}, {"id": 2}])
        self.gravar("devto", "artigos-xstate-p2.json", [{"id": 2}, {"id": 3}])
        self.assertEqual(sorted(a["id"] for a in analisar.artigos_devto("xstate")), [1, 2, 3])

    def test_sensibilidade_sem_downloads_diz_que_soma_zero(self):
        fichas = [{"pacote": p, "downloads": 0, "maior_dep_dl": None} for p in ("a", "b")]
        saida = io.StringIO()
        with contextlib.redirect_stdout(saida), contextlib.redirect_stderr(io.StringIO()):
            analisar.tabela_sensibilidade("t", fichas)
        self.assertIn("dobro da segunda e maioria (rejeitada no ADR 0031) | " + analisar.TOTAL_ZERO, saida.getvalue())
        self.assertIn("descontado o maior dependente | " + analisar.TOTAL_ZERO, saida.getvalue())

    def test_escolha_pede_maioria(self):
        fichas = [{"pacote": "a", "x": 60}, {"pacote": "b", "x": 40}]
        self.assertEqual(analisar.escolha(fichas, "x")[0], "a")
        fichas = [{"pacote": "a", "x": 50}, {"pacote": "b", "x": 50}]
        self.assertIsNone(analisar.escolha(fichas, "x")[0])

    def test_filtro_tira_depreciada_e_a_sem_versao_ha_24_meses(self):
        velha = {"deprecated": False, "arquivado": False, "data_latest": "2024-01-01"}
        self.assertTrue(analisar.filtro(velha, "deprec"))
        self.assertFalse(analisar.filtro(velha, "24m"))
        self.assertFalse(analisar.filtro({"deprecated": True}, "deprec"))

    def test_corte_de_24_meses_e_o_mesmo_dia_dois_anos_antes(self):
        # medida de 2026-10-25: 2024-10-25 fica; 2024-10-24, com 24 meses e um dia, sai
        self.assertTrue(analisar.filtro({"data_latest": "2024-10-25"}, "24m"))
        self.assertFalse(analisar.filtro({"data_latest": "2024-10-24"}, "24m"))
        self.assertEqual(analisar.marcas({"data_latest": "2024-10-24"}), "24m")
        self.assertFalse(analisar.filtro({}, "24m"))

    def test_escolha_avisa_uma_vez_a_metrica_que_falta(self):
        analisar.AVISOS_DADOS.clear()
        erro = io.StringIO()
        with contextlib.redirect_stderr(erro):
            r = analisar.escolha([{"pacote": "a", "x": 60}, {"pacote": "b", "x": None}], "x")
            analisar.escolha([{"pacote": "a", "x": 60}, {"pacote": "b", "x": None}], "x")
        self.assertEqual(r[0], "a")
        self.assertEqual(erro.getvalue().count("x sem dado para b"), 1)

    def test_formatos_em_portugues(self):
        self.assertEqual(analisar.fmt(1234567), "1.234.567")
        self.assertEqual(analisar.fmt(12.5), "12,5")
        self.assertEqual(analisar.pct(1, 3), "33,3%")
        self.assertEqual(analisar.pct(1, 0), "—")


if __name__ == "__main__":
    unittest.main()
