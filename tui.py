import random

from textual.app import App, ComposeResult
from textual.reactive import reactive
from textual.containers import Horizontal, Vertical
from textual.widgets import Header, Footer, Static, Log
from textual.widget import Widget
from rich.text import Text

from environment import Environment
    
class AppEntregas(App):
    BINDINGS = [
        ("q", "quit", "Sair"),
        ("n", "new_map", "Novo Mapa"),
        ]
    CSS_PATH = "tui.tcss"
    
    env: reactive[Environment | None] = reactive(None)

    def compose(self) -> ComposeResult:
        yield Header()

        self.horizontal = Horizontal(id="corpo")
        self.mapa = Static(id="mapa", classes="painel")
        self.lateral = Vertical(id="lateral")
        self.controles = Static(id="controles", classes="painel")
        self.metricas = Static(id="metricas", classes="painel")
        self.logs = Log(id="logs", classes="painel")

        with self.horizontal:
            yield self.mapa
            with self.lateral:
                yield self.controles
                yield self.metricas
        yield self.logs
        yield Footer()

    def on_mount(self) -> None:
        self.title = "AgenteRotas"
        self.sub_title = "Roteamento dinamico"

        self.mapa.border_title = "Mapa"
        self.controles.border_title = "Controles"
        self.metricas.border_title = "Métricas"
        self.logs.border_title = "Logs"        



    # def watch_counter(self, value: int) -> None:
    #     """Atualiza a interface quando o contador muda."""
    #     self.query_one("#welcome", Static).update(f"Novo mapa gerado! ({value})")

    def watch_env(self, value: Environment) -> None:
        """Atualiza a interface quando o ambiente muda."""
        if value is not None:
            self.mapa.update(f"Start: {value.start}, Pickup: {value.pickup}, Dropoff: {value.dropoff}")
        else:
            self.mapa.update("Nenhum mapa gerado ainda.")

    def action_new_map(self) -> None:
        """Ação para gerar um novo mapa."""
        self.env = Environment()
        self.logs.write_line(f"Novo mapa gerado: S={self.env.start}, P={self.env.pickup}, D={self.env.dropoff}")


if __name__ == "__main__":
    app = AppEntregas()
    app.run()