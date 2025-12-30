#!/usr/bin/env python3
"""
Agent Runner Script - MiniMax M2.1

Ejecuta un agente MiniMax desde línea de comandos.
"""

import os
import sys
import asyncio
import argparse
from pathlib import Path
from dotenv import load_dotenv

# Agregar el skill al path
sys.path.insert(0, str(Path(__file__).parent.parent))


def load_config(config_path: str = None):
    """Carga configuración desde YAML."""
    import yaml

    if config_path is None:
        config_path = Path("config/config.yaml")

    if config_path.exists():
        with open(config_path, 'r') as f:
            return yaml.safe_load(f)
    return {}


def run_demo(template: str = "basic"):
    """Ejecuta un demo del agente."""
    from templates.research_agent import ResearchAgent
    from templates.code_agent import CodeAgent
    from templates.web_agent import WebSearchAgent

    API_KEY = os.getenv("MINIMAX_API_KEY")

    demos = {
        "research": {
            "agent": ResearchAgent,
            "task": "What are the main applications of AI in healthcare?",
        },
        "code": {
            "agent": CodeAgent,
            "task": "Create a Python function that calculates fibonacci numbers efficiently",
        },
        "web": {
            "agent": WebSearchAgent,
            "task": "Latest developments in quantum computing 2024",
        },
    }

    if template not in demos:
        print(f"Template '{template}' not found")
        print(f"Available: {', '.join(demos.keys())}")
        return

    demo = demos[template]
    agent = demo["agent"](api_key=API_KEY)

    print(f"\n{'='*60}")
    print(f"Running {template} demo")
    print(f"{'='*60}\n")

    result = asyncio.run(agent.research(demo["task"]))

    print(f"\n{'='*60}")
    print("Result:")
    print(f"{'='*60}")
    print(result[:1000] + "..." if len(result) > 1000 else result)


def interactive_mode():
    """Modo interactivo con el agente."""
    from templates.research_agent import ResearchAgent

    API_KEY = os.getenv("MINIMAX_API_KEY")
    agent = ResearchAgent(api_key=API_KEY)

    print("\nMiniMax Agent - Interactive Mode")
    print("Type 'exit' to quit, 'clear' to clear context\n")

    while True:
        try:
            task = input("\nYou: ").strip()

            if task.lower() in ["exit", "quit"]:
                print("Goodbye!")
                break

            if task.lower() == "clear":
                agent.agent.reset()
                print("Context cleared.")
                continue

            if not task:
                continue

            result = asyncio.run(agent.research(task))
            print(f"\nAgent: {result[:500]}...")

        except KeyboardInterrupt:
            print("\nGoodbye!")
            break
        except Exception as e:
            print(f"Error: {e}")


def main():
    """CLI entry point."""
    parser = argparse.ArgumentParser(
        description="MiniMax Agent Runner",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python scripts/run_agent.py --demo research
  python scripts/run_agent.py --demo code
  python scripts/run_agent.py --demo web
  python scripts/run_agent.py --interactive
        """,
    )

    parser.add_argument(
        "--demo", "-d",
        choices=["research", "code", "web"],
        help="Run a demo agent",
    )
    parser.add_argument(
        "--interactive", "-i",
        action="store_true",
        help="Run in interactive mode",
    )
    parser.add_argument(
        "--config", "-c",
        help="Path to config file",
    )

    args = parser.parse_args()

    # Cargar variables de entorno
    load_dotenv()

    # Verificar API key
    if not os.getenv("MINIMAX_API_KEY"):
        print("⚠️  MINIMAX_API_KEY not set")
        print("Please set your API key:")
        print("  export MINIMAX_API_KEY='your-api-key'")
        print("  Or create a .env file with MINIMAX_API_KEY=your-api-key")
        sys.exit(1)

    if args.demo:
        run_demo(args.demo)
    elif args.interactive:
        interactive_mode()
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
