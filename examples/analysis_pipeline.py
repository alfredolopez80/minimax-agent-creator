"""
Analysis Pipeline Example - MiniMax M2.1

Pipeline completo de análisis con múltiples etapas.
"""

import asyncio
from pathlib import Path
from typing import Dict, Any, Optional
from mini_agent import LLMClient, Agent
from mini_agent.tools import ReadTool, WriteTool, BashTool, EditTool


class AnalysisPipeline:
    """
    Pipeline de análisis multi-etapa.

    Fases:
    1. Research - Investigación del tema
    2. Analysis - Análisis profundo
    3. Synthesis - Síntesis de hallazgos
    4. Report - Generación de reporte final
    """

    def __init__(
        self,
        api_key: str,
        workspace_dir: str = "./analysis_workspace",
        api_base: str = "https://api.minimax.io",
        model: str = "MiniMax-M2.1",
    ):
        self.workspace_dir = Path(workspace_dir)
        self.workspace_dir.mkdir(parents=True, exist_ok=True)

        self.llm_client = LLMClient(
            api_key=api_key,
            api_base=f"{api_base}/anthropic",
            model=model,
        )

        # Archivos intermedios
        self.research_file = self.workspace_dir / "phase1_research.md"
        self.analysis_file = self.workspace_dir / "phase2_analysis.md"
        self.synthesis_file = self.workspace_dir / "phase3_synthesis.md"

    async def run(self, task: str) -> Dict[str, Any]:
        """
        Ejecuta el pipeline completo.

        Args:
            task: Tarea a analizar

        Returns:
            Diccionario con resultados de cada fase
        """
        print(f"🚀 Starting analysis pipeline: {task[:50]}...")

        # Fase 1: Research
        print("📚 Phase 1: Research")
        research_result = await self._phase_research(task)
        self._save_result(self.research_file, research_result)

        # Fase 2: Analysis
        print("🔍 Phase 2: Analysis")
        analysis_result = await self._phase_analysis(research_result)
        self._save_result(self.analysis_file, analysis_result)

        # Fase 3: Synthesis
        print("✨ Phase 3: Synthesis")
        synthesis_result = await self._phase_synthesis(analysis_result)
        self._save_result(self.synthesis_file, synthesis_result)

        # Fase 4: Report
        print("📝 Phase 4: Report Generation")
        report = await self._phase_report(synthesis_result)

        return {
            "task": task,
            "research": research_result,
            "analysis": analysis_result,
            "synthesis": synthesis_result,
            "report": report,
            "files": {
                "research": str(self.research_file),
                "analysis": str(self.analysis_file),
                "synthesis": str(self.synthesis_file),
            }
        }

    async def _phase_research(self, query: str) -> str:
        """Fase 1: Investigación del tema."""
        agent = self._create_agent(
            system_prompt="""Eres un investigador exhaustivo.

## Tu Objetivo
Investigar un tema profundamente, identificando:
- Definiciones y conceptos clave
- Fuentes primarias y secundarias
- Perspectivas y enfoques múltiples
- Controversias y debates actuales

## Metodología
1. Identificar conceptos fundamentales
2. Buscar fuentes confiables
3. Sintetizar perspectivas
4. Documentar hallazgos

## Output
- Resumen ejecutivo del tema
- Conceptos clave identificados
- Fuentes consultadas
- Áreas de incertidumbre""",
            max_steps=50,
        )

        agent.add_user_message(f"""
        Investiga exhaustivamente el siguiente tema:

        {query}

        Proporciona un análisis completo que incluya:
        1. Resumen ejecutivo (3-4 oraciones)
        2. Conceptos clave
        3. Perspectivas diferentes
        4. Fuentes principales
        5. Preguntas abiertas o debates
        """)
        return await agent.run()

    async def _phase_analysis(self, context: str) -> str:
        """Fase 2: Análisis profundo."""
        agent = self._create_agent(
            system_prompt="""Eres un analista riguroso.

## Tu Objetivo
Analizar información de forma profunda, identificando:
- Patrones y tendencias
- Inconsistencias y gaps
- Implicaciones y consecuencias
- Relationships entre conceptos

## Enfoque
- Piensa críticamente sobre la información
- Identifica fortalezas y debilidades de argumentos
- Conecta ideas de formas no obvias
- Cuantifica cuando sea posible

## Output
- Patrones identificados
- Análisis de calidad de fuentes
- Gaps de información
- Hipótesis y predicciones""",
            max_steps=50,
        )

        agent.add_user_message(f"""
        Analiza en profundidad la siguiente información de investigación:

        {context}

        Tu análisis debe incluir:
        1. Patrones y tendencias identificados
        2. Fortalezas y debilidades de la información
        3. Gaps o información faltante
        4. Implicaciones de los hallazgos
        5. Conexiones con otros campos o conceptos
        """)
        return await agent.run()

    async def _phase_synthesis(self, context: str) -> str:
        """Fase 3: Síntesis de hallazgos."""
        agent = self._create_agent(
            system_prompt="""Eres un sintetizador experto.

## Tu Objetivo
Combinar múltiples perspectivas en una síntesis coherente que:
- Identifique consensos
- Reconozca desacuerdos
- Proporcione claridad sobre temas complejos
- Genere insights nuevos

## Metodología
- Buscar puntos en común
- Explicar divergencias
- Generar síntesis que va más allá de las partes
- Proponer frameworks o modelos

## Output
- Síntesis integrada
- Consensos identificados
- Áreas de desacuerdo
- Nuevas perspectivas o insights""",
            max_steps=50,
        )

        agent.add_user_message(f"""
        Sintetiza el siguiente análisis:

        {context}

        Genera:
        1. Síntesis integrada (resumen de hallazgos clave)
        2. Consensos y desacuerdos
        3. Nuevo framework o perspectiva (si aplica)
        4. Recomendaciones derivadas
        """)
        return await agent.run()

    async def _phase_report(self, context: str) -> str:
        """Fase 4: Generación de reporte final."""
        agent = self._create_agent(
            system_prompt="""Eres un redactor técnico profesional.

## Tu Objetivo
Producir reportes claros, bien estructurados y accionables.

## Estructura de Reporte
1. Executive Summary
2. Hallazgos Principales
3. Análisis Detallado
4. Recomendaciones
5. Apéndices (fuentes, metodología)

## Principios
- Claridad sobre brevedad
- Estructura visual clara
- Datos respaldan conclusiones
- Accionable y práctico""",
            max_steps=50,
        )

        agent.add_user_message(f"""
        Genera un reporte final estructurado basado en:

        {context}

        Estructura el reporte como un documento profesional con:
        1. Título descriptivo
        2. Executive Summary (máximo 200 palabras)
        3. Hallazgos Principales (bullet points)
        4. Análisis Detallado (secciones por tema)
        5. Recomendaciones Prácticas
        6. Fuentes y Metodología
        """)
        result = await agent.run()

        # Guardar reporte final
        output_file = self.workspace_dir / "final_report.md"
        self._save_result(output_file, result)

        return result

    def _create_agent(
        self,
        system_prompt: str,
        max_steps: int = 50,
    ) -> Agent:
        """Crea un agente para una fase específica."""
        tools = [
            ReadTool(workspace_dir=str(self.workspace_dir)),
            WriteTool(workspace_dir=str(self.workspace_dir)),
            EditTool(workspace_dir=str(self.workspace_dir)),
            BashTool(),
        ]
        return Agent(
            llm_client=self.llm_client,
            system_prompt=system_prompt,
            tools=tools,
            max_steps=max_steps,
            workspace_dir=str(self.workspace_dir),
        )

    def _save_result(self, file: Path, content: str):
        """Guarda un resultado en archivo."""
        file.write_text(content, encoding='utf-8')
        print(f"  📄 Saved: {file.name}")


