import random
from typing import List, Tuple, Optional

class Environment:
    def __init__(self, width: int = 20, height: int = 20):
        self.width = width
        self.height = height
        
        # Matriz 20x20 preenchida com custo base 1 (rua livre)
        # TODO (Membro 1): Implementar geração real de obstáculos (-1) e trânsito inicial
        self.grid: List[List[int]] = [[1 for _ in range(width)] for _ in range(height)]
        
        # Coordenadas falsas iniciais para o esqueleto funcionar
        # TODO (Membro 1): Sortear coordenadas únicas e válidas
        self.start: Tuple[int, int] = (0, 0)
        self.pickup: Tuple[int, int] = (5, 5)
        self.dropoff: Tuple[int, int] = (19, 19)

    def update_traffic(self) -> None:
        """
        Altera aleatoriamente o custo de trânsito de algumas ruas transitáveis.
        Chamado a cada turno da simulação.
        """
        # TODO (Membro 1): Sortear células livres e alterar custo (ex: 2 a 10)
        pass

    def get_neighbors(self, node: Tuple[int, int]) -> List[Tuple[Tuple[int, int], int]]:
        """
        Retorna os vizinhos válidos (cima, baixo, esquerda, direita) e seus custos atuais.
        Formato de retorno: [((x, y), custo), ...]
        """
        # TODO (Membro 1): Validar bordas da matriz e ignorar obstáculos (-1)
        x, y = node
        neighbors = []
        
        # Mock básico (apenas direita e baixo para não quebrar o teste inicial)
        if x + 1 < self.width:
            neighbors.append(((x + 1, y), self.grid[y][x + 1]))
        if y + 1 < self.height:
            neighbors.append(((x, y + 1), self.grid[y + 1][x]))
            
        return neighbors

    def draw_terminal(self, agent_pos: Optional[Tuple[int, int]] = None, current_path: List[Tuple[int, int]] = []) -> None:
        """
        Imprime a matriz no terminal usando caracteres ASCII.
        """
        # TODO (Membro 1): Implementar impressão completa com S, P, D, #, * e custos
        print(f"[MOCK TERMINAL] Posição do Agente: {agent_pos} | Passos restantes na rota: {len(current_path)}")