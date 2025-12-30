"""
Code Agent Template - MiniMax M2.1

Agente especializado en desarrollo de código y refactoring.
"""

import asyncio
from pathlib import Path
from typing import Optional, Dict, Any
from mini_agent import LLMClient, Agent
from mini_agent.tools import (
    ReadTool, WriteTool, EditTool, BashTool
)


class CodeAgent:
    """
    Agente de desarrollo con herramientas de código.

    Características:
    - Lectura/escritura de archivos
    - Refactoring con EditTool
    - Ejecución de tests y comandos
    - Análisis de código
    """

    def __init__(
        self,
        api_key: str,
        workspace_dir: str = "./workspace",
        api_base: str = "https://api.minimax.io",
        model: str = "MiniMax-M2.1",
        max_steps: int = 50,
        token_limit: int = 80000,
        language: str = "python",
    ):
        self.workspace_dir = Path(workspace_dir)
        self.workspace_dir.mkdir(parents=True, exist_ok=True)
        self.language = language

        self.llm_client = LLMClient(
            api_key=api_key,
            api_base=f"{api_base}/anthropic",
            model=model,
        )

        self.agent = self._create_agent(max_steps, token_limit)

    def _create_agent(
        self, max_steps: int, token_limit: int
    ) -> Agent:
        """Crea el agente con herramientas de desarrollo."""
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
            token_limit=token_limit,
        )

    def _get_system_prompt(self) -> str:
        lang_guidelines = {
            "python": """
            - Usa type hints en todas las funciones
            - Sigue PEP 8 y PEP 484
            - Usa list/dict comprehensions cuando sea apropiado
            - Documenta con docstrings Google style
            - Imports organizados: stdlib, third-party, local
            """,
            "javascript": """
            - Usa const/let en lugar de var
            - Arrow functions para callbacks
            - Promises/async-await para operaciones async
            - Template literals para strings dinámicos
            - Destructuring para objetos y arrays
            """,
            "typescript": """
            - Define interfaces para tipos complejos
            - Usa tipos explícitos cuando el inference no es claro
            - Generics para funciones reutilizables
            - strict mode habilitado
            """,
            "java": """
            - Sigue convenciones de nomenclatura Java
            - Usa try-with-resources para recursos
            - Optional para valores nullables
            - Streams para procesamiento de colecciones
            """,
        }

        return f"""Eres un desarrollador senior experto en {self.language}.

## Principios de Código

1. **Legibilidad**
   - Código claro es mejor que código clever
   - Nombres descriptivos para variables y funciones
   - Funciones pequeñas y con una sola responsabilidad

2. **Mantenibilidad**
   - DRY (Don't Repeat Yourself)
   - SOLID principios cuando aplique
   - Código autodocumentado con comentarios necesarios

3. **Robustez**
   - Manejo explícito de errores
   - Validación de inputs
   - Type safety

## Guidelines de {self.language}

{lang_guidelines.get(self.language, lang_guidelines["python"])}

## Estructura de Proyecto

```
src/
├── main.py          # Entry point
├── config/          # Configuraciones
├── models/          # Modelos de datos
├── services/        # Lógica de negocio
├── utils/           # Helpers
└── tests/           # Tests
```

## Testing

- Escribe tests antes de implementar (TDD cuando sea posible)
- Unit tests para funciones críticas
- Coverage mínimo del 80%
- Mock dependencies externos

## Comportamiento

- Verifica que el código compile/funcione
- Ejecuta tests después de cambios
- Haz commits atómicos
- Documenta breaking changes"""


