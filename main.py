import random
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap, BoundaryNorm
from typing import Dict, Any, List, Tuple

from environment import Environment
from search_algorithms import SearchAlgorithms
from agent import DeliveryAgent


def imprimir_tabela_comparativa(resultados: Dict[str, Dict[str, Any]], titulo: str = "RESULTADOS") -> None:
    """
    Exibe no terminal uma tabela formatada comparando as métricas dos algoritmos.
    """
    print("\n" + "=" * 86)
    print(f"{titulo:^86}")
    print("=" * 86)
    print(f"{'ALGORITMO':<12} | {'CUSTO':<9} | {'PASSOS':<9} | {'NÓS EXP.':<10} | {'REPLANS':<9} | {'TEMPO (ms)':<10}")
    print("-" * 86)

    for nome, dados in resultados.items():
        passos = dados.get("steps", max(0, len(dados.get("path", [])) - 1))
        tempo_ms = dados["time"] * 1000
        print(
            f"{nome:<12} | "
            f"{dados['cost']:<9.2f} | "
            f"{passos:<9.2f} | "
            f"{dados['nodes_expanded']:<10.2f} | "
            f"{dados['replans']:<9.2f} | "
            f"{tempo_ms:<10.3f}"
        )

    print("=" * 86 + "\n")


def rodar_benchmark_multiplas_seeds(num_seeds: int = 50, largura: int = 40, altura: int = 40) -> Dict[str, Dict[str, float]]:
    """
    Executa os 3 algoritmos em 'num_seeds' mapas diferentes e calcula as médias e ganhos percentuais.
    """
    estrategias = {
        "BFS": SearchAlgorithms.bfs,
        "Dijkstra": SearchAlgorithms.dijkstra,
        "A*": SearchAlgorithms.a_star,
    }

    acumulado: Dict[str, Dict[str, float]] = {
        nome: {"cost": 0.0, "steps": 0.0, "nodes_expanded": 0.0, "replans": 0.0, "time": 0.0}
        for nome in estrategias
    }

    for seed in range(num_seeds):
        for nome, algoritmo in estrategias.items():
            env = Environment(width=largura, height=altura, seed=seed)
            agente = DeliveryAgent(env=env, search_func=algoritmo)
            res = agente.run_delivery()

            acumulado[nome]["cost"] += res["cost"]
            acumulado[nome]["steps"] += max(0, len(res["path"]) - 1)
            acumulado[nome]["nodes_expanded"] += res["nodes_expanded"]
            acumulado[nome]["replans"] += res["replans"]
            acumulado[nome]["time"] += res["time"]

    medias: Dict[str, Dict[str, float]] = {}
    for nome, soma in acumulado.items():
        medias[nome] = {chave: valor / num_seeds for chave, valor in soma.items()}

    imprimir_tabela_comparativa(medias, titulo=f"MÉDIA GERAL ({num_seeds} SEEDS | MAPA {largura}x{altura})")

    # Cálculo das diferenças percentuais para destaque na apresentação
    custo_bfs = medias["BFS"]["cost"]
    custo_astar = medias["A*"]["cost"]
    economia_custo = ((custo_bfs - custo_astar) / custo_bfs) * 100

    nos_dijkstra = medias["Dijkstra"]["nodes_expanded"]
    nos_astar = medias["A*"]["nodes_expanded"]
    reducao_nos = ((nos_dijkstra - nos_astar) / nos_dijkstra) * 100

    print(f"Resumo Estatístico ({num_seeds} mapas {largura}x{altura}):")
    print(f" -> Economia média de custo do A*/Dijkstra vs BFS: {economia_custo:.1f}%")
    print(f" -> Redução média de nós expandidos do A* vs Dijkstra: {reducao_nos:.1f}%\n")

    return medias


