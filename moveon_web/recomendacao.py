# Fonte: MoveOn.ipynb, células 4 e 10, checkpoint fc9476f.

import math
from math import isfinite

RAIO_METROS = 500


def validar_coordenadas(latitude, longitude):
    for valor in (latitude, longitude):
        if (type(valor) not in (int, float)
                or not isfinite(valor)):
            raise ValueError("Coordenadas inválidas.")

    if not -90 <= latitude <= 90:
        raise ValueError("Latitude fora do intervalo permitido.")

    if not -180 <= longitude <= 180:
        raise ValueError("Longitude fora do intervalo permitido.")

    return latitude, longitude


def preparar_dados(origem, destino, raio=RAIO_METROS):
    origem = validar_coordenadas(*origem)
    destino = validar_coordenadas(*destino)

    if origem == destino:
        raise ValueError("Origem e destino devem ser diferentes.")

    if (type(raio) not in (int, float)
            or not isfinite(raio)
            or not 1 <= raio <= 1000):
        raise ValueError("O raio deve estar entre 1 e 1000 metros.")

    return {
        "origem": origem,
        "destino": destino,
        "raio_metros": raio
    }


# Calcula a distância entre duas coordenadas em quilômetros
def haversine(lat1, lon1, lat2, lon2):
    lat1, lon1, lat2, lon2 = map(
        math.radians, (lat1, lon1, lat2, lon2)
    )

    a = (math.sin((lat2 - lat1) / 2)**2
         + math.cos(lat1) * math.cos(lat2)
         * math.sin((lon2 - lon1) / 2)**2)

    return 12742 * math.asin(math.sqrt(min(1, max(0, a))))


def recomendar(dados_iniciais, base):
    # Dados dos integrantes 1 e 2
    origem = dados_iniciais["origem"]
    destino = dados_iniciais["destino"]
    raio = dados_iniciais["raio_metros"] / 1000
    melhor = None

    # Busca paradas próximas da origem e do destino
    for linha in base:
        embarques = []
        desembarques = []

        for indice, parada in enumerate(linha["paradas"]):
            try:
                ponto = validar_coordenadas(
                    float(parada["latitude"]),
                    float(parada["longitude"])
                )
            except (ValueError, TypeError, KeyError):
                continue

            d_origem = haversine(*origem, *ponto)
            d_destino = haversine(*destino, *ponto)

            if d_origem <= raio:
                embarques.append((parada, d_origem, indice))

            if d_destino <= raio:
                desembarques.append((parada, d_destino, indice))

        # Escolhe a menor distância total de caminhada
        for inicio, d1, i1 in embarques:
            for fim, d2, i2 in desembarques:
                if i1 >= i2 or inicio["codigo_parada"] == fim["codigo_parada"]:
                    continue

                if melhor is None or d1 + d2 < melhor[0]:
                    melhor = (d1 + d2, linha, inicio, fim, d1, d2)


    # Resultado da recomendação
    recomendacao = None

    if melhor:
        _, linha, inicio, fim, d1, d2 = melhor

        recomendacao = {
            "codigo_linha": linha["codigo_linha"],
            "linha": linha["numero"],
            "sentido": linha["sentido"],
            "codigo_parada_embarque": inicio["codigo_parada"],
            "codigo_parada_desembarque": fim["codigo_parada"],
            "parada_embarque": inicio["nome"],
            "parada_desembarque": fim["nome"],
            "coordenadas_embarque": (inicio["latitude"], inicio["longitude"]),
            "coordenadas_desembarque": (fim["latitude"], fim["longitude"]),
            "distancia_embarque": round(d1, 2),
            "distancia_desembarque": round(d2, 2),
            "ordem_confirmada": False
        }
    return recomendacao
