from typing import Callable, List, Tuple, Dict, Any

class DeliveryAgent:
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

    def _navigate_to(self, target: Tuple[int, int]) -> None:
        """
        Gerencia o loop de turnos (ticks) e o replanejamento ingênuo até um alvo.
        """
        # TODO (Membro 3): Implementar o loop while self.current_pos != target:
        # 1. Calcular rota inicial com self.search_func
        # 2. A cada passo, chamar self.env.update_traffic()
        # 3. Verificar se o custo do próximo passo subiu; se sim, recalcular e somar self.replan_count
        
        # Simulação falsa (teletransporte) para o esqueleto rodar sem travar
        result = self.search_func(self.env, self.current_pos, target)
        self.total_nodes_expanded += result['nodes_expanded']
        self.total_time += result['execution_time']
        
        for step in result['path'][1:]:
            self.env.update_traffic()
            self.current_pos = step
            self.full_path_taken.append(step)
            self.total_cost += 1

    def run_delivery(self) -> Dict[str, Any]:
        """Executa a missão completa: Início -> Coleta -> Entrega."""
        print("Iniciando trajeto até a Coleta (Pickup)...")
        self._navigate_to(self.env.pickup)
        
        print("Pacote coletado! Indo para a Entrega (Dropoff)...")
        self._navigate_to(self.env.dropoff)
        
        return {
            'path': self.full_path_taken,
            'replans': self.replan_count,
            'cost': self.total_cost,
            'nodes_expanded': self.total_nodes_expanded,
            'time': self.total_time
        }