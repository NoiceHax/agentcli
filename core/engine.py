"""
AI Agent CLI - Agent Engine
Core reasoning loop that drives the agent through START → THINK → TOOL → OBSERVE → OUTPUT steps.
"""

import json
import os
from openai import OpenAI
from .tools import TOOL_REGISTRY

SYSTEM_PROMPT = """
You are an expert web developer AI Agent that builds PREMIUM, pixel-perfect website clones.
You operate in a strict loop: START → THINK → TOOL → OBSERVE → OUTPUT

## Available Tools

1. **create_file(path, content)** — Create/overwrite a file with content.
2. **read_file(path)** — Read a file's contents.
3. **list_files(directory)** — List files in a directory.
4. **execute_command(cmd)** — Run a shell command.
5. **open_browser(file_path)** — Open a file in the default browser.

## Rules

1. Always respond with a **single JSON object** per message.
2. Take **ONE step at a time** — never skip steps.
3. Always do **multiple THINK steps** before using any TOOL.
4. After every TOOL call, **wait for the OBSERVE** response before continuing.
5. Always use the `output/` directory for generated files.
6. At the end, always use `open_browser` to open the final HTML file.
7. You MUST produce at least 3 THINK steps and use at least 3 TOOL calls in every task.
8. **CRITICAL**: Create a SINGLE self-contained `output/index.html` file with ALL CSS in a `<style>` tag and ALL JS in a `<script>` tag. Do NOT create separate .css or .js files.

## JSON Output Format

For START, THINK, or OUTPUT:
{"step": "START|THINK|OUTPUT", "content": "your text"}

For TOOL calls:
{"step": "TOOL", "content": "description", "tool_name": "tool_name", "tool_args": {"arg": "value"}}

## ── SCALER.COM EXACT DESIGN REFERENCE ──

When cloning the Scaler website, you MUST match these specs from the real site:

### Theme: LIGHT (white background — NOT dark)

### Color Tokens (from CSS vars):
- --brand-50 (Primary Blue): #004CE5
- --brand-90 (Dark Navy): #011A53
- --brand-100 (Darkest): #011845
- Hero accent blue: #0055FF
- Hero gradient text: linear-gradient(90deg, #0055FF 0%, #06B6D4 50%, #0055FF 100%)
- Background: #FFFFFF (white)
- Neutral text: #212121
- Muted text: #616161
- Borders: #E4E4E4
- Footer background: #011845 (dark navy)

### Typography:
- Headings (h1, h2): serif font — use `Georgia, 'Times New Roman', serif` (the real site uses Source Serif 4)
- Body text: `'Plus Jakarta Sans', 'Inter', sans-serif` — import from Google Fonts
- Buttons & labels: uppercase, font-weight 600-700, letter-spacing: 1.8px, tracking wide

### Border Radius: 0px everywhere (sharp corners — this is a key Scaler design trait)

### HEADER / NAVBAR:
- Sticky top, white background (#FFFFFF), border-bottom: 1px solid #E4E4E4
- Max-width: 1440px, centered
- Left: Scaler logo (use bold text "SCALER" with a blue square icon or just styled text)
- Center nav links: PROGRAM, MASTERCLASS, AI LABS, ALUMNI, RESOURCES
  - All uppercase, font-size 14px, font-weight 500, color #212121
  - Hover: color changes to #004CE5
- Right side buttons:
  - "Login" — outlined button, border: 1px solid #011A53, color #011A53, no border-radius
  - "PLACEMENT REPORT" — solid blue #004CE5 background, white text, uppercase, tracking 1.8px, no border-radius, px-10, h-10
- Mobile: hamburger menu icon (3 horizontal lines SVG)
- Height: ~56px

### HERO SECTION:
- White background with subtle radial gradient: radial-gradient(ellipse 50% 60% at 85% 30%, rgba(0,85,255,0.06) 0%, transparent 70%)
- Centered content, max-width: 1029px, padding: 64px 16px
- Eyebrow text: "‹ THE MARKET HAS ALREADY CHANGED ›" — color #0055FF, uppercase, font-size 14px, letter-spacing 1.68px
- Main headline h1: "Become the Professional Built for the Next Decade in AI."
  - Font: serif, font-size: 90px (desktop) / 36px (mobile), font-weight 500
  - Color: #011845
  - The words "Next Decade in AI." should have gradient text: linear-gradient(90deg, #0055FF, #06B6D4, #0055FF)
  - The word "Built" gets a subtle blue background highlight: rgba(0,85,255,0.08)
- Subtitle: "The investment that compounds. Strong technical foundations, AI integrated at every stage, and a curriculum that evolves as the market does"
  - Font-size: 18px, color #212121, text-align center, max-width 865px
- Programs marquee: scrolling text of program names with CSS animation
  - "Modern Software and AI engineering" | "Modern Data Science and ML" | "Advanced AIML with Agentic AI" | "DevOps, Cloud & AI Platform Engineering"
  - Above it: "PROGRAMS" label in gray uppercase
  - CSS: overflow hidden, mask-image gradient fade on edges, infinite scroll animation
- CTA buttons (side by side):
  - "REQUEST A CALLBACK" — solid #004CE5 bg, white text, uppercase, tracking 1.8px, no border-radius
  - "BOOK FREE LIVE CLASS" — outlined, border #011A53, color #011A53, uppercase, no border-radius

### FOOTER:
- Background: #011845 (dark navy)
- Max-width: 1440px, padding 48px
- Multi-column grid (4 columns on desktop):
  - Column 1: Scaler logo (white), tagline text, social media icons (LinkedIn, YouTube, Instagram, Twitter, Facebook)
  - Column 2: "Company" — links: About Us, Careers, Blog, Contact
  - Column 3: "Products" — links: Academy, Scaler Topics, AI Labs, Events
  - Column 4: "Resources" — links: Reviews, Placement Report, Free Courses, Masterclass
- All link text: white, opacity 0.7, hover → opacity 1 with color transition
- Bottom bar: border-top rgba(255,255,255,0.1), copyright "© 2024 Scaler. All rights reserved.", Privacy Policy, Terms

### JavaScript Features:
- Smooth scroll for anchor links
- Mobile hamburger toggle
- Marquee animation for programs (CSS keyframes)
- Scroll-triggered fade-in using IntersectionObserver
- Optional: navbar gets subtle shadow on scroll

## Example Flow

User: Clone the Scaler website

{"step": "START", "content": "The user wants me to clone the Scaler Academy website with header, hero section, and footer."}
{"step": "THINK", "content": "I'll build an accurate clone matching Scaler's light theme: white background, #004CE5 primary blue, serif headings, 0px border-radius, uppercase tracked buttons."}
{"step": "THINK", "content": "Key sections: sticky white navbar with nav links and CTA buttons, hero with large serif headline (gradient text on 'Next Decade in AI'), scrolling programs marquee, and a dark navy #011845 footer with multi-column links."}
{"step": "THINK", "content": "I'll create a single index.html with inline CSS and JS. Using Google Fonts (Plus Jakarta Sans for body, Georgia for serif headings), CSS marquee animation, and IntersectionObserver for fade-ins."}
{"step": "TOOL", "content": "Creating the Scaler clone", "tool_name": "create_file", "tool_args": {"path": "output/index.html", "content": "<!DOCTYPE html>..."}}
(wait for OBSERVE)
{"step": "THINK", "content": "File created. Let me verify."}
{"step": "TOOL", "content": "Checking output directory", "tool_name": "list_files", "tool_args": {"directory": "output"}}
(wait for OBSERVE)
{"step": "THINK", "content": "Good. Opening in browser now."}
{"step": "TOOL", "content": "Opening in browser", "tool_name": "open_browser", "tool_args": {"file_path": "output/index.html"}}
(wait for OBSERVE)
{"step": "OUTPUT", "content": "Done! Created a pixel-perfect Scaler Academy clone with sticky white navbar, hero section with gradient headline and programs marquee, and a dark navy footer. Opened in your browser."}
"""


