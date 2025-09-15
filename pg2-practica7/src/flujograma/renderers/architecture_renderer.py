"""
Renderer específico para diagramas de arquitectura horizontales
Mantiene el estilo visual pero con nodos cuadrados y flechas arrow.png
"""

import os
from PIL import Image, ImageDraw, ImageFont
from typing import List, Dict, Any, Tuple, Optional
from ..core.nodes import BaseNode
from ..core.edges import Edge


class ArchitectureRenderer:
    """
    Renderer especializado para diagramas de arquitectura horizontales
    Estilo: Título arriba, nodos cuadrados, flechas arrow.png horizontales
    """
    
    def __init__(self):
        self.canvas_width = 1200
        self.canvas_height = 800
        self.title_height = 100
        self.node_size = 75  # Cuadrados un poco más pequeños
        self.node_spacing = 100  # Menos espaciado horizontal
        self.row_spacing = 80   # Menos espaciado vertical para mejor distribución
        self.margin = 60
        
        # Colores del estilo
        self.background_color = "#f2e7d0"  # Tu color de fondo
        self.node_colors = {
            'ELB': "#9b59b6",     # Púrpura para Load Balancer
            'EC2': "#e67e22",     # Naranja para servidores
            'RDS': "#3498db",     # Azul para base de datos
            'S3': "#27ae60",      # Verde para almacenamiento
            'default': "#95a5a6"  # Gris por defecto
        }
        self.text_color = "#ffffff"
        self.title_color = "#333333"
        
        # Paths
        self.assets_path = os.path.join(os.path.dirname(__file__), "..", "assets")
        self.arrow_path = os.path.join(self.assets_path, "arrow.png")
        self.watermark_path = os.path.join(self.assets_path, "marca-agua.png")
        
    def render_architecture_diagram(self, 
                                   title: str,
                                   nodes: List[BaseNode],
                                   connections: List[Tuple[BaseNode, BaseNode]],
                                   filename: str = "architecture.png") -> str:
        """
        Renderiza un diagrama de arquitectura horizontal
        
        Args:
            title: Título del diagrama
            nodes: Lista de nodos a renderizar
            connections: Lista de tuplas (origen, destino)
            filename: Nombre del archivo de salida
            
        Returns:
            Ruta del archivo generado
        """
        
        # Organizar nodos en filas
        rows = self._organize_nodes_in_rows(nodes, connections)
        
        # Calcular dimensiones del canvas
        canvas_width, canvas_height = self._calculate_canvas_size(rows)
        self.canvas_width = canvas_width  # Actualizar para usar en otros métodos
        self.canvas_height = canvas_height
        
        # Crear imagen
        img = Image.new('RGB', (canvas_width, canvas_height), self.background_color)
        draw = ImageDraw.Draw(img)
        
        # Dibujar título
        self._draw_title(draw, title, canvas_width)
        
        # Dibujar nodos
        node_positions = self._draw_nodes(draw, rows)
        
        # Dibujar conexiones
        self._draw_connections(draw, connections, node_positions)
        
        # Dibujar marca de agua
        self._draw_watermark(img)
        
        # Guardar imagen
        output_path = os.path.abspath(filename)
        img.save(output_path, 'PNG', quality=95, optimize=True)
        
        print(f"✅ Diagrama de arquitectura generado: {output_path}")
        return output_path
        
    def _organize_nodes_in_rows(self, nodes: List[BaseNode], connections: List[Tuple[BaseNode, BaseNode]]) -> List[List[BaseNode]]:
        """
        Organiza nodos en filas de manera simple y directa
        Intenta poner todos los nodos en una sola fila horizontal cuando sea posible
        """
        
        if not nodes:
            return []
        
        # Estrategia simple: intentar una sola fila con todos los nodos únicos
        # Ordenar por el orden de aparición en las conexiones
        ordered_nodes = []
        seen = set()
        
        # Primero agregar nodos en el orden que aparecen en las conexiones
        for source, target in connections:
            if source not in seen:
                ordered_nodes.append(source)
                seen.add(source)
            if target not in seen:
                ordered_nodes.append(target)
                seen.add(target)
        
        # Agregar cualquier nodo restante
        for node in nodes:
            if node not in seen:
                ordered_nodes.append(node)
                seen.add(node)
        
        # Por ahora, poner todo en una sola fila
        return [ordered_nodes] if ordered_nodes else []
        
    def _calculate_canvas_size(self, rows: List[List[BaseNode]]) -> Tuple[int, int]:
        """Calcula el tamaño del canvas basado en las filas"""
        if not rows:
            return 800, 600
            
        max_nodes_in_row = max(len(row) for row in rows) if rows else 1
        
        # Ancho: máximo nodos en fila + espaciado + márgenes (más ajustado)
        width = (max_nodes_in_row * self.node_size + 
                (max_nodes_in_row - 1) * self.node_spacing + 
                2 * self.margin)
        
        # Alto: todas las filas + espaciado + título + márgenes (más ajustado)
        height = (len(rows) * self.node_size + 
                 (len(rows) - 1) * self.row_spacing + 
                 self.title_height + 
                 2 * self.margin)
        
        # Tamaño más ajustado al contenido real
        return max(width, 600), max(height, 400)
        
    def _draw_title(self, draw: ImageDraw.Draw, title: str, canvas_width: int):
        """Dibuja el título en la parte superior"""
        try:
            # Intentar cargar fuente personalizada
            font_path = os.path.join(self.assets_path, "fonts", "ProductSans-Bold.ttf")
            if os.path.exists(font_path):
                font = ImageFont.truetype(font_path, 32)
            else:
                font = ImageFont.load_default()
        except:
            font = ImageFont.load_default()
            
        # Calcular posición centrada
        bbox = draw.textbbox((0, 0), title, font=font)
        title_width = bbox[2] - bbox[0]
        title_x = (canvas_width - title_width) // 2
        title_y = 30
        
        # Dibujar título
        draw.text((title_x, title_y), title, fill=self.title_color, font=font)
        
    def _draw_nodes(self, draw: ImageDraw.Draw, rows: List[List[BaseNode]]) -> Dict[BaseNode, Tuple[int, int]]:
        """
        Dibuja los nodos de manera simple en una sola fila horizontal
        Retorna diccionario con posiciones de cada nodo (centro)
        """
        node_positions = {}
        
        if not rows or not rows[0]:
            return node_positions
            
        # Usar solo la primera fila para simplicidad
        row = rows[0]
        
        # Calcular espaciado para centrar la fila
        total_row_width = len(row) * self.node_size + (len(row) - 1) * self.node_spacing
        start_x = (self.canvas_width - total_row_width) // 2
        y = (self.canvas_height - self.node_size) // 2  # Centrar verticalmente
        
        for node_idx, node in enumerate(row):
            x = start_x + node_idx * (self.node_size + self.node_spacing)
            
            # Determinar color del nodo
            node_type = self._get_node_type(node)
            color = self.node_colors.get(node_type, self.node_colors['default'])
            
            # Dibujar cuadrado con esquinas redondeadas
            self._draw_rounded_rectangle(
                draw, 
                [x, y, x + self.node_size, y + self.node_size],
                radius=8,
                fill=color
            )
            
            # Dibujar texto del nodo
            self._draw_node_text(draw, node.label, x, y)
            
            # Guardar posición (centro del nodo)
            center_x = x + self.node_size // 2
            center_y = y + self.node_size // 2
            node_positions[node] = (center_x, center_y)
                
        return node_positions
        
    def _get_node_type(self, node: BaseNode) -> str:
        """Determina el tipo de nodo basado en su clase"""
        class_name = node.__class__.__name__
        
        if 'ELB' in class_name:
            return 'ELB'
        elif 'EC2' in class_name:
            return 'EC2'
        elif 'RDS' in class_name:
            return 'RDS'
        elif 'S3' in class_name:
            return 'S3'
        else:
            return 'default'
            
    def _draw_rounded_rectangle(self, draw: ImageDraw.Draw, coords: List[int], radius: int, fill: str):
        """Dibuja un rectángulo con esquinas redondeadas"""
        x1, y1, x2, y2 = coords
        
        # Dibujar rectángulo principal
        draw.rectangle([x1 + radius, y1, x2 - radius, y2], fill=fill)
        draw.rectangle([x1, y1 + radius, x2, y2 - radius], fill=fill)
        
        # Dibujar esquinas redondeadas
        draw.pieslice([x1, y1, x1 + 2*radius, y1 + 2*radius], 180, 270, fill=fill)
        draw.pieslice([x2 - 2*radius, y1, x2, y1 + 2*radius], 270, 360, fill=fill)
        draw.pieslice([x1, y2 - 2*radius, x1 + 2*radius, y2], 90, 180, fill=fill)
        draw.pieslice([x2 - 2*radius, y2 - 2*radius, x2, y2], 0, 90, fill=fill)
        
    def _draw_node_text(self, draw: ImageDraw.Draw, text: str, x: int, y: int):
        """Dibuja el texto del nodo centrado"""
        try:
            font_path = os.path.join(self.assets_path, "fonts", "ProductSans-Regular.ttf")
            if os.path.exists(font_path):
                font = ImageFont.truetype(font_path, 14)
            else:
                font = ImageFont.load_default()
        except:
            font = ImageFont.load_default()
            
        # Calcular posición centrada
        bbox = draw.textbbox((0, 0), text, font=font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]
        
        text_x = x + (self.node_size - text_width) // 2
        text_y = y + (self.node_size - text_height) // 2
        
        draw.text((text_x, text_y), text, fill=self.text_color, font=font)
        
    def _draw_connections(self, draw: ImageDraw.Draw, connections: List[Tuple[BaseNode, BaseNode]], 
                         node_positions: Dict[BaseNode, Tuple[int, int]]):
        """Dibuja las conexiones de manera simple y directa"""
        
        for source, target in connections:
            if source not in node_positions or target not in node_positions:
                continue
                
            source_pos = node_positions[source]
            target_pos = node_positions[target]
            
            # Dibujar línea directa entre centros
            draw.line([source_pos, target_pos], fill="#333333", width=2)
            
            # Dibujar flecha simple en el destino
            self._draw_simple_arrow(draw, target_pos[0], target_pos[1])
            
    def _draw_arrow(self, draw: ImageDraw.Draw, start_x: int, start_y: int, end_x: int, end_y: int):
        """Dibuja la flecha en la conexión"""
        # Por ahora usar flecha simple hasta arreglar el problema del PNG
        self._draw_simple_arrow(draw, end_x, end_y)
        
        # TODO: Arreglar carga de arrow.png
        # if not os.path.exists(self.arrow_path):
        #     self._draw_simple_arrow(draw, end_x, end_y)
        #     return
            
    def _draw_simple_arrow(self, draw: ImageDraw.Draw, x: int, y: int):
        """Dibuja una flecha simple como fallback"""
        size = 8
        points = [
            (x, y),
            (x - size, y - size//2),
            (x - size, y + size//2)
        ]
        draw.polygon(points, fill="#666666")
        
    def _draw_watermark(self, img: Image.Image):
        """Dibuja la marca de agua en la esquina inferior derecha"""
        
        if not os.path.exists(self.watermark_path):
            print(f"⚠️ Marca de agua no encontrada: {self.watermark_path}")
            return
            
        try:
            watermark = Image.open(self.watermark_path)
            
            # Mantener proporciones originales del logo
            original_width, original_height = watermark.size
            max_size = 45  # Tamaño máximo
            
            # Calcular nuevo tamaño manteniendo proporciones
            if original_width > original_height:
                new_width = max_size
                new_height = int((original_height * max_size) / original_width)
            else:
                new_height = max_size
                new_width = int((original_width * max_size) / original_height)
            
            watermark = watermark.resize((new_width, new_height), Image.Resampling.LANCZOS)
            
            # Posición en esquina inferior derecha
            margin = 15
            x = img.width - new_width - margin
            y = img.height - new_height - margin
            
            # Pegar marca de agua simple y efectiva
            if watermark.mode == 'RGBA':
                img.paste(watermark, (x, y), watermark)
            else:
                watermark_rgba = watermark.convert('RGBA')
                img.paste(watermark_rgba, (x, y), watermark_rgba)
                
            print(f"✅ Marca de agua aplicada")
            
        except Exception as e:
            print(f"⚠️ Error aplicando marca de agua: {e}")
            # Fallback simple
            from PIL import ImageDraw
            draw = ImageDraw.Draw(img)
            draw.text((img.width - 120, img.height - 30), "DiagramsOffline", fill=(150, 150, 150))


# Función de conveniencia para usar el renderer
def render_architecture_diagram(title: str, 
                               nodes: List[BaseNode], 
                               connections: List[Tuple[BaseNode, BaseNode]],
                               filename: str = "architecture.png") -> str:
    """
    Función de conveniencia para renderizar diagramas de arquitectura
    
    Args:
        title: Título del diagrama
        nodes: Lista de nodos
        connections: Lista de conexiones (tuplas de nodos)
        filename: Nombre del archivo de salida
        
    Returns:
        Ruta del archivo generado
    """
    renderer = ArchitectureRenderer()
    return renderer.render_architecture_diagram(title, nodes, connections, filename)