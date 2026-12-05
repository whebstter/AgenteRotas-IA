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
