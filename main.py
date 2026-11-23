import numpy as np
import matplotlib.pyplot as plt
from environment import Environment
from search_algorithms import SearchAlgorithms
from agent import DeliveryAgent

def plot_final_route(env: Environment, final_path: list, title: str = "Rota Final"):
    """
    Gera o gráfico final do trajeto sobre o mapa de calor do trânsito.
    """
    # TODO (Membro 4): Converter env.grid em array numpy, colorir obstáculos de preto,
    # plotar S, P, D e desenhar a linha do final_path por cima.
    
    grid_array = np.array(env.grid)
    
    plt.figure(figsize=(8, 8))
    plt.imshow(grid_array, cmap='YlOrRd', origin='upper')
    
    # Extraindo coordenadas X e Y do caminho para plotar a linha
    if final_path:
        xs = [coord[0] for coord in final_path]
        ys = [coord[1] for coord in final_path]
        plt.plot(xs, ys, color='blue', linewidth=2, marker='o', markersize=4, label='Rota')
        
    plt.title(title)
    plt.legend()
    plt.grid(True, which='both', color='gray', linestyle='-', linewidth=0.5)
    plt.show()

def main():
    # 1. Inicializa o Ambiente
    env = Environment(width=20, height=20)
    
    # 2. Instancia o Agente escolhendo o algoritmo (Mude para bfs ou dijkstra para testar)
    agent = DeliveryAgent(env=env, search_func=SearchAlgorithms.a_star)
    
    # 3. Executa a entrega
    metrics = agent.run_delivery()
    
    # 4. Exibe resultados no terminal
    env.draw_terminal(agent_pos=agent.current_pos, current_path=metrics['path'])
    print("\n--- MÉTRICAS FINAIS ---")
    for key, value in metrics.items():
        if key != 'path':
            print(f"{key}: {value}")
            
    # 5. Gera o gráfico
    plot_final_route(env, metrics['path'], title="Simulação A* - Roteamento Dinâmico")

if __name__ == "__main__":
    main()