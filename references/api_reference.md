# API Reference - MiniMax Agent

## LLMClient

### Constructor

```python
from mini_agent import LLMClient, LLMProvider

client = LLMClient(
    api_key: str,
    provider: LLMProvider = LLMProvider.ANTHROPIC,
    api_base: str = "https://api.minimax.io",
    model: str = "MiniMax-M2.1",
    retry_config: RetryConfig | None = None,
)
```

### Métodos

#### `generate()`

```python
async def generate(
    self,
    messages: list[Message],
    tools: list[Tool] = None,
    system_prompt: str = None,
    temperature: float = 1.0,
    max_tokens: int = 4096,
    stream: bool = True,
) -> LLMResponse:
    """
    Genera una respuesta del modelo.

    Args:
        messages: Lista de mensajes en la conversación
        tools: Lista de herramientas disponibles
        system_prompt: Prompt del sistema (opcional)
        temperature: Temperatura de generación (0-2)
        max_tokens: Máximo de tokens de salida
        stream: Habilitar streaming

    Returns:
        LLMResponse con contenido, tool calls, y uso de tokens
    """
```

#### Propiedades

| Propiedad | Tipo | Descripción |
|-----------|------|-------------|
| `api_key` | str | API key para autenticación |
| `api_base` | str | URL base del API |
| `model` | str | Nombre del modelo |
| `provider` | LLMProvider | Proveedor (ANTHROPIC u OPENAI) |

---

## Agent

### Constructor

```python
from mini_agent import Agent

agent = Agent(
    llm_client: LLMClient,
    system_prompt: str,
    tools: list[Tool],
    max_steps: int = 50,
    workspace_dir: str = "./workspace",
    token_limit: int = 80000,
)
```

### Métodos

#### `add_user_message()`

```python
def add_user_message(self, message: str) -> None:
    """Añade un mensaje del usuario al historial."""
```

#### `add_system_message()`

```python
def add_system_message(self, message: str) -> None:
    """Añade un mensaje del sistema al historial."""
```

#### `run()`

```python
async def run(self) -> str:
    """
    Ejecuta el loop del agente hasta completar la tarea.

    Returns:
        Contenido de la respuesta final

    Raises:
        AgentMaxStepsError: Si se alcanza max_steps
    """
```

#### `reset()`

```python
def reset(self) -> None:
    """Resetea el historial de mensajes del agente."""
```

### Propiedades

| Propiedad | Tipo | Descripción |
|-----------|------|-------------|
| `messages` | list[Message] | Historial de mensajes |
| `step_count` | int | Contador de pasos ejecutados |
| `is_complete` | bool | Si la tarea está completa |

---

## Tool Base Class

### Constructor

```python
from mini_agent.tools.base import Tool

class MyTool(Tool):
    def __init__(self, config: dict = None):
        self.config = config or {}
```

### Propiedades Abstractas

```python
@property
def name(self) -> str:
    """Nombre de la herramienta (snake_case)."""

@property
def description(self) -> str:
    """Descripción de qué hace la herramienta."""

@property
def parameters(self) -> dict:
    """Esquema JSON Schema de parámetros."""
```

### Métodos Abstractos

```python
async def execute(self, **kwargs) -> ToolResult:
    """Ejecuta la herramienta."""
```

### Métodos de Instancia

```python
def to_schema(self) -> dict:
    """Convierte a esquema Anthropic tool."""

def to_openai_schema(self) -> dict:
    """Convierte a esquema OpenAI function."""
```

---

## Built-in Tools

### ReadTool

```python
from mini_agent.tools import ReadTool

tool = ReadTool(workspace_dir: str)

result = await tool.execute(path: str)
# Result: ToolResult(success=True, content=file_content)
```

### WriteTool

```python
from mini_agent.tools import WriteTool

tool = WriteTool(workspace_dir: str)

result = await tool.execute(
    path: str,
    content: str,
    append: bool = False,
)
```

### EditTool

```python
from mini_agent.tools import EditTool

tool = EditTool(workspace_dir: str)

result = await tool.execute(
    file_path: str,
    old_string: str,
    new_string: str,
    replace_all: bool = False,
)
```

