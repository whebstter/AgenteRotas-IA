import time
import heapq
from collections import deque
from typing import Tuple, Dict, Any, List


class SearchAlgorithms:

    @staticmethod
    def _reconstruir_caminho(
        veio_de: Dict[Tuple[int, int], Tuple[int, int]],
        start: Tuple[int, int],
        goal: Tuple[int, int],
    ) -> List[Tuple[int, int]]:
        """
        Reconstrói o caminho do início até o objetivo usando o dicionário 'veio_de'.
        Como guardamos "de onde viemos" para chegar em cada célula, fazemos o trajeto
        de trás para frente (do goal até o start) e depois invertemos a lista.
        """
        caminho: List[Tuple[int, int]] = []
        atual = goal

        # Vai voltando passo a passo até chegar no ponto inicial
        while atual != start:
            caminho.append(atual)
            atual = veio_de[atual]

        # Adiciona o ponto inicial e inverte para ficar na ordem: start -> ... -> goal
        caminho.append(start)
        caminho.reverse()

        return caminho

    @staticmethod
    def _heuristica_manhattan(
        ponto_a: Tuple[int, int],
        ponto_b: Tuple[int, int],
    ) -> int:
        """
        Calcula a Distância de Manhattan entre dois pontos (x, y).
        É a soma da diferença horizontal com a diferença vertical: |x1 - x2| + |y1 - y2|.
        Como o agente só anda em 4 direções (sem diagonais) e o custo mínimo de uma rua é 1,
        essa heurística nunca superestima o custo real (ou seja, é admissível).
        """
        x1, y1 = ponto_a
        x2, y2 = ponto_b
        return abs(x1 - x2) + abs(y1 - y2)

    @staticmethod
    def bfs(env: Any, start: Tuple[int, int], goal: Tuple[int, int]) -> Dict[str, Any]:
        """
        Busca em Largura (Breadth-First Search - Cega Espacial).
        Explora o mapa em "camadas" (distância em número de passos), ignorando
        completamente o peso do trânsito. Garante o menor número de passos,
        mas não necessariamente o menor custo de trânsito.
        """
        start_time = time.perf_counter()

        # Fila FIFO (First-In, First-Out): quem entra primeiro sai primeiro
        fila = deque()
        fila.append(start)

        # Conjunto para lembrar quais células já foram colocadas na fila (evita loops)
        visitados = set()
        visitados.add(start)

        # Dicionário para guardar o "pai" de cada célula e reconstruir o caminho no final
        veio_de: Dict[Tuple[int, int], Tuple[int, int]] = {}

        nos_expandidos = 0
        encontrou = False

        # Enquanto ainda houver posições na fila para explorar
        while len(fila) > 0:
            # Remove e pega a célula mais antiga da fila
            atual = fila.popleft()
            nos_expandidos = nos_expandidos + 1

            # Se chegamos no destino, podemos parar a busca
            if atual == goal:
                encontrou = True
                break

            # Olha todos os vizinhos válidos (cima, baixo, esquerda, direita)
            # Note que usamos '_custo' porque o BFS ignora o peso do trânsito
            for vizinho, _custo in env.get_neighbors(atual):
                if vizinho not in visitados:
                    visitados.add(vizinho)
                    veio_de[vizinho] = atual
                    fila.append(vizinho)

        # Se encontrou o destino, monta a lista do caminho; senão retorna lista vazia
        if encontrou:
            caminho = SearchAlgorithms._reconstruir_caminho(veio_de, start, goal)
        else:
            caminho = []

        return {
            'path': caminho,
            'nodes_expanded': nos_expandidos,
            'execution_time': time.perf_counter() - start_time
        }

    @staticmethod
    def dijkstra(env: Any, start: Tuple[int, int], goal: Tuple[int, int]) -> Dict[str, Any]:
        """
        Algoritmo de Dijkstra (Busca de Custo Uniforme).
        Usa uma fila de prioridade (heap) para sempre expandir primeiro a célula
        com menor custo acumulado de trânsito (g_score). Garante o caminho mais barato.
        """
        start_time = time.perf_counter()

        # Fila de prioridade (min-heap): guarda tuplas no formato (custo_acumulado, posicao).
        # O heapq sempre tira primeiro a tupla com o menor primeiro elemento (menor custo).
        fila_prioridade: List[Tuple[int, Tuple[int, int]]] = []
        heapq.heappush(fila_prioridade, (0, start))

        # Guarda o menor custo acumulado (g_score) encontrado até agora para cada célula
        menor_custo: Dict[Tuple[int, int], int] = {}
        menor_custo[start] = 0

        # Conjunto de células que já foram expandidas com seu custo mínimo definitivo
        visitados = set()

        # Guarda o "pai" de cada célula no melhor caminho conhecido
        veio_de: Dict[Tuple[int, int], Tuple[int, int]] = {}

        nos_expandidos = 0
        encontrou = False

        while len(fila_prioridade) > 0:
            # Retira da fila a célula com menor custo acumulado até o momento
            custo_atual, atual = heapq.heappop(fila_prioridade)

            # Uma mesma célula pode entrar mais de uma vez na fila com custos diferentes.
            # Se ela já foi expandida antes com um custo menor, ignoramos esta entrada antiga.
            if atual in visitados:
                continue

            visitados.add(atual)
            nos_expandidos = nos_expandidos + 1

            # Se chegamos no destino, este é garantidamente o caminho de menor custo
            if atual == goal:
                encontrou = True
                break

            # Avalia cada vizinho e soma o custo do trânsito daquela rua
            for vizinho, custo_vizinho in env.get_neighbors(atual):
                if vizinho in visitados:
                    continue

                novo_custo = custo_atual + custo_vizinho

                # Se nunca visitamos esse vizinho OU achamos um caminho mais barato até ele
                if vizinho not in menor_custo or novo_custo < menor_custo[vizinho]:
                    menor_custo[vizinho] = novo_custo
                    veio_de[vizinho] = atual
                    heapq.heappush(fila_prioridade, (novo_custo, vizinho))

        if encontrou:
            caminho = SearchAlgorithms._reconstruir_caminho(veio_de, start, goal)
        else:
            caminho = []

        return {
            'path': caminho,
            'nodes_expanded': nos_expandidos,
            'execution_time': time.perf_counter() - start_time
        }

    @staticmethod
    def a_star(env: Any, start: Tuple[int, int], goal: Tuple[int, int]) -> Dict[str, Any]:
        """
        Algoritmo A* (A-Estrela - Busca Informada).
        Funciona de forma parecida com o Dijkstra, mas além do custo real já percorrido
        (g_score), soma uma estimativa de quanto falta até o destino (h_score = Manhattan):
            f_score = g_score + h_score
        Assim ele "mira" na direção do objetivo e expande menos nós que o Dijkstra,
        mantendo o caminho ótimo de menor custo.
        """
        start_time = time.perf_counter()

        # Fila de prioridade (min-heap): guarda tuplas no formato (f_score, posicao)
        fila_prioridade: List[Tuple[int, Tuple[int, int]]] = []
        heuristica_inicial = SearchAlgorithms._heuristica_manhattan(start, goal)
        heapq.heappush(fila_prioridade, (heuristica_inicial, start))

        # g_score: guarda o menor custo REAL acumulado do início até cada célula
        menor_custo: Dict[Tuple[int, int], int] = {}
        menor_custo[start] = 0

        # Conjunto de células já expandidas definitivamente
        visitados = set()

        # Guarda o "pai" de cada célula para reconstruir a rota
        veio_de: Dict[Tuple[int, int], Tuple[int, int]] = {}

        nos_expandidos = 0
        encontrou = False

        while len(fila_prioridade) > 0:
            # Pega a célula com menor f_score (custo real + estimativa até o fim)
            _f_atual, atual = heapq.heappop(fila_prioridade)

            # Ignora se essa célula já foi expandida antes
            if atual in visitados:
                continue

            visitados.add(atual)
            nos_expandidos = nos_expandidos + 1

            # Se chegamos no destino, encerramos a busca
            if atual == goal:
                encontrou = True
                break

            custo_atual = menor_custo[atual]

            # Avalia os vizinhos transitáveis
            for vizinho, custo_vizinho in env.get_neighbors(atual):
                if vizinho in visitados:
                    continue

                # g_score candidato para chegar até o vizinho passando por 'atual'
                novo_custo = custo_atual + custo_vizinho

                # Se é a primeira vez que vemos esse vizinho ou se o novo caminho é mais barato
                if vizinho not in menor_custo or novo_custo < menor_custo[vizinho]:
                    menor_custo[vizinho] = novo_custo
                    veio_de[vizinho] = atual

                    # Calcula f_score = g_score + h_score (Manhattan)
                    h_score = SearchAlgorithms._heuristica_manhattan(vizinho, goal)
                    f_score = novo_custo + h_score
                    heapq.heappush(fila_prioridade, (f_score, vizinho))

        if encontrou:
            caminho = SearchAlgorithms._reconstruir_caminho(veio_de, start, goal)
        else:
            caminho = []

        return {
            'path': caminho,
            'nodes_expanded': nos_expandidos,
            'execution_time': time.perf_counter() - start_time
        }