class MultiSourceAnalysisPipeline(AnalysisPipeline):
    """
    Pipeline que analiza múltiples fuentes en paralelo.
    """

    async def run_multi_source(
        self,
        task: str,
        sources: list[str],
    ) -> Dict[str, Any]:
        """
        Ejecuta análisis en paralelo de múltiples fuentes.

        Args:
            task: Tarea común
            sources: Lista de fuentes a analizar

        Returns:
            Resultados de cada fuente + análisis cruzado
        """
        print(f"🚀 Starting multi-source analysis: {task}")
        print(f"📊 Sources: {len(sources)}")

        # Análisis paralelo de cada fuente
        results = await asyncio.gather(*[
            self._analyze_source(task, source)
            for source in sources
        ])

        # Combinar resultados
        combined = "\n\n".join([
            f"=== Fuente: {s['source']} ===\n{s['analysis']}"
            for s in results
        ])

        # Análisis cruzado
        cross_analysis = await self._cross_analysis(task, results)

        return {
            "task": task,
            "source_analyses": results,
            "cross_analysis": cross_analysis,
        }

    async def _analyze_source(self, task: str, source: str) -> Dict[str, str]:
        """Analiza una fuente específica."""
        agent = self._create_agent(
            system_prompt="Eres un analista especializado en evaluar fuentes.",
            max_steps=30,
        )

        agent.add_user_message(f"""
        Tarea: {task}
        Fuente: {source}

        Analiza:
        1. Relevancia de la fuente para la tarea
        2. Calidad y credibilidad
        3. Información clave encontrada
        4. Limitaciones de la fuente
        """)
        return {
            "source": source,
            "analysis": await agent.run(),
        }

    async def _cross_analysis(
        self,
        task: str,
        results: list[Dict],
    ) -> str:
        """Análisis cruzado de múltiples fuentes."""
        agent = self._create_agent(
            system_prompt="""Eres un experto en síntesis multi-fuente.

Compara y contrasta información de múltiples fuentes.""",
            max_steps=50,
        )

        combined = "\n\n".join([
            f"=== {r['source']} ===\n{r['analysis']}"
            for r in results
        ])

        agent.add_user_message(f"""
        Realiza un análisis cruzado de las siguientes fuentes:

        {combined}

        Identifica:
        1. Consensos entre fuentes
        2. Contradicciones o divergencias
        3. Patrones comunes
        4. Valor único de cada fuente
        5. Síntesis final integrada
        """)
        return await agent.run()


