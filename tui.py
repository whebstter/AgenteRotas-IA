import random

from textual import on
from textual.app import App, ComposeResult
from textual.reactive import reactive
from textual.containers import Horizontal, Vertical, Container
from textual.widgets import Header, Footer, Static, Log, Label, Input, Select, Button
from textual.validation import Number

from environment import Environment
from mapa_widget import MapaWidget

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
                        yield Input(type="integer", id="in-largura", value="40", placeholder="Largura", validators=Number(minimum=9, maximum=50))
                        yield Input(type="integer", id="in-altura", value="40", placeholder="Altura", validators=Number(minimum=9, maximum=50))
                    yield Button("Novo Mapa (n)", id="btn-novo-mapa", variant="primary")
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
        random.seed(seed)

        self.env = Environment(width=largura, height=altura)
        self.logs.write_line(f"Gerado novo mapa {largura}x{altura} | Seed: {seed}.")

    def action_traffic(self) -> None:
        if self.env is None:
            self.logs.write_line("Gere um mapa antes (tecla n).")
            return
        self.env.update_traffic()
        self.mapa.refresh()
        self.logs.write_line("Trânsito atualizado.")


if __name__ == "__main__":
    app = AppEntregas()
    app.run()