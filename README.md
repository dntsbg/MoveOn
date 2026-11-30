# 🚌 MoveOn — Mobilidade Inteligente

## Sobre o projeto

O **MoveOn** é um projeto acadêmico desenvolvido para auxiliar usuários na identificação de linhas de transporte público próximas aos pontos de origem e destino.

Utilizando **Python e a API Olho Vivo da SPTrans**, o sistema consulta informações de linhas e paradas de ônibus, calcula distâncias e apresenta recomendações em um mapa interativo.

O projeto também conta com uma interface web para facilitar a utilização.

## 🌐 Acesse o MoveOn

**Link da aplicação:** Em breve.

*A hospedagem pública está em preparação.*

## ⚙️ Funcionalidades

- Consulta de linhas e paradas pela API Olho Vivo.
- Validação de coordenadas geográficas.
- Cálculo de distâncias com a fórmula de Haversine.
- Identificação de linhas candidatas para deslocamento.
- Visualização de paradas em mapa interativo.
- Consulta de previsões reais de chegada.
- Interface web responsiva.

## 👨‍💻 Equipe e responsabilidades

| Integrante | Responsabilidades |
|---|---|
| **Integrante 1 — Bryan** | Autenticação na API, validação de coordenadas e funções de consulta. |
| **Integrante 2 - Werik** | Consulta de linhas e paradas e processamento dos dados da SPTrans. |
| **Integrante 3 - Maju** | Algoritmo de recomendação, cálculo de distâncias e identificação de linhas candidatas. |
| **Integrante 4 — Matheus** | Mapa interativo com Folium, exibição dos resultados e previsões de chegada. |

### Integração geral — Bryan

Responsável pela integração dos quatro módulos Python, compatibilização dos códigos, correção de incompatibilidades, testes de funcionamento e coordenação da integração com a interface web.

## 🛠️ Tecnologias utilizadas

**Backend:** Python, Requests, API Olho Vivo e Flask.

**Frontend:** HTML, CSS e JavaScript.

**Mapas:** Folium e OpenStreetMap.

**Desenvolvimento:** VS Code, Jupyter Notebook, Git e GitHub.

A interface web foi desenvolvida com auxílio de inteligência artificial, utilizando as funcionalidades Python criadas pela equipe.

## 📌 Observações

O MoveOn é um protótipo acadêmico com cobertura limitada às linhas e paradas cadastradas.

As recomendações identificam linhas candidatas por proximidade, mas ainda não confirmam integralmente o itinerário real.

As previsões de chegada são consultadas diretamente na API Olho Vivo e dependem da disponibilidade dos dados da SPTrans.

---

**Projeto acadêmico desenvolvido em equipe — 2026.**