# ============ Usage Examples ============

async def main():
    """Ejemplos de uso del pipeline."""
    import os

    API_KEY = os.getenv("MINIMAX_API_KEY", "tu-api-key-aqui")

    # Pipeline básico
    pipeline = AnalysisPipeline(
        api_key=API_KEY,
        workspace_dir="./analysis_output",
    )

    result = await pipeline.run(
        "Impacto de la inteligencia artificial en el mercado laboral 2024"
    )

    print("\n" + "="*60)
    print("FINAL REPORT PREVIEW")
    print("="*60)
    print(result["report"][:1000] + "...")

    # Pipeline multi-fuente
    multi_pipeline = MultiSourceAnalysisPipeline(
        api_key=API_KEY,
        workspace_dir="./multi_source_output",
    )

    sources = [
        "https://www.mckinsey.com/capabilities/people-analytics/our-insights",
        "https://www.weforum.org/agenda/2024/01/future-of-jobs-2024/",
        "https://www.pwc.com/gx/en/issues/ceo-agenda/future-of-work.html",
    ]

    multi_result = await multi_pipeline.run_multi_source(
        "Tendencias en inteligencia artificial generativa",
        sources=sources,
    )

    print("\n" + "="*60)
    print("CROSS-ANALYSIS PREVIEW")
    print("="*60)
    print(multi_result["cross_analysis"][:500] + "...")


if __name__ == "__main__":
    asyncio.run(main())
