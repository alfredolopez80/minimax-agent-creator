"""
Agent with Retry Pattern - MiniMax M2.1

Agente robusto con manejo de errores y reintentos automáticos.
"""

import asyncio
import logging
from typing import Optional, Callable, Any
from datetime import datetime, timedelta
from functools import wraps
from mini_agent import LLMClient, Agent
from mini_agent.tools import ReadTool, WriteTool, BashTool, EditTool
from mini_agent.retry import async_retry, RetryConfig


# ============ Retry Configuration ============

class RetryPolicy:
    """
    Políticas de reintento configurables.
    """

    # Políticas predefinidas
    FAST = RetryConfig(max_retries=3, initial_delay=1.0, max_delay=10.0)
    NORMAL = RetryConfig(max_retries=5, initial_delay=2.0, max_delay=60.0)
    AGGRESSIVE = RetryConfig(max_retries=10, initial_delay=1.0, max_delay=120.0)
    EXPONENTIAL = RetryConfig(
        max_retries=5,
        initial_delay=1.0,
        max_delay=60.0,
        exponential_base=2.0,
    )

    @staticmethod
    def with_jitter(
        max_retries: int = 5,
        base_delay: float = 1.0,
        max_delay: float = 60.0,
    ) -> RetryConfig:
        """Crea política con jitter aleatorio."""
        import random
        return RetryConfig(
            max_retries=max_retries,
            initial_delay=base_delay,
            max_delay=max_delay,
        )


# ============ Error Handling ============

class ErrorHandler:
    """
    Manejador de errores centralizado.
    """

    # Categorías de error
    RETRYABLE_ERRORS = {
        "rate_limit",
        "timeout",
        "connection_error",
        "server_error",
        "service_unavailable",
    }

    NON_RETRYABLE_ERRORS = {
        "authentication_error",
        "authorization_error",
        "validation_error",
        "invalid_request",
    }

    def __init__(self):
        self.error_counts = {}
        self.logger = logging.getLogger(__name__)

    def categorize_error(self, error: Exception) -> str:
        """Categoriza un error para determinar si es reintentable."""
        error_str = str(error).lower()

        for category in self.RETRYABLE_ERRORS:
            if category in error_str:
                return "retryable"
        for category in self.NON_RETRYABLE_ERRORS:
            if category in error_str:
                return "non_retryable"

        return "unknown"

    def should_retry(self, error: Exception, attempt: int) -> bool:
        """Determina si se debe reintentar."""
        category = self.categorize_error(error)

        if category == "non_retryable":
            return False
        if category == "retryable":
            return attempt < 5  # Límite de reintentos

        # Para errores desconocidos, reintentar con cuidado
        return attempt < 2

    def record_error(self, error: Exception):
        """Registra un error para métricas."""
        category = self.categorize_error(error)
        self.error_counts[category] = self.error_counts.get(category, 0) + 1
        self.logger.warning(f"Error ({category}): {error}")


# ============ Resilient Agent ============

