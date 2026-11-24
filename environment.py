import random
from collections import deque
from typing import List, Tuple, Optional

class Environment:
    DENSIDADE_OBSTACULOS = 0.3
    MAX_TENTATIVAS = 1000

    def __init__(self, width: int = 20, height: int = 20):
        self.width = width
        self.height = height

        self._generate_map()

    def _generate_map(self) -> None:
        """
        Gera o mapa inicial com obstáculos.
        """
        for _ in range(self.MAX_TENTATIVAS):
            self.grid = [[1 for _ in range(self.width)] for _ in range(self.height)]

            for y in range(self.height):
                for x in range(self.width):
                    if random.random() < self.DENSIDADE_OBSTACULOS:
                        self.grid[y][x] = -1

            livres = [(x, y) for y in range(self.height) for x in range(self.width) if self.grid[y][x] != -1]
            if len(livres) < 3:
                continue

            self.start, self.pickup, self.dropoff = random.sample(livres, 3)

            if self._is_reachable(self.start, self.pickup) and self._is_reachable(self.pickup, self.dropoff):
                return

        raise RuntimeError("Não foi possível gerar um mapa válido após várias tentativas. Reduza a densidade de obstáculos.")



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
        x, y = node
        neighbors: List[Tuple[Tuple[int, int], int]] = []
        
        direcoes = [(-1, 0), (1, 0), (0, -1), (0, 1)]
        for dx, dy in direcoes:
            nx, ny = x + dx, y + dy
            if 0 <= nx < self.width and 0 <= ny < self.height:
                cost = self.grid[ny][nx]
                if cost != -1:
                    neighbors.append(((nx, ny), cost))
            
        return neighbors

    def draw_terminal(self, agent_pos: Optional[Tuple[int, int]] = None, current_path: List[Tuple[int, int]] = []) -> None:
        """
        Imprime a matriz no terminal usando caracteres ASCII.
        """
        rota = set(current_path)

        for y in range(self.height):
            linha: List[str] = []
            for x in range(self.width):
                if agent_pos and (x, y) == agent_pos:
                    simbolo = "A" 
                elif (x, y) == self.start:
                    simbolo = "S"
                elif (x, y) == self.pickup:
                    simbolo = "P"
                elif (x, y) == self.dropoff:
                    simbolo = "D"
                elif (x, y) in rota:
                    simbolo = "*"
                else:
                    cost = self.grid[y][x]
                    if cost == -1:
                        simbolo = "#"
                    elif cost > 1:
                        simbolo = str(cost)
                    else:
                        simbolo = "."
                linha.append(f"{simbolo:>2}")
            print(" ".join(linha))

    def _is_reachable(self, origem: Tuple[int, int], destino: Tuple[int, int]) -> bool:
        """
        Verifica se existe caminho entre a origem e o destino.
        """
        
        fila = deque([origem])
        visitados = {origem}

        while fila:
            atual = fila.popleft()
            if atual == destino:
                return True
            
            for neighbor, _custo in self.get_neighbors(atual):
                if neighbor not in visitados:
                    visitados.add(neighbor)
                    fila.append(neighbor)

        return False

if __name__ == "__main__":
    import random

    # 1) Visual: um mapa sorteado
    env = Environment()
    env.draw_terminal()
    print("S:", env.start, "| P:", env.pickup, "| D:", env.dropoff)

    # 2) Robustez: 200 mapas seguidos devem ser todos válidos
    for i in range(200):
        e = Environment()
        assert len({e.start, e.pickup, e.dropoff}) == 3, "S, P e D repetidos!"
        assert e._is_reachable(e.start, e.pickup), f"Mapa {i}: S→P sem caminho"
        assert e._is_reachable(e.pickup, e.dropoff), f"Mapa {i}: P→D sem caminho"
    print("200 mapas válidos")

    # 3) Reprodutibilidade: mesma semente = mesmo mapa
    random.seed(42); a = Environment()
    random.seed(42); b = Environment()
    print("Mesma semente gera mesmo mapa:", a.grid == b.grid and a.start == b.start)