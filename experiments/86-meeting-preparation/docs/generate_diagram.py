#!/usr/bin/env python3
"""Render docs/architecture_diagram.png. Matplotlib is used only for this script."""

from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch


def box(ax, x, y, w, h, title, body, face, edge):
    patch = FancyBboxPatch(
        (x, y), w, h,
        boxstyle="round,pad=0.02,rounding_size=0.08",
        facecolor=face, edgecolor=edge, linewidth=1.4,
    )
    ax.add_patch(patch)
    ax.text(x + w / 2, y + h - 0.28, title, ha="center", va="top", fontsize=11, fontweight="bold", color="#1a1a1a")
    ax.text(x + 0.18, y + h - 0.55, body, ha="left", va="top", fontsize=8.2, color="#333333", linespacing=1.35)


def main() -> None:
    fig, ax = plt.subplots(figsize=(12.8, 7.6))
    ax.set_xlim(0, 12.8)
    ax.set_ylim(0, 7.6)
    ax.axis("off")
    fig.patch.set_facecolor("white")

    ax.text(
        0.3, 7.2,
        "Meeting brief — the signed-in user confirms, then acknowledges",
        fontsize=13, fontweight="bold", color="#1a1a1a",
    )
    ax.text(
        0.3, 6.82,
        "Experiment 86. Autonomy A0. Catalogue W002. The agent does not send or write.",
        fontsize=9, color="#444444",
    )

    box(
        ax, 0.25, 3.85, 3.15, 2.6,
        "1. Human confirms",
        "The meeting and the\nsources, before any read.\nDeny if this step is missing.\nA sentence in mail is not it.",
        "#fdecea", "#8a1f11",
    )
    box(
        ax, 3.6, 3.85, 4.15, 2.6,
        "2. Either harness",
        "Copilot Studio, standard\ntopics or Microsoft Copilot\nharness skills. Both call\nthe Python core. No write.",
        "#e8f6ee", "#1e7a46",
    )
    box(
        ax, 7.95, 3.85, 4.55, 2.6,
        "3. Draft brief",
        "Purpose, agenda, people,\nactions, documents, questions.\nEach fact cites a source.\nAbove-ceiling text stays out.",
        "#fff6e8", "#8a5a00",
    )
    box(
        ax, 0.25, 0.35, 8.15, 3.15,
        "4. Human acknowledges",
        "The signed-in user sees the flags inside the hash.\n"
        "Acknowledgement is bound to the agent-held copy.\n"
        "An edit after that step is refused.\n"
        "Seeing the brief does not send it and does not change the meeting.\n"
        "Distress, a grievance, whistleblowing, and safeguarding stay with the user.",
        "#fdecea", "#8a1f11",
    )
    box(
        ax, 8.6, 0.35, 3.9, 3.15,
        "Not a tool",
        "Send or email attendees.\nAccept, decline, reschedule.\nWrite a calendar or a file.\nPost to a chat.\nInvent a fact or a quote.",
        "#f4f4f4", "#555555",
    )

    path = Path(__file__).resolve().parent / "architecture_diagram.png"
    fig.savefig(path, dpi=140, bbox_inches="tight", facecolor="white")
    print(path)


if __name__ == "__main__":
    main()
