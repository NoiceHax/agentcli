#!/usr/bin/env python3
"""
AI Agent CLI - Interactive Terminal Agent
A conversational CLI agent that reasons through tasks step-by-step,
generates code, and produces working websites.

Usage:
    python agent.py
"""

import os
import sys
from dotenv import load_dotenv

load_dotenv()

# ── Color helpers (no external dependency needed) ──────────────────────────

COLORS = {
    "reset": "\033[0m",
    "bold": "\033[1m",
    "dim": "\033[2m",
    "cyan": "\033[96m",
    "yellow": "\033[93m",
    "magenta": "\033[95m",
    "green": "\033[92m",
    "blue": "\033[94m",
    "red": "\033[91m",
    "white": "\033[97m",
    "gray": "\033[90m",
}

# Enable ANSI colors on Windows
if sys.platform == "win32":
    os.system("")


def colorize(text: str, color: str) -> str:
    return f"{COLORS.get(color, '')}{text}{COLORS['reset']}"


# ── Step display ───────────────────────────────────────────────────────────

STEP_ICONS = {
    "START": ("🚀", "cyan"),
    "THINK": ("💭", "yellow"),
    "TOOL": ("🔧", "magenta"),
    "OBSERVE": ("👁 ", "green"),
    "OUTPUT": ("✅", "blue"),
}


def print_banner():
    banner = f"""
{colorize("╔══════════════════════════════════════════════════════════╗", "cyan")}
{colorize("║", "cyan")}  {colorize("🤖 AI Agent CLI", "bold")} {colorize("— Your Intelligent Coding Assistant", "dim")}   {colorize("║", "cyan")}
{colorize("║", "cyan")}  {colorize("Powered by Groq (LLaMA 3.3 70B)  •  Python Edition", "gray")}        {colorize("║", "cyan")}
{colorize("╚══════════════════════════════════════════════════════════╝", "cyan")}
{colorize("  Type your instruction and press Enter.", "dim")}
{colorize("  Type 'exit' or 'quit' to stop.", "dim")}
{colorize("  Type 'clear' to reset conversation.", "dim")}
"""
    print(banner)


def print_step(step: dict):
    """Pretty-print a single agent step to the terminal."""
    step_type = step.get("step", "UNKNOWN")
    content = step.get("content", "")
    icon, color = STEP_ICONS.get(step_type, ("❓", "white"))

    if step_type == "OUTPUT":
        print(f"\n{colorize('━' * 60, 'blue')}")
        print(f"  {icon}  {colorize('OUTPUT', color)}")
        print(f"  {content}")
        print(f"{colorize('━' * 60, 'blue')}\n")
    elif step_type == "TOOL":
        tool_name = step.get("tool_name", "unknown")
        print(f"  {icon}  {colorize('TOOL', color)} → {colorize(tool_name, 'bold')}")
        # Show a truncated content line
        if content:
            print(f"     {colorize(content[:120], 'dim')}")
    elif step_type == "OBSERVE":
        # Truncate long observation outputs
        display = content[:300]
        if len(content) > 300:
            display += f"... ({len(content)} chars total)"
        print(f"  {icon}  {colorize('OBSERVE', color)}")
        for line in display.split("\n")[:5]:
            print(f"     {colorize(line, 'dim')}")
        if len(content.split("\n")) > 5:
            print(f"     {colorize(f'... ({len(content.split(chr(10)))} lines total)', 'dim')}")
    else:
        print(f"  {icon}  {colorize(step_type, color)}: {content}")


def print_step_counter(count: int):
    print(f"\n  {colorize(f'─── Step {count} ', 'gray')}{colorize('─' * 40, 'gray')}")


# ── Main CLI loop ─────────────────────────────────────────────────────────

def main():
    # Verify API key
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        print(colorize("\n  ❌ Error: GROQ_API_KEY not found in environment.", "red"))
        print(colorize("  Set it with: set GROQ_API_KEY=gsk_...\n", "dim"))
        sys.exit(1)

    from core.engine import AgentEngine

    print_banner()

    engine = AgentEngine(api_key=api_key)
    step_count = 0

    def on_step(step: dict):
        nonlocal step_count
        step_count += 1
        print_step_counter(step_count)
        print_step(step)

    while True:
        try:
            user_input = input(f"\n  {colorize('You ▸ ', 'green')}").strip()

            if not user_input:
                continue

            if user_input.lower() in ("exit", "quit", "q"):
                print(f"\n  {colorize('Goodbye! 👋', 'cyan')}\n")
                break

            if user_input.lower() == "clear":
                engine = AgentEngine(api_key=api_key)
                step_count = 0
                print(f"\n  {colorize('🔄 Conversation cleared.', 'cyan')}\n")
                continue

            print(f"\n  {colorize('Agent is working...', 'dim')}")
            step_count = 0
            engine.run_loop(user_input, on_step=on_step)

        except KeyboardInterrupt:
            print(f"\n\n  {colorize('Interrupted. Goodbye! 👋', 'cyan')}\n")
            break
        except Exception as e:
            print(f"\n  {colorize(f'❌ Error: {str(e)}', 'red')}\n")


if __name__ == "__main__":
    main()
