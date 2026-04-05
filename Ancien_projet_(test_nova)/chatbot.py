"""Chatbot TUI — Textual + Strands Agent (Claude Opus)."""

from __future__ import annotations

from datetime import datetime

from textual import work
from textual.app import App, ComposeResult
from textual.binding import Binding
from textual.containers import Container, Vertical, VerticalScroll
from textual.css.query import NoMatches
from textual.widgets import Footer, Header, Input, Label, Markdown, Static

from strands import Agent
from strands.models import BedrockModel

# ── Strands Agent ────────────────────────────────────────────────
MODEL_ID = "us.anthropic.claude-opus-4-6-v1"
REGION = "us-east-1"

SYSTEM_PROMPT = """\
Tu es un assistant intelligent, chaleureux et concis qui parle français.
Tu utilises le Markdown pour formater tes réponses quand c'est pertinent.
"""


def build_agent() -> Agent:
    model = BedrockModel(
        model_id=MODEL_ID,
        region_name=REGION,
        temperature=0.3,
    )
    return Agent(
        model=model,
        system_prompt=SYSTEM_PROMPT,
        callback_handler=None,
    )


# ── Widgets ──────────────────────────────────────────────────────

class MessageBubble(Vertical):
    """Bulle de message (utilisateur ou assistant)."""

    DEFAULT_CSS = """
    MessageBubble {
        width: 100%;
        padding: 0 1;
        margin: 1 0 0 0;
    }

    MessageBubble .bubble-header {
        color: $text-muted;
        text-style: bold;
        margin-bottom: 0;
    }

    MessageBubble.user .bubble-header {
        color: #61afef;
    }
    MessageBubble.assistant .bubble-header {
        color: #98c379;
    }

    MessageBubble .bubble-body {
        padding: 0 2;
    }
    """

    def __init__(self, role: str, content: str = "", **kw) -> None:
        super().__init__(**kw)
        self.role = role
        self.content = content
        self.add_class(role)

    def compose(self) -> ComposeResult:
        icon = "🧑" if self.role == "user" else "🤖"
        name = "Vous" if self.role == "user" else "Assistant"
        ts = datetime.now().strftime("%H:%M")
        yield Label(f"{icon}  {name}  ·  {ts}", classes="bubble-header")
        yield Markdown(self.content, classes="bubble-body")


class ThinkingIndicator(Static):
    """Indicateur de chargement."""

    DEFAULT_CSS = """
    ThinkingIndicator {
        color: $text-muted;
        text-style: italic;
        padding: 0 3;
        margin: 1 0 0 0;
    }
    """

    def __init__(self) -> None:
        super().__init__("⏳ L'assistant réfléchit…")


# ── Application ──────────────────────────────────────────────────

class ChatBot(App):
    """Chat TUI propulsé par Strands Agent + Claude Opus."""

    TITLE = "💬 Chatbot — Claude Opus"

    CSS = """
    Screen {
        background: $surface;
    }

    #chat-scroll {
        height: 1fr;
        padding: 1 2;
    }

    #chat-container {
        width: 100%;
    }

    #input-bar {
        dock: bottom;
        height: auto;
        padding: 1 2;
        background: $panel;
    }

    #user-input {
        width: 100%;
    }

    #welcome {
        color: $text-muted;
        text-align: center;
        padding: 2;
        margin: 2 0;
    }
    """

    BINDINGS = [
        Binding("ctrl+c", "quit", "Quitter", show=True),
        Binding("ctrl+l", "clear", "Effacer", show=True),
    ]

    def __init__(self) -> None:
        super().__init__()
        self.agent: Agent | None = None
        self._thinking = False

    def compose(self) -> ComposeResult:
        yield Header()
        with VerticalScroll(id="chat-scroll"):
            with Vertical(id="chat-container"):
                yield Static(
                    "Bienvenue ! Posez-moi une question pour commencer.\n"
                    "Tapez votre message ci-dessous et appuyez sur Entrée.",
                    id="welcome",
                )
        with Container(id="input-bar"):
            yield Input(placeholder="Écrivez votre message…", id="user-input")
        yield Footer()

    def on_mount(self) -> None:
        self.query_one("#user-input", Input).focus()

    # ── Actions ──────────────────────────────────────────────────

    def action_clear(self) -> None:
        """Efface l'historique de la conversation."""
        container = self.query_one("#chat-container", Vertical)
        container.remove_children()
        container.mount(
            Static(
                "Conversation effacée. Posez une nouvelle question !",
                id="welcome",
            )
        )
        self.agent = None

    # ── Gestion des messages ─────────────────────────────────────

    async def on_input_submitted(self, event: Input.Submitted) -> None:
        text = event.value.strip()
        if not text or self._thinking:
            return

        inp = self.query_one("#user-input", Input)
        inp.value = ""

        # Supprimer le message de bienvenue s'il existe
        try:
            self.query_one("#welcome").remove()
        except NoMatches:
            pass

        # Ajouter la bulle utilisateur
        container = self.query_one("#chat-container", Vertical)
        await container.mount(MessageBubble("user", text))

        # Afficher l'indicateur de chargement
        self._thinking = True
        inp.disabled = True
        await container.mount(ThinkingIndicator())

        # Scroller vers le bas
        scroll = self.query_one("#chat-scroll", VerticalScroll)
        scroll.scroll_end(animate=False)

        # Lancer la réponse en arrière-plan
        self.send_to_agent(text)

    @work(thread=True)
    def send_to_agent(self, text: str) -> None:
        """Envoie le message à l'agent dans un thread séparé."""
        if self.agent is None:
            self.agent = build_agent()

        try:
            result = self.agent(text)
            response = str(result)
        except Exception as e:
            response = f"**Erreur** : {e}"

        self.app.call_from_thread(self._show_response, response)

    def _show_response(self, response: str) -> None:
        """Affiche la réponse de l'assistant (appelé depuis le thread principal)."""
        self._thinking = False

        # Retirer l'indicateur de chargement
        try:
            self.query_one(ThinkingIndicator).remove()
        except NoMatches:
            pass

        container = self.query_one("#chat-container", Vertical)
        bubble = MessageBubble("assistant", response)
        container.mount(bubble)

        scroll = self.query_one("#chat-scroll", VerticalScroll)
        scroll.scroll_end(animate=False)

        inp = self.query_one("#user-input", Input)
        inp.disabled = False
        inp.focus()


# ── Point d'entrée ───────────────────────────────────────────────

if __name__ == "__main__":
    ChatBot().run()
