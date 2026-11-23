import time
import heapq
from collections import deque
from typing import Tuple, Dict, Any

class SearchAlgorithms:
    
    @staticmethod
    def bfs(env: Any, start: Tuple[int, int], goal: Tuple[int, int]) -> Dict[str, Any]:
        """Busca em Largura (Cega Espacial)."""
        start_time = time.perf_counter()
        
        # TODO (Membro 2): Implementar fila (deque) ignorando custos de trânsito
        mock_path = [start, (start[0], goal[1]), goal]
        
        return {
            'path': mock_path,
            'nodes_expanded': 15,
            'execution_time': time.perf_counter() - start_time
        }

    @staticmethod
    def dijkstra(env: Any, start: Tuple[int, int], goal: Tuple[int, int]) -> Dict[str, Any]:
        """Busca de Custo Uniforme (Considera o peso do trânsito)."""
        start_time = time.perf_counter()
        
        # TODO (Membro 2): Implementar fila de prioridade (heapq) usando g_score
        mock_path = [start, (goal[0], start[1]), goal]
        
        return {
            'path': mock_path,
            'nodes_expanded': 10,
            'execution_time': time.perf_counter() - start_time
        }

    @staticmethod
    def a_star(env: Any, start: Tuple[int, int], goal: Tuple[int, int]) -> Dict[str, Any]:
        """Busca Informada (Custo do trânsito + Heurística de Manhattan)."""
        start_time = time.perf_counter()
        
        # TODO (Membro 2): Implementar heapq com f_score = g_score + manhattan(atual, goal)
        # Caminho falso em linha reta/L só para testar a integração
        mock_path = [start, (1, 1), (2, 2), goal]
        
        return {
            'path': mock_path,
            'nodes_expanded': 4,
            'execution_time': time.perf_counter() - start_time
        }