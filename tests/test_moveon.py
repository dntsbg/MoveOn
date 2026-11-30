import ast
import json
import unittest
from unittest.mock import Mock

import requests

from moveon_web import RAIZ, create_app
from moveon_web.sptrans import OlhoVivo


ORIGEM = {"latitude": -23.534564, "longitude": -46.654302}
DESTINO = {"latitude": -23.536318, "longitude": -46.651201}
CONSULTA = {"origem": ORIGEM, "destino": DESTINO}
PAR = "/api/previsoes?linha=2506&parada=7014417"


def resposta(codigo, dados):
    obj = Mock(status_code=codigo)
    obj.json.return_value = dados
    return obj


class Aplicacao(unittest.TestCase):
    def setUp(self):
        self.sessao = Mock()
        self.sessao.post.return_value = resposta(200, True)
        cliente = OlhoVivo("teste", self.sessao)
        self.web = create_app({"TESTING": True}, cliente).test_client()

    def recomendar(self, dados):
        return self.web.post("/api/recomendacoes", json=dados)

    def test_inicio_e_cobertura(self):
        self.assertIn(b"Sua viagem", self.web.get("/").data)
        self.assertEqual(self.web.get("/mapa/cobertura").data.count(b"L.circleMarker("), 36)
        self.sessao.post.assert_not_called()

    def test_recomendacao_do_checkpoint(self):
        resultado = self.recomendar(CONSULTA).json
        rec = resultado["recomendacao"]
        self.assertEqual((rec["codigo_linha"], rec["codigo_parada_embarque"],
                          rec["codigo_parada_desembarque"]), (2506, 7014417, 700016866))
        self.assertEqual([rec["distancia_embarque"], rec["distancia_desembarque"]], [0, 0])
        self.assertFalse(rec["ordem_confirmada"])
        self.assertIn("L.polyline(", resultado["mapa_html"])

    def test_sem_cobertura(self):
        self.assertIsNone(self.recomendar({**CONSULTA, "destino": {"latitude": 0, "longitude": 0}}).json["recomendacao"])
        self.sessao.get.assert_not_called()

    def test_validacao(self):
        for ponto in (None, {}, [], {"latitude": True, "longitude": 0}, DESTINO,
                      {"latitude": 91, "longitude": 0}, {"latitude": 0, "longitude": 181},
                      {"latitude": "2", "longitude": 0}, {"latitude": float("nan"), "longitude": 0}):
            with self.subTest(ponto=ponto):
                self.assertEqual(self.recomendar({**CONSULTA, "origem": ponto}).status_code, 400)
        for raio in (0, 1001):
            self.assertEqual(self.recomendar({**CONSULTA, "raio_metros": raio}).status_code, 400)
        for raio in (1, 1000):
            self.assertEqual(self.recomendar({**CONSULTA, "raio_metros": raio}).status_code, 200)

    def test_reautenticacao_e_reuso(self):
        valido = resposta(200, {"hr":"12:00", "p":{"cp":7014417,"l":[{"cl":2506,"vs":[{"t":"12:05"}]}]}})
        self.sessao.get.side_effect = [resposta(401, None), valido, valido]
        for _ in range(2):
            self.assertEqual(self.web.get(PAR).json["horarios"], ["12:05"])
        self.assertEqual(self.sessao.post.call_count, 2)
        self.assertEqual(self.sessao.get.call_count, 3)

    def test_401_persistente(self):
        self.sessao.get.return_value = resposta(401, None)
        self.assertEqual(self.web.get(PAR).status_code, 502)
        self.assertEqual(self.sessao.get.call_count, 2)

    def test_previsoes_vazias(self):
        for ponto in (None, {"cp":7014417,"l":[]}, {"cp":7014417,"l":[{"cl":2506, "vs":[]}]}):
            self.sessao.get.return_value = resposta(200, {"hr":"12:00","p":ponto})
            self.assertEqual(self.web.get(PAR).json["estado"], "sem_previsao")

    def test_falhas(self):
        invalida = resposta(200, None)
        invalida.json.side_effect = ValueError()
        for retorno in (resposta(503, {}), resposta(200, {}), invalida):
            self.sessao.get.return_value = retorno
            self.assertEqual(self.web.get(PAR).json["estado"], "indisponivel")
        self.sessao.get.side_effect = requests.Timeout()
        self.assertEqual(self.web.get(PAR).status_code, 502)

    def test_autenticacao_recusada(self):
        self.sessao.post.return_value = resposta(200, False)
        self.assertEqual(self.web.get(PAR).status_code, 502)
        self.sessao.get.assert_not_called()

    def test_par_invalido(self):
        self.assertEqual(self.web.get("/api/previsoes?linha=8000&parada=1").status_code, 400)
        self.sessao.post.assert_not_called()

    def test_equivalencia_das_funcoes_originais(self):
        nb = json.loads((RAIZ / "MoveOn.ipynb").read_text(encoding="utf-8"))
        def funcoes(texto):
            return {no.name: ast.dump(no) for no in ast.parse(texto).body if isinstance(no, ast.FunctionDef)}
        originais = {}
        for cel in nb["cells"]:
            if cel["cell_type"] == "code":
                originais.update(funcoes("".join(cel["source"])))
        for arquivo, nomes in [("recomendacao", ["validar_coordenadas", "preparar_dados", "haversine"]),
                               ("mapas", ["desenhar_mapa"])]:
            copias = funcoes((RAIZ / "moveon_web" / (arquivo + ".py")).read_text(encoding="utf-8"))
            for nome in nomes:
                self.assertEqual(copias[nome], originais[nome])
