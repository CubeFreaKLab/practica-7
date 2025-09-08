"""
Renderizador usando Pillow para generar imágenes PNG
"""

from PIL import Image, ImageDraw, ImageFont
from typing import Tuple, Dict, Optional
import math
import os
from pathlib import Path
from ..core.diagram import FlowDiagram
from ..core.ast_nodes import FlowNode, NodeType


class PillowRenderer:
    """Renderizador que usa Pillow para crear imágenes PNG de diagramas de flujo de alta calidad"""
    
    def __init__(self, diagram: FlowDiagram):
        self.diagram = diagram
        # Configuración automática de alta calidad
        self.base_width = 1800    # Ancho base para alta calidad
        self.margin = 100         # Márgenes generosos
        self.node_width = 200     # Nodos más grandes para mejor legibilidad
        self.node_height = 100    # Altura aumentada
        self.font_size = 16       # Fuente más grande para nitidez
        self.spacing_y = 180      # Espaciado vertical aumentado
        
        # Colores mejorados con fondo #ececec
        self.colors = {
            'background': (236, 236, 236),      # Fondo #ececec como solicitado
            'node_fill': (255, 255, 255),       # Blanco puro
            'node_border': (60, 60, 60),        # Gris oscuro para contraste
            'decision_fill': (255, 248, 220),   # Amarillo muy suave
            'decision_border': (255, 140, 0),   # Naranja
            'start_end_fill': (240, 255, 240),  # Verde muy suave
            'start_end_border': (34, 139, 34),  # Verde
            'input_output_fill': (240, 248, 255), # Azul muy suave
            'input_output_border': (70, 130, 180), # Azul
            'text': (30, 30, 30),               # Gris muy oscuro para legibilidad
            'connection': (80, 80, 80)          # Gris para flechas
        }
        
        # Intentar cargar fuentes mejores
        self.font = self._load_best_font(self.font_size)
        self.font_bold = self._load_best_font(self.font_size + 1, bold=True)
        self.font_title = self._load_best_font(32, bold=True)  # Título aún más grande: 32px
        self.font_small = self._load_best_font(self.font_size - 2)
    
    def _load_best_font(self, size: int, bold: bool = False):
        """Carga la mejor fuente disponible, priorizando las incluidas en el paquete"""
        import os
        from pathlib import Path
        
        # Ruta a las fuentes incluidas en el paquete
        package_dir = Path(__file__).parent.parent
        fonts_dir = package_dir / "assets" / "fonts"
        
        font_paths = []
        
        if bold:
            font_paths = [
                # 1. Fuentes incluidas en el paquete (PRIORIDAD MÁXIMA)
                str(fonts_dir / "ProductSans-Bold.ttf"),
                str(fonts_dir / "Roboto-Bold.ttf"),
                str(fonts_dir / "GoogleSans-Bold.ttf"),
                
                # 2. Fuentes del sistema (Windows)
                "C:/Windows/Fonts/ProductSans-Bold.ttf",
                "C:/Windows/Fonts/Product Sans Bold.ttf",
                "C:/Windows/Fonts/segoeuib.ttf",   # Segoe UI Bold
                "C:/Windows/Fonts/arialbd.ttf",    # Arial Bold
                "C:/Windows/Fonts/calibrib.ttf",   # Calibri Bold
                
                # 3. macOS
                "/System/Library/Fonts/SF-Pro-Text-Bold.ttf",
                "/System/Library/Fonts/Arial Bold.ttf",
                
                # 4. Linux
                "/usr/share/fonts/truetype/roboto/Roboto-Bold.ttf",
                "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
            ]
        else:
            font_paths = [
                # 1. Fuentes incluidas en el paquete (PRIORIDAD MÁXIMA)
                str(fonts_dir / "ProductSans-Regular.ttf"),
                str(fonts_dir / "Roboto-Regular.ttf"),
                str(fonts_dir / "GoogleSans-Regular.ttf"),
                
                # 2. Fuentes del sistema (Windows)
                "C:/Windows/Fonts/ProductSans-Regular.ttf",
                "C:/Windows/Fonts/Product Sans Regular.ttf",
                "C:/Windows/Fonts/segoeui.ttf",    # Segoe UI
                "C:/Windows/Fonts/arial.ttf",      # Arial
                "C:/Windows/Fonts/calibri.ttf",    # Calibri
                
                # 3. macOS
                "/System/Library/Fonts/SF-Pro-Text-Regular.ttf",
                "/System/Library/Fonts/Arial.ttf",
                
                # 4. Linux
                "/usr/share/fonts/truetype/roboto/Roboto-Regular.ttf",
                "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
            ]
        
        # Intentar cargar fuentes en orden de prioridad
        for font_path in font_paths:
            try:
                if Path(font_path).exists():
                    return ImageFont.truetype(font_path, size)
            except Exception:
                continue
        
        # Fallback final: fuente por defecto del sistema
        return ImageFont.load_default()

    def _calculate_optimal_dimensions(self):
        """Calcula las dimensiones óptimas del canvas basado en el contenido"""
        if not self.diagram.nodes:
            return self.base_width, 600
        
        # Calcular layout si no está hecho
        if not any(hasattr(node, 'position') and node.position for node in self.diagram.nodes):
            self.diagram.calculate_layout()
        
        # Encontrar el rango de posiciones
        min_x = min(node.position[0] if hasattr(node, 'position') and node.position else 0 
                   for node in self.diagram.nodes)
        max_x = max(node.position[0] if hasattr(node, 'position') and node.position else 0 
                   for node in self.diagram.nodes)
        min_y = min(node.position[1] if hasattr(node, 'position') and node.position else 0 
                   for node in self.diagram.nodes)
        max_y = max(node.position[1] if hasattr(node, 'position') and node.position else 0 
                   for node in self.diagram.nodes)
        
        # Calcular dimensiones necesarias
        content_width = max_x - min_x + self.node_width
        content_height = max_y - min_y + self.node_height
        
        # Agregar márgenes y espacio para título más compacto
        self.width = max(self.base_width, content_width + 2 * self.margin)
        self.height = content_height + 2 * self.margin + 100  # +100 para título compacto
        
        # Asegurar alta calidad mínima
        self.width = max(self.width, 1600)
        self.height = max(self.height, 800)
        
        return self.width, self.height

    def _draw_custom_arrow(self, draw, start_pos, end_pos, color=(80, 80, 80)):
        """Dibuja una flecha personalizada elegante como en tu imagen"""
        x1, y1 = start_pos
        x2, y2 = end_pos
        
        # Calcular ángulo de la flecha
        import math
        dx = x2 - x1
        dy = y2 - y1
        length = math.sqrt(dx*dx + dy*dy)
        
        if length == 0:
            return
            
        # Normalizar dirección
        dx_norm = dx / length
        dy_norm = dy / length
        
        # Dibujar línea principal más gruesa y suave
        line_width = 3
        draw.line([x1, y1, x2, y2], fill=color, width=line_width)
        
        # Parámetros de la punta de flecha (más elegante)
        arrow_length = 15
        arrow_width = 8
        
        # Calcular puntos de la punta de flecha
        back_x = x2 - arrow_length * dx_norm
        back_y = y2 - arrow_length * dy_norm
        
        # Perpendicular para los lados de la flecha
        perp_x = -dy_norm * arrow_width
        perp_y = dx_norm * arrow_width
        
        # Puntos de la punta de flecha
        arrow_points = [
            (x2, y2),  # Punta
            (back_x + perp_x, back_y + perp_y),  # Lado izquierdo
            (back_x, back_y),  # Base (centro)
            (back_x - perp_x, back_y - perp_y),  # Lado derecho
        ]
        
        # Dibujar la punta de flecha rellena
        draw.polygon(arrow_points, fill=color, outline=color)

    def _draw_custom_arrow_with_label(self, draw, start_pos, end_pos, label=""):
        """Dibuja una flecha personalizada con etiqueta usando el diseño del SVG"""
        # Calcular puntos de borde de los nodos
        edge_start = self._get_node_edge_point(start_pos[0], start_pos[1], end_pos[0], end_pos[1])
        edge_end = self._get_node_edge_point(end_pos[0], end_pos[1], start_pos[0], start_pos[1])
        
        # Dibujar la flecha personalizada basada en el SVG
        self._draw_svg_style_arrow(draw, edge_start, edge_end, self.colors['connection'])
        
        # Dibujar etiqueta si existe
        if label:
            mid_x = (edge_start[0] + edge_end[0]) // 2
            mid_y = (edge_start[1] + edge_end[1]) // 2
            
            # Fondo blanco para la etiqueta
            bbox = draw.textbbox((0, 0), label, font=self.font)
            text_width = bbox[2] - bbox[0]
            text_height = bbox[3] - bbox[1]
            
            label_bg = [
                mid_x - text_width // 2 - 2,
                mid_y - text_height // 2 - 1,
                mid_x + text_width // 2 + 2,
                mid_y + text_height // 2 + 1
            ]
            draw.rectangle(label_bg, fill=self.colors['background'], 
                         outline=self.colors['background'])
            
            # Texto de la etiqueta
            draw.text((mid_x - text_width // 2, mid_y - text_height // 2), 
                     label, fill=self.colors['text'], font=self.font)

    def _draw_svg_style_arrow(self, draw, start_pos, end_pos, color=(80, 80, 80)):
        """Dibuja una flecha que mantiene la forma del SVG original, solo rotando"""
        x1, y1 = start_pos
        x2, y2 = end_pos
        
        # Calcular ángulo para rotación
        dx = x2 - x1
        dy = y2 - y1
        length = math.sqrt(dx*dx + dy*dy)
        
        if length == 0:
            return
            
        angle = math.atan2(dy, dx)
        
        # Dibujar línea recta (como en el SVG original)
        draw.line([start_pos, end_pos], fill=color, width=3)
        
        # Dibujar la flecha con la forma exacta del SVG, pero rotada
        self._draw_svg_arrowhead(draw, end_pos, angle, color)

    def _draw_svg_arrowhead(self, draw, end_point, angle, color):
        """Dibuja la punta de flecha con la forma exacta del SVG original"""
        x2, y2 = end_point
        
        # Dimensiones de la flecha basadas en el SVG original
        # El SVG original apunta hacia la izquierda, así que ajustamos
        arrow_length = 18
        arrow_width = 12
        curve_depth = 8
        
        # Puntos base de la flecha (forma del SVG original apuntando derecha)
        base_points = [
            (0, 0),                              # Punta
            (-arrow_length, -arrow_width),       # Lado superior
            (-arrow_length + curve_depth, 0),    # Curvatura interna
            (-arrow_length, arrow_width),        # Lado inferior
        ]
        
        # Rotar y trasladar los puntos según el ángulo necesario
        rotated_points = []
        for px, py in base_points:
            # Rotar punto
            cos_a = math.cos(angle)
            sin_a = math.sin(angle)
            rx = px * cos_a - py * sin_a
            ry = px * sin_a + py * cos_a
            
            # Trasladar al punto final
            final_x = x2 + rx
            final_y = y2 + ry
            rotated_points.append((final_x, final_y))
        
        # Dibujar la punta de flecha sólida
        draw.polygon(rotated_points, fill=color, outline=color)
    
    def render(self, filename: str = "flujograma.png", background_image: str = None) -> str:
        """
        Renderiza el flujograma con dimensiones y calidad automáticas optimizadas
        
        Args:
            filename: Nombre del archivo de salida
            background_image: Ruta a imagen de fondo (opcional)
        """
        # Calcular posiciones si no están calculadas
        if not any(hasattr(node, 'position') and node.position for node in self.diagram.nodes):
            self.diagram.calculate_layout()
        
        # Calcular dimensiones óptimas automáticamente
        self._calculate_optimal_dimensions()
        
        # Centrar el diagrama en el canvas
        self._center_diagram()
        
        # Crear imagen base con las dimensiones calculadas
        if background_image and os.path.exists(background_image):
            # Usar imagen de fondo
            try:
                bg_image = Image.open(background_image)
                # Redimensionar imagen de fondo al tamaño del canvas
                bg_image = bg_image.resize((self.width, self.height), Image.Resampling.LANCZOS)
                image = bg_image.convert('RGBA')
                
                # Crear overlay semitransparente para mejorar legibilidad
                overlay = Image.new('RGBA', (self.width, self.height), (236, 236, 236, 180))
                image = Image.alpha_composite(image, overlay)
                image = image.convert('RGB')
                
            except Exception as e:
                print(f"⚠️ Error cargando imagen de fondo: {e}")
                # Fallback a color sólido
                image = Image.new('RGB', (self.width, self.height), self.colors['background'])
        else:
            # Usar color de fondo sólido (#ececec)
            image = Image.new('RGB', (self.width, self.height), self.colors['background'])
        
        # Configurar draw con antialiasing mejorado
        draw = ImageDraw.Draw(image)
        
        # Añadir título si existe
        if self.diagram.title:
            self._draw_title(draw)
        
        # Dibujar conexiones primero con flechas personalizadas
        self._draw_connections_with_custom_arrows(draw)
        
        # Dibujar nodos con antialiasing
        self._draw_nodes(draw)
        
        # Guardar imagen con máxima calidad
        image.save(filename, 'PNG', quality=100, optimize=False)
        return filename
    
    def _center_diagram(self):
        """Centra el diagrama en el canvas asegurando que no se corte"""
        if not self.diagram.nodes:
            return
        
        # Encontrar límites del diagrama incluyendo el tamaño de los nodos
        positions = [node.position for node in self.diagram.nodes if node.position]
        if not positions:
            return
        
        min_x = min(pos[0] for pos in positions) - self.node_width // 2
        max_x = max(pos[0] for pos in positions) + self.node_width // 2
        min_y = min(pos[1] for pos in positions) - self.node_height // 2
        max_y = max(pos[1] for pos in positions) + self.node_height // 2
        
        # Calcular dimensiones del diagrama
        diagram_width = max_x - min_x
        diagram_height = max_y - min_y
        
        # Calcular offset para centrar, considerando márgenes
        available_width = self.width - 2 * self.margin
        available_height = self.height - 2 * self.margin
        
        # Espacio para título más compacto (más cerca del diagrama)
        title_space = 40 if self.diagram.title else 0
        available_height -= title_space
        
        offset_x = (available_width - diagram_width) // 2 + self.margin - min_x
        offset_y = (available_height - diagram_height) // 2 + self.margin + title_space - min_y
        
        # Aplicar offset a todos los nodos
        for node in self.diagram.nodes:
            if node.position:
                x, y = node.position
                node.position = (x + offset_x, y + offset_y)
    
    def _draw_title(self, draw: ImageDraw.Draw):
        """Dibuja el título del diagrama con fuente grande y elegante"""
        # Calcular posición centrada con fuente grande
        bbox = draw.textbbox((0, 0), self.diagram.title, font=self.font_title)
        text_width = bbox[2] - bbox[0]
        text_x = (self.width - text_width) // 2
        text_y = 10  # Título cerca del borde pero con espacio suficiente
        
        # Dibujar título con fuente grande y elegante
        draw.text((text_x, text_y), self.diagram.title, 
                 fill=self.colors['text'], font=self.font_title)
    
    def _draw_nodes(self, draw: ImageDraw.Draw):
        """Dibuja todos los nodos del diagrama"""
        for node in self.diagram.nodes:
            if not node.position:
                continue
            
            x, y = node.position
            
            if node.type == NodeType.START or node.type == NodeType.END:
                self._draw_oval_node(draw, x, y, node.text, 
                                   self.colors['start_end_fill'],
                                   self.colors['start_end_border'])
            
            elif node.type == NodeType.DECISION:
                self._draw_diamond_node(draw, x, y, node.text,
                                      self.colors['decision_fill'],
                                      self.colors['decision_border'])
            
            elif node.type == NodeType.INPUT_OUTPUT:
                self._draw_parallelogram_node(draw, x, y, node.text,
                                            self.colors['node_fill'],
                                            self.colors['node_border'])
            
            else:  # PROCESS y otros
                self._draw_rectangle_node(draw, x, y, node.text,
                                        self.colors['node_fill'],
                                        self.colors['node_border'])
    
    def _draw_rectangle_node(self, draw: ImageDraw.Draw, x: int, y: int, 
                           text: str, fill_color: Tuple, border_color: Tuple):
        """Dibuja un nodo rectangular (proceso)"""
        left = x - self.node_width // 2
        top = y - self.node_height // 2
        right = x + self.node_width // 2
        bottom = y + self.node_height // 2
        
        # Dibujar rectángulo
        draw.rectangle([left, top, right, bottom], 
                      fill=fill_color, outline=border_color, width=2)
        
        # Dibujar texto centrado
        self._draw_centered_text(draw, x, y, text)
    
    def _draw_oval_node(self, draw: ImageDraw.Draw, x: int, y: int, 
                       text: str, fill_color: Tuple, border_color: Tuple):
        """Dibuja un nodo oval (inicio/fin)"""
        left = x - self.node_width // 2
        top = y - self.node_height // 2
        right = x + self.node_width // 2
        bottom = y + self.node_height // 2
        
        # Dibujar óvalo
        draw.ellipse([left, top, right, bottom],
                    fill=fill_color, outline=border_color, width=2)
        
        # Dibujar texto centrado
        self._draw_centered_text(draw, x, y, text)
    
    def _draw_diamond_node(self, draw: ImageDraw.Draw, x: int, y: int,
                          text: str, fill_color: Tuple, border_color: Tuple):
        """Dibuja un nodo de diamante (decisión) más grande para evitar cortes de texto"""
        # Hacer el diamante más grande para acomodar mejor el texto
        diamond_size = max(self.node_width, self.node_height) // 2 + 20
        
        # Puntos del diamante
        points = [
            (x, y - diamond_size),  # Arriba
            (x + diamond_size, y),  # Derecha
            (x, y + diamond_size),  # Abajo
            (x - diamond_size, y)   # Izquierda
        ]
        
        # Dibujar diamante con borde más grueso
        draw.polygon(points, fill=fill_color, outline=border_color, width=3)
        
        # Dibujar texto centrado con espacio específico para diamante
        self._draw_centered_text(draw, x, y, text, max_width=diamond_size * 1.3)
    
    def _draw_parallelogram_node(self, draw: ImageDraw.Draw, x: int, y: int,
                               text: str, fill_color: Tuple, border_color: Tuple):
        """Dibuja un nodo de paralelogramo (entrada/salida)"""
        offset = 20
        left = x - self.node_width // 2
        top = y - self.node_height // 2
        right = x + self.node_width // 2
        bottom = y + self.node_height // 2
        
        # Puntos del paralelogramo
        points = [
            (left + offset, top),
            (right, top),
            (right - offset, bottom),
            (left, bottom)
        ]
        
        # Dibujar paralelogramo
        draw.polygon(points, fill=fill_color, outline=border_color, width=2)
        
        # Dibujar texto centrado
        self._draw_centered_text(draw, x, y, text)
    
    def _draw_centered_text(self, draw: ImageDraw.Draw, x: int, y: int, text: str, max_width: int = None):
        """Dibuja texto centrado en las coordenadas dadas con mejor manejo de texto"""
        if max_width is None:
            max_width = self.node_width - 20
        
        # Dividir texto en líneas si es muy largo
        lines = self._wrap_text(text, max_width)
        
        # Calcular altura total del texto con espaciado mejorado
        line_height = self.font_size + 4  # Más espacio entre líneas
        total_height = len(lines) * line_height
        
        # Posición inicial
        start_y = y - total_height // 2
        
        for i, line in enumerate(lines):
            # Obtener dimensiones del texto
            bbox = draw.textbbox((0, 0), line, font=self.font)
            text_width = bbox[2] - bbox[0]
            text_height = bbox[3] - bbox[1]
            
            # Calcular posición centrada
            text_x = x - text_width // 2
            text_y = start_y + i * line_height
            
            # Dibujar texto con mejor contraste
            draw.text((text_x, text_y), line, fill=self.colors['text'], font=self.font)
    
    def _wrap_text(self, text: str, max_width: int) -> list:
        """Divide el texto en líneas que caben en el ancho especificado"""
        words = text.split()
        lines = []
        current_line = []
        
        for word in words:
            # Estimar ancho de la línea actual + nueva palabra
            test_line = ' '.join(current_line + [word])
            
            # Usar el font real para calcular el ancho más precisamente
            try:
                bbox = ImageDraw.Draw(Image.new('RGB', (1, 1))).textbbox((0, 0), test_line, font=self.font)
                text_width = bbox[2] - bbox[0]
            except:
                # Fallback a estimación si hay error
                text_width = len(test_line) * 7
            
            if text_width <= max_width:
                current_line.append(word)
            else:
                if current_line:
                    lines.append(' '.join(current_line))
                    current_line = [word]
                else:
                    # Palabra muy larga, añadirla de todas formas
                    lines.append(word)
        
        if current_line:
            lines.append(' '.join(current_line))
        
        return lines
    
    def _draw_connections_with_custom_arrows(self, draw: ImageDraw.Draw):
        """Dibuja todas las conexiones entre nodos con flechas personalizadas"""
        for node in self.diagram.nodes:
            if not node.position:
                continue
            
            for connection in node.connections:
                target = connection.target
                if not target.position:
                    continue
                
                self._draw_custom_arrow_with_label(draw, node.position, target.position, connection.label)
    
    def _draw_connections(self, draw: ImageDraw.Draw):
        """Dibuja todas las conexiones entre nodos"""
        for node in self.diagram.nodes:
            if not node.position:
                continue
            
            for connection in node.connections:
                target = connection.target
                if not target.position:
                    continue
                
                self._draw_arrow(draw, node.position, target.position, connection.label)
    
    def _draw_arrow(self, draw: ImageDraw.Draw, start: Tuple[int, int], 
                   end: Tuple[int, int], label: str = ""):
        """Dibuja una flecha entre dos puntos"""
        x1, y1 = start
        x2, y2 = end
        
        # Calcular puntos de borde de los nodos
        edge_start = self._get_node_edge_point(x1, y1, x2, y2)
        edge_end = self._get_node_edge_point(x2, y2, x1, y1)
        
        # Dibujar línea
        draw.line([edge_start, edge_end], fill=self.colors['connection'], width=2)
        
        # Dibujar punta de flecha
        self._draw_arrowhead(draw, edge_start, edge_end)
        
        # Dibujar etiqueta si existe
        if label:
            mid_x = (edge_start[0] + edge_end[0]) // 2
            mid_y = (edge_start[1] + edge_end[1]) // 2
            
            # Fondo blanco para la etiqueta
            bbox = draw.textbbox((0, 0), label, font=self.font)
            text_width = bbox[2] - bbox[0]
            text_height = bbox[3] - bbox[1]
            
            label_bg = [
                mid_x - text_width // 2 - 2,
                mid_y - text_height // 2 - 1,
                mid_x + text_width // 2 + 2,
                mid_y + text_height // 2 + 1
            ]
            draw.rectangle(label_bg, fill=self.colors['background'], 
                         outline=self.colors['background'])
            
            # Texto de la etiqueta
            draw.text((mid_x - text_width // 2, mid_y - text_height // 2), 
                     label, fill=self.colors['text'], font=self.font)
    
    def _get_node_edge_point(self, x1: int, y1: int, x2: int, y2: int) -> Tuple[int, int]:
        """Calcula el punto en el borde del nodo para la conexión"""
        # Calcular ángulo
        angle = math.atan2(y2 - y1, x2 - x1)
        
        # Calcular offset desde el centro del nodo
        offset_x = int(self.node_width // 2 * math.cos(angle))
        offset_y = int(self.node_height // 2 * math.sin(angle))
        
        return (x1 + offset_x, y1 + offset_y)
    
    def _draw_arrowhead(self, draw: ImageDraw.Draw, start: Tuple[int, int], 
                       end: Tuple[int, int]):
        """Dibuja la punta de una flecha"""
        x1, y1 = start
        x2, y2 = end
        
        # Calcular ángulo y longitud de la punta
        angle = math.atan2(y2 - y1, x2 - x1)
        arrow_length = 10
        arrow_angle = math.pi / 6  # 30 grados
        
        # Puntos de la punta de flecha
        point1_x = x2 - arrow_length * math.cos(angle - arrow_angle)
        point1_y = y2 - arrow_length * math.sin(angle - arrow_angle)
        
        point2_x = x2 - arrow_length * math.cos(angle + arrow_angle)
        point2_y = y2 - arrow_length * math.sin(angle + arrow_angle)
        
        # Dibujar punta de flecha
        points = [(x2, y2), (point1_x, point1_y), (point2_x, point2_y)]
        draw.polygon(points, fill=self.colors['connection'])