class ResilientAgent:
    """
    Agente con manejo robusto de errores y reintentos.
    """

    def __init__(
        self,
        api_key: str,
        workspace_dir: str = "./workspace",
        api_base: str = "https://api.minimax.io",
        model: str = "MiniMax-M2.1",
        retry_policy: RetryConfig = None,
        error_handler: ErrorHandler = None,
    ):
        self.workspace_dir = workspace_dir
        self.retry_policy = retry_policy or RetryPolicy.NORMAL
        self.error_handler = error_handler or ErrorHandler()

        self.llm_client = LLMClient(
            api_key=api_key,
            api_base=f"{api_base}/anthropic",
            model=model,
        )

    @async_retry(RetryPolicy.NORMAL)
    async def run_with_retry(
        self,
        task: str,
        max_steps: int = 50,
    ) -> str:
        """
        Ejecuta una tarea con reintentos automáticos.

        Args:
            task: Tarea a ejecutar
            max_steps: Pasos máximos del agente

        Returns:
            Resultado de la ejecución
        """
        agent = self._create_agent(max_steps)
        agent.add_user_message(task)
        return await agent.run()

    async def run_safe(
        self,
        task: str,
        max_steps: int = 50,
        on_error: Callable[[Exception], Any] = None,
    ) -> dict:
        """
        Ejecuta una tarea con manejo de errores seguro.

        Args:
            task: Tarea a ejecutar
            max_steps: Pasos máximos
            on_error: Callback cuando ocurre un error

        Returns:
            Diccionario con resultado o error
        """
        try:
            result = await self.run_with_retry(task, max_steps)
            return {
                "success": True,
                "result": result,
                "error": None,
            }
        except Exception as e:
            self.error_handler.record_error(e)

            if on_error:
                on_error(e)

            return {
                "success": False,
                "result": None,
                "error": str(e),
                "error_type": self.error_handler.categorize_error(e),
            }

    def _create_agent(self, max_steps: int) -> Agent:
        """Crea el agente con herramientas base."""
        tools = [
            ReadTool(workspace_dir=self.workspace_dir),
            WriteTool(workspace_dir=self.workspace_dir),
            EditTool(workspace_dir=self.workspace_dir),
            BashTool(),
        ]
        return Agent(
            llm_client=self.llm_client,
            system_prompt="Eres un asistente preciso y cuidadoso.",
            tools=tools,
            max_steps=max_steps,
            workspace_dir=self.workspace_dir,
        )


# ============ Circuit Breaker ============

class CircuitBreaker:
    """
    Circuit breaker para evitar cascading failures.
    """

    def __init__(
        self,
        failure_threshold: int = 5,
        recovery_time: timedelta = timedelta(minutes=5),
    ):
        self.failure_threshold = failure_threshold
        self.recovery_time = recovery_time
        self.failures = 0
        self.last_failure = None
        self.state = "closed"  # closed, open, half-open

    def record_success(self):
        """Registra un éxito."""
        self.failures = 0
        self.last_failure = None

    def record_failure(self):
        """Registra un fallo."""
        self.failures += 1
        self.last_failure = datetime.now()

        if self.failures >= self.failure_threshold:
            self.state = "open"

    def can_execute(self) -> bool:
        """Determina si se puede ejecutar."""
        if self.state == "closed":
            return True
        if self.state == "open":
            if datetime.now() - self.last_failure > self.recovery_time:
                self.state = "half-open"
                return True
            return False
        if self.state == "half-open":
            return True  # Allow one trial
        return False

    def get_state(self) -> str:
        """Retorna el estado actual."""
        if self.state == "open":
            return f"OPEN (wait {self.recovery_time})"
        return self.state.upper()


class ResilientAgentWithCircuitBreaker(ResilientAgent):
    """
    Agente resiliente con circuit breaker.
    """

    def __init__(
        self,
        api_key: str,
        workspace_dir: str = "./workspace",
        api_base: str = "https://api.minimax.io",
        model: str = "MiniMax-M2.1",
        retry_policy: RetryConfig = None,
        failure_threshold: int = 5,
        recovery_minutes: int = 5,
    ):
        super().__init__(api_key, workspace_dir, api_base, model, retry_policy)
        self.circuit_breaker = CircuitBreaker(
            failure_threshold=failure_threshold,
            recovery_time=timedelta(minutes=recovery_minutes),
        )

    async def run_safe_with_circuit_breaker(
        self,
        task: str,
        max_steps: int = 50,
    ) -> dict:
        """Ejecuta con circuit breaker."""
        if not self.circuit_breaker.can_execute():
            return {
                "success": False,
                "error": "Circuit breaker is open",
                "state": self.circuit_breaker.get_state(),
            }

        try:
            result = await self.run_with_retry(task, max_steps)
            self.circuit_breaker.record_success()
            return {
                "success": True,
                "result": result,
                "error": None,
                "state": self.circuit_breaker.get_state(),
            }
        except Exception as e:
            self.circuit_breaker.record_failure()
            return {
                "success": False,
                "result": None,
                "error": str(e),
                "state": self.circuit_breaker.get_state(),
            }


# ============ Bulkhead Pattern ============

class Bulkhead:
    """
    Bulkhead para limitar concurrencia.
    """

    def __init__(self, max_concurrent: int = 3):
        self.max_concurrent = max_concurrent
        self.current = 0
        self.semaphore = asyncio.Semaphore(max_concurrent)

    async def execute(self, coro):
        """Ejecuta una coroutine con límite de concurrencia."""
        async with self.semaphore:
            return await coro


class ParallelAgentExecutor:
    """
    Ejecuta múltiples agentes en paralelo con límites.
    """

    def __init__(
        self,
        api_key: str,
        max_concurrent: int = 3,
        **agent_kwargs,
    ):
        self.agent_kwargs = agent_kwargs
        self.bulkhead = Bulkhead(max_concurrent)
        self.results = []

    async def run_all(self, tasks: list[str]) -> list[dict]:
        """Ejecuta múltiples tareas en paralelo."""
        coroutines = [
            self._run_single(task)
            for task in tasks
        ]

        results = await asyncio.gather(*coroutines, return_exceptions=True)

        return [
            r if isinstance(r, dict) else {"success": False, "error": str(r)}
            for r in results
        ]

    async def _run_single(self, task: str) -> dict:
        """Ejecuta una tarea individual."""
        async with self.bulkhead.semaphore:
            agent = ResilientAgent(**self.agent_kwargs)
            return await agent.run_safe(task)


# ============ Health Check ============

class AgentHealthCheck:
    """
    Health check para agentes.
    """

    def __init__(self, agent: ResilientAgent):
        self.agent = agent

    async def check(self) -> dict:
        """Ejecuta health check."""
        try:
            # Test básico
            result = await self.agent.run_safe(
                "Responde solo con 'OK'",
                max_steps=5,
            )
            return {
                "healthy": result["success"],
                "status": "OK" if result["success"] else "DEGRADED",
                "last_check": datetime.now().isoformat(),
                "circuit_breaker": getattr(
                    self.agent, "circuit_breaker", None
                ).get_state() if hasattr(self.agent, "circuit_breaker") else "N/A",
            }
        except Exception as e:
            return {
                "healthy": False,
                "status": "UNHEALTHY",
                "error": str(e),
                "last_check": datetime.now().isoformat(),
            }


# ============ Usage Examples ============

async def main():
    """Ejemplos de uso de agentes resilientes."""
    import os

    API_KEY = os.getenv("MINIMAX_API_KEY", "tu-api-key-aqui")

    # Agente con reintentos básicos
    print("="*60)
    print("1. Basic Resilient Agent")
    print("="*60)

    agent = ResilientAgent(
        api_key=API_KEY,
        workspace_dir="./resilient_workspace",
    )

    result = await agent.run_safe(
        "Explica brevemente qué es MiniMax M2.1",
        max_steps=10,
    )

    print(f"Success: {result['success']}")
    if result['success']:
        print(f"Result: {result['result'][:200]}...")
    else:
        print(f"Error: {result['error']}")

    # Agente con circuit breaker
    print("\n" + "="*60)
    print("2. Agent with Circuit Breaker")
    print("="*60)

    cb_agent = ResilientAgentWithCircuitBreaker(
        api_key=API_KEY,
        workspace_dir="./cb_workspace",
        failure_threshold=3,
        recovery_minutes=1,
    )

    result = await cb_agent.run_safe_with_circuit_breaker(
        "Dame un resumen de 2 oraciones",
        max_steps=5,
    )

    print(f"State: {result['state']}")
    print(f"Success: {result['success']}")

    # Ejecución en paralelo
    print("\n" + "="*60)
    print("3. Parallel Execution with Bulkhead")
    print("="*60)

    executor = ParallelAgentExecutor(
        api_key=API_KEY,
        max_concurrent=2,
        workspace_dir="./parallel_workspace",
    )

    tasks = [
        "Qué es Python?",
        "Qué es JavaScript?",
        "Qué es Rust?",
    ]

    results = await executor.run_all(tasks)
    for i, r in enumerate(results):
        print(f"Task {i+1}: {'✓' if r['success'] else '✗'}")


if __name__ == "__main__":
    asyncio.run(main())
