# Fonte: MoveOn.ipynb, célula 13, checkpoint fc9476f.

import folium

# Cria o mapa com origem, destino, ligação entre as paradas e seus marcadores
def desenhar_mapa(origem, destino, trecho):
    mapa = folium.Map(location=origem, zoom_start=14)

    folium.Marker(
        origem, popup="Origem",
        icon=folium.Icon(color="green")
    ).add_to(mapa)

    folium.Marker(
        destino, popup="Destino",
        icon=folium.Icon(color="red")
    ).add_to(mapa)

    # Ligação ilustrativa, não o trajeto real do ônibus
    folium.PolyLine(
        [(p["latitude"], p["longitude"]) for p in trecho],
        color="blue",
        dash_array="6,8"
    ).add_to(mapa)

    for p in trecho:
        folium.CircleMarker(
            (p["latitude"], p["longitude"]),
            radius=4, popup=p["nome"]
        ).add_to(mapa)

    folium.Marker(
        (trecho[0]["latitude"], trecho[0]["longitude"]),
        popup=f"Embarque: {trecho[0]['nome']}",
        icon=folium.Icon(color="blue")
    ).add_to(mapa)

    folium.Marker(
        (trecho[-1]["latitude"], trecho[-1]["longitude"]),
        popup=f"Desembarque: {trecho[-1]['nome']}",
        icon=folium.Icon(color="purple")
    ).add_to(mapa)

    return mapa
