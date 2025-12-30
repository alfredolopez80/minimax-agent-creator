#!/usr/bin/env python3
"""
Agent Init Script - MiniMax M2.1

Inicializa un nuevo proyecto de agente MiniMax.
"""

import os
import sys
import json
import argparse
from pathlib import Path
from datetime import datetime


def create_agent_structure(
    name: str,
    output_dir: str = ".",
    template: str = "basic",
    with_mcp: bool = False,
):
    """
    Crea la estructura de un nuevo proyecto de agente.

    Args:
        name: Nombre del agente
        output_dir: Directorio de salida
        template: Template a usar (basic, research, code, web)
        with_mcp: Incluir configuración MCP
    """
    # Crear directorio
    agent_dir = Path(output_dir) / name.lower().replace(" ", "_")
    agent_dir.mkdir(parents=True, exist_ok=True)

    print(f"📁 Creating agent: {name}")
    print(f"   Directory: {agent_dir}")

    # Estructura de directorios
    dirs = ["src", "tests", "workspace", "config"]
    for d in dirs:
        (agent_dir / d).mkdir(exist_ok=True)

    # Archivos a crear
    files = {}

    # config.yaml
    files["config/config.yaml"] = f'''# Configuración del Agente: {name}
# Generado: {datetime.now().isoformat()}

# ===== LLM Configuration =====
api_key: "YOUR_API_KEY_HERE"
api_base: "https://api.minimax.io"  # Global
# api_base: "https://api.minimaxi.com"  # China
model: "MiniMax-M2.1"
provider: "anthropic"

# ===== Retry Configuration =====
retry:
  enabled: true
  max_retries: 3
  initial_delay: 1.0
  max_delay: 60.0
  exponential_base: 2.0

# ===== Agent Configuration =====
agent:
  max_steps: 50
  workspace_dir: "./workspace"
  token_limit: 80000
  system_prompt: "config/system_prompt.md"

# ===== Tools Configuration =====
tools:
  enable_file_tools: true
  enable_bash: true
  enable_mcp: {str(with_mcp).lower()}
  enable_skills: false
  skills_dir: "./skills"

# ===== MCP Configuration =====
'''

    # mcp.json (si aplica)
    if with_mcp:
        files["config/mcp.json"] = '''{
  "mcpServers": {
    "context7": {
      "command": "npx",
      "args": ["-y", "@upstash/context7-mcp"],
      "disabled": false
    }
  }
}
'''

    # pyproject.toml
    files["pyproject.toml"] = f'''[project]
name = "{name.lower().replace(" ", "-")}"
version = "0.1.0"
description = "Agente MiniMax M2.1 - {name}"
requires-python = ">=3.10"
dependencies = [
    "mini-agent>=0.1.0",
    "httpx>=0.25.0",
    "pydantic>=2.0.0",
]

[project.optional-dependencies]
dev = [
    "pytest>=7.0.0",
    "pytest-asyncio>=0.21.0",
    "black>=23.0.0",
    "mypy>=1.0.0",
]

[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[tool.pytest.ini_options]
asyncio_mode = "auto"
testpaths = ["tests"]

[tool.black]
line-length = 100
target-version = ["py310"]

[tool.mypy]
python_version = "3.10"
warn_return_any = true
'''

    # system_prompt.md
    files["config/system_prompt.md"] = f'''# System Prompt - {name}

Eres un agente especializado en {name.lower().replace("_", " ")}.

## Tu Rol

## Principios

## Restricciones

## Herramientas Disponibles

## Ejemplos de Interacción
'''

    # Main agent file
    template_files = {
        "basic": "basic_agent.py",
        "research": "research_agent.py",
        "code": "code_agent.py",
        "web": "web_agent.py",
    }

    if template in template_files:
        files["src/agent.py"] = f'''"""
{name} - Agente MiniMax M2.1

Template: {template}
Generado: {datetime.now().isoformat()}
"""

import asyncio
from pathlib import Path
from mini_agent import LLMClient, Agent
from mini_agent.tools import ReadTool, WriteTool, EditTool, BashTool
from mini_agent.tools.mcp_loader import load_mcp_tools_async


class {name.replace(" ", "").replace("-", "")}Agent:
    """
    Agente especializado en {name}.
    """

    def __init__(
        self,
        api_key: str,
        workspace_dir: str = "./workspace",
        api_base: str = "https://api.minimax.io",
        model: str = "MiniMax-M2.1",
        max_steps: int = 50,
    ):
        self.workspace_dir = Path(workspace_dir)
        self.workspace_dir.mkdir(parents=True, exist_ok=True)

        self.llm_client = LLMClient(
            api_key=api_key,
            api_base=f"{{api_base}}/anthropic",
            model=model,
        )

        self.agent = self._create_agent(max_steps)

    def _create_agent(self, max_steps: int) -> Agent:
        """Crea el agente con herramientas."""
        tools = [
            ReadTool(workspace_dir=str(self.workspace_dir)),
            WriteTool(workspace_dir=str(self.workspace_dir)),
            EditTool(workspace_dir=str(self.workspace_dir)),
            BashTool(),
        ]
        return Agent(
            llm_client=self.llm_client,
            system_prompt=self._get_system_prompt(),
            tools=tools,
            max_steps=max_steps,
            workspace_dir=str(self.workspace_dir),
        )

    def _get_system_prompt(self) -> str:
        return """Eres un agente especializado."""

    async def run(self, task: str) -> str:
        """Ejecuta una tarea."""
        self.agent.add_user_message(task)
        return await self.agent.run()


async def main():
    """Demo del agente."""
    API_KEY = os.getenv("MINIMAX_API_KEY", "tu-api-key")

    agent = {name.replace(" ", "").replace("-", "")}Agent(
        api_key=API_KEY,
        workspace_dir="./workspace",
    )

    result = await agent.run("Tu tarea aquí")
    print(result)


if __name__ == "__main__":
    asyncio.run(main())
'''

    # requirements.txt
    files["requirements.txt"] = '''# Dependencies
mini-agent>=0.1.0
httpx>=0.25.0
pydantic>=2.0.0

# Dev dependencies
pytest>=7.0.0
pytest-asyncio>=0.21.0
'''

    # README.md
    files["README.md"] = f'''# {name}

Agente MiniMax M2.1 - {name}

## Quick Start

```bash
# Instalar dependencias
pip install -r requirements.txt

# Configurar API key
export MINIMAX_API_KEY="tu-api-key"

# Ejecutar
python -m src.agent
```

## Estructura

```
{name.lower().replace(" ", "_")}/
├── config/
│   ├── config.yaml      # Configuración principal
│   └── system_prompt.md # Prompt del sistema
├── src/
│   └── agent.py         # Implementación del agente
├── tests/               # Tests
├── workspace/           # Archivos de trabajo
└── pyproject.toml       # Configuración del proyecto
```

## Configuración

Edita `config/config.yaml` para configurar:
- API key y endpoint
- Límites del agente
- Herramientas habilitadas

## Personalización

Modifica `_get_system_prompt()` en `src/agent.py` para personalizar
el comportamiento del agente.
'''

    # .env.example
    files[".env.example"] = '''# Environment Configuration
MINIMAX_API_KEY=your-api-key-here
'''

    # .gitignore
    files[".gitignore"] = '''# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
build/
develop-eggs/
dist/
downloads/
eggs/
.eggs/
lib/
lib64/
parts/
sdist/
var/
wheels/
*.egg-info/
.installed.cfg
*.egg

# Virtual Environment
venv/
ENV/
env/
.venv

# IDE
.vscode/
.idea/
*.swp
*.swo
*~
.DS_Store

# Configuración local
.env
config.local.yaml

# Workspace
workspace/*
!workspace/.gitkeep

# Logs
*.log
'''

    # Crear archivos
    for file_path, content in files.items():
        full_path = agent_dir / file_path
        full_path.parent.mkdir(parents=True, exist_ok=True)
        full_path.write_text(content, encoding='utf-8')
        print(f"   ✓ {file_path}")

    # Crear __init__.py
    (agent_dir / "src" / "__init__.py").write_text("", encoding='utf-8')
    (agent_dir / "tests" / "__init__.py").write_text("", encoding='utf-8')

    # Crear .gitkeep para workspace
    (agent_dir / "workspace" / ".gitkeep").write_text("", encoding='utf-8')

    print(f"\n✅ Agent '{name}' created successfully!")
    print(f"\n📋 Next steps:")
    print(f"   1. cd {agent_dir}")
    print(f"   2. pip install -r requirements.txt")
    print(f"   3. Edit config/config.yaml with your API key")
    print(f"   4. python -m src.agent")

    return agent_dir


def main():
    """CLI entry point."""
    parser = argparse.ArgumentParser(
        description="Inicializa un nuevo agente MiniMax"
    )
    parser.add_argument(
        "name",
        help="Nombre del agente",
    )
    parser.add_argument(
        "--output", "-o",
        default=".",
        help="Directorio de salida",
    )
    parser.add_argument(
        "--template", "-t",
        choices=["basic", "research", "code", "web"],
        default="basic",
        help="Template del agente",
    )
    parser.add_argument(
        "--with-mcp", "-m",
        action="store_true",
        help="Incluir configuración MCP",
    )

    args = parser.parse_args()

    create_agent_structure(
        name=args.name,
        output_dir=args.output,
        template=args.template,
        with_mcp=args.with_mcp,
    )


if __name__ == "__main__":
    main()