class CodeReviewAgent(CodeAgent):
    """
    Agente especializado en code review.
    """

    def _get_system_prompt(self) -> str:
        return super()._get_system_prompt() + """

## Code Review Focus

1. **Bug Detection**
   - Null pointer exceptions
   - Resource leaks
   - Race conditions
   - Error handling ausente

2. **Code Quality**
   - Code smells
   - Complexidad ciclomática
   - Duplicación

3. **Security**
   - SQL injection
   - XSS vulnerabilities
   - Hardcoded secrets
   - Improper auth

4. **Performance**
   - N+1 queries
   - Memory leaks
   - Inefficient loops
   - Unnecessary allocations

## Formato de Review

```markdown
## Resumen
- Archivos revisados: X
- Issues críticos: X
- Issues menores: X
- Suggestions: X

## Issues Críticos
[Descripción con línea y solución]

## Issues Menores
[Descripción con sugerencia]

## Suggestions
[Mejoras opcionales]
```
"""

    async def review_file(self, file_path: str) -> str:
        """
        Revisa un archivo de código.

        Args:
            file_path: Path al archivo a revisar

        Returns:
            Reporte de review
        """
        read_tool = ReadTool(workspace_dir=str(self.workspace_dir))
        result = await read_tool.execute(path=file_path)

        self.agent.add_user_message(
            f"Realiza un code review del siguiente archivo "
            f"({self.language}):\n\n{result.content}"
        )
        return await self.agent.run()

    async def review_pr(self, description: str, diff: str) -> str:
        """
        Revisa cambios de un PR.

        Args:
            description: Descripción del PR
            diff: Diff de los cambios

        Returns:
            Reporte de review del PR
        """
        prompt = f"""
        ## Pull Request Description
        {description}

        ## Changes
        {diff}

        Realiza un code review completo siguiendo el formato definido.
        """
        self.agent.add_user_message(prompt)
        return await self.agent.run()


class RefactoringAgent(CodeAgent):
    """
    Agente especializado en refactoring.
    """

    def _get_system_prompt(self) -> str:
        return super()._get_system_prompt() + """

## Refactoring Focus

1. **Extract Method**
   - Funciones largas -> funciones pequeñas
   - Código duplicado -> funciones reutilizables

2. **Rename**
   - Nombres confusos -> nombres claros
   - Nombres genéricos -> nombres específicos

3. **Simplify**
   - Nested conditionals -> guard clauses
   - Complex conditionals -> boolean variables

4. **Modernize**
   - Old patterns -> modern equivalents
   - Legacy code -> current best practices

## Approach

1. Primero,entender el código actual
2. Identificar issues prioritarios
3. Hacer cambios incrementales
4. Verificar que tests pasan después de cada cambio
5. Documentar cambios significativos
"""

    async def refactor_file(
        self,
        file_path: str,
        focus: str = "all",
    ) -> Dict[str, Any]:
        """
        Refactoriza un archivo de código.

        Args:
            file_path: Path al archivo
            focus: Área de focus (all, extract, rename, simplify, modernize)

        Returns:
            Diccionario con cambios realizados
        """
        read_tool = ReadTool(workspace_dir=str(self.workspace_dir))
        result = await read_tool.execute(path=file_path)

        self.agent.add_user_message(
            f"Refactoriza el siguiente archivo ({self.language}) "
            f"con focus en: {focus}\n\n{result.content}"
        )
        result_text = await self.agent.run()

        return {
            "file": file_path,
            "refactoring_focus": focus,
            "result": result_text,
            "changes_applied": True,
        }


# ============ Usage Examples ============

async def main():
    """Ejemplos de uso del CodeAgent."""
    import os

    API_KEY = os.getenv("MINIMAX_API_KEY", "tu-api-key-aqui")

    # Agent de desarrollo general
    code_agent = CodeAgent(
        api_key=API_KEY,
        workspace_dir="./code_workspace",
        language="python",
    )

    # Crear nuevo archivo
    code_agent.agent.add_user_message("""
    Crea un archivo llamado `utils.py` con funciones para:
    1. Validar email
    2. Formatear fecha
    3. Retry decorator con exponential backoff
    """)
    result = await code_agent.agent.run()
    print("Created file:")
    print(result[:300] + "..." if len(result) > 300 else result)

    # Agent de code review
    review_agent = CodeReviewAgent(
        api_key=API_KEY,
        workspace_dir="./code_workspace",
        language="python",
    )

    review = await review_agent.review_file("utils.py")
    print("\nCode review:")
    print(review)


if __name__ == "__main__":
    asyncio.run(main())
