# Ejemplos de Flujograma

Esta carpeta contiene 5 ejemplos prácticos de diagramas de flujo en español que demuestran diferentes tipos de procesos y casos de uso.

## 📋 Lista de Ejemplos

### 1. Sistema de Login (`ejemplo_1_login.py`)
- **Descripción**: Proceso de autenticación de usuario
- **Características**: Condicional simple con dos ramas
- **Archivo generado**: `ejemplo_1_sistema_login.png`
- **Caso de uso**: Sistemas web, aplicaciones móviles

### 2. Calculadora de Números (`ejemplo_2_calculadora.py`)
- **Descripción**: Proceso de cálculo matemático básico
- **Características**: Flujo secuencial con decisión
- **Archivo generado**: `ejemplo_2_calculadora.png`
- **Caso de uso**: Aplicaciones de cálculo, herramientas educativas

### 3. Proceso de Compras (`ejemplo_3_compras.py`)
- **Descripción**: Flujo completo de compra en línea
- **Características**: Proceso de negocio con validación
- **Archivo generado**: `ejemplo_3_compras.png`
- **Caso de uso**: E-commerce, tiendas virtuales

### 4. Validación de Edad (`ejemplo_4_validacion_edad.py`)
- **Descripción**: Sistema de control de acceso por edad
- **Características**: Validación con cálculo de edad
- **Archivo generado**: `ejemplo_4_validacion_edad.png`
- **Caso de uso**: Control parental, acceso a contenido

### 5. Registro de Usuario (`ejemplo_5_registro.py`)
- **Descripción**: Flujo completo de registro de nuevo usuario
- **Características**: Proceso con validación y notificación
- **Archivo generado**: `ejemplo_5_registro.png`
- **Caso de uso**: Plataformas web, aplicaciones con usuarios

## 🚀 Cómo Ejecutar los Ejemplos

### Ejecutar un ejemplo individual:
```bash
python ejemplo_1_login.py
python ejemplo_2_calculadora.py
python ejemplo_3_compras.py
python ejemplo_4_validacion_edad.py
python ejemplo_5_registro.py
```

### Ejecutar todos los ejemplos de una vez:
```bash
python generar_todos_ejemplos.py
```

## 📁 Archivos Generados

Cada ejemplo genera un archivo PNG con el diagrama correspondiente:
- `ejemplo_1_sistema_login.png`
- `ejemplo_2_calculadora.png`
- `ejemplo_3_compras.png`
- `ejemplo_4_validacion_edad.png`
- `ejemplo_5_registro.png`

## 🎯 Características Destacadas

### Layout Horizontal
Todos los ejemplos utilizan el layout horizontal inteligente para decisiones:
```
SI condición ENTONCES acción_verdadera SINO acción_falsa
```

### Español Natural
Los diagramas están escritos en español coloquial y fácil de entender:
- "Mostrar pantalla de login"
- "Leer nombre de usuario"
- "SI credenciales son válidas ENTONCES..."

### Casos Reales
Cada ejemplo representa un proceso del mundo real que encontrarías en:
- Aplicaciones web
- Sistemas de gestión
- E-commerce
- Plataformas digitales

## 📝 Formato de los Ejemplos

Cada script ejemplo sigue esta estructura:
```python
#!/usr/bin/env python3
"""
Descripción del ejemplo
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from flujograma import generate_diagram

def main():
    # Texto del diagrama
    texto_diagrama = """
    INICIO
    [pasos del proceso...]
    FIN
    """
    
    # Generar diagrama
    archivo_generado = generate_diagram(
        text=texto_diagrama,
        language="es",
        filename="archivo_salida.png",
        title="Título del Diagrama"
    )
```

## 🔧 Requisitos

- Python 3.7+
- Librería Flujograma instalada
- Dependencias: Pillow, lark

## 🎨 Personalización

Puedes modificar cualquier ejemplo cambiando:
- El texto del diagrama
- El nombre del archivo de salida
- El título del diagrama
- Agregar más pasos o condiciones