if __name__ == "__main__":
    # Testes simples para validar os 3 algoritmos em um mapa real com trânsito
    import random
    from environment import Environment

    def calcular_custo_caminho(env: Environment, caminho: List[Tuple[int, int]]) -> int:
        custo_total = 0
        # Soma o custo de cada célula visitada (ignorando o ponto de partida)
        for x, y in caminho[1:]:
            custo_total = custo_total + env.grid[y][x]
        return custo_total

    def validar_caminho(env: Environment, caminho: List[Tuple[int, int]], start: Tuple[int, int], goal: Tuple[int, int]) -> None:
        assert len(caminho) > 0, "Caminho veio vazio!"
        assert caminho[0] == start, "Caminho não começa em start!"
        assert caminho[-1] == goal, "Caminho não termina em goal!"

        for i in range(len(caminho) - 1):
            x1, y1 = caminho[i]
            x2, y2 = caminho[i + 1]
            # Cada passo deve ser de exatamente 1 célula na horizontal ou vertical
            assert abs(x1 - x2) + abs(y1 - y2) == 1, f"Salto inválido: {(x1, y1)} -> {(x2, y2)}"
            assert env.grid[y2][x2] != -1, f"Caminho atravessou obstáculo em {(x2, y2)}!"

    # Roda 100 mapas aleatórios com trânsito para garantir que tudo funciona sem erros
    for semente in range(100):
        random.seed(semente)
        env = Environment()
        # Aplica alguns turnos de trânsito para ter pesos variados (1..10)
        for _ in range(15):
            env.update_traffic()

        res_bfs = SearchAlgorithms.bfs(env, env.start, env.pickup)
        res_dij = SearchAlgorithms.dijkstra(env, env.start, env.pickup)
        res_ast = SearchAlgorithms.a_star(env, env.start, env.pickup)

        validar_caminho(env, res_bfs['path'], env.start, env.pickup)
        validar_caminho(env, res_dij['path'], env.start, env.pickup)
        validar_caminho(env, res_ast['path'], env.start, env.pickup)

        custo_bfs = calcular_custo_caminho(env, res_bfs['path'])
        custo_dij = calcular_custo_caminho(env, res_dij['path'])
        custo_ast = calcular_custo_caminho(env, res_ast['path'])

        # Dijkstra e A* devem SEMPRE encontrar exatamente o mesmo menor custo
        assert custo_dij == custo_ast, f"Semente {semente}: Dijkstra ({custo_dij}) != A* ({custo_ast})"
        # O custo ótimo não pode ser maior que o do BFS
        assert custo_dij <= custo_bfs, f"Semente {semente}: Dijkstra ({custo_dij}) > BFS ({custo_bfs})"
        # O número de passos do BFS não pode ser maior que o do Dijkstra ou A*
        assert len(res_bfs['path']) <= len(res_dij['path']), "BFS não achou o menor número de passos!"

    print("100 mapas com trânsito testados com sucesso! ✔")

    # Mostra um exemplo visual no terminal
    random.seed(42)
    env = Environment()
    for _ in range(15):
        env.update_traffic()

    print(f"\nExemplo (Start={env.start} -> Pickup={env.pickup}):")
    for nome, func in [
        ("BFS", SearchAlgorithms.bfs),
        ("Dijkstra", SearchAlgorithms.dijkstra),
        ("A*", SearchAlgorithms.a_star),
    ]:
        res = func(env, env.start, env.pickup)
        custo = calcular_custo_caminho(env, res['path'])
        passos = len(res['path']) - 1
        print(
            f"{nome:<10} | Custo real: {custo:<4} | Passos: {passos:<3} "
            f"| Nós expandidos: {res['nodes_expanded']:<4} | Tempo: {res['execution_time']*1000:.3f} ms"
        )
