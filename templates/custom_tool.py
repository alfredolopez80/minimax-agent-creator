"""
Custom Tool Template - MiniMax M2.1

Template para crear herramientas personalizadas.
"""

import asyncio
from typing import Dict, Any, Optional
from mini_agent.tools.base import Tool, ToolResult


class CustomToolTemplate(Tool):
    """
    Template base para herramientas personalizadas.

    Para crear una nueva herramienta:
    1. Hereda de Tool
    2. Implementa name, description, parameters
    3. Implementa execute()
    4. Opcionalmente implementa to_schema() o to_openai_schema()
    """

    def __init__(self, config: Dict[str, Any] = None):
        """
        Inicializa la herramienta.

        Args:
            config: Configuración opcional para la herramienta
        """
        self.config = config or {}
        self._setup()

    def _setup(self):
        """Configuración adicional de la herramienta."""
        pass

    @property
    def name(self) -> str:
        """Nombre de la herramienta (snake_case)."""
        return "custom_tool"

    @property
    def description(self) -> str:
        """Descripción de qué hace la herramienta."""
        return "Una herramienta personalizada para operaciones específicas."

    @property
    def parameters(self) -> Dict[str, Any]:
        """
        Esquema de parámetros (JSON Schema format).

        Returns:
            Dict con la estructura del esquema
        """
        return {
            "type": "object",
            "properties": {
                "input_param": {
                    "type": "string",
                    "description": "Descripción del parámetro de entrada",
                    "default": "default_value"
                },
                "optional_param": {
                    "type": "integer",
                    "description": "Parámetro opcional con valor por defecto",
                    "default": 10
                },
                "flag_param": {
                    "type": "boolean",
                    "description": "Parámetro booleano para flags",
                    "default": False
                }
            },
            "required": ["input_param"]
        }

    async def execute(
        self,
        input_param: str,
        optional_param: int = 10,
        flag_param: bool = False,
    ) -> ToolResult:
        """
        Ejecuta la herramienta.

        Args:
            input_param: Parámetro obligatorio
            optional_param: Parámetro opcional
            flag_param: Flag booleano

        Returns:
            ToolResult con el resultado
        """
        try:
            # Implementa la lógica aquí
            result = self._process(input_param, optional_param, flag_param)

            return ToolResult(
                success=True,
                content=result,
                error=None
            )

        except Exception as e:
            return ToolResult(
                success=False,
                content="",
                error=str(e)
            )

    def _process(
        self,
        input_param: str,
        optional_param: int,
        flag_param: bool,
    ) -> str:
        """
        Procesa la lógica de la herramienta.

        Args:
            input_param: Parámetro de entrada
            optional_param: Parámetro opcional
            flag_param: Flag

        Returns:
            Resultado del procesamiento
        """
        # Implementar lógica específica
        if flag_param:
            return f"Processing {input_param} with option {optional_param}"
        return f"Simple result for {input_param}"


# ============ Ejemplos de Herramientas Completas ============

class CalculatorTool(Tool):
    """Herramienta para operaciones matemáticas básicas."""

    @property
    def name(self) -> str:
        return "calculator"

    @property
    def description(self) -> str:
        return "Realiza operaciones matemáticas básicas: +, -, *, /, pow, sqrt, log"

    @property
    def parameters(self) -> Dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "operation": {
                    "type": "string",
                    "enum": ["add", "subtract", "multiply", "divide", "power", "sqrt", "log"],
                    "description": "Operación a realizar"
                },
                "a": {
                    "type": "number",
                    "description": "Primer operando"
                },
                "b": {
                    "type": "number",
                    "description": "Segundo operando (no requerido para sqrt, log)"
                }
            },
            "required": ["operation", "a"]
        }

    async def execute(
        self,
        operation: str,
        a: float,
        b: float = None,
    ) -> ToolResult:
        import math
        try:
            if operation == "add":
                result = a + b
            elif operation == "subtract":
                result = a - b
            elif operation == "multiply":
                result = a * b
            elif operation == "divide":
                if b == 0:
                    return ToolResult(success=False, error="División por cero")
                result = a / b
            elif operation == "power":
                result = a ** b
            elif operation == "sqrt":
                if a < 0:
                    return ToolResult(success=False, error="Raíz cuadrada de número negativo")
                result = math.sqrt(a)
            elif operation == "log":
                if a <= 0:
                    return ToolResult(success=False, error="Log de número no positivo")
                result = math.log(a)
            else:
                return ToolResult(success=False, error=f"Operación desconocida: {operation}")

            return ToolResult(success=True, content=str(result))
        except Exception as e:
            return ToolResult(success=False, error=str(e))


