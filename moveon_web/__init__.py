import json
import os
from html import escape
from pathlib import Path

import folium
from dotenv import dotenv_values
from flask import Flask, jsonify, render_template, request

from .mapas import desenhar_mapa
from .recomendacao import preparar_dados, recomendar
from .sptrans import FalhaSPTrans, OlhoVivo

RAIZ = Path(__file__).resolve().parent.parent


def coordenadas(corpo, campo):
    ponto = corpo.get(campo)
    if not isinstance(ponto, dict) or not {"latitude", "longitude"} <= ponto.keys():
        raise ValueError(f"Informe a latitude e a longitude de {campo}.")
    return ponto["latitude"], ponto["longitude"]


def create_app(config=None, cliente=None):
    app = Flask(__name__)
    app.config.from_mapping(MAX_CONTENT_LENGTH=8192)
    app.config.update(config or {})
    base = json.loads((RAIZ / "base_sptrans.json").read_text(encoding="utf-8"))
    if cliente is None:
        token = os.getenv("SPTRANS_TOKEN") or dotenv_values(RAIZ / ".env").get("SPTRANS_TOKEN")
        cliente = OlhoVivo((token or "").strip())
    pares = {(l["codigo_linha"], p["codigo_parada"]) for l in base for p in l["paradas"]}
    paradas = {p["codigo_parada"]: p for l in base for p in l["paradas"]}
    mapa_base = folium.Map(tiles="OpenStreetMap", control_scale=True)
    pontos = []
    for p in paradas.values():
        ponto = (p["latitude"], p["longitude"])
        pontos.append(ponto)
        folium.CircleMarker(ponto, radius=5, color="#066254", fill=True,
                            fill_color="#cef584", fill_opacity=1, weight=2,
                            tooltip=escape(p["nome"])).add_to(mapa_base)
    if pontos:
        mapa_base.fit_bounds(pontos, padding=(24, 24))
    cobertura_html = mapa_base.get_root().render()

    @app.get("/")
    def index():
        return render_template("index.html", total=len(paradas))

    @app.get("/mapa/cobertura")
    def cobertura():
        return cobertura_html

    @app.post("/api/recomendacoes")
    def recomendacoes():
        corpo = request.get_json(silent=True)
        if not isinstance(corpo, dict):
            return jsonify(erro="Envie origem e destino em JSON."), 400
        try:
            dados = preparar_dados(coordenadas(corpo, "origem"), coordenadas(corpo, "destino"),
                                   corpo.get("raio_metros", 500))
        except (OverflowError, ValueError) as exc:
            mensagem = str(exc) if isinstance(exc, ValueError) else "Valor fora do intervalo."
            return jsonify(erro=mensagem), 400
        rec = recomendar(dados, base)
        if rec is None:
            return jsonify(recomendacao=None, mapa_html=None)
        trecho = []
        for etapa in ("embarque", "desembarque"):
            lat, lon = rec["coordenadas_" + etapa]
            trecho.append(dict(nome=escape(rec["parada_" + etapa]), latitude=lat, longitude=lon))
        mapa = desenhar_mapa(dados["origem"], dados["destino"], trecho)
        mapa.fit_bounds([dados["origem"], dados["destino"], rec["coordenadas_embarque"],
                         rec["coordenadas_desembarque"]], padding=(45, 45), max_zoom=16)
        return jsonify(recomendacao=rec, mapa_html=mapa.get_root().render())

    @app.get("/api/previsoes")
    def previsoes():
        linha = request.args.get("linha", type=int)
        parada = request.args.get("parada", type=int)
        if (linha, parada) not in pares:
            return jsonify(erro="Linha e parada fora da base disponível."), 400
        try:
            return jsonify(cliente.previsao(parada, linha))
        except FalhaSPTrans as exc:
            return jsonify(estado="indisponivel", erro=str(exc)), 502

    return app
