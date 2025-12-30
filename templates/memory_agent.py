"""
Memory Agent Template - MiniMax M2.1

Agente especializado en memoria persistente y contexto prolongado.
"""

import asyncio
import json
from pathlib import Path
from typing import Dict, Any, Optional, List
from datetime import datetime
from mini_agent import LLMClient, Agent
from mini_agent.tools import ReadTool, WriteTool, BashTool
from mini_agent.tools.base import Tool, ToolResult


class MemoryManager:
    """
    Gestor de memoria persistente para agentes.

    Almacena:
    - Notas de sesión
    - Contexto del usuario
    - Preferencias
    - Historial de tareas
    - Conocimiento acumulado
    """

    def __init__(self, memory_file: str):
        """
        Inicializa el gestor de memoria.

        Args:
            memory_file: Path al archivo JSON de memoria
        """
        self.memory_file = Path(memory_file)
        self.memory_file.parent.mkdir(parents=True, exist_ok=True)
        self._ensure_file_exists()

    def _ensure_file_exists(self):
        """Crea el archivo de memoria si no existe."""
        if not self.memory_file.exists():
            self._save({
                "version": "1.0",
                "created_at": datetime.now().isoformat(),
                "notes": [],
                "user_context": {},
                "preferences": {},
                "task_history": [],
                "knowledge_base": [],
            })

    def _load(self) -> Dict[str, Any]:
        """Carga la memoria desde archivo."""
        try:
            with open(self.memory_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception:
            return {}

    def _save(self, data: Dict[str, Any]):
        """Guarda la memoria en archivo."""
        with open(self.memory_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

    # ============ Notas ============

    def add_note(
        self,
        content: str,
        category: str = "general",
        tags: List[str] = None,
        metadata: Dict = None,
    ) -> str:
        """
        Añade una nota a la memoria.

        Args:
            content: Contenido de la nota
            category: Categoría de la nota
            tags: Tags para la nota
            metadata: Metadata adicional

        Returns:
            ID de la nota creada
        """
        data = self._load()
        note_id = f"note_{datetime.now().strftime('%Y%m%d%H%M%S')}"

        note = {
            "id": note_id,
            "content": content,
            "category": category,
            "tags": tags or [],
            "metadata": metadata or {},
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat(),
        }

        data["notes"].append(note)
        self._save(data)

        return note_id

    def get_notes(
        self,
        category: str = None,
        tags: List[str] = None,
        limit: int = 50,
    ) -> List[Dict]:
        """
        Recupera notas de la memoria.

        Args:
            category: Filtrar por categoría
            tags: Filtrar por tags
            limit: Máximo número de notas

        Returns:
            Lista de notas
        """
        data = self._load()
        notes = data.get("notes", [])

        # Filtrar
        if category:
            notes = [n for n in notes if n.get("category") == category]
        if tags:
            notes = [n for n in notes if any(t in n.get("tags", []) for t in tags)]

        return notes[:limit]

    def search_notes(self, query: str) -> List[Dict]:
        """
        Busca en el contenido de las notas.

        Args:
            query: Query de búsqueda

        Returns:
            Notas que coinciden con la búsqueda
        """
        data = self._load()
        query_lower = query.lower()

        return [
            n for n in data.get("notes", [])
            if query_lower in n.get("content", "").lower()
            or query_lower in n.get("category", "").lower()
            or any(query_lower in t.lower() for t in n.get("tags", []))
        ]

    # ============ Contexto de Usuario ============

    def set_user_context(self, key: str, value: Any):
        """Establece información del contexto del usuario."""
        data = self._load()
        data["user_context"][key] = {
            "value": value,
            "updated_at": datetime.now().isoformat(),
        }
        self._save(data)

    def get_user_context(self, key: str = None) -> Dict:
        """
        Recupera el contexto del usuario.

        Args:
            key: Clave específica (None para todo el contexto)

        Returns:
            Valor del contexto
        """
        data = self._load()
        context = data.get("user_context", {})

        if key:
            return context.get(key, {}).get("value")
        return context

    # ============ Preferencias ============

    def set_preference(self, key: str, value: Any):
        """Establece una preferencia."""
        data = self._load()
        data["preferences"][key] = {
            "value": value,
            "updated_at": datetime.now().isoformat(),
        }
        self._save(data)

    def get_preference(self, key: str, default: Any = None) -> Any:
        """Recupera una preferencia."""
        data = self._load()
        return data.get("preferences", {}).get(key, {}).get("value", default)

    # ============ Historial de Tareas ============

    def add_task(self, task: str, result: str = None, status: str = "completed"):
        """
        Registra una tarea completada.

        Args:
            task: Descripción de la tarea
            result: Resultado de la tarea
            status: Estado de la tarea
        """
        data = self._load()
        data["task_history"].append({
            "task": task,
            "result": result,
            "status": status,
            "completed_at": datetime.now().isoformat(),
        })
        self._save(data)

    def get_task_history(self, limit: int = 20) -> List[Dict]:
        """Recupera el historial de tareas."""
        data = self._load()
        return data.get("task_history", [])[-limit:]

    # ============ Base de Conocimiento ============

    def add_knowledge(
        self,
        topic: str,
        facts: List[str],
        source: str = None,
    ):
        """
        Añade conocimiento adquirido.

        Args:
            topic: Tema del conocimiento
            facts: Lista de hechos
            source: Fuente del conocimiento
        """
        data = self._load()
        data["knowledge_base"].append({
            "topic": topic,
            "facts": facts,
            "source": source,
            "learned_at": datetime.now().isoformat(),
        })
        self._save(data)

    def get_knowledge(self, topic: str = None) -> List[Dict]:
        """
        Recupera conocimiento.

        Args:
            topic: Filtrar por tema (None para todo)

        Returns:
            Conocimiento relevante
        """
        data = self._load()
        knowledge = data.get("knowledge_base", [])

        if topic:
            knowledge = [k for k in knowledge if topic.lower() in k.get("topic", "").lower()]

        return knowledge

    def summarize_knowledge(self) -> str:
        """Genera un resumen de la base de conocimiento."""
        knowledge = self._load().get("knowledge_base", [])

        if not knowledge:
            return "No hay conocimiento acumulado."

        topics = set(k.get("topic") for k in knowledge)
        return f"Conocimiento en {len(topics)} temas, {len(knowledge)} entries"


class MemoryAgent:
    """
    Agente con sistema de memoria avanzado.

    Características:
    - Memoria persistente entre sesiones
    - Contexto de usuario acumulativo
    - Historial de tareas
    - Base de conocimiento creciente
    """

    def __init__(
        self,
        api_key: str,
        workspace_dir: str = "./workspace",
        memory_file: str = None,
        api_base: str = "https://api.minimax.io",
        model: str = "MiniMax-M2.1",
        max_steps: int = 50,
    ):
        self.workspace_dir = Path(workspace_dir)
        self.workspace_dir.mkdir(parents=True, exist_ok=True)

        # Archivo de memoria
        if memory_file is None:
            memory_file = str(self.workspace_dir / ".agent_memory.json")

        self.memory_manager = MemoryManager(memory_file)

        self.llm_client = LLMClient(
            api_key=api_key,
            api_base=f"{api_base}/anthropic",
            model=model,
        )

        self.agent = self._create_agent(max_steps)

    def _create_agent(self, max_steps: int) -> Agent:
        """Crea el agente con herramientas de memoria."""
        tools = [
            ReadTool(workspace_dir=str(self.workspace_dir)),
            WriteTool(workspace_dir=str(self.workspace_dir)),
            BashTool(),
            SessionMemoryTool(self.memory_manager),
            RecallMemoryTool(self.memory_manager),
            KnowledgeBaseTool(self.memory_manager),
        ]

        return Agent(
            llm_client=self.llm_client,
            system_prompt=self._get_system_prompt(),
            tools=tools,
            max_steps=max_steps,
            workspace_dir=str(self.workspace_dir),
        )

    def _get_system_prompt(self) -> str:
        # Obtener contexto del usuario
        user_context = self.memory_manager.get_user_context()

        context_str = ""
        if user_context:
            context_str = "\n## Contexto del Usuario\n"
            for key, value in user_context.items():
                context_str += f"- **{key}**: {value}\n"

        return f"""Eres un agente de IA con memoria persistente.

Tu característica principal es recordar información entre sesiones
y construir conocimiento acumulativo.

## Tu Comportamiento

1. **Recuerda Todo**
   - Guarda información importante en memoria
   - Recupera contexto de sesiones anteriores
   - Construye sobre conocimiento previo

2. **Aprende Continuamente**
   - Añade nuevos hechos a tu base de conocimiento
   - Corrige malentendidos cuando los detectes
   - Mejora con cada interacción

3. **Personaliza la Experiencia**
   - Adapta respuestas al contexto del usuario
   - Respeta preferencias establecidas
   - Anticipa necesidades basándote en el historial

{context_str}

## Memoria

Tienes acceso a herramientas de memoria:
- `memory_save`: Guarda información importante
- `memory_recall`: Recupera información
- `knowledge_add`: Añade conocimiento
- `knowledge_query`: Consulta conocimiento

## Ejemplo de Flujo de Trabajo

1. Usuario hace una petición
2. Recuperas contexto relevante de memoria
3. Ejecutas la tarea
4. Guardas resultados importantes en memoria
5. Añades nuevo conocimiento si aplica"""


# ============ Herramientas de Memoria ============

class SessionMemoryTool(Tool):
    """Tool para guardar en memoria de sesión."""

    def __init__(self, memory_manager: MemoryManager):
        self.mm = memory_manager

    @property
    def name(self) -> str:
        return "memory_save"

    @property
    def description(self) -> str:
        return "Guarda información importante en la memoria persistente del agente"

    @property
    def parameters(self) -> Dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "content": {
                    "type": "string",
                    "description": "Contenido a guardar"
                },
                "category": {
                    "type": "string",
                    "description": "Categoría de la nota",
                    "default": "general"
                },
                "tags": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Tags para la nota"
                }
            },
            "required": ["content"]
        }

    async def execute(
        self,
        content: str,
        category: str = "general",
        tags: List[str] = None,
    ) -> ToolResult:
        try:
            note_id = self.mm.add_note(content, category, tags)
            return ToolResult(
                success=True,
                content=f"Guardado en memoria (ID: {note_id})"
            )
        except Exception as e:
            return ToolResult(success=False, error=str(e))


