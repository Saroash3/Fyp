#!/usr/bin/env python3
"""
emotion_analyzer.py
Analyses text emotion using j-hartmann/emotion-english-distilroberta-base (runs 100% locally).
Usage:
  python emotion_analyzer.py "I can't believe you did this to me!"
  python emotion_analyzer.py          # interactive mode
"""

import sys
import subprocess


def _ensure(package: str, import_name: str | None = None) -> None:
    name = import_name or package
    try:
        __import__(name)
    except ImportError:
        print(f"  Installing {package}…")
        subprocess.check_call(
            [sys.executable, "-m", "pip", "install", package, "-q"],
            stdout=subprocess.DEVNULL,
        )


print("Checking dependencies…")
_ensure("transformers")
_ensure("torch")
_ensure("rich")
print("OK\n")

# ── imports after deps are guaranteed ─────────────────────────────────────────
from transformers import pipeline          # noqa: E402
from rich.console import Console           # noqa: E402
from rich.table import Table               # noqa: E402
from rich.text import Text                 # noqa: E402

# ── constants ─────────────────────────────────────────────────────────────────
MODEL = "j-hartmann/emotion-english-distilroberta-base"
BAR_W = 22

EMOTION_COLORS = {
    "anger":    "bold red",
    "disgust":  "bold green",
    "fear":     "bold yellow",
    "joy":      "bold bright_yellow",
    "neutral":  "white",
    "sadness":  "bold blue",
    "surprise": "bold magenta",
}

EMOTION_ORDER = ["anger", "disgust", "fear", "joy", "neutral", "sadness", "surprise"]


# ── helpers ───────────────────────────────────────────────────────────────────

def make_bar(score: float, width: int = BAR_W) -> str:
    filled = round(score * width)
    return "█" * filled + "░" * (width - filled)


def build_summary(sorted_results: list[tuple[str, float]]) -> str:
    top, top_score = sorted_results[0]
    if top_score >= 0.60:
        return f"This line carries strong [bold]{top}[/bold]."
    second = sorted_results[1] if len(sorted_results) > 1 else None
    if second and second[1] >= 0.20:
        return (
            f"This line carries [bold]{top}[/bold] "
            f"with underlying [bold]{second[0]}[/bold]."
        )
    return f"This line carries moderate [bold]{top}[/bold]."


# ── analysis ──────────────────────────────────────────────────────────────────

def analyse(text: str, classifier, console: Console) -> None:
    raw = classifier(text, return_all_scores=True)
    scores: dict[str, float] = {r["label"].lower(): r["score"] for r in raw[0]}

    sorted_results: list[tuple[str, float]] = sorted(
        scores.items(), key=lambda x: x[1], reverse=True
    )
    dominant = sorted_results[0][0]

    console.print(f"\n[bold]Input:[/bold] [italic dim]{text}[/italic dim]\n")
    console.print("[bold]Emotion Breakdown:[/bold]")

    table = Table(show_header=False, box=None, padding=(0, 1))
    table.add_column(width=10, justify="right")   # emotion name
    table.add_column(width=BAR_W + 2)             # bar
    table.add_column(width=7, justify="right")    # percentage
    table.add_column()                             # tag

    for emotion, score in sorted_results:
        color   = EMOTION_COLORS.get(emotion, "white")
        bar_str = make_bar(score)
        pct_str = f"{score * 100:.1f}%"
        tag     = Text("← dominant", style="bold green") if emotion == dominant else Text("")

        em_text  = Text(emotion, style=color + (" bold" if emotion == dominant else ""))
        bar_text = Text(bar_str, style=color if emotion == dominant else "dim " + color)
        pct_text = Text(pct_str, style="bold" if emotion == dominant else "dim")

        table.add_row(em_text, bar_text, pct_text, tag)

    console.print(table)
    console.print(f"\n[bold]Summary:[/bold] {build_summary(sorted_results)}\n")
    console.rule(style="dim")


# ── entry point ───────────────────────────────────────────────────────────────

def main() -> None:
    console = Console()
    console.print(f"[bold purple]Loading model[/bold purple] [dim]{MODEL}[/dim][bold purple]…[/bold purple]")
    classifier = pipeline("text-classification", model=MODEL, return_all_scores=True)
    console.print("[bold green]✓ Model ready[/bold green]\n")

    if len(sys.argv) > 1:
        analyse(" ".join(sys.argv[1:]), classifier, console)
        return

    console.print("[dim]Interactive mode — press Ctrl+C or enter a blank line to quit.[/dim]\n")
    while True:
        try:
            text = input("  Enter text > ").strip()
        except (KeyboardInterrupt, EOFError):
            break
        if not text:
            break
        analyse(text, classifier, console)

    console.print("\n[dim]Goodbye![/dim]")


if __name__ == "__main__":
    main()
