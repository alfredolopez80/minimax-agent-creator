"""
Research Agent Template - MiniMax M2.1

Agente especializado en investigación y análisis de información.
"""

import asyncio
from pathlib import Path
from typing import Optional
from mini_agent import LLMClient, Agent
from mini_agent.tools import (
    ReadTool, WriteTool, BashTool,
    SessionNoteTool, RecallNoteTool
)


class ResearchAgent:
    """
    Agente de investigación con memoria persistente.

    Características:
    - Búsqueda y análisis de información
    - Memoria de sesión para contexto prolongado
    - Generación de reportes estructurados
    """

    def __init__(
        self,
        api_key: str,
        workspace_dir: str = "./workspace",
        api_base: str = "https://api.minimax.io",
        model: str = "MiniMax-M2.1",
        max_steps: int = 100,
        token_limit: int = 80000,
    ):
        self.workspace_dir = Path(workspace_dir)
        self.workspace_dir.mkdir(parents=True, exist_ok=True)

        self.llm_client = LLMClient(
            api_key=api_key,
            api_base=f"{api_base}/anthropic",
            model=model,
        )

        self.agent = self._create_agent(max_steps, token_limit)

    def _create_agent(
        self, max_steps: int, token_limit: int
    ) -> Agent:
        """Crea el agente con herramientas de investigación."""
        memory_file = self.workspace_dir / ".research_memory.json"

        tools = [
            ReadTool(workspace_dir=str(self.workspace_dir)),
            WriteTool(workspace_dir=str(self.workspace_dir)),
            BashTool(),
            SessionNoteTool(memory_file=str(memory_file)),
            RecallNoteTool(memory_file=str(memory_file)),
        ]

        return Agent(
            llm_client=self.llm_client,
            system_prompt=self._get_system_prompt(),
            tools=tools,
            max_steps=max_steps,
            workspace_dir=str(self.workspace_dir),
            token_limit=token_limit,
        )

    def _get_system_prompt(self) -> str:
        return """Eres un agente de investigación especializado en analizar temas complejos
y sintetizar información de múltiples fuentes.

## Tu Metodología

1. **Identificación de Fuentes**
   - Busca fuentes primarias y confiables
   - Prioriza documentación oficial y papers
   - Verifica la actualidad de la información

2. **Análisis Cruzado**
   - Compara información de múltiples fuentes
   - Identifica consensos y desacuerdos
   - Documenta las fuentes utilizadas

3. **Síntesis de Hallazgos**
   - Resume puntos clave en bullet points
   - Identifica patrones y tendencias
   - Proporciona conclusiones basadas en evidencia

## Restricciones

- Solo usa fuentes verificables y citables
- Indica claramente cuando hay incertidumbre
- No inventes información; si no la tienes, dilo
- Prefiere datos cuantitativos cuando estén disponibles

## Formato de Respuesta

Para reportes:
- Executive Summary (2-3 oraciones)
- Hallazgos Principales
- Análisis Detallado por tema
- Fuentes Consultadas
- Recomendaciones (si aplica)

## Comportamiento

- Sé exhaustivo pero organizado
- Usa estructura clara con headers
- Incluye ejemplos concretos cuando sea útil
- Mantén objectivity en el análisis"""

    async def research(
        self,
        query: str,
        output_file: Optional[str] = None,
    ) -> str:
        """
        Ejecuta una investigación sobre el tema dado.

        Args:
            query: Tema o pregunta a investigar
            output_file: Path opcional para guardar el reporte

        Returns:
            Reporte de investigación completo
        """
        self.agent.add_user_message(
            f"Realiza una investigación exhaustiva sobre:\n\n{query}\n\n"
            "Genera un reporte estructurado con hallazgos, fuentes y conclusiones."
        )

        result = await self.agent.run()

        if output_file:
            output_path = self.workspace_dir / output_file
            await WriteTool(workspace_dir=str(self.workspace_dir)).execute(
                path=str(output_path),
                content=f"# Investigación: {query}\n\n{result}"
            )

        return result

    async def compare_topics(self, topics: list[str]) -> str:
        """
        Compara múltiples temas o perspectivas.

        Args:
            topics: Lista de temas a comparar

        Returns:
            Análisis comparativo
        """
        comparison_prompt = f"""
        Compara y analiza los siguientes temas:

        {chr(10).join(f'- {t}' for t in topics)}

        Estructura tu análisis en:
        1. Tabla comparativa de características
        2. Análisis de similitudes
        3. Análisis de diferencias
        4. Conclusiones y recomendaciones
        """
        self.agent.add_user_message(comparison_prompt)
        return await self.agent.run()

    async def summarize_document(self, file_path: str) -> str:
        """
        Resume un documento existente.

        Args:
            file_path: Path al documento a resumir

        Returns:
            Resumen estructurado
        """
        read_tool = ReadTool(workspace_dir=str(self.workspace_dir))
        result = await read_tool.execute(path=file_path)

        self.agent.add_user_message(
            f"Resume el siguiente documento de forma estructurada:\n\n{result.content}"
        )
        return await self.agent.run()


# ============ Usage Example ============

async def main():
    """Ejemplo de uso del ResearchAgent."""
    import os

    API_KEY = os.getenv("MINIMAX_API_KEY", "tu-api-key-aqui")

    agent = ResearchAgent(
        api_key=API_KEY,
        workspace_dir="./research_workspace",
        max_steps=100,
    )

    # Investigación simple
    result = await agent.research(
        query="Latest developments in quantum computing 2024",
        output_file="quantum_computing_report.md"
    )
    print("Research result:")
    print(result[:500] + "..." if len(result) > 500 else result)

    # Comparación de temas
    comparison = await agent.compare_topics([
        "Python vs JavaScript for backend development",
        "React vs Vue for frontend",
        "SQL vs NoSQL databases"
    ])
    print("\nComparison result:")
    print(comparison)


if __name__ == "__main__":
    asyncio.run(main())