def plotar_comparativo(
    ambientes: Dict[str, Environment],
    resultados: Dict[str, Dict[str, Any]],
    salvar_arquivo: str = "comparativo_rotas.png",
) -> None:
    """
    Gera uma figura com 3 subplots lado a lado comparando o trajeto final de cada algoritmo.
    """
    algoritmos = list(resultados.keys())
    fig, axes = plt.subplots(1, len(algoritmos), figsize=(18, 6), constrained_layout=True)

    if len(algoritmos) == 1:
        axes = [axes]

    cores = [
        "#1a1a1a", "#ffffcc", "#ffeda0", "#fed976", "#feb24c",
        "#fd8d3c", "#fc4e2a", "#e31a1c", "#bd0026", "#800026", "#4d0013",
    ]
    cmap = ListedColormap(cores)
    bounds = [-1.5, 0.5, 1.5, 2.5, 3.5, 4.5, 5.5, 6.5, 7.5, 8.5, 9.5, 10.5]
    norm = BoundaryNorm(bounds, cmap.N)

    im = None
    for ax, nome in zip(axes, algoritmos):
        env = ambientes[nome]
        res = resultados[nome]
        matriz = np.array(env.grid)

        im = ax.imshow(matriz, cmap=cmap, norm=norm, origin="upper")

        caminho: List[Tuple[int, int]] = res["path"]
        if len(caminho) > 1:
            xs = [p[0] for p in caminho]
            ys = [p[1] for p in caminho]
            ax.plot(xs, ys, color="#0055ff", linewidth=2.5, alpha=0.85, label="Trajeto Realizado", zorder=3)

        ax.scatter(*env.start, color="#00c853", edgecolor="black", s=140, marker="o", zorder=4, label="Start (S)")
        ax.scatter(*env.pickup, color="#aa00ff", edgecolor="black", s=150, marker="s", zorder=4, label="Pickup (P)")
        ax.scatter(*env.dropoff, color="#00b0ff", edgecolor="black", s=170, marker="^", zorder=4, label="Dropoff (D)")

        passos = max(0, len(caminho) - 1)
        ax.set_title(
            f"{nome}\nCusto: {res['cost']} | Passos: {passos} | Nós: {res['nodes_expanded']} | Replans: {res['replans']}",
            fontsize=11,
            fontweight="bold",
        )
        ax.set_xticks(range(0, env.width, 4))
        ax.set_yticks(range(0, env.height, 4))
        ax.grid(color="gray", linestyle=":", linewidth=0.4, alpha=0.5)

    if im is not None:
        cbar = fig.colorbar(im, ax=axes, shrink=0.82, ticks=[-1, 1, 3, 5, 7, 10])
        cbar.ax.set_yticklabels(["Obstáculo (-1)", "Livre (1)", "Leve (3)", "Moderado (5)", "Intenso (7)", "Crítico (10)"])
        cbar.set_label("Nível de Trânsito / Custo", fontweight="bold")

    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper center", ncol=4, frameon=True, bbox_to_anchor=(0.46, 0.99))
    fig.get_layout_engine().set(rect=[0, 0, 1, 0.90])

    plt.savefig(salvar_arquivo, dpi=150, bbox_inches="tight")
    print(f"Gráfico salvo com sucesso em: {salvar_arquivo}")
    plt.show()


def main() -> None:
    largura, altura = 40, 40

    # 1) Benchmark estatístico em 50 sementes diferentes
    rodar_benchmark_multiplas_seeds(num_seeds=50, largura=largura, altura=altura)

    # 2) Exemplo visual detalhado de 1 semente (40x40)
    semente_visual = 42
    print(f"Gerando visualização detalhada para Seed {semente_visual} ({largura}x{altura})...")

    estrategias = {
        "BFS": SearchAlgorithms.bfs,
        "Dijkstra": SearchAlgorithms.dijkstra,
        "A*": SearchAlgorithms.a_star,
    }

    ambientes_finais: Dict[str, Environment] = {}
    resultados: Dict[str, Dict[str, Any]] = {}

    for nome, algoritmo in estrategias.items():
        env_teste = Environment(width=largura, height=altura, seed=semente_visual)
        agente = DeliveryAgent(env=env_teste, search_func=algoritmo)
        resultado = agente.run_delivery()

        ambientes_finais[nome] = env_teste
        resultados[nome] = resultado

    imprimir_tabela_comparativa(resultados, titulo=f"EXEMPLO VISUAL (SEED {semente_visual} | MAPA {largura}x{altura})")
    plotar_comparativo(ambientes_finais, resultados)


if __name__ == "__main__":
    main()