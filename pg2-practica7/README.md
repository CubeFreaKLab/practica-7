# Flujograma

Una librería Python para generar flujogramas automáticamente a partir de texto en lenguaje natural controlado.

## Características

-  **100% Offline**: No requiere conexión a internet ni servicios de IA
-  **Ligero**: Sin dependencias pesadas como GraphViz o herramientas externas
-  **Multiidioma**: Soporte para español, inglés y fácil extensión a otros idiomas
-  **Lenguaje controlado**: Basado en gramáticas simples, no IA completa

## Instalación

```bash
pip install flujograma
```

## Uso básico

```python
from flujograma import generate_diagram

# Generar diagrama en español
generate_diagram(
    language="es",
    text="Si la variable es mayor a 5, entonces imprimir mensaje sino incrementar contador",
    output_format="png",
    filename="mi_diagrama.png"
)

# Generar diagrama en inglés
generate_diagram(
    language="en", 
    text="If variable is greater than 5, then print message else increment counter",
    output_format="svg",
    filename="my_diagram.svg"
)
```

## Sintaxis soportada

### Español
- `Si [condición], entonces [acción]`
- `Si [condición], entonces [acción] sino [acción]`
- `Mientras [condición], [acción]`
- `Para cada [elemento] en [lista], [acción]`
- `Inicio` / `Fin`

### Inglés
- `If [condition], then [action]`
- `If [condition], then [action] else [action]`
- `While [condition], [action]`
- `For each [element] in [list], [action]`
- `Start` / `End`

## Estructura del proyecto

```
flujograma/
├── src/
│   └── flujograma/
│       ├── core/           # Lógica principal
│       ├── languages/      # Soporte multiidioma
│       └── renderers/      # Generadores de salida
├── tests/                  # Pruebas unitarias
├── examples/              # Ejemplos de uso
└── docs/                  # Documentación
```

## Desarrollo

```bash
# Clonar repositorio
git clone https://github.com/CubeFreaKLab/flujograma.git
cd flujograma

# Instalar dependencias de desarrollo
pip install -e ".[dev]"

# Ejecutar pruebas
pytest

# Formatear código
black src/
```

## Licencia

MIT License
