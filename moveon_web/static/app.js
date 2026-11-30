const byId = id => document.getElementById(id);
const form = byId("planner");
const map = byId("map");
const result = byId("result");
const statusText = byId("status");
let selection = null;
let searchVersion = 0;
let forecastVersion = 0;

function clearResult() {
  ++searchVersion;
  ++forecastVersion;
  selection = null;
  result.hidden = true;
  form.querySelector(".primary").disabled = false;
  statusText.textContent = "";
  map.removeAttribute("srcdoc");
  byId("mapTitle").textContent = "Cobertura da base";
  byId("mapLegend").textContent = "Paradas cadastradas na base do projeto";
  document.querySelector(".count").hidden = false;
}
form.addEventListener("input", clearResult);
byId("example").onclick = () => {
  clearResult();
  // Coordenadas da demonstração registrada no checkpoint fc9476f.
  for (const [name,value] of Object.entries({origem_latitude:-23.534564,origem_longitude:-46.654302,destino_latitude:-23.536318,destino_longitude:-46.651201}))
    form.elements[name].value = value;
  statusText.textContent = "Exemplo preenchido. Você pode buscar a linha.";
};
async function forecast() {
  if (!selection) return;
  const version = ++forecastVersion;
  byId("arrival").textContent = "Consultando a SPTrans…";
  byId("refresh").disabled = true;
  const query = new URLSearchParams({linha:selection.codigo_linha, parada:selection.codigo_parada_embarque});
  try {
    const response = await fetch("/api/previsoes?" + query, {cache:"no-store"});
    const data = await response.json();
    if (version !== forecastVersion) return;
    if (!response.ok) throw new Error(data.erro);
    const times = data.horarios.length ? data.horarios.join(" · ") : "Sem previsão disponível agora.";
    byId("arrival").textContent = times + (data.referencia ? "  |  Referência SPTrans: " + data.referencia : "");
  } catch (err) {
    if (version === forecastVersion) byId("arrival").textContent = err.message || "Não foi possível atualizar a previsão.";
  } finally {
    if (version === forecastVersion) byId("refresh").disabled = false;
  }
}
byId("refresh").onclick = forecast;
form.onsubmit = async event => {
  event.preventDefault();
  clearResult();
  const version = searchVersion;
  const point = key => ({latitude:form.elements[key+"_latitude"].valueAsNumber,longitude:form.elements[key+"_longitude"].valueAsNumber});
  form.querySelector(".primary").disabled = true;
  statusText.textContent = "Buscando na base…";
  try {
    const response = await fetch("/api/recomendacoes",{method:"POST",headers:{"Content-Type":"application/json"},
      body:JSON.stringify({origem:point("origem"),destino:point("destino"),raio_metros:Number(form.elements.raio.value)})});
    const data = await response.json();
    if (version !== searchVersion) return;
    if (!response.ok) throw new Error(data.erro);
    selection = data.recomendacao;
    if (!selection) {
      statusText.textContent = "Nenhuma linha candidata encontrada na base para esses pontos e raio.";
      return;
    }
    byId("line").textContent = selection.linha + " · Sentido " + selection.sentido;
    byId("board").textContent = selection.parada_embarque;
    byId("leave").textContent = selection.parada_desembarque;
    byId("walkA").textContent = Math.round(selection.distancia_embarque*1000) + " m da origem";
    byId("walkB").textContent = Math.round(selection.distancia_desembarque*1000) + " m do destino";
    map.srcdoc = data.mapa_html;
    byId("mapTitle").textContent = "Embarque e desembarque";
    document.querySelector(".count").hidden = true;
    byId("mapLegend").textContent = "Ligação tracejada ilustrativa entre as paradas";
    result.hidden = false;
    statusText.textContent = "Linha candidata encontrada.";
    forecast();
    result.scrollIntoView({block:"nearest"});
  } catch (err) {
    if (version === searchVersion) statusText.textContent = err.message || "Falha ao buscar a linha.";
  } finally {
    if (version === searchVersion) form.querySelector(".primary").disabled = false;
  }
};