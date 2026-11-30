from threading import Lock
from datetime import time

import requests


class FalhaSPTrans(Exception):
    """Mensagem pública sem URL de autenticação ou credenciais."""


class OlhoVivo:
    base_url = "https://api.olhovivo.sptrans.com.br/v2.1"

    def __init__(self, token, sessao=None):
        self._token = token
        self._sessao = sessao if sessao is not None else requests.Session()
        self._autenticado = False
        self._lock = Lock()

    def _login(self):
        if not self._token:
            raise FalhaSPTrans("Credencial da SPTrans ausente no servidor.")
        resposta = self._sessao.post(
            self.base_url + "/Login/Autenticar", params={"token": self._token},
            timeout=(4, 8), allow_redirects=False,
        )
        if resposta.status_code != 200 or resposta.json() is not True:
            raise FalhaSPTrans("A SPTrans não autorizou a consulta.")
        self._autenticado = True

    def previsao(self, parada, linha):
        with self._lock:
            try:
                for tentativa in range(2):
                    if not self._autenticado:
                        self._login()
                    resposta = self._sessao.get(
                        self.base_url + "/Previsao",
                        params={"codigoParada": parada, "codigoLinha": linha},
                        timeout=(4, 8), allow_redirects=False,
                    )
                    if resposta.status_code == 401:
                        self._autenticado = False
                        if tentativa == 0:
                            continue
                        raise FalhaSPTrans("A SPTrans não autorizou a consulta.")
                    if resposta.status_code != 200:
                        raise FalhaSPTrans("A SPTrans está indisponível para consulta.")
                    return interpretar(resposta.json(), parada, linha)
            except requests.Timeout:
                raise FalhaSPTrans("A SPTrans demorou para responder.") from None
            except (requests.RequestException, ValueError):
                raise FalhaSPTrans("Não foi possível obter uma resposta válida da SPTrans.") from None


def interpretar(dados, parada, linha):
    erro = "A SPTrans retornou um formato inesperado."
    if not isinstance(dados, dict) or "p" not in dados:
        raise FalhaSPTrans(erro)
    ponto = dados["p"]
    horarios = []
    if ponto is not None:
        if not isinstance(ponto, dict) or ponto.get("cp") != parada or not isinstance(ponto.get("l"), list):
            raise FalhaSPTrans(erro)
        for item in ponto["l"]:
            if not isinstance(item, dict) or "cl" not in item:
                raise FalhaSPTrans(erro)
            if item["cl"] != linha:
                continue
            if not isinstance(item.get("vs"), list):
                raise FalhaSPTrans(erro)
            for veiculo in item["vs"]:
                if not isinstance(veiculo, dict):
                    raise FalhaSPTrans(erro)
                horario = veiculo.get("t")
                if horario is not None:
                    if not isinstance(horario, str):
                        raise FalhaSPTrans(erro)
                    try:
                        time.fromisoformat(horario)
                    except ValueError:
                        raise FalhaSPTrans(erro) from None
                    horarios.append(horario)
    return {"estado": "disponivel" if horarios else "sem_previsao",
            "horarios": horarios, "referencia": dados.get("hr")}
