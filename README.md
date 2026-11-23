# 🚚 Agente Autônomo de Roteamento Dinâmico (Introdução à IA)

Projeto prático desenvolvido para a disciplina de **Introdução à Inteligência Artificial (IMD/UFRN)**. O objetivo é simular um sistema de entregas autônomo em uma matriz 2D mutável, comparando o desempenho e o comportamento de algoritmos de busca cega e informada diante de imprevistos de trânsito em tempo real.

---

## 🧠 Conceito e Funcionamento

1. **O Ambiente (`20x20`):** O entregador nasce em uma coordenada aleatória (`Start`), precisa ir até o ponto de coleta (`Pickup`) e depois finalizar a entrega no destino (`Dropoff`), desviando de obstáculos fixos (`#`).
2. **Trânsito Dinâmico:** A cada passo dado pelo agente (turno/tick), o ambiente atualiza aleatoriamente os custos de deslocamento de algumas ruas.
3. **Replanejamento Ingênuo (Naive Replanning):** Se o trânsito piorar à frente na rota previamente calculada, o agente descarta o trajeto antigo e recalcula uma nova rota a partir da sua posição atual.
4. **Algoritmos Comparados:**
   - **BFS (Busca em Largura):** Exploração espacial cega (ignora custos de trânsito).
   - **Dijkstra:** Busca por menor custo acumulado de tráfego.
   - **A* (A-Estrela):** Busca informada guiada pelo custo acumulado + Heurística de Manhattan.

---

## 📂 Estrutura do Projeto e Divisão da Equipe

O projeto foi estruturado em **Contratos Orientados a Objetos**. Cada integrante é responsável por um módulo isolado para evitar conflitos de código (*Merge Conflicts*):

| Arquivo | Branch | Responsabilidade |
| :--- | :--- | :--- |
| `environment.py` | `feature/ambiente` | Geração do grid 20x20, obstáculos, sorteio de pontos, mutação de trânsito e visualização ASCII. |
| `search_algorithms.py` | `feature/algoritmos` | Implementação matemática do BFS, Dijkstra e A* (com contagem de nós expandidos e tempo). |
| `agent.py` | `feature/agente` | Lógica de movimentação em duas fases (`Start -> Pickup -> Dropoff`) e replanejamento dinâmico. |
| `main.py` | `feature/visualizacao` | Orquestração da execução, gráficos de mapa de calor (`matplotlib`) e comparativo de métricas. |

*(Nota: A versão inicial na `main` contém dados simulados/mocks apenas para validar as importações e a abertura dos gráficos).*

---

## ⚙️ Como Configurar e Rodar o Projeto

### 1. Clonar o repositório
```bash
git clone [https://github.com/whebstter/AgenteRotas-IA.git](https://github.com/whebstter/AgenteRotas-IA.git)
cd AgenteRotas-IA
```

### 2. Criar e ativar o Ambiente Virtual (`venv`)
**No Linux (Ubuntu):**
```bash
python3 -m venv venv
source venv/bin/activate
```
*(Caso dê erro de `ensurepip` no Ubuntu, rode: `sudo apt install python3-venv python3-tk`)*

**No Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

### 3. Instalar as dependências
Com o `(venv)` ativo no terminal:
```bash
pip install -r requirements.txt
```

### 4. Executar o teste base
```bash
python3 main.py
```

---

## 🔀 Fluxo de Trabalho no Git (Importante!)

Para não sobrescrever o código dos colegas, siga este fluxo:

1. **Nunca faça commits direto na branch `main`.**
2. Mude para a sua branch designada antes de começar a programar:
   ```bash
   git checkout feature/nome-da-sua-branch
   ```
3. Edite **apenas o arquivo** sob sua responsabilidade, mantendo os nomes das classes, métodos e retornos já definidos no esqueleto.
4. Ao finalizar sua parte, envie para o GitHub:
   ```bash
   git add .
   git commit -m "feat: implementa logica do meu modulo"
   git push origin feature/nome-da-sua-branch
   ```
5. Abra um **Pull Request** no GitHub para integrarmos tudo na `main`.