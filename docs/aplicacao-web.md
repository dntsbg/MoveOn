# MoveOn no navegador

## Instalação e execução no Windows

Abra a pasta MoveOn no VS Code. No PowerShell da raiz, use o Python do ambiente virtual. Se o ambiente ainda precisar ser criado, execute `py -m venv .venv` com um Python instalado. No VS Code, selecione `.venv\Scripts\python.exe` como interpretador.

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m flask --app moveon_web run --host 127.0.0.1 --port 5000
```

Abra http://127.0.0.1:5000 no navegador. Encerre com Ctrl+C. A variável `SPTRANS_TOKEN` pode vir do ambiente do servidor ou do arquivo local `.env`. O aplicativo lê a configuração durante a inicialização. A previsão depende de uma credencial válida e de acesso à internet.

## Demonstração

1. Explore as paradas da base no mapa de cobertura.
2. Preencha latitude e longitude de cada ponto ou use **Usar coordenadas de exemplo**. O exemplo vem da execução registrada em `fc9476f`.
3. Clique em **Buscar linha candidata**. No exemplo com raio de 500 m, a base indica 8000, sentido 1, de ANGELICA B/C a NOTHMANN C/B.
4. Observe o mapa e as distâncias. O trecho tracejado liga os pontos escolhidos. O algoritmo não confirma a ordem do itinerário.
5. Leia a previsão da SPTrans para o embarque. **Atualizar** consulta novamente o serviço. Horários vazios, indisponibilidade e credencial recusada têm mensagens próprias.

## Arquitetura e autoria

| Arquivo novo | Papel e origem |
|---|---|
| moveon_web/recomendacao.py | Validação do integrante 1 (célula 4) e Haversine/seleção do integrante 3 (célula 10). Recebe os dados de cada busca como parâmetros. |
| moveon_web/__init__.py | Cria o Flask, lê a base produzida pelo integrante 2, oferece as rotas e prepara o mapa. |
| moveon_web/sptrans.py | Adapta a autenticação do integrante 1 e a consulta de previsão do integrante 4 para uma sessão por processo com lock, timeout e uma reautenticação por GET. |
| moveon_web/mapas.py | Função Folium do integrante 4, extraída da célula 13. O adaptador ajusta o enquadramento no navegador. |
| moveon_web/templates e moveon_web/static | Formulário, cobertura, resultado, CSS responsivo e interações. |
| tests/test_moveon.py | Testes de integração Flask, validação, equivalência e falhas da API usando respostas controladas apenas nos testes. |

`GET /` serve a página, `GET /mapa/cobertura` serve o mapa inicial. `POST /api/recomendacoes` recebe JSON com `origem` e `destino` (objetos com `latitude` e `longitude` numéricas) e `raio_metros` opcional de 1 a 1000. Devolve a candidata e o mapa em memória, ou ambos nulos. `GET /api/previsoes?linha=2506&parada=7014417` aceita códigos associados na base e consulta a API oficial. A interface solicita a previsão depois de apresentar o resultado local.

## Cobertura e evolução do backend

A base de referência tem oito registros de linha/sentido, 36 paradas distintas e dois registros sem paradas. As distâncias são geográficas. O mapa interativo depende de recursos Leaflet e tiles externos. O estado da previsão descreve somente o que o serviço forneceu na consulta.

**Relatório para avaliação de evolução futura**

| Item | Avaliação |
|---|---|
| Problema identificado | A seleção de um par de paradas não comprova que o ônibus realiza a viagem naquela ordem. |
| Localização | MoveOn.ipynb, célula 10, condição `i1 >= i2` e campo `ordem_confirmada`. |
| Causa provável | Os índices representam posições na lista da base. O cadastro não contém a sequência por viagem. |
| Impacto | Pares podem ser aceitos ou descartados por sua posição no arquivo. |
| Solução proposta para uma evolução | Vincular os identificadores oficiais de linha, sentido e variante a viagens GTFS e validar as duas paradas por sequência na mesma viagem. |
| Alternativa adotada | Preservar o filtro acadêmico e apresentar a saída como candidata, com aviso textual e ligação ilustrativa. |
| Riscos da evolução | Um vínculo incorreto entre variantes altera a candidata e pode confirmar um sentido errado. A disponibilidade e a versão dos dados devem ser verificadas. |
| Validação necessária | Casos de ordem direta e inversa, variantes com o mesmo número e viagens com paradas repetidas, comparados ao checkpoint. |
| Aprovação | Uma alteração nos originais para esse fim depende de autorização explícita do responsável. A versão web funciona com a alternativa descrita. |

A aplicação lê o JSON em modo de leitura. A coleta que grava a base (célula 8), o exemplo automático e a exibição do IPython ficam no notebook. O tratamento de 401 e a distinção entre erro e ausência de previsão ficam no cliente novo.

## Executar os testes locais

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
git diff --exit-code fc9476f -- MoveOn.ipynb Matheus_mapa.ipynb base_sptrans.json
```

O primeiro comando usa a biblioteca padrão e não envia requisições à SPTrans. A conferência Git cobre os três arquivos versionados. O arquivo local de credenciais não pertence ao checkpoint.