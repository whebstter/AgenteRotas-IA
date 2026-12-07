from typing import Callable, Iterator, List, Tuple, Dict, Any


class DeliveryAgent:
    # Trava de segurança: número máximo de turnos (passos) por trecho.
    # Evita loop infinito caso o trânsito fique "empurrando" o agente para longe do alvo.
    MAX_TURNOS_POR_TRECHO: int = 2000
    TOLERANCIA_REPLANEJAMENTO: float = 0.2

    def __init__(self, env: Any, search_func: Callable):
        self.env = env
        self.search_func = search_func
        self.current_pos: Tuple[int, int] = env.start

        # Histórico e Métricas
        self.full_path_taken: List[Tuple[int, int]] = [self.current_pos]
        self.replan_count: int = 0
        self.total_cost: int = 0
        self.total_nodes_expanded: int = 0
        self.total_time: float = 0.0

    # ------------------------------------------------------------------
    # Auxiliares
    # ------------------------------------------------------------------
    def _custo_celula(self, pos: Tuple[int, int]) -> int:
        """Custo ATUAL de entrar em uma célula (o grid é indexado como grid[y][x])."""
        x, y = pos
        return self.env.grid[y][x]

    def _planejar(
        self, target: Tuple[int, int]
    ) -> Tuple[List[Tuple[int, int]], Dict[Tuple[int, int], int]]:
        """
        Chama o algoritmo de busca a partir da posição atual e acumula as métricas
        (nós expandidos e tempo). Retorna:
          - a rota (lista de células, começando na posição atual);
          - um "snapshot" com o custo de cada célula da rota no momento do cálculo,
            que é a referência usada para detectar piora no trânsito.
        """
        resultado = self.search_func(self.env, self.current_pos, target)
        self.total_nodes_expanded += resultado['nodes_expanded']
        self.total_time += resultado['execution_time']

        rota: List[Tuple[int, int]] = resultado['path']
        if not rota:
            raise RuntimeError(
                f"Nenhum caminho encontrado de {self.current_pos} até {target}."
            )

        custos_planejados = {celula: self._custo_celula(celula) for celula in rota[1:]}
        return rota, custos_planejados

    # ------------------------------------------------------------------
    # Navegação
    # ------------------------------------------------------------------
    def _navigate_to(self, target: Tuple[int, int]) -> Iterator[Dict[str, Any]]:
        """
        Gerencia o loop de turnos (ticks) e o replanejamento dinâmico até um alvo.

        A cada turno:
          1. O ambiente atualiza o trânsito (env.update_traffic()).
          2. O agente verifica se o custo do restante da rota aumentou além da
             tolerância. Se piorou, recalcula a rota e só contabiliza o
             replanejamento caso o trajeto tenha efetivamente mudado.
          3. O agente avança uma célula e paga o custo atual dela.
        """
        if self.current_pos == target:
            return

        # Rota inicial do trecho (não conta como replanejamento)
        rota, custos_planejados = self._planejar(target)
        indice = 0  # posição atual dentro de 'rota'
        turnos = 0

        while self.current_pos != target:
            turnos += 1
            if turnos > self.MAX_TURNOS_POR_TRECHO:
                raise RuntimeError(
                    f"Limite de {self.MAX_TURNOS_POR_TRECHO} turnos excedido rumo a {target}."
                )

            # 1) O mundo muda: novo turno de trânsito
            self.env.update_traffic()

            # 2) Antes de avançar, confere se o restante da rota piorou
            restante = rota[indice + 1:]
            custo_planejado = sum(custos_planejados[c] for c in restante)
            custo_atual = sum(self._custo_celula(c) for c in restante)
            piorou = custo_atual > custo_planejado * (1 + self.TOLERANCIA_REPLANEJAMENTO)

            replanejou = False
            if piorou:
                rota_anterior = rota[indice:]
                rota, custos_planejados = self._planejar(target)
                indice = 0
                if rota != rota_anterior:
                    self.replan_count += 1
                    replanejou = True

            proxima = rota[indice + 1]
            custo_agora = self._custo_celula(proxima)

            # 3) Avança uma célula e paga o custo ATUAL dela
            self.current_pos = proxima
            indice += 1
            self.full_path_taken.append(proxima)
            self.total_cost += custo_agora

            yield {
                'pos': self.current_pos,
                'alvo': target,
                'rota': rota[indice:],
                'replanejou': replanejou,
                'custo_passo': custo_agora,
            }

    def passos(self) -> Iterator[Dict[str, Any]]:
        """
        Executa a missão um tick por vez (Início -> Coleta -> Entrega).
        Cada next() avança um tick e devolve o evento daquele passo. Usado pela TUI.
        """
        yield from self._navigate_to(self.env.pickup)
        yield from self._navigate_to(self.env.dropoff)

    def metricas(self) -> Dict[str, Any]:
        """Métricas acumuladas até o momento (pode ser chamado no meio da missão)."""
        return {
            'path': self.full_path_taken,
            'replans': self.replan_count,
            'cost': self.total_cost,
            'nodes_expanded': self.total_nodes_expanded,
            'time': self.total_time
        }

    def run_delivery(self) -> Dict[str, Any]:
        """Executa a missão completa: Início -> Coleta -> Entrega."""
        print("Iniciando trajeto até a Coleta (Pickup)...")
        for _ in self._navigate_to(self.env.pickup):
            pass

        print("Pacote coletado! Indo para a Entrega (Dropoff)...")
        for _ in self._navigate_to(self.env.dropoff):
            pass

        return self.metricas()