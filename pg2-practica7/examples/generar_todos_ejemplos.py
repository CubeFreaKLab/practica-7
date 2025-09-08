#!/usr/bin/env python3
"""
Ejecutor de Todos los Ejemplos
Genera todos los diagramas de ejemplo en español
"""
import os
import sys

# Agregar src al path para importar flujograma
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from flujograma import generate_diagram

def generar_todos_los_ejemplos():
    print("🎯 FLUJOGRAMA - Ejemplos en Español")
    print("=" * 50)
    print("Generando 5 ejemplos de diagramas de flujo...")
    print()
    
    ejemplos = [
        {
            "nombre": "Sistema de Login",
            "texto": """
INICIO
Mostrar pantalla de login
Leer nombre de usuario
Leer contraseña
SI credenciales son válidas ENTONCES mostrar dashboard SINO mostrar mensaje de error
FIN
            """,
            "archivo": "ejemplo_1_sistema_login.png",
            "descripcion": "Proceso de autenticación de usuario"
        },
        {
            "nombre": "Calculadora de Números",
            "texto": """
INICIO
Mostrar menú de operaciones
Leer opción del usuario
Leer primer número
Leer segundo número
SI opción es suma ENTONCES calcular suma SINO verificar otras operaciones
Mostrar resultado
FIN
            """,
            "archivo": "ejemplo_2_calculadora.png",
            "descripcion": "Proceso de cálculo matemático básico"
        },
        {
            "nombre": "Proceso de Compras Online",
            "texto": """
INICIO
Mostrar catálogo de productos
Seleccionar producto
Agregar al carrito
SI carrito tiene productos ENTONCES proceder al pago SINO volver al catálogo
Ingresar datos de pago
Procesar transacción
Mostrar confirmación
FIN
            """,
            "archivo": "ejemplo_3_compras.png",
            "descripcion": "Flujo completo de compra en línea"
        },
        {
            "nombre": "Validación de Edad",
            "texto": """
INICIO
Solicitar fecha de nacimiento
Calcular edad actual
SI edad es mayor a 18 ENTONCES permitir acceso SINO denegar acceso
Registrar intento de acceso
Mostrar mensaje al usuario
FIN
            """,
            "archivo": "ejemplo_4_validacion_edad.png",
            "descripcion": "Sistema de control de acceso por edad"
        },
        {
            "nombre": "Proceso de Registro de Usuario",
            "texto": """
INICIO
Mostrar formulario de registro
Leer nombre de usuario
Leer correo electrónico
Leer contraseña
SI datos son válidos ENTONCES crear cuenta SINO mostrar errores de validación
Enviar email de confirmación
Mostrar mensaje de éxito
FIN
            """,
            "archivo": "ejemplo_5_registro.png",
            "descripcion": "Flujo completo de registro de nuevo usuario"
        }
    ]
    
    exitosos = 0
    errores = 0
    
    for i, ejemplo in enumerate(ejemplos, 1):
        print(f"📋 {i}/5 - Generando: {ejemplo['nombre']}")
        try:
            archivo_generado = generate_diagram(
                text=ejemplo["texto"],
                language="es",
                filename=ejemplo["archivo"],
                title=ejemplo["nombre"]
            )
            
            print(f"   ✅ Generado: {archivo_generado}")
            print(f"   📝 {ejemplo['descripcion']}")
            exitosos += 1
            
        except Exception as e:
            print(f"   ❌ Error: {e}")
            errores += 1
        
        print()
    
    print("🎉 Resumen de Generación:")
    print(f"   ✅ Exitosos: {exitosos}")
    print(f"   ❌ Errores: {errores}")
    print(f"   📊 Total: {len(ejemplos)}")
    print()
    print("📁 Archivos generados en la carpeta actual:")
    for ejemplo in ejemplos:
        print(f"   • {ejemplo['archivo']}")
    
    print()
    print("🔍 Características de los ejemplos:")
    print("   • Todos en español")
    print("   • Layout horizontal para decisiones")
    print("   • Procesos de la vida real")
    print("   • Diferentes tipos de flujo")

if __name__ == "__main__":
    generar_todos_los_ejemplos()