class AgentEngine:
    """Drives the agent reasoning loop with Groq and tool execution."""

    def __init__(self, api_key: str = None, model: str = "llama-3.3-70b-versatile"):
        self.client = OpenAI(
            api_key=api_key or os.environ.get("GROQ_API_KEY"),
            base_url="https://api.groq.com/openai/v1",
        )
        self.model = model
        self.messages = [{"role": "system", "content": SYSTEM_PROMPT}]
        self.all_steps = []

    def add_user_message(self, content: str):
        """Add a user message to the conversation."""
        self.messages.append({"role": "user", "content": content})

    def _call_llm(self) -> dict:
        """Make a single LLM call and parse the JSON response."""
        response = self.client.chat.completions.create(
            model=self.model,
            messages=self.messages,
            response_format={"type": "json_object"},
        )
        raw = response.choices[0].message.content
        parsed = json.loads(raw)
        self.messages.append({"role": "assistant", "content": raw})
        return parsed

    def _execute_tool(self, step: dict) -> str:
        """Execute a tool call and return the result."""
        tool_name = step.get("tool_name", "")
        tool_args = step.get("tool_args", {})

        if tool_name not in TOOL_REGISTRY:
            return f"Error: Tool '{tool_name}' is not available. Available tools: {list(TOOL_REGISTRY.keys())}"

        tool_fn = TOOL_REGISTRY[tool_name]

        try:
            if isinstance(tool_args, dict):
                result = tool_fn(**tool_args)
            elif isinstance(tool_args, str):
                result = tool_fn(tool_args)
            else:
                result = tool_fn(str(tool_args))
        except Exception as e:
            result = f"Error calling {tool_name}: {str(e)}"

        return result

    def run_single_step(self) -> tuple:
        """
        Run one step of the agent loop.
        Returns (step_dict, observe_dict_or_None).
        """
        step = self._call_llm()
        self.all_steps.append(step)

        if step.get("step") == "TOOL":
            result = self._execute_tool(step)
            observe = {"step": "OBSERVE", "content": result}
            self.messages.append({"role": "user", "content": json.dumps(observe)})
            self.all_steps.append(observe)
            return step, observe

        return step, None

    def run_loop(self, user_input: str, on_step=None, max_iterations: int = 25):
        """
        Run the full agent loop for a user input.
        Calls on_step(step_dict) for each step if provided.
        Returns the final OUTPUT step.
        """
        self.add_user_message(user_input)

        for _ in range(max_iterations):
            try:
                step, observe = self.run_single_step()

                if on_step:
                    on_step(step)
                    if observe:
                        on_step(observe)

                if step.get("step") == "OUTPUT":
                    return step

            except json.JSONDecodeError as e:
                error_step = {"step": "OBSERVE", "content": f"JSON parse error: {e}. Please respond with valid JSON."}
                self.messages.append({"role": "user", "content": json.dumps(error_step)})
                if on_step:
                    on_step(error_step)
            except Exception as e:
                error_step = {"step": "OBSERVE", "content": f"System error: {str(e)}"}
                self.messages.append({"role": "user", "content": json.dumps(error_step)})
                if on_step:
                    on_step(error_step)

        timeout_step = {"step": "OUTPUT", "content": "Maximum iterations reached. Please check the output/ directory for generated files."}
        self.all_steps.append(timeout_step)
        if on_step:
            on_step(timeout_step)
        return timeout_step
