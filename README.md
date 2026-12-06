# AgenteRotas-IA

**Disciplina:** IMD3001 - Introdução à Inteligência Artificial  
**Semestre:** 2026.2  
**Professor:** Prof. Dr. André Fonseca  
**Turma:** T02  

---

## Integrantes do Grupo
- **Arthur Whebster de Brito Silva** — Matrícula: `20250041205`
- **Alison Sidnei Ferreira de Andrade** — Matrícula: `20260040604`
- **Zeus Justino de Lima** — Matrícula: `20210058262`
- **Renan Avelino de Lima Farias** — Matrícula: `20240005690`

---

## Descrição do Projeto
O **AgenteRotas-IA** é um simulador de roteamento urbano para entregas autônomas em ambientes dinâmicos, fundamentado nos conceitos de agentes inteligentes e busca em espaços de estados de Russell & Norvig (*Artificial Intelligence: A Modern Approach*). O agente parte de uma base inicial (**Start**), navega até um ponto de coleta (**Pickup**) e conclui a entrega no destino final (**Dropoff**) dentro de uma malha urbana composta por quarteirões bloqueados, ruas livres, travessas e avenidas sujeitas a congestionamentos temporários.

Implementado em **Python 3** com arquitetura modular desacoplada, o sistema permite comparar de forma determinística (via `random.Random(seed)`) o desempenho de três algoritmos clássicos de busca — **BFS** (Busca em Largura), **Dijkstra** (Custo Uniforme) e **A\*** (com heurística de Manhattan admissível) — associados a um mecanismo de replanejamento dinâmico com tolerância de custo (`20%`). O projeto conta com duas interfaces de análise: um **benchmark comparativo automatizado** com gráficos em **Matplotlib** (`main.py`) e uma **interface interativa no terminal (TUI)** construída com **Textual** (`tui.py`) para acompanhamento passo a passo (`Tick` a `Tick`) da tomada de decisão do agente.

---

## Guia de Instalação e Execução

### 1. Instalação das Dependências
Certifique-se de ter o **Python 3.10+** instalado. Clone o repositório, ative o ambiente virtual e instale as dependências listadas no `requirements.txt`:

```bash
# Clone o repositório
git clone [https://github.com/whebstter/AgenteRotas-IA.git](https://github.com/whebstter/AgenteRotas-IA.git)

# Entre na pasta do projeto
cd AgenteRotas-IA

# Crie e ative o ambiente virtual (Linux/macOS)
python3 -m venv venv
source venv/bin/activate

# Instale as dependências
pip install -r requirements.txt
```

### 2. Como Executar

**Opção A — Interface Interativa no Terminal (TUI Passo a Passo):**
Permite configurar `Seed`, dimensões do mapa (ex: `40x40`), selecionar o algoritmo (`BFS`, `Dijkstra` ou `A*`) e acompanhar o agente tick a tick ou em modo automático:

```bash
python tui.py
```

**Opção B — Benchmark Comparativo e Gráficos (Matplotlib):**
Executa os três algoritmos sob exatamente a mesma semente e sequência de trânsito, exibindo a tabela de métricas no console e gerando o comparativo visual:

```bash
python main.py
```

---

## Estrutura dos Arquivos
- `environment.py`: Modela a malha urbana (quarteirões, avenidas, travessas e vias interditadas), validação de alcançabilidade via BFS interno (`_is_reachable`), gerador aleatório isolado (`random.Random(seed)`) e simulação de engarrafamentos lineares temporários (`update_traffic`).
- `search_algorithms.py`: Implementa os algoritmos de busca **BFS**, **Dijkstra** e **A\*** (heurística de Manhattan) com reconstrução de caminhos e métricas de nós expandidos e tempo de execução.
- `agent.py`: Implementa o `DeliveryAgent` como um gerador reativo (`passos()` e `run_delivery()`), gerenciando a missão `Start → Pickup → Dropoff` e o replanejamento dinâmico quando o custo restante encarece acima da tolerância de `20%`.
- `main.py`: Orquestra o benchmark determinístico entre os três algoritmos, imprime a tabela comparativa no terminal e exporta a figura `comparativo_rotas.png`.
- `tui.py`, `mapa_widget.py` e `tui.tcss`: Implementam a interface gráfica interativa no terminal (Textual) com visualização em tempo real do agente, rota planejada, logs de replanejamento e métricas.
- `requirements.txt`: Lista as dependências externas (`numpy`, `matplotlib`, `textual`, `textual-dev`).

---

## Resultados e Demonstração

### Benchmark Estatístico (50 Seeds | Mapa `40x40`)
Para garantir rigor experimental, os três algoritmos foram avaliados em **50 sementes distintas** sob exatamente as mesmas condições de topologia e evolução de trânsito:

| Algoritmo | Custo Médio | Passos Médios | Nós Expandidos | Replanejamentos | Tempo Médio (ms) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **BFS** | 163.22 | 56.14 | 1113.16 | 1.68 | 0.817 |
| **Dijkstra** | 142.34 | 71.50 | 2726.26 | 5.34 | 2.784 |
| **A\*** | **138.88** | 70.30 | **1370.22** | 5.12 | **1.640** |

- **Economia de custo (A\* vs. BFS):** redução média de **14,9%** no custo total acumulado ao desviar de engarrafamentos.
- **Eficiência computacional (A\* vs. Dijkstra):** redução média de **49,7%** nos nós expandidos (e ~41% no tempo de busca), mantendo a otimalidade guiada pela heurística de Manhattan.

### Comparativo Visual (`Seed 42` | Mapa `40x40` — Matplotlib)
Na `Seed 42`, o **BFS** prioriza o menor número de passos (53) e atravessa vias congestionadas com custo **211**, enquanto **Dijkstra** e **A\*** contornam o tráfego intenso atingindo custo **112** — com o **A\*** expandindo **971 nós contra 2.817 do Dijkstra** (-65,5%):

![Comparativo de Rotas 40x40](comparativo_rotas.png)

### Interface Interativa no Terminal (`tui.py`)
Acompanhamento em tempo real da navegação, formação de engarrafamentos e eventos de replanejamento:

![Interface Interativa TUI](tui_demo.png)
---

## Referências
- RUSSELL, Stuart; NORVIG, Peter. *Artificial Intelligence: A Modern Approach*. 4th ed. Pearson, 2020. Disponível em: https://aima.cs.berkeley.edu/
- UNIVERSITY OF CALIFORNIA, Berkeley. *CS188: Introduction to Artificial Intelligence*. Disponível em: https://inst.eecs.berkeley.edu/~cs188/
- FONSECA, André. *Material de Apoio — IMD3001: Introdução à Inteligência Artificial*. IMD/UFRN, 2026.
