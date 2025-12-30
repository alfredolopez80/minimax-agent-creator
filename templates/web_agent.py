"""
Web Agent Template - MiniMax M2.1

Agente especializado en scraping y extracción web.
"""

import asyncio
from pathlib import Path
from typing import Optional, Dict, Any, List
from mini_agent import LLMClient, Agent
from mini_agent.tools import ReadTool, WriteTool, BashTool


class WebAgent:
    """
    Agente de web scraping y extracción de datos.

    Características:
    - Scraping de páginas web
    - Extracción de datos estructurados
    - Búsqueda de información
    - Resumen de contenido
    """

    def __init__(
        self,
        api_key: str,
        workspace_dir: str = "./workspace",
        api_base: str = "https://api.minimax.io",
        model: str = "MiniMax-M2.1",
        max_steps: int = 30,
        rate_limit_delay: float = 1.0,
    ):
        self.workspace_dir = Path(workspace_dir)
        self.workspace_dir.mkdir(parents=True, exist_ok=True)
        self.rate_limit_delay = rate_limit_delay

        self.llm_client = LLMClient(
            api_key=api_key,
            api_base=f"{api_base}/anthropic",
            model=model,
        )

        self.agent = self._create_agent(max_steps)

    def _create_agent(self, max_steps: int) -> Agent:
        """Crea el agente con herramientas web."""
        tools = [
            ReadTool(workspace_dir=str(self.workspace_dir)),
            WriteTool(workspace_dir=str(self.workspace_dir)),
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
        return """Eres un agente especializado en extracción y análisis de contenido web.

## Principios

1. **Ética en Scraping**
   - Respeta robots.txt
   - No sobrecargar servidores
   - Usa rate limiting apropiado
   - Identifícate cuando sea necesario

2. **Calidad de Datos**
   - Verifica la información extraída
   - Maneja contenido malformado
   - Detecta y reporta errores

3. **Organización**
   - Almacena datos de forma estructurada
   - Usa formatos estándar (JSON, CSV, Markdown)
   - Documenta las fuentes

## Capacidades

- Scraping de páginas HTML
- Extracción de datos estructurados
- Búsqueda de información específica
- Resumen de contenido largo
- Análisis comparativo de fuentes

## Output Formats

### Para datos estructurados:
```json
{
  "field": "value",
  "source": "url",
  "extracted_at": "timestamp"
}
```

### Para reportes:
```markdown
# Topic Analysis

## Summary
...

## Key Findings
- ...

## Sources
- [1] url
- [2] url

## Methodology
...
```

## Restricciones

- No violar términos de servicio
- No extraer información personal sin consentimiento
- No causar daño al servidor objetivo
- Respetar copyright y licencias"""


class WebSearchAgent(WebAgent):
    """
    Agente especializado en búsqueda web.
    """

    def _get_system_prompt(self) -> str:
        return super()._get_system_prompt() + """

## Búsqueda Efectiva

1. **Query Construction**
   - Keywords específicos
   - Fechas para contenido reciente
   - Sites específicos cuando aplique
   - Operadores avanzados (site:, inurl:, etc.)

2. **Evaluación de Resultados**
   - Authority de la fuente
   - Actualidad del contenido
   - Relevancia al query
   - Posibles biases

3. **Verificación**
   - Cross-reference con otras fuentes
   - Verificar claims importantes
   - Distinguir opinión de hecho
"""

    async def search_and_summarize(
        self,
        query: str,
        num_results: int = 5,
        output_format: str = "markdown",
    ) -> str:
        """
        Busca información y resume hallazgos.

        Args:
            query: Query de búsqueda
            num_results: Número de resultados a considerar
            output_format: Formato de salida (markdown, json, csv)

        Returns:
            Resumen de la búsqueda
        """
        self.agent.add_user_message(f"""
        Realiza una búsqueda sobre: "{query}"

        Requisitos:
        1. Busca {num_results} fuentes relevantes
        2. Evalúa credibility de cada fuente
        3. Extrae información clave
        4. Sintetiza en un {output_format} estructurado

        Formato de salida:
        - Resumen ejecutivo (2-3 oraciones)
        - Hallazgos principales con fuentes
        - Conclusiones
        """)
        return await self.agent.run()

    async def competitive_analysis(
        self,
        competitors: List[str],
        aspects: List[str] = None,
    ) -> str:
        """
        Análisis competitivo de múltiples productos/servicios.

        Args:
            competitors: Lista de competidores a analizar
            aspects: Aspectos a comparar

        Returns:
            Análisis comparativo
        """
        if aspects is None:
            aspects = ["pricing", "features", "pros", "cons"]

        prompt = f"""
        Realiza un análisis competitivo de:

        Competidores: {', '.join(competitors)}

        Aspectos a evaluar: {', '.join(aspects)}

        Formato:
        1. Tabla comparativa
        2. Análisis por aspecto
        3. Recomendaciones según caso de uso
        """
        self.agent.add_user_message(prompt)
        return await self.agent.run()


class DataExtractionAgent(WebAgent):
    """
    Agente especializado en extracción de datos estructurados.
    """

    def _get_system_prompt(self) -> str:
        return super()._get_system_prompt() + """

## Extracción de Datos

1. **Identificación de Schema**
   - Analiza la estructura del contenido
   - Identifica entidades y atributos
   - Define tipos de datos

2. **Extracción Robusta**
   - Maneja missing values
   - Normaliza formatos (fechas, monedas)
   - Detecta duplicados

3. **Validación**
   - Verifica consistencia
   - Check constraints
   - Reporta quality issues
"""

    async def extract_table(
        self,
        url: str,
        table_selector: str = None,
    ) -> str:
        """
        Extrae datos tabulares de una página.

        Args:
            url: URL de la página
            table_selector: CSS selector para la tabla (opcional)

        Returns:
            Datos en formato estructurado
        """
        self.agent.add_user_message(f"""
        Extrae datos tabulares de: {url}

        Instrucciones:
        1. Identifica todas las tablas en la página
        2. Si table_selector no se especifica, identifica la tabla principal
        3. Convierte a formato estructurado (JSON/CSV)
        4. Incluye metadata: headers, row count, data types

        Output:
        ```json
        {{
            "source": "url",
            "table_index": 0,
            "headers": [...],
            "rows": [...],
            "row_count": N
        }}
        ```
        """)
        return await self.agent.run()

    async def extract_json_ld(
        self,
        url: str,
        schema_type: str = None,
    ) -> Dict[str, Any]:
        """
        Extrae datos estructurados JSON-LD.

        Args:
            url: URL de la página
            schema_type: Tipo de schema a buscar (Article, Product, etc.)

        Returns:
            Datos estructurados encontrados
        """
        self.agent.add_user_message(f"""
        Extrae datos estructurados JSON-LD de: {url}

        {f'Buscar específicamente schema.org/{schema_type}' if schema_type else ''}

        Output:
        - Lista de todos los JSON-LD encontrados
        - Schema type de cada uno
        - Datos relevantes
        """)
        result = await self.agent.run()
        return {"url": url, "data": result}

    async def scrape_api(
        self,
        url: str,
        method: str = "GET",
        headers: Dict = None,
        params: Dict = None,
    ) -> Dict[str, Any]:
        """
        Accede a APIs públicas.

        Args:
            url: Endpoint URL
            method: HTTP method
            headers: Headers opcionales
            params: Query parameters

        Returns:
            Respuesta de la API
        """
        self.agent.add_user_message(f"""
        Accede a la API: {method} {url}

        {f'Headers: {headers}' if headers else ''}
        {f'Parameters: {params}' if params else ''}

        Extrae y resume:
        1. Status de la response
        2. Estructura de datos devuelta
        3. Datos relevantes para el caso de uso
        """)
        result = await self.agent.run()
        return {"url": url, "method": method, "response": result}


class MonitoringAgent(WebAgent):
    """
    Agente especializado en monitoreo de cambios web.
    """

    async def track_changes(
        self,
        url: str,
        baseline_content: str = None,
        check_interval: int = 24,
    ) -> Dict[str, Any]:
        """
        Monitorea cambios en una página.

        Args:
            url: URL a monitorear
            baseline_content: Contenido baseline para comparación
            check_interval: Intervalo de check en horas

        Returns:
            Estado del monitoreo
        """
        self.agent.add_user_message(f"""
        Monitorea cambios en: {url}

        {f'Baseline: {baseline_content[:500]}...' if baseline_content else ''}

        Detecta y reporta:
        1. Cambios en el contenido
        2. Cambios en la estructura
        3. Nuevos elementos relevantes
        4. Contenido eliminado

        Output: Reporte de diferencias
        """)
        result = await self.agent.run()
        return {"url": url, "monitoring": result}

    async def check_availability(
        self,
        urls: List[str],
    ) -> List[Dict[str, Any]]:
        """
        Verifica disponibilidad de múltiples URLs.

        Args:
            urls: Lista de URLs a verificar

        Returns:
            Status de cada URL
        """
        prompt = f"""
        Verifica disponibilidad de las siguientes URLs:

        {chr(10).join(f'- {url}' for url in urls)}

        Para cada URL reporta:
        1. Status HTTP
        2. Tiempo de respuesta
        3. Content type
        4. Si está disponible, resumen del contenido
        5. Si no está disponible, posible causa
        """
        self.agent.add_user_message(prompt)
        result = await self.agent.run()
        return [{"url": u, "status": result} for u in urls]


# ============ Usage Examples ============

async def main():
    """Ejemplos de uso del WebAgent."""
    import os

    API_KEY = os.getenv("MINIMAX_API_KEY", "tu-api-key-aqui")

    # Agent de búsqueda web
    search_agent = WebSearchAgent(
        api_key=API_KEY,
        workspace_dir="./web_workspace",
    )

    result = await search_agent.search_and_summarize(
        query="MiniMax M2.1 model features 2024",
        num_results=5,
    )
    print("Search result:")
    print(result[:500] + "..." if len(result) > 500 else result)

    # Agent de extracción de datos
    extract_agent = DataExtractionAgent(
        api_key=API_KEY,
        workspace_dir="./web_workspace",
    )

    table_data = await extract_agent.extract_table(
        url="https://example.com/pricing"
    )
    print("\nExtracted table:")
    print(table_data[:300] + "..." if len(table_data) > 300 else table_data)


if __name__ == "__main__":
    asyncio.run(main())