### BashTool

```python
from mini_agent.tools import BashTool

tool = BashTool()

# Ejecución simple
result = await tool.execute(command: str)

# Con timeout
result = await tool.execute(command: str, timeout: int)

# Background execution
result = await tool.execute(command: str, background: True)
# Returns: (process_id, stdout_reader)
```

### BashOutputTool

```python
from mini_agent.tools import BashOutputTool

tool = BashOutputTool()

result = await tool.execute(process_id: str)
```

### BashKillTool

```python
from mini_agent.tools import BashKillTool

tool = BashKillTool()

result = await tool.execute(process_id: str)
```

### SessionNoteTool

```python
from mini_agent.tools import SessionNoteTool

tool = SessionNoteTool(memory_file: str)

result = await tool.execute(
    content: str,
    category: str = "general",
)
```

### RecallNoteTool

```python
from mini_agent.tools import RecallNoteTool

tool = RecallNoteTool(memory_file: str)

result = await tool.execute(category: str)
```

---

## ToolResult

```python
from mini_agent.tools.base import ToolResult

result = ToolResult(
    success: bool,
    content: str = "",
    error: str | None = None,
)
```

---

## Config Classes

### Config

```python
from mini_agent.config import Config

config = Config.load(path: str)
# or
config = Config.from_dict(data: dict)
```

### Propiedades

| Propiedad | Tipo | Descripción |
|-----------|------|-------------|
| `api_key` | str | API key |
| `api_base` | str | URL base del API |
| `model` | str | Modelo a usar |
| `provider` | str | Proveedor LLM |
| `max_steps` | int | Pasos máximos |
| `workspace_dir` | str | Directorio de trabajo |
| `token_limit` | int | Límite de tokens |

---

## Retry Configuration

### RetryConfig

```python
from mini_agent.retry import RetryConfig, async_retry

config = RetryConfig(
    max_retries: int = 3,
    initial_delay: float = 1.0,
    max_delay: float = 60.0,
    exponential_base: float = 2.0,
)
```

---

## Exceptions

| Excepción | Descripción |
|-----------|-------------|
| `AgentMaxStepsError` | Se alcanzó max_steps |
| `ToolExecutionError` | Error en ejecución de herramienta |
| `LLMAPIError` | Error del API del LLM |
| `ConfigurationError` | Error de configuración |
| `AuthenticationError` | Error de autenticación |
| `RateLimitError` | Rate limit excedido |
| `TimeoutError` | Timeout en operación |

---

## Enums

### LLMProvider

```python
from mini_agent import LLMProvider

LLMProvider.ANTHROPIC  # "anthropic"
LLMProvider.OPENAI     # "openai"
```

---

## Message Schema

```python
class Message(BaseModel):
    role: str  # "system", "user", "assistant", "tool"
    content: str | list[dict]
    thinking: str | None = None
    tool_calls: list[ToolCall] | None = None
    tool_call_id: str | None = None
    name: str | None = None
```

---

## Usage Examples

### Ejemplo 1: Cliente Básico

```python
import asyncio
from mini_agent import LLMClient

async def main():
    client = LLMClient(
        api_key="tu-api-key",
        model="MiniMax-M2.1",
    )

    response = await client.generate(
        messages=[{"role": "user", "content": "Hola"}],
        max_tokens=100,
    )

    print(response.content)

asyncio.run(main())
```

### Ejemplo 2: Con Herramientas

```python
import asyncio
from mini_agent import LLMClient, Agent
from mini_agent.tools import ReadTool, WriteTool

async def main():
    client = LLMClient(api_key="tu-api-key")

    tools = [
        ReadTool(workspace_dir="./"),
        WriteTool(workspace_dir="./"),
    ]

    agent = Agent(
        llm_client=client,
        system_prompt="Eres un asistente útil.",
        tools=tools,
    )

    agent.add_user_message("Crea un archivo test.txt")
    result = await agent.run()
    print(result)

asyncio.run(main())
```