class DateTimeTool(Tool):
    """Herramienta para operaciones con fecha y hora."""

    @property
    def name(self) -> str:
        return "datetime_ops"

    @property
    def description(self) -> str:
        return "Obtiene fecha/hora actual, parsea fechas, calcula diferencias"

    @property
    def parameters(self) -> Dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "operation": {
                    "type": "string",
                    "enum": ["now", "parse", "format", "diff", "add"],
                    "description": "Operación a realizar"
                },
                "value": {
                    "type": "string",
                    "description": "Valor de fecha para parse/format/add"
                },
                "format": {
                    "type": "string",
                    "description": "Formato de salida (para format)"
                },
                "add_days": {
                    "type": "integer",
                    "description": "Días a agregar (para add)"
                }
            },
            "required": ["operation"]
        }

    async def execute(
        self,
        operation: str,
        value: str = None,
        format: str = "%Y-%m-%d %H:%M:%S",
        add_days: int = None,
    ) -> ToolResult:
        from datetime import datetime, timedelta
        try:
            if operation == "now":
                result = datetime.now().strftime(format)
            elif operation == "parse":
                parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
                result = parsed.strftime(format)
            elif operation == "format":
                parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
                result = parsed.strftime(format)
            elif operation == "diff":
                d1 = datetime.fromisoformat(value.replace("Z", "+00:00"))
                d2 = datetime.now()
                result = str((d2 - d1).days)
            elif operation == "add":
                d = datetime.fromisoformat(value.replace("Z", "+00:00"))
                result = (d + timedelta(days=add_days)).strftime(format)
            else:
                return ToolResult(success=False, error=f"Operación desconocida: {operation}")

            return ToolResult(success=True, content=result)
        except Exception as e:
            return ToolResult(success=False, error=str(e))


class APITool(Tool):
    """Herramienta para llamadas HTTP."""

    def __init__(self, base_url: str = None, default_headers: Dict = None):
        super().__init__()
        self.base_url = base_url
        self.default_headers = default_headers or {}

    @property
    def name(self) -> str:
        return "api_call"

    @property
    def description(self) -> str:
        return "Realiza llamadas HTTP a APIs REST"

    @property
    def parameters(self) -> Dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "method": {
                    "type": "string",
                    "enum": ["GET", "POST", "PUT", "DELETE", "PATCH"],
                    "description": "HTTP method"
                },
                "url": {
                    "type": "string",
                    "description": "Endpoint URL"
                },
                "headers": {
                    "type": "object",
                    "description": "Request headers"
                },
                "json": {
                    "type": "object",
                    "description": "JSON body para POST/PUT/PATCH"
                },
                "params": {
                    "type": "object",
                    "description": "Query parameters"
                }
            },
            "required": ["method", "url"]
        }

    async def execute(
        self,
        method: str,
        url: str,
        headers: Dict = None,
        json: Dict = None,
        params: Dict = None,
    ) -> ToolResult:
        import httpx
        try:
            full_headers = {**self.default_headers, **(headers or {})}

            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.request(
                    method,
                    url,
                    headers=full_headers,
                    json=json,
                    params=params,
                )

                return ToolResult(
                    success=response.status_code < 400,
                    content=f"Status: {response.status_code}\nBody: {response.text}",
                    error=f"HTTP {response.status_code}" if response.status_code >= 400 else None
                )
        except Exception as e:
            return ToolResult(success=False, error=str(e))


class FileSearchTool(Tool):
    """Herramienta para buscar archivos."""

    def __init__(self, workspace_dir: str = "./"):
        self.workspace_dir = workspace_dir

    @property
    def name(self) -> str:
        return "file_search"

    @property
    def description(self) -> str:
        return "Busca archivos por patrón, extensión o contenido"

    @property
    def parameters(self) -> Dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "pattern": {
                    "type": "string",
                    "description": "Patrón de búsqueda (glob o regex)"
                },
                "type": {
                    "type": "string",
                    "enum": ["file", "dir", "all"],
                    "description": "Tipo de búsqueda"
                },
                "content": {
                    "type": "string",
                    "description": "Buscar en contenido (opcional)"
                },
                "recursive": {
                    "type": "boolean",
                    "description": "Buscar recursivamente",
                    "default": True
                }
            },
            "required": ["pattern"]
        }

    async def execute(
        self,
        pattern: str,
        type: str = "all",
        content: str = None,
        recursive: bool = True,
    ) -> ToolResult:
        import glob
        import os
        from pathlib import Path

        try:
            results = []
            base = Path(self.workspace_dir)

            if recursive:
                search_pattern = "**/" + pattern
            else:
                search_pattern = pattern

            paths = list(base.glob(search_pattern))

            for path in paths:
                if type == "file" and not path.is_file():
                    continue
                if type == "dir" and not path.is_dir():
                    continue

                if content:
                    try:
                        text = path.read_text()
                        if content.lower() in text.lower():
                            results.append(str(path))
                    except Exception:
                        pass
                else:
                    results.append(str(path))

            return ToolResult(
                success=True,
                content="\n".join(results) if results else "No se encontraron archivos",
            )
        except Exception as e:
            return ToolResult(success=False, error=str(e))


# ============ Registro de Herramientas ============

def get_custom_tools(config: Dict[str, Any] = None) -> list:
    """
    Retorna lista de herramientas personalizadas.

    Args:
        config: Configuración global para las herramientas

    Returns:
        Lista de instancias de Tool
    """
    return [
        CalculatorTool(),
        DateTimeTool(),
        APITool(),
        FileSearchTool(),
        # Agregar herramientas custom aquí
    ]


# ============ Ejemplo de Uso ============

async def main():
    """Demuestra uso de herramientas personalizadas."""
    from mini_agent import LLMClient, Agent
    from mini_agent.tools import ReadTool, WriteTool

    # Crear herramientas
    custom_tools = get_custom_tools()

    # Usar en un agente
    tools = [
        ReadTool(workspace_dir="./workspace"),
        WriteTool(workspace_dir="./workspace"),
        *custom_tools,
    ]

    print("Herramientas personalizadas disponibles:")
    for tool in custom_tools:
        print(f"  - {tool.name}: {tool.description}")


if __name__ == "__main__":
    asyncio.run(main())
