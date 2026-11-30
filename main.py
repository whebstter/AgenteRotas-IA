import random
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap, BoundaryNorm
from typing import Dict, Any, List, Tuple

from environment import Environment
from search_algorithms import SearchAlgorithms
from agent import DeliveryAgent


def imprimir_tabela_comparativa(resultados: Dict[str, Dict[str, Any]]) -> None:
    """
    Exibe no terminal uma tabela formatada comparando as métricas dos algoritmos.
    """
    print("\n" + "=" * 82)
    print(f"{'ALGORITMO':<12} | {'CUSTO':<8} | {'PASSOS':<8} | {'NÓS EXP.':<10} | {'REPLANS':<9} | {'TEMPO (ms)':<10}")
    print("-" * 82)

    for nome, dados in resultados.items():
        passos = max(0, len(dados["path"]) - 1)
        tempo_ms = dados["time"] * 1000
        print(
            f"{nome:<12} | "
            f"{dados['cost']:<8} | "
            f"{passos:<8} | "
            f"{dados['nodes_expanded']:<10} | "
            f"{dados['replans']:<9} | "
            f"{tempo_ms:<10.3f}"
        )

    print("=" * 82 + "\n")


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

    # Paleta: Preto para obstáculo (-1), degradê amarelo -> laranja -> vermelho para trânsito (1..10)
    cores = [
        "#1a1a1a",  # -1: Obstáculo / Quarteirão
        "#ffffcc",  #  1: Rua livre
        "#ffeda0",  #  2
        "#fed976",  #  3
        "#feb24c",  #  4
        "#fd8d3c",  #  5
        "#fc4e2a",  #  6
        "#e31a1c",  #  7
        "#bd0026",  #  8
        "#800026",  #  9
        "#4d0013",  # 10: Congestionamento máximo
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

        # Desenha a linha do trajeto percorrido
        caminho: List[Tuple[int, int]] = res["path"]
        if len(caminho) > 1:
            xs = [p[0] for p in caminho]
            ys = [p[1] for p in caminho]
            ax.plot(xs, ys, color="#0055ff", linewidth=2.5, alpha=0.85, label="Trajeto Realizado", zorder=3)

        # Marcadores de Start (S), Pickup (P) e Dropoff (D)
        ax.scatter(*env.start, color="#00c853", edgecolor="black", s=140, marker="o", zorder=4, label="Start (S)")
        ax.scatter(*env.pickup, color="#aa00ff", edgecolor="black", s=150, marker="s", zorder=4, label="Pickup (P)")
        ax.scatter(*env.dropoff, color="#00b0ff", edgecolor="black", s=170, marker="^", zorder=4, label="Dropoff (D)")

        passos = max(0, len(caminho) - 1)
        ax.set_title(
            f"{nome}\nCusto: {res['cost']} | Passos: {passos} | Nós: {res['nodes_expanded']} | Replans: {res['replans']}",
            fontsize=11,
            fontweight="bold",
        )
        ax.set_xticks(range(0, env.width, 2))
        ax.set_yticks(range(0, env.height, 2))
        ax.grid(color="gray", linestyle=":", linewidth=0.4, alpha=0.5)

    # Barra de legenda de trânsito compartilhada à direita
    if im is not None:
        cbar = fig.colorbar(im, ax=axes, shrink=0.82, ticks=[-1, 1, 3, 5, 7, 10])
        cbar.ax.set_yticklabels(["Obstáculo (-1)", "Livre (1)", "Leve (3)", "Moderado (5)", "Intenso (7)", "Crítico (10)"])
        cbar.set_label("Nível de Trânsito / Custo", fontweight="bold")

    # Legenda única dos marcadores no topo
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper center", ncol=4, frameon=True, bbox_to_anchor=(0.46, 0.99))
    fig.get_layout_engine().set(rect=[0, 0, 1, 0.90])

    plt.savefig(salvar_arquivo, dpi=150, bbox_inches="tight")
    print(f"Gráfico salvo com sucesso em: {salvar_arquivo}")
    plt.show()


def main() -> None:
    semente = random.randint(1, 10000)
    print(f"Gerando ambiente urbano (20x20) | Seed: {semente}...")

    random.seed(semente)
    ambiente_base = Environment(width=20, height=20)

    print(f"Pontos sorteados -> Start: {ambiente_base.start} | Pickup: {ambiente_base.pickup} | Dropoff: {ambiente_base.dropoff}")
    print("\nMapa Inicial (Terminal):")
    ambiente_base.draw_terminal()

    estrategias = {
        "BFS": SearchAlgorithms.bfs,
        "Dijkstra": SearchAlgorithms.dijkstra,
        "A*": SearchAlgorithms.a_star,
    }

    ambientes_finais: Dict[str, Environment] = {}
    resultados: Dict[str, Dict[str, Any]] = {}

    for nome, algoritmo in estrategias.items():
        # Reseta a semente antes de cada algoritmo para garantir o mesmo mapa E a mesma sequência de trânsito
        random.seed(semente)
        env_teste = Environment(width=20, height=20)

        agente = DeliveryAgent(env=env_teste, search_func=algoritmo)
        resultado = agente.run_delivery()

        ambientes_finais[nome] = env_teste
        resultados[nome] = resultado

    imprimir_tabela_comparativa(resultados)
    plotar_comparativo(ambientes_finais, resultados)


if __name__ == "__main__":
    main()