class RecallMemoryTool(Tool):
    """Tool para recuperar de memoria de sesión."""

    def __init__(self, memory_manager: MemoryManager):
        self.mm = memory_manager

    @property
    def name(self) -> str:
        return "memory_recall"

    @property
    def description(self) -> str:
        return "Recupera información de la memoria persistente"

    @property
    def parameters(self) -> Dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "Buscar en el contenido de notas"
                },
                "category": {
                    "type": "string",
                    "description": "Filtrar por categoría"
                },
                "limit": {
                    "type": "integer",
                    "description": "Máximo número de notas",
                    "default": 10
                }
            },
            "required": ["query"]
        }

    async def execute(
        self,
        query: str,
        category: str = None,
        limit: int = 10,
    ) -> ToolResult:
        try:
            notes = self.mm.search_notes(query)
            if category:
                notes = [n for n in notes if n.get("category") == category]
            notes = notes[:limit]

            if not notes:
                return ToolResult(success=True, content="No se encontraron notas")

            formatted = "\n\n".join([
                f"[{n['category']}] {n['content']}"
                for n in notes
            ])

            return ToolResult(success=True, content=formatted)
        except Exception as e:
            return ToolResult(success=False, error=str(e))


class KnowledgeBaseTool(Tool):
    """Tool para acceder a la base de conocimiento."""

    def __init__(self, memory_manager: MemoryManager):
        self.mm = memory_manager

    @property
    def name(self) -> str:
        return "knowledge_query"

    @property
    def description(self) -> str:
        return "Consulta la base de conocimiento del agente"

    @property
    def parameters(self) -> Dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "topic": {
                    "type": "string",
                    "description": "Tema a buscar"
                },
                "get_summary": {
                    "type": "boolean",
                    "description": "Obtener resumen de todo el conocimiento",
                    "default": False
                }
            },
            "required": ["topic"]
        }

    async def execute(
        self,
        topic: str = None,
        get_summary: bool = False,
    ) -> ToolResult:
        try:
            if get_summary:
                result = self.mm.summarize_knowledge()
            else:
                knowledge = self.mm.get_knowledge(topic)
                if not knowledge:
                    return ToolResult(success=True, content="No hay conocimiento sobre este tema")

                result = "\n\n".join([
                    f"Tema: {k['topic']}\nHechos: {', '.join(k['facts'])}"
                    for k in knowledge
                ])

            return ToolResult(success=True, content=result)
        except Exception as e:
            return ToolResult(success=False, error=str(e))


# ============ Usage Example ============

async def main():
    """Ejemplo de uso del MemoryAgent."""
    import os

    API_KEY = os.getenv("MINIMAX_API_KEY", "tu-api-key-aqui")

    agent = MemoryAgent(
        api_key=API_KEY,
        workspace_dir="./memory_workspace",
    )

    # Guardar información importante
    agent.memory_manager.set_user_context("name", "Alfredo")
    agent.memory_manager.set_preference("language", "Spanish")
    agent.memory_manager.set_preference("detail_level", "comprehensive")

    # Añadir conocimiento
    agent.memory_manager.add_knowledge(
        topic="MiniMax M2.1",
        facts=[
            "API compatible con Anthropic",
            "Soporta interleaved thinking",
            "Modelo de razonamiento extenso"
        ],
        source="Documentación oficial"
    )

    # Ejecutar tarea con contexto
    agent.agent.add_user_message("""
    Crea un resumen de los conceptos clave de MiniMax
    usando el conocimiento que tienes almacenado.
    """)
    result = await agent.agent.run()
    print("Result with memory:")
    print(result)


if __name__ == "__main__":
    asyncio.run(main())
