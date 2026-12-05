from textual import on
from textual.app import App, ComposeResult
from textual.reactive import reactive
from textual.containers import Horizontal, Vertical, Container
from textual.widgets import Header, Footer, Static, Log, Label, Input, Select, Button
from textual.validation import Number
from textual.widget import Widget
from rich.text import Text

from environment import Environment

COR_QUARTEIRAO = "#1c1c1c"  # custo -1 (obstáculo)
COR_RUA = "#4a4a4a"         # custo 1 (rua livre)

CORES_TRANSITO = [
    "#fdd835", "#fbc02d", "#f9a825", "#ff8f00", "#ef6c00",
    "#e65100", "#d84315", "#c62828", "#8e0000",
]

ESTILO_START = "bold white on #1565c0"    # azul
ESTILO_PICKUP = "bold white on #6a1b9a"   # roxo
ESTILO_DROPOFF = "bold white on #2e7d32"  # verde
ESTILO_AGENTE = "bold black on #00e5ff"   # ciano
COR_ROTA = "bold #00e5ff"                 # cor dos pontinhos da rota

def cor_custo(custo: int) -> str:
    """Devolve o estilo Rich (só o fundo) para um custo da matriz."""
    if custo == -1:
        return f"on {COR_QUARTEIRAO}"
    if custo <= 1:
        return f"on {COR_RUA}"
    indice = min(custo, 10) - 2  # garante que custo > 10 não estoure a lista
    return f"on {CORES_TRANSITO[indice]}"

class MapaWidget(Widget):
    """Widget para exibir o mapa do ambiente."""

    DEFAULT_CSS = """
    MapaWidget {
        width: auto;
        height: auto;
    }
    """

    env: reactive[Environment | None] = reactive(None, layout=True)
    pos_agente: reactive[tuple[int, int] | None] = reactive(None)
    rota: reactive[list[tuple[int, int]] | None] = reactive(list)

    def render(self) -> Text:
        env = self.env
        if env is None:
            return Text("Nenhum mapa gerado ainda.")

        rota = set(self.rota)
        marcadores = {
            env.start: ("S ", ESTILO_START),
            env.pickup: ("P ", ESTILO_PICKUP),
            env.dropoff: ("D ", ESTILO_DROPOFF),
        }

        texto = Text()
        for y in range(env.height):
            for x in range(env.width):
                pos = (x, y)
                custo = env.grid[y][x]

                if pos == self.pos_agente:
                    texto.append("A ", ESTILO_AGENTE)
                elif pos in marcadores:
                    simbolo, estilo = marcadores[pos]
                    texto.append(simbolo, estilo)
                elif pos in rota:
                    texto.append("••", style=(f"{COR_ROTA} {cor_custo(custo)}"))
                else:
                    texto.append("  ", style=cor_custo(custo))

            if y < env.height - 1:
                texto.append("\n")

        return texto

    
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
            with Container(id="painel-mapa", classes="painel"):
                yield self.mapa
            with Vertical(id="lateral"):
                with Vertical(id="controles", classes="painel"):
                    yield Label("Seed")
                    yield Input(type="integer", placeholder="Vazio = aleatória", id="seed")
                    with Horizontal(id="linha-tamanho"):
                        yield Input(id="in-largura", value="20", placeholder="Largura", validators=Number(minimum=9, maximum=50))
                        yield Input(id="in-altura", value="20", placeholder="Altura", validators=Number(minimum=9, maximum=50))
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



    # def watch_counter(self, value: int) -> None:
    #     """Atualiza a interface quando o contador muda."""
    #     self.query_one("#welcome", Static).update(f"Novo mapa gerado! ({value})")

    def watch_env(self, value: Environment) -> None:
        """Atualiza a interface quando o ambiente muda."""
        self.mapa.env = value

    def action_new_map(self) -> None:
        """Ação para gerar um novo mapa."""
        self.env = Environment()
        self.logs.write_line(f"Novo mapa gerado: S={self.env.start}, P={self.env.pickup}, D={self.env.dropoff}")

    def action_traffic(self) -> None:
        if self.env is None:
            self.logs.write_line("Gere um mapa antes (tecla n).")
            return
        self.env.update_traffic()
        # update_traffic muda o grid POR DENTRO: o reactive não percebe,
        # então pedimos o redesenho manualmente.
        self.mapa.refresh()
        self.logs.write_line("Trânsito atualizado.")


if __name__ == "__main__":
    app = AppEntregas()
    app.run()