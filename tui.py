import random

from textual import on
from textual.app import App, ComposeResult
from textual.reactive import reactive
from textual.containers import Horizontal, Vertical, ScrollableContainer
from textual.widgets import Header, Footer, Static, Log, Label, Input, Select, Button
from textual.validation import Number

from environment import Environment
from search_algorithms import SearchAlgorithms
from agent import DeliveryAgent
from mapa_widget import MapaWidget

ALGORITMOS = {
    "BFS": SearchAlgorithms.bfs,
    "Dijkstra": SearchAlgorithms.dijkstra,
    "A*": SearchAlgorithms.a_star
}

class AppEntregas(App):
    BINDINGS = [
        ("q", "quit", "Sair"),
        ("n", "new_map", "Novo Mapa"),
        ("t", "traffic", "Trânsito"),
        ]
    CSS_PATH = "tui.tcss"
    
    env: reactive[Environment | None] = reactive(None)

    def compose(self) -> ComposeResult:
        yield Header()

        self.mapa = MapaWidget()
        self.metricas = Static(id="metricas", classes="painel")
        self.logs = Log(id="logs", classes="painel")

        with Horizontal(id="corpo"):
            with ScrollableContainer(id="painel-mapa", classes="painel"):
                yield self.mapa
            with Vertical(id="lateral"):
                with Vertical(id="controles", classes="painel"):
                    yield Label("Seed")
                    yield Input(type="integer", placeholder="Vazio = aleatória", id="seed")
                    with Horizontal(id="linha-tamanho"):
                        yield Input(type="integer", id="in-largura", value="40", placeholder="Largura", validators=Number(minimum=9, maximum=60))
                        yield Input(type="integer", id="in-altura", value="40", placeholder="Altura", validators=Number(minimum=9, maximum=60))
                    yield Button("Novo Mapa (n)", id="btn-novo-mapa", variant="primary")
                    yield Select([(nome, nome) for nome in ALGORITMOS], allow_blank=False, id="sel-algoritmo")
                    yield Button("Iniciar Entrega", id="btn-iniciar", variant="success")
                    with Horizontal(id="linha-ticks"):
                        yield Button("Tick", id="btn-tick", disabled=True)
                        yield Button("Auto", id="btn-auto", disabled=True)
                yield self.metricas
        yield self.logs
        yield Footer()

    def on_mount(self) -> None:
        self.title = "AgenteRotas"
        self.sub_title = "Roteamento dinamico"

        self.query_one("#painel-mapa").border_title = "Mapa"
        self.query_one("#controles").border_title = "Controles"
        self.metricas.border_title = "Métricas"
        self.logs.border_title = "Logs"        

        self.config = None
        self.agente = None
        self.passos = None
        self.timer = None
        self.ticks = 0
        self.nome_algoritmo = None

    def watch_env(self, value: Environment) -> None:
        """Atualiza a interface quando o ambiente muda."""
        self.mapa.env = value

    @on(Button.Pressed, "#btn-novo-mapa")
    def action_new_map(self) -> None:
        """Ação para gerar um novo mapa."""

        in_larg = self.query_one("#in-largura", Input)
        in_alt = self.query_one("#in-altura", Input)
        in_seed = self.query_one("#seed", Input)

        if not (in_larg.is_valid and in_alt.is_valid):
            self.logs.write_line("Largura e altura devem ser números entre 9 e 50.")
            return

        largura = int(in_larg.value)
        altura = int(in_alt.value)

        seed = int(in_seed.value) if in_seed.value else random.randint(0, 99999)

        self._encerrar_entrega()
        self.mapa.pos_agente = None

        self.config = (seed, largura, altura)
        self.env = self._criar_ambiente()
        self.logs.write_line(f"Gerado novo mapa {largura}x{altura} | Seed: {seed}.")

    def action_traffic(self) -> None:
        if self.env is None:
            self.logs.write_line("Gere um mapa antes (tecla n).")
            return
        self.env.update_traffic()
        self.mapa.refresh()
        self.logs.write_line("Trânsito atualizado.")

    def _criar_ambiente(self):
        seed, largura, altura = self.config
        return Environment(width=largura, height=altura, seed=seed)

    @on(Button.Pressed, "#btn-iniciar")
    def iniciar_entrega(self):
        """Começa uma entrega no mapa atual com o algoritmo escolhido"""
        if self.config is None:
            self.logs.write_line("Gere um mapa antes.")
            return

        self._parar()

        self.env = self._criar_ambiente()

        self.nome_algoritmo = self.query_one("#sel-algoritmo").value
        self.agente = DeliveryAgent(self.env, ALGORITMOS[self.nome_algoritmo])
        self.passos = self.agente.passos()
        self.ticks = 0

        self.mapa.pos_agente = self.env.start
        self.mapa.rota = []

        self.query_one("#btn-tick", Button).disabled = False
        self.query_one("#btn-auto", Button).disabled = False

        self.logs.write_line(f"Entrega iniciada com {self.nome_algoritmo}.")
        self._atualizar_metricas()

    def _parar(self) -> None:
        """Desliga o modo automático, se estiver ligado."""
        if self.timer is not None:
            self.timer.stop()
            self.timer = None
        self.query_one("#btn-auto", Button).label = "Auto"

    def _atualizar_metricas(self) -> None:
        """Mostra no painel as métricas acumuladas do agente."""
        m = self.agente.metricas()
        self.metricas.update(
            f"Algoritmo: {self.nome_algoritmo}\n"
            f"Tick: {self.ticks}\n"
            f"Custo: {m['cost']}\n"
            f"Passos: {len(m['path']) - 1}\n"
            f"Replanejamentos: {m['replans']}\n"
            f"Nós expandidos: {m['nodes_expanded']}\n"
            f"Tempo de busca: {m['time'] * 1000:.2f} ms"
        )

    @on(Button.Pressed, "#btn-tick")
    def action_proximo_tick(self) -> None:
        """Avança a entrega em um tick."""
        if self.passos is None:
            return

        try:
            evento = next(self.passos)
        except StopIteration:
            self._concluir()
            return
        except RuntimeError as erro:
            self.logs.write_line(f"Erro: {erro}")
            self._encerrar_entrega()
            return

        self.ticks += 1
        self.mapa.pos_agente = evento["pos"]
        self.mapa.rota = evento["rota"]
        self.mapa.refresh()

        if evento["replanejou"]:
            self.logs.write_line(f"Tick {self.ticks}: trânsito piorou, rota recalculada.")
        if evento["pos"] == self.env.pickup:
            self.logs.write_line(f"Tick {self.ticks}: pacote coletado!")

        self._atualizar_metricas()

    @on(Button.Pressed, "#btn-auto")
    def action_auto(self) -> None:
        """Liga/desliga o avanço automático dos ticks."""
        if self.passos is None:
            return

        if self.timer is None:
            self.timer = self.set_interval(0.25, self.action_proximo_tick)
            self.query_one("#btn-auto", Button).label = "Pausar"
        else:
            self._parar()

    def action_desfocar(self) -> None:
        """Tira o foco do campo de texto para os atalhos voltarem a funcionar."""
        self.set_focus(None)

    def _concluir(self) -> None:
        """Finaliza a entrega quando o agente chega ao destino."""
        m = self.agente.metricas()
        self._encerrar_entrega()
        self.logs.write_line(
            f"Entrega concluída ({self.nome_algoritmo}): custo {m['cost']}, "
            f"{len(m['path']) - 1} passos, {m['replans']} replanejamentos, "
            f"{m['nodes_expanded']} nós expandidos."
        )

    def _encerrar_entrega(self) -> None:
        """Para o timer e desliga os controles da entrega atual."""
        self._parar()
        self.passos = None
        self.mapa.rota = []
        self.query_one("#btn-tick", Button).disabled = True
        self.query_one("#btn-auto", Button).disabled = True

if __name__ == "__main__":
    app = AppEntregas()
    app.run()