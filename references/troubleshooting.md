# Troubleshooting Guide - MiniMax Agent

## Errores Comunes

### 1. SSL Certificate Error

**Error:**
```
ssl.SSLCertVerificationError: [SSL: CERTIFICATE_VERIFY_FAILED]
```

**Causa:** Certificados SSL expirados o no confiables.

**Solución:**

```bash
# Actualizar certificados
pip install --upgrade certifi

# O para desarrollo, deshabilitar verificación
# En mini_agent/llm.py, línea ~50:
async with httpx.AsyncClient(timeout=120.0, verify=False) as client:
```

**Advertencia:** No usar `verify=False` en producción.

---

### 2. Module Not Found Error

**Error:**
```
ModuleNotFoundError: No module named 'mini_agent'
```

**Causa:** No estás en el directorio del proyecto o no instalaste dependencias.

**Solución:**

```bash
# Clonar e instalar
git clone https://github.com/MiniMax-AI/Mini-Agent.git
cd Mini-Agent
pip install -e .

# O usar el script de inicio
uv run python -m mini_agent.cli
```

---

### 3. Authentication Error (401)

**Error:**
```
401 Unauthorized
```

**Causa:** API key inválida o malformada.

**Solución:**

```python
# Verificar formato de API key
from mini_agent import LLMClient

client = LLMClient(
    api_key="tu-api-key-aquí",  # Sin espacios extra
    api_base="https://api.minimax.io",
)
```

**Verificar en la plataforma:**
1. Ir a https://platform.minimax.io/account/api-keys
2. Copiar la key exactamente (solo se muestra una vez)
3. Verificar que la key esté activa

---

### 4. Rate Limit Error (429)

**Error:**
```
429 Too Many Requests
```

**Causa:** Demasiadas requests en poco tiempo.

**Solución:**

```python
import asyncio
from mini_agent.retry import RetryConfig

# Implementar rate limiting
async def rate_limited_request():
    await asyncio.sleep(1.0)  # 1 request por segundo
    return await make_request()

# O usar retry con backoff
@async_retry(RetryConfig(max_retries=5, initial_delay=2.0))
async def request_with_backoff():
    return await make_request()
```

---

### 5. Timeout Error

**Error:**
```
TimeoutError: Request timed out
```

**Causa:** La request tardó más del tiempo límite.

**Solución:**

```python
from mini_agent import LLMClient

client = LLMClient(
    api_key="tu-api-key",
    api_base="https://api.minimax.io",
)

# Timeout más largo
async with httpx.AsyncClient(timeout=300.0) as client:
    # ...
```

**Configuración global:**

```json
// ~/.claude/settings.json
{
  "env": {
    "API_TIMEOUT_MS": "3000000"
  }
}
```

---

### 6. Context Overflow

**Error:**
```
Context length exceeded
```

**Causa:** El contexto excede el límite del modelo.

**Solución:**

```python
agent = Agent(
    llm_client=client,
    system_prompt=system_prompt,
    tools=tools,
    max_steps=100,
    workspace_dir="./workspace",
    token_limit=40000,  # Reducir límite
)
```

**O implementar resumen manual:**

```python
async def summarize_context(messages, max_tokens=4000):
    """Resume mensajes antiguos."""
    # Tomar solo los últimos mensajes
    recent_messages = messages[-10:]
    return recent_messages
```

---

### 7. Model Not Found

**Error:**
```
Model not found: MiniMax-M2.1-lightning
```

**Causa:** El modelo especificado no existe.

**Solución:**

```python
# Usar modelo correcto
client = LLMClient(
    api_key="tu-api-key",
    model="MiniMax-M2.1",  # Correcto
    # No: "MiniMax-M2.1-lightning"
    # No: "minimax-m2.1"
)
```

**Modelos disponibles:**
- `MiniMax-M2.1` - Modelo completo
- `MiniMax-M2.1-lightning` - Versión rápida (no disponible en Coding Plan)

---

### 8. Tool Execution Error

**Error:**
```
Tool execution failed: ReadTool
```

**Causa:** Error al ejecutar una herramienta.

**Solución:**

```python
from mini_agent.tools.base import ToolResult

async def safe_execute(tool, **kwargs):
    result = await tool.execute(**kwargs)
    if not result.success:
        print(f"Error: {result.error}")
        # Manejar error
    return result
```

**Debugging:**

```python
# Verificar workspace
from pathlib import Path
print(Path.cwd())
print(Path("./workspace").exists())
```

---

### 9. MCP Connection Error

**Error:**
```
MCP server connection failed
```

**Causa:** Servidor MCP no disponible o mal configurado.

**Solución:**

```json
// config/mcp.json
{
  "mcpServers": {
    "server-name": {
      "command": "npx",
      "args": ["-y", "package-name"],
      "disabled": true  // Deshabilitar temporalmente
    }
  }
}
```

**Verificar servidor:**

```bash
# Test manual del servidor
npx -y package-name --help
```

---

### 10. File Permission Error

**Error:**
```
PermissionError: [Errno 13] Permission denied
```

**Causa:** Sin permisos para escribir/leer archivos.

**Solución:**

```bash
# Cambiar permisos
chmod -R 755 ./workspace

# O cambiar owner
sudo chown -R $USER:$USER ./workspace
```

---

## Diagnóstico

### Verificar Instalación

```python
import mini_agent
print(f"Mini-Agent version: {mini_agent.__version__}")

# Verificar dependencias
import httpx
import pydantic
import yaml
print("All dependencies OK")
```

### Verificar API

```python
import asyncio
from mini_agent import LLMClient

async def test_api():
    client = LLMClient(api_key="tu-api-key")
    try:
        response = await client.generate(
            messages=[{"role": "user", "content": "test"}],
            max_tokens=10,
        )
        print("API connection: OK")
        print(f"Response: {response.content}")
    except Exception as e:
        print(f"API connection: FAILED")
        print(f"Error: {e}")

asyncio.run(test_api())
```

### Verificar Herramientas

```python
import asyncio
from mini_agent.tools import ReadTool, WriteTool

async def test_tools():
    # Test Read
    read_tool = ReadTool(workspace_dir="./")
    result = await read_tool.execute(__file__)
    print(f"ReadTool: {'OK' if result.success else 'FAILED'}")

    # Test Write
    write_tool = WriteTool(workspace_dir="./")
    result = await write_tool.execute(
        path="./test_write.txt",
        content="test",
    )
    print(f"WriteTool: {'OK' if result.success else 'FAILED'}")

asyncio.run(test_tools())
```

---

## Logs

### Ubicación de Logs

```
~/.mini-agent/logs/
├── mini-agent.log
├── requests.log
└── errors.log
```

### Ver Logs en Tiempo Real

```bash
tail -f ~/.mini-agent/logs/*.log
```

### Configurar Logging

```python
import logging

logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('agent.log'),
        logging.StreamHandler(),
    ]
)
```

---

## Configuración de Rede

### Proxy

```python
import httpx

client = LLMClient(
    api_key="tu-api-key",
    api_base="https://api.minimax.io",
)

# Configurar proxy
os.environ["HTTPS_PROXY"] = "http://proxy:8080"
os.environ["HTTP_PROXY"] = "http://proxy:8080"
```

### Firewall

Asegúrate de que los siguientes endpoints estén desbloqueados:

```
https://api.minimax.io
https://api.minimaxi.com
https://api.minimax.io/anthropic
```

---

## Checklist de Debugging

- [ ] API key correcta y activa
- [ ] Dependencias instaladas
- [ ] Entorno virtual activado
- [ ] Endpoint correcto
- [ ] Workspace directory existe
- [ ] Permisos de archivo correctos
- [ ] Certificados SSL válidos
- [ ] Sin proxy blocking
- [ ] Logs revisados

---

## Obtener Ayuda

### Crear Issue

Cuando crees un issue, incluye:

1. **Logs de error:**
```bash
cat ~/.mini-agent/logs/*.log
```

2. **Configuración:**
```python
# Tu configuración (sin API key)
print(config.__dict__)
```

3. **Pasos para reproducir:**
```
1. Ejecuto este código...
2. Esperaba esto...
3. Pero obtuve este error...
```

4. **Ambiente:**
```bash
python --version
pip list | grep -E "mini-agent|httpx|pydantic"
```

### Recursos

- [GitHub Issues](https://github.com/MiniMax-AI/Mini-Agent/issues)
- [Documentación](https://platform.minimax.io/docs)
- [Discord Community](https://discord.gg/minimax)
