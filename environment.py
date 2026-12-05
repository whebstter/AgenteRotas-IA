import random
from collections import deque
from typing import List, Tuple, Optional

class Environment:
    MAX_TENTATIVAS: int = 1000

    QUARTEIRAO_MIN: int = 2
    QUARTEIRAO_MAX: int = 4
    NUM_AVENIDAS: int = 1
    PROB_INTERDITADO: float = 0.08
    PROB_TRAVESSA: float = 0.25

    TAXA_NOVOS_ENGARRAFAMENTOS: float = 0.004       # por célula de rua livre, por tick
    DURACAO_ENGARRAFAMENTO: Tuple[int, int] = (15, 40)    # ticks
    COMPRIMENTO_ENGARRAFAMENTO: Tuple[int, int] = (3, 7)  # células
    CUSTO_ENGARRAFAMENTO: Tuple[int, int] = (4, 10)
    PREFERENCIA_AVENIDA: float = 0.15   # chance de o engarrafamento nascer numa avenida

    def __init__(self, width: int = 20, height: int = 20, seed: Optional[int] = None, tipo_mapa: str = "quarteiroes") -> None:
        self.width = width
        self.height = height
        self.tipo_mapa = tipo_mapa
        self.rng = random.Random(seed)
        
        self._generate_map()

    def _generate_map(self) -> None:
        """
        Gera o mapa inicial com obstáculos.
        Sorteia posições para o ponto de partida, ponto de coleta e ponto de entrega e valida se há caminho possível entre eles.
        """
        for _ in range(self.MAX_TENTATIVAS):
            self._avenidas: set[Tuple[int, int]] = set()
            self._engarrafamentos: List[dict] = []

            self._gerar_quarteiroes()

            livres = [(x, y) for y in range(self.height) for x in range(self.width) if self.grid[y][x] != -1]
            if len(livres) < 3:
                continue

            self.start, self.pickup, self.dropoff = self.rng.sample(livres, 3)

            if self._is_reachable(self.start, self.pickup) and self._is_reachable(self.pickup, self.dropoff):
                # Atualiza o trânsito inicial para ruas e avenidas
                for _ in range(20):
                    self.update_traffic()

                return
        raise RuntimeError(
            f"Não foi possível gerar um mapa {self.width}x{self.height} válido "
            f"após {self.MAX_TENTATIVAS} tentativas."
        )

    def _gerar_quarteiroes(self) -> None:
        """
        Modo cidade: mapa com quarteirões, avenidas, ruas interditadas e travessas.
        """
        self.grid = [[-1 for _ in range(self.width)] for _ in range(self.height)]

        # Sorteia linhas e colunas que serão ruas
        colunas_ruas = self._sortear_ruas(self.width)
        linhas_ruas = self._sortear_ruas(self.height)
        set_colunas, set_linhas = set(colunas_ruas), set(linhas_ruas)
        for y in range(self.height):
            for x in range(self.width):
                if x in set_colunas or y in set_linhas:
                    self.grid[y][x] = 1

        # Sorteia linhas e colunas que serão avenidas. Avenidas geralmente vão ter transito mais pesado.
        self._avenidas = set()
        for _ in range(self.NUM_AVENIDAS):
            if self.rng.random() < 0.5:
                col = self.rng.choice(colunas_ruas[1:-1])
                for y in range(self.height):
                    self.grid[y][col] = 1
                    self._avenidas.add((col, y))
            else:
                row = self.rng.choice(linhas_ruas[1:-1])
                for x in range(self.width):
                    self.grid[row][x] = 1
                    self._avenidas.add((x, row))

        # Sorteia algumas ruas para serem interditadas.
        for y in range(self.height):
            for x in range(self.width):
                if self.grid[y][x] != 1:
                    continue
                if x in set_colunas and y in set_linhas:
                    continue
                if (x, y) in self._avenidas:
                    continue
                if self.rng.random() < self.PROB_INTERDITADO:
                    self.grid[y][x] = -1

        # Sorteia a algumas travessas no meio dos quarteirões.
        for x0, x1 in zip(colunas_ruas, colunas_ruas[1:]):
            for y0, y1 in zip(linhas_ruas, linhas_ruas[1:]):
                if self.rng.random() >= self.PROB_TRAVESSA:
                    continue
                if self.rng.random() < 0.5:
                    if y1 - y0 < 4:
                        continue
                    y = self.rng.randint(y0 + 2, y1 - 2)
                    for x in range(x0 + 1, x1):
                        self.grid[y][x] = 1
                else:
                    if x1 - x0 < 4:
                        continue
                    x = self.rng.randint(x0 + 2, x1 - 2)
                    for y in range(y0 + 1, y1):
                        self.grid[y][x] = 1


    def _sortear_ruas(self, tamanho: int) -> List[int]:
        """
        Sorteia linhas/colunas que serão ruas.
        """
        posicoes: List[int] = [0]

        while True:
            proxima = posicoes[-1] + self.rng.randint(self.QUARTEIRAO_MIN, self.QUARTEIRAO_MAX) + 1
            if proxima >= tamanho -1:
                break
            posicoes.append(proxima)

        sobra = (tamanho - 1) - posicoes[-1] - 1
        if sobra < self.QUARTEIRAO_MIN and len(posicoes) > 1:
            posicoes.pop()

        posicoes.append(tamanho - 1)
        
        return posicoes

    def update_traffic(self) -> None:
        """
        Avança um tick: envelhece os engarrafamentos ativos (liberando os que terminaram) 
        e cria novos, em quantidade proporcional às ruas livres.
        """
        ativos: List[dict] = []
        for engarrafamento in self._engarrafamentos:
            engarrafamento["ticks"] -= 1
            if engarrafamento["ticks"] <= 0:
                for (x, y) in engarrafamento["celulas"]:
                    self.grid[y][x] = 1
            else:
                ativos.append(engarrafamento)
        self._engarrafamentos = ativos
        
        especiais = {self.start, self.pickup, self.dropoff}
        livres = [(x, y) for y in range(self.height) for x in range(self.width)
                  if self.grid[y][x] == 1 and (x, y) not in especiais]

        esperado = len(livres) * self.TAXA_NOVOS_ENGARRAFAMENTOS
        quantidade = int(esperado)
        if self.rng.random() < esperado - quantidade:
            quantidade += 1
        for _ in range(quantidade):
            self._criar_engarrafamento(livres, especiais)

    def _criar_engarrafamento(self, livres: List[Tuple[int, int]], especiais: set) -> None:
        """
        Cria um engarrafamento que nasce numa célula livre e se estende ao longo da rua.
        Só ocupa células com custo 1, então engarrafamentos nunca se sobrepõem.
        """
        # Escolhe onde nasce
        if self.rng.random() < self.PREFERENCIA_AVENIDA:
            opcoes = [c for c in livres if c in self._avenidas]
        else:
            opcoes = livres
        if not opcoes:
            return
        x, y = self.rng.choice(opcoes)

        # Outro engarrafamento deste mesmo tick pode ter ocupado a célula
        if self.grid[y][x] != 1:
            return

        # Só direções que continuam pela rua
        direcoes = [(dx, dy) for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]
                    if 0 <= x + dx < self.width and 0 <= y + dy < self.height
                    and self.grid[y + dy][x + dx] == 1]
        if not direcoes:
            return
        dx, dy = self.rng.choice(direcoes)

        custo = self.rng.randint(*self.CUSTO_ENGARRAFAMENTO)
        comprimento = self.rng.randint(*self.COMPRIMENTO_ENGARRAFAMENTO)

        celulas: List[Tuple[int, int]] = []
        cx, cy = x, y
        for _ in range(comprimento):
            if not (0 <= cx < self.width and 0 <= cy < self.height):
                break
            if self.grid[cy][cx] != 1 or (cx, cy) in especiais:
                break
            self.grid[cy][cx] = custo
            celulas.append((cx, cy))
            cx, cy = cx + dx, cy + dy

        if celulas:
            self._engarrafamentos.append({
                "celulas": celulas,
                "ticks": self.rng.randint(*self.DURACAO_ENGARRAFAMENTO),
            })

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

    def draw_terminal(self, agent_pos: Optional[Tuple[int, int]] = None, current_path: Optional[List[Tuple[int, int]]] = None) -> None:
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

    for _ in range(5):
        print(env._sortear_ruas(20))

    for _ in range(1000):
        p = env._sortear_ruas(20)
        assert p[0] == 0 and p[-1] == 19, f"Bordas erradas: {p}"
        blocos = [b - a - 1 for a, b in zip(p, p[1:])]
        assert all(t >= env.QUARTEIRAO_MIN for t in blocos), f"Quarteirão pequeno demais: {p}"
    print("Linhas de rua OK ✔")

     # 4) Modo quarteirões
    random.seed(3)
    env = Environment()
    env.draw_terminal()
    print("Células de avenida:", len(env._avenidas))

    for i in range(200):
        e = Environment()
        assert len({e.start, e.pickup, e.dropoff}) == 3
        assert e._is_reachable(e.start, e.pickup) and e._is_reachable(e.pickup, e.dropoff)
        assert all(e.grid[y][x] != -1 for (x, y) in e._avenidas), f"Mapa {i}: avenida interditada!"
    print("200 cidades válidas")

    # 5) Trânsito dinâmico
    random.seed(1545)
    env = Environment()
    obstaculos_antes = [(x, y) for y in range(env.height) for x in range(env.width) if env.grid[y][x] == -1]

    def pct_transito(celulas):
        if not celulas:
            return 0.0
        return sum(env.grid[y][x] > 1 for (x, y) in celulas) / len(celulas) * 100

    ruas = [(x, y) for y in range(env.height) for x in range(env.width)
            if env.grid[y][x] != -1 and (x, y) not in env._avenidas]
    avenidas = list(env._avenidas)

    for turno in range(1, 501):
        env.update_traffic()

        # Toda célula congestionada pertence a exatamente um engarrafamento ativo, e vice-versa
        donas = [c for eng in env._engarrafamentos for c in eng['celulas']]
        assert len(donas) == len(set(donas)), "engarrafamentos sobrepostos!"
        congestionadas = {(x, y) for y in range(env.height) for x in range(env.width) if env.grid[y][x] > 1}
        assert congestionadas == set(donas), "célula congestionada sem engarrafamento (ou o contrário)!"

        if turno in (1, 10, 100, 500):
            print(f"Turno {turno:>3}: ruas {pct_transito(ruas):4.0f}% | avenidas {pct_transito(avenidas):4.0f}%")

    obstaculos_depois = [(x, y) for y in range(env.height) for x in range(env.width) if env.grid[y][x] == -1]
    assert obstaculos_antes == obstaculos_depois, "update_traffic alterou obstáculos!"
    assert all(env.grid[y][x] == 1 for (x, y) in (env.start, env.pickup, env.dropoff)), "S/P/D ganharam trânsito!"
    assert all(1 <= c <= 10 for linha in env.grid for c in linha if c != -1), "Custo fora de 1..10!"
    print("Trânsito OK ✔")
    env.draw_terminal()
    env.update_traffic()
    print("Após update_traffic:")
    env.draw_terminal()