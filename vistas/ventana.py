import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import pandas as pd
from reportlab.lib.pagesizes import letter, landscape
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle
from reportlab.lib import colors
from PIL import Image, ImageTk
from io import BytesIO
import os
from tkcalendar import DateEntry
from datetime import datetime

class SistemaVentas:
    def __init__(self, root):
        self.root = root

        self.root.title("Sistema de Gestión de Ventas - admonventas")
        self.root.geometry("1200x800")
        self.root.iconbitmap("favicon.ico")
        self.style = ttk.Style()
        self.style.theme_use('default')
        self.style.configure('TFrame', background='#e3f0ff')
        self.style.configure('TLabel', background="#ffffff", foreground='#003366', font=('Arial', 11))
        self.style.configure('TButton', background='#cce4ff', foreground='#003366', font=('Arial', 11, 'bold'))
        self.style.configure('Accent.TButton', background='#003366', foreground='white', font=('Arial', 11, 'bold'))
        self.style.configure('TNotebook', background='#e3f0ff')
        self.style.configure('TNotebook.Tab', background='#cce4ff', foreground='#003366', font=('Arial', 11, 'bold'))
        self.style.configure('Dark.TLabelframe', background='#b3d1f7', bordercolor="#6ba3dc")
        self.style.configure('Dark.TLabelframe.Label', background='#003366', foreground='white', font=('Arial', 11, 'bold'))
        self.style.configure('Dark.Treeview', background='#b3d1f7', fieldbackground='#b3d1f7', foreground='#003366', font=('Arial', 11))
        self.root.configure(bg='#e3f0ff')
        self.ruta_imagen_producto = None  # ruta de la imagen del producto
        self.ruta_imagen_cliente = None   # ruta de la imagen del cliente
        self.img_tk_cliente = None

        # Crear directorios para imágenes si no existen
        # directorios legacy (no obligatorios cuando se guardan BLOBs)
        os.makedirs("imagenes_productos", exist_ok=True)
        os.makedirs("imagenes_clientes", exist_ok=True)
        
        # Registrar funciones de validación
        self.vcmd_integer = (self.root.register(self.validate_integer), '%P')
        self.vcmd_float = (self.root.register(self.validate_float), '%P')

    def crear_interfaz(self):
      
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill='both', expand=True, padx=10, pady=10)
        self.frame_clientes = ttk.Frame(self.notebook)
        self.frame_productos = ttk.Frame(self.notebook)
        self.frame_categorias = ttk.Frame(self.notebook)
        self.frame_ventas = ttk.Frame(self.notebook)
        self.frame_detalle_ventas = ttk.Frame(self.notebook)
        self.notebook.add(self.frame_clientes, text='👥Clientes')
        self.notebook.add(self.frame_productos, text='🍾Productos')
        self.notebook.add(self.frame_categorias, text='🌐Categorías')
        self.notebook.add(self.frame_ventas, text='🛒Realizar Venta')
        self.notebook.add(self.frame_detalle_ventas, text='🛍️Historial Ventas')

        self.configurar_pestaña_clientes()
        self.configurar_pestaña_productos()
        self.configurar_pestaña_categorias()
        self.configurar_pestaña_ventas()
        self.configurar_pestaña_detalle_ventas()

    # ========== MÉTODOS DE VALIDACIÓN PARA WIDGETS ==========

    def validate_integer(self, P):
        """Valida que la entrada sea un número entero."""
        return P.isdigit() or P == ""

    def validate_float(self, P):
        """Valida que la entrada sea un número flotante."""
        if P == "":
            return True
        try:
            float(P)
            return True
        except ValueError:
            return False

    def configurar_pestaña_clientes(self):
        frame = ttk.Frame(self.frame_clientes)

        frame.pack(fill='both', expand=True, padx=10, pady=10)
        frame_form = ttk.LabelFrame(frame, text="Registrar Cliente", style='Dark.TLabelframe')
        frame_form.pack(fill='x', padx=5, pady=5)

        ttk.Label(frame_form, text="Nombre:").grid(row=0, column=0, padx=5, pady=5, sticky='w')
        self.entry_nombre_cliente = ttk.Entry(frame_form, width=30)
        self.entry_nombre_cliente.grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(frame_form, text="Correo:").grid(row=1, column=0, padx=5, pady=5, sticky='w')
        self.entry_correo_cliente = ttk.Entry(frame_form, width=30)
        self.entry_correo_cliente.grid(row=1, column=1, padx=5, pady=5)

        ttk.Label(frame_form, text="Teléfono:").grid(row=2, column=0, padx=5, pady=5, sticky='w')
        self.entry_telefono_cliente = ttk.Entry(frame_form, width=30, validate="key", validatecommand=self.vcmd_integer)
        self.entry_telefono_cliente.grid(row=2, column=1, padx=5, pady=5)

        # Widgets para imagen del cliente (botón + vista previa)
        self.btn_seleccionar_img_cliente = ttk.Button(frame_form, text="Seleccionar Imagen")
        self.btn_seleccionar_img_cliente.grid(row=0, column=2, padx=5, pady=5)
        self.canvas_imagen_cliente = tk.Canvas(frame_form, width=150, height=150, bg="white", relief="solid")
        self.canvas_imagen_cliente.grid(row=0, column=3, rowspan=3, padx=10, pady=5)

        frame_botones = ttk.Frame(frame_form)
        frame_botones.grid(row=3, column=0, columnspan=4, pady=10)

        self.btn_guardar_cliente = ttk.Button(frame_botones, text="👥Guardar Cliente")
        self.btn_guardar_cliente.pack(side='left', padx=5)
        self.btn_actualizar_cliente = ttk.Button(frame_botones, text="🔄️Actualizar Cliente")
        self.btn_actualizar_cliente.pack(side='left', padx=5)
        self.btn_eliminar_cliente = ttk.Button(frame_botones, text="❌Eliminar Cliente")
        self.btn_eliminar_cliente.pack(side='left', padx=5)
        self.btn_limpiar_cliente = ttk.Button(frame_botones, text="🗑️Limpiar Campos")
        self.btn_limpiar_cliente.pack(side='left', padx=5)
        ttk.Button(frame_botones, text="🗳️Exportar a Excel", command=self.exportar_clientes_excel).pack(side='left', padx=5)
        ttk.Button(frame_botones, text="📄Exportar a PDF", command=self.exportar_clientes_pdf).pack(side='left', padx=5)

        frame_tree = ttk.LabelFrame(frame, text="Clientes Registrados", style='Dark.TLabelframe')
        frame_tree.pack(fill='both', expand=True, padx=5, pady=5)

        # Añadimos columna oculta para la ruta de la imagen
        self.tree_clientes = ttk.Treeview(frame_tree, columns=("ID", "Nombre", "Correo", "Teléfono", "Imagen"), show='headings', style='Dark.Treeview')
        self.tree_clientes.heading("ID", text="ID")
        self.tree_clientes.heading("Nombre", text="Nombre")
        self.tree_clientes.heading("Correo", text="Correo")
        self.tree_clientes.heading("Teléfono", text="Teléfono")
        self.tree_clientes.column("Imagen", width=0, stretch=tk.NO)
        self.tree_clientes.column("ID", width=50)
        self.tree_clientes.column("Nombre", width=150)
        self.tree_clientes.column("Correo", width=150)
        self.tree_clientes.column("Teléfono", width=100)

        scrollbar = ttk.Scrollbar(frame_tree, orient='vertical', command=self.tree_clientes.yview)
        self.tree_clientes.configure(yscrollcommand=scrollbar.set)
        self.tree_clientes.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        # El bind se hará en el controlador
        
    def mostrar_clientes_en_treeview(self, clientes):
        """Limpia el treeview y lo llena con una lista de clientes."""
        try:
            for item in self.tree_clientes.get_children():
                self.tree_clientes.delete(item)
            for cliente in clientes:
                self.tree_clientes.insert('', 'end', values=(cliente.cliente_id, cliente.nombre, cliente.correo, cliente.telefono, cliente.imagen or ''))
        except Exception as e:
            messagebox.showerror("Error", f"No se pudieron cargar los clientes: {e}")

    def obtener_datos_formulario_cliente(self):
        """Devuelve los datos actuales del formulario de cliente."""
        # Si hay una nueva imagen seleccionada, usa esa. Si no, usa la que ya estaba cargada.
        imagen_existente_valores = self.tree_clientes.item(self.tree_clientes.selection())['values']
        imagen_existente = imagen_existente_valores[4] if len(imagen_existente_valores) > 4 else None
        imagen_a_guardar = self.ruta_imagen_cliente if self.ruta_imagen_cliente is not None else imagen_existente

        return {
            "nombre": self.entry_nombre_cliente.get(),
            "correo": self.entry_correo_cliente.get(),
            "telefono": self.entry_telefono_cliente.get(),
            "ruta_imagen": imagen_a_guardar
        }

    def rellenar_formulario_cliente(self, event):
        """Rellena el formulario con los datos del cliente seleccionado en la tabla."""
        seleccion = self.tree_clientes.selection()
        if seleccion:
            item = self.tree_clientes.item(seleccion[0])['values']
            self.entry_nombre_cliente.delete(0, tk.END)
            self.entry_nombre_cliente.insert(0, item[1])
            self.entry_correo_cliente.delete(0, tk.END)
            self.entry_correo_cliente.insert(0, item[2])
            self.entry_telefono_cliente.delete(0, tk.END)
            self.entry_telefono_cliente.insert(0, item[3])
            # Cargar imagen asociada
            self.ruta_imagen_cliente = item[4] if len(item) > 4 else None
            self.mostrar_imagen_cliente(self.ruta_imagen_cliente)
    
    def mostrar_imagen_cliente(self, ruta_imagen): # Corregido
        if not hasattr(self, 'canvas_imagen_cliente'):
            return
        self.canvas_imagen_cliente.delete("all")
        if not ruta_imagen:
            return
        try:
            if isinstance(ruta_imagen, (bytes, bytearray)):
                img = Image.open(BytesIO(ruta_imagen))
            elif isinstance(ruta_imagen, str) and os.path.exists(ruta_imagen):
                img = Image.open(ruta_imagen)
            else:
                return
            img.thumbnail((150, 150)) # Ajustado a 150x150
            self.img_tk_cliente = ImageTk.PhotoImage(img)
            self.canvas_imagen_cliente.create_image(75, 75, image=self.img_tk_cliente)
        except Exception:
            return

    def limpiar_campos_cliente(self):
        self.entry_nombre_cliente.delete(0, tk.END)
        self.entry_correo_cliente.delete(0, tk.END)
        self.entry_telefono_cliente.delete(0, tk.END)
        self.tree_clientes.selection_remove(self.tree_clientes.selection())
        # Limpiar imagen
        if hasattr(self, 'canvas_imagen_cliente'):
            self.canvas_imagen_cliente.delete("all")
        self.ruta_imagen_cliente = None

    def obtener_id_cliente_seleccionado(self):
        """Devuelve el ID del cliente seleccionado en la tabla, o None si no hay selección."""
        seleccion = self.tree_clientes.selection()
        if seleccion:
            return self.tree_clientes.item(seleccion[0])['values'][0]
        return None

    def abrir_dialogo_imagen(self):
        """Abre el dialogo para seleccionar un archivo y devuelve la ruta."""
        return filedialog.askopenfilename(
            title="Seleccionar imagen de cliente",
            filetypes=[("Archivos de imagen", "*.jpg *.jpeg *.png *.gif")]
        )

    def establecer_ruta_imagen_cliente(self, ruta_destino, ruta_origen_preview):
        self.ruta_imagen_cliente = ruta_destino
        self.mostrar_imagen_cliente(ruta_origen_preview)

    def exportar_clientes_excel(self):
        try:
            from modelos.cliente import Cliente
            clientes = Cliente.obtener_todos()
            if not clientes:
                messagebox.showinfo("Información", "No hay clientes para exportar.")
                return
            datos = [{'ID': c.cliente_id, 'Nombre': c.nombre, 'Correo': c.correo, 'Teléfono': c.telefono} for c in clientes]
            df = pd.DataFrame(datos)
            df.to_excel("reporte_clientes.xlsx", index=False, engine='openpyxl')
            messagebox.showinfo("Éxito", "Reporte de clientes exportado a 'reporte_clientes.xlsx'")
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo exportar a Excel: {e}")

    def exportar_clientes_pdf(self):
        try:
            from modelos.cliente import Cliente
            clientes = Cliente.obtener_todos()
            if not clientes:
                messagebox.showinfo("Información", "No hay clientes para exportar.")
                return

            filepath = "reporte_clientes.pdf"
            doc = SimpleDocTemplate(filepath, pagesize=landscape(letter))
            elements = []

            data = [['ID', 'Nombre', 'Correo', 'Teléfono']]
            for c in clientes:
                data.append([c.cliente_id, c.nombre, c.correo, c.telefono])

            table = Table(data)
            style = TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ])
            table.setStyle(style)
            elements.append(table)
            doc.build(elements)
            messagebox.showinfo("Éxito", f"Reporte de clientes exportado a '{filepath}'")
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo exportar a PDF: {e}. Asegúrate de tener 'reportlab' instalado (pip install reportlab).")
    # ========== MÉTODOS PARA PRODUCTOS ==========

    def configurar_pestaña_productos(self):
        frame = ttk.Frame(self.frame_productos)

        frame.pack(fill='both', expand=True, padx=10, pady=10)
        frame_form = ttk.LabelFrame(frame, text="Registrar Producto", style='Dark.TLabelframe')
        frame_form.pack(fill='x', padx=5, pady=5)

        ttk.Label(frame_form, text="Nombre:").grid(row=0, column=0, padx=5, pady=5, sticky='w')
        self.entry_nombre_producto = ttk.Entry(frame_form, width=30)
        self.entry_nombre_producto.grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(frame_form, text="Precio:").grid(row=1, column=0, padx=5, pady=5, sticky='w')
        self.entry_precio_producto = ttk.Entry(frame_form, width=30, validate="key", validatecommand=self.vcmd_float)
        self.entry_precio_producto.grid(row=1, column=1, padx=5, pady=5)

        ttk.Label(frame_form, text="Stock:").grid(row=2, column=0, padx=5, pady=5, sticky='w')
        self.entry_stock_producto = ttk.Entry(frame_form, width=30, validate="key", validatecommand=self.vcmd_integer)
        self.entry_stock_producto.grid(row=2, column=1, padx=5, pady=5)

        # Nuevos widgets para la imagen
        self.btn_seleccionar_img_producto = ttk.Button(frame_form, text="Seleccionar Imagen")
        self.btn_seleccionar_img_producto.grid(row=0, column=2, padx=5, pady=5)
        self.canvas_imagen = tk.Canvas(frame_form, width=150, height=150, bg="white", relief="solid")
        self.canvas_imagen.grid(row=0, column=3, rowspan=3, padx=10, pady=5)

        frame_botones = ttk.Frame(frame_form)
        frame_botones.grid(row=3, column=0, columnspan=4, pady=10)

        self.btn_guardar_producto = ttk.Button(frame_botones, text="✅Guardar Producto")
        self.btn_guardar_producto.pack(side='left', padx=5)
        self.btn_actualizar_producto = ttk.Button(frame_botones, text="🔄️Actualizar Producto")
        self.btn_actualizar_producto.pack(side='left', padx=5)
        self.btn_eliminar_producto = ttk.Button(frame_botones, text="❌Eliminar Producto")
        self.btn_eliminar_producto.pack(side='left', padx=5)
        self.btn_limpiar_producto = ttk.Button(frame_botones, text="🗑️Limpiar Campos")
        self.btn_limpiar_producto.pack(side='left', padx=5)
        ttk.Button(frame_botones, text="🗳️Exportar a Excel", command=self.exportar_productos_excel).pack(side='left', padx=5)
        ttk.Button(frame_botones, text="📄Exportar a PDF", command=self.exportar_productos_pdf).pack(side='left', padx=5)

        frame_tree = ttk.LabelFrame(frame, text="Productos Registrados", style='Dark.TLabelframe')
        frame_tree.pack(fill='both', expand=True, padx=5, pady=5)

        self.tree_productos = ttk.Treeview(frame_tree, columns=("ID", "Nombre", "Precio", "Stock", "Imagen"), show='headings', style='Dark.Treeview')
        self.tree_productos.heading("ID", text="ID")
        self.tree_productos.heading("Nombre", text="Nombre")
        self.tree_productos.heading("Precio", text="Precio")
        self.tree_productos.heading("Stock", text="Stock")
        self.tree_productos.column("ID", width=50)
        self.tree_productos.column("Nombre", width=150)
        self.tree_productos.column("Precio", width=100)
        self.tree_productos.column("Stock", width=80)
        self.tree_productos.column("Imagen", width=0, stretch=tk.NO) # Ocultar columna de imagen


        scrollbar = ttk.Scrollbar(frame_tree, orient='vertical', command=self.tree_productos.yview)
        self.tree_productos.configure(yscrollcommand=scrollbar.set)
        self.tree_productos.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        # El bind se hará en el controlador

    def mostrar_productos_en_treeview(self, productos):
        try:
            for item in self.tree_productos.get_children():
                self.tree_productos.delete(item)
            for producto in productos:
                self.tree_productos.insert('', 'end', values=(producto.producto_id, producto.nombre, producto.precio, producto.stock, producto.imagen or ''))
        except Exception as e:
            messagebox.showerror("Error", f"No se pudieron cargar los productos: {e}")

    def rellenar_formulario_producto(self, event):
        seleccion = self.tree_productos.selection()
        if seleccion:
            item = self.tree_productos.item(seleccion[0])['values']
            self.entry_nombre_producto.delete(0, tk.END)
            self.entry_nombre_producto.insert(0, item[1])
            self.entry_precio_producto.delete(0, tk.END)
            self.entry_precio_producto.insert(0, item[2])
            self.entry_stock_producto.delete(0, tk.END)
            self.entry_stock_producto.insert(0, item[3])
            # Cargar imagen asociada
            self.ruta_imagen_producto = item[4] if len(item) > 4 else None
            self.mostrar_imagen_producto(self.ruta_imagen_producto)

    def obtener_datos_formulario_producto(self):
        """Devuelve los datos actuales del formulario de producto."""
        imagen_existente_valores = self.tree_productos.item(self.tree_productos.selection())['values']
        imagen_existente = imagen_existente_valores[4] if len(imagen_existente_valores) > 4 else None
        imagen_a_guardar = self.ruta_imagen_producto if self.ruta_imagen_producto is not None else imagen_existente

        return {
            "nombre": self.entry_nombre_producto.get(),
            "precio": self.entry_precio_producto.get(),
            "stock": self.entry_stock_producto.get(),
            "ruta_imagen": imagen_a_guardar
        }

    def obtener_id_producto_seleccionado(self):
        seleccion = self.tree_productos.selection()
        return self.tree_productos.item(seleccion[0])['values'][0] if seleccion else None

    def mostrar_imagen_producto(self, ruta_imagen):
        self.canvas_imagen.delete("all")
        if not ruta_imagen:
            return
        try:
            if isinstance(ruta_imagen, (bytes, bytearray)):
                img = Image.open(BytesIO(ruta_imagen))
            elif isinstance(ruta_imagen, str) and os.path.exists(ruta_imagen):
                img = Image.open(ruta_imagen)
            else:
                return
            img.thumbnail((150, 150))
            self.img_tk = ImageTk.PhotoImage(img)
            self.canvas_imagen.create_image(75, 75, image=self.img_tk)
        except Exception:
            return

    def limpiar_campos_producto(self):
        self.entry_nombre_producto.delete(0, tk.END)
        self.entry_precio_producto.delete(0, tk.END)
        self.entry_stock_producto.delete(0, tk.END)
        self.canvas_imagen.delete("all")
        self.ruta_imagen_producto = None
        self.tree_productos.selection_remove(self.tree_productos.selection())

    def seleccionar_imagen_producto(self):
        ruta_archivo = filedialog.askopenfilename(
            title="Seleccionar imagen de producto",
            filetypes=[("Archivos de imagen", "*.jpg *.jpeg *.png *.gif")]
        )
        if ruta_archivo:
            # Copiar imagen a la carpeta local y guardar la ruta relativa
            nombre_archivo = os.path.basename(ruta_archivo)
            ruta_destino = os.path.join("imagenes_productos", nombre_archivo)
            self.ruta_imagen_producto = ruta_destino
            self.mostrar_imagen_producto(ruta_archivo) # Mostrar la previsualización desde la ruta original

    def exportar_productos_excel(self):
        try:
            from modelos.producto import Producto
            productos = Producto.obtener_todos()
            if not productos:
                messagebox.showinfo("Información", "No hay productos para exportar.")
                return
            datos = [{'ID': p.producto_id, 'Nombre': p.nombre, 'Precio': p.precio, 'Stock': p.stock} for p in productos]
            df = pd.DataFrame(datos)
            df.to_excel("reporte_productos.xlsx", index=False, engine='openpyxl')
            messagebox.showinfo("Éxito", "Reporte de productos exportado a 'reporte_productos.xlsx'")
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo exportar a Excel: {e}")

    def exportar_productos_pdf(self):
        try:
            from modelos.producto import Producto
            productos = Producto.obtener_todos()
            if not productos:
                messagebox.showinfo("Información", "No hay productos para exportar.")
                return

            filepath = "reporte_productos.pdf"
            doc = SimpleDocTemplate(filepath, pagesize=letter)
            elements = []

            data = [['ID', 'Nombre', 'Precio', 'Stock']]
            for p in productos:
                data.append([p.producto_id, p.nombre, f"${p.precio:.2f}", p.stock])

            table = Table(data)
            style = TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ])
            table.setStyle(style)
            elements.append(table)
            doc.build(elements)
            messagebox.showinfo("Éxito", f"Reporte de productos exportado a '{filepath}'")
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo exportar a PDF: {e}. Asegúrate de tener 'reportlab' instalado (pip install reportlab).")
    # ========== MÉTODOS PARA CATEGORÍAS ==========

    def configurar_pestaña_categorias(self):
        frame = ttk.Frame(self.frame_categorias)

        frame.pack(fill='both', expand=True, padx=10, pady=10)
        frame_form = ttk.LabelFrame(frame, text="Registrar Categoría", style='Dark.TLabelframe')
        frame_form.pack(fill='x', padx=5, pady=5)

        ttk.Label(frame_form, text="Nombre:").grid(row=0, column=0, padx=5, pady=5, sticky='w')
        self.entry_nombre_categoria = ttk.Entry(frame_form, width=30)
        self.entry_nombre_categoria.grid(row=0, column=1, padx=5, pady=5)

        frame_botones = ttk.Frame(frame_form)
        frame_botones.grid(row=1, column=0, columnspan=2, pady=10)

        self.btn_guardar_categoria = ttk.Button(frame_botones, text="✅Guardar Categoría")
        self.btn_guardar_categoria.pack(side='left', padx=5)
        self.btn_actualizar_categoria = ttk.Button(frame_botones, text="🔄️Actualizar Categoría")
        self.btn_actualizar_categoria.pack(side='left', padx=5)
        self.btn_eliminar_categoria = ttk.Button(frame_botones, text="❌Eliminar Categoría")
        self.btn_eliminar_categoria.pack(side='left', padx=5)
        self.btn_limpiar_categoria = ttk.Button(frame_botones, text="🗑️Limpiar Campo")
        self.btn_limpiar_categoria.pack(side='left', padx=5)
        ttk.Button(frame_botones, text="🗳️Exportar a Excel", command=self.exportar_categorias_excel).pack(side='left', padx=5)
        ttk.Button(frame_botones, text="📄Exportar a PDF", command=self.exportar_categorias_pdf).pack(side='left', padx=5)

        frame_tree = ttk.LabelFrame(frame, text="Categorías Registradas", style='Dark.TLabelframe')
        frame_tree.pack(fill='both', expand=True, padx=5, pady=5)

        self.tree_categorias = ttk.Treeview(frame_tree, columns=("ID", "Nombre"), show='headings', style='Dark.Treeview')
        self.tree_categorias.heading("ID", text="ID")
        self.tree_categorias.heading("Nombre", text="Nombre")
        self.tree_categorias.column("ID", width=50)
        self.tree_categorias.column("Nombre", width=200)

        scrollbar = ttk.Scrollbar(frame_tree, orient='vertical', command=self.tree_categorias.yview)
        self.tree_categorias.configure(yscrollcommand=scrollbar.set)
        self.tree_categorias.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        # El bind se hará en el controlador

    def mostrar_categorias_en_treeview(self, categorias):
        try:
            for item in self.tree_categorias.get_children():
                self.tree_categorias.delete(item)
            for categoria in categorias:
                self.tree_categorias.insert('', 'end', values=(categoria.categoria_id, categoria.nombre))
        except Exception as e:
            messagebox.showerror("Error", f"No se pudieron cargar las categorías: {e}")

    def rellenar_formulario_categoria(self, event):
        seleccion = self.tree_categorias.selection()
        if seleccion:
            item = self.tree_categorias.item(seleccion[0])['values']
            self.entry_nombre_categoria.delete(0, tk.END)
            self.entry_nombre_categoria.insert(0, item[1])

    def obtener_datos_formulario_categoria(self):
        return self.entry_nombre_categoria.get()

    def obtener_id_categoria_seleccionada(self):
        seleccion = self.tree_categorias.selection()
        return self.tree_categorias.item(seleccion[0])['values'][0] if seleccion else None

    def limpiar_campos_categoria(self):
        self.entry_nombre_categoria.delete(0, tk.END)
        self.tree_categorias.selection_remove(self.tree_categorias.selection())

    def exportar_categorias_excel(self):
        try:
            from modelos.categoria import Categoria
            categorias = Categoria.obtener_todos()
            if not categorias:
                messagebox.showinfo("Información", "No hay categorías para exportar.")
                return
            datos = [{'ID': c.categoria_id, 'Nombre': c.nombre} for c in categorias]
            df = pd.DataFrame(datos)
            df.to_excel("reporte_categorias.xlsx", index=False, engine='openpyxl')
            messagebox.showinfo("Éxito", "Reporte de categorías exportado a 'reporte_categorias.xlsx'")
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo exportar a Excel: {e}")

    def exportar_categorias_pdf(self):
        try:
            from modelos.categoria import Categoria
            categorias = Categoria.obtener_todos()
            if not categorias:
                messagebox.showinfo("Información", "No hay categorías para exportar.")
                return

            filepath = "reporte_categorias.pdf"
            doc = SimpleDocTemplate(filepath, pagesize=letter)
            elements = []

            data = [['ID', 'Nombre']]
            for c in categorias:
                data.append([c.categoria_id, c.nombre])

            table = Table(data)
            style = TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ])
            table.setStyle(style)
            elements.append(table)
            doc.build(elements)
            messagebox.showinfo("Éxito", f"Reporte de categorías exportado a '{filepath}'")
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo exportar a PDF: {e}. Asegúrate de tener 'reportlab' instalado (pip install reportlab).")
    # ========== MÉTODOS PARA VENTAS ==========

    def configurar_pestaña_ventas(self):

        frame_principal = ttk.Frame(self.frame_ventas)
        frame_principal.pack(fill='both', expand=True, padx=10, pady=10)
        frame_izquierdo = ttk.LabelFrame(frame_principal, text="Seleccionar Productos", style='Dark.TLabelframe')
        frame_izquierdo.pack(side='left', fill='both', expand=True, padx=5, pady=5)
        frame_derecho = ttk.LabelFrame(frame_principal, text="Carrito de Compra", style='Dark.TLabelframe')
        frame_derecho.pack(side='right', fill='both', expand=True, padx=5, pady=5)

        ttk.Label(frame_izquierdo, text="Cliente:").grid(row=0, column=0, padx=5, pady=5, sticky='w')
        self.combo_cliente = ttk.Combobox(frame_izquierdo, width=30)
        self.combo_cliente.grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(frame_izquierdo, text="Producto:").grid(row=1, column=0, padx=5, pady=5, sticky='w')
        self.combo_producto = ttk.Combobox(frame_izquierdo, width=30)
        self.combo_producto.grid(row=1, column=1, padx=5, pady=5)
        # El bind se hará en el controlador
        
        self.frame_info_producto = ttk.LabelFrame(frame_izquierdo, text="Información del Producto")
        self.frame_info_producto.grid(row=2, column=0, columnspan=2, padx=5, pady=5, sticky='we')

        ttk.Label(self.frame_info_producto, text="Precio:").grid(row=0, column=0, padx=5, pady=2, sticky='w')
        self.label_precio = ttk.Label(self.frame_info_producto, text="$0.00")
        self.label_precio.grid(row=0, column=1, padx=5, pady=2, sticky='w')

        ttk.Label(self.frame_info_producto, text="Stock:").grid(row=1, column=0, padx=5, pady=2, sticky='w')
        self.label_stock = ttk.Label(self.frame_info_producto, text="0")
        self.label_stock.grid(row=1, column=1, padx=5, pady=2, sticky='w')

        ttk.Label(frame_izquierdo, text="Cantidad:").grid(row=3, column=0, padx=5, pady=5, sticky='w')
        self.spin_cantidad = tk.Spinbox(frame_izquierdo, from_=1, to=100, width=10)
        self.spin_cantidad.grid(row=3, column=1, padx=5, pady=5, sticky='w')

        self.btn_agregar_carrito = ttk.Button(frame_izquierdo, text="Agregar al Carrito")
        self.btn_agregar_carrito.grid(row=4, column=0, columnspan=2, pady=10)
        self.tree_carrito = ttk.Treeview(frame_derecho, columns=('Producto', 'Cantidad', 'Precio', 'Subtotal'), show='headings', style='Dark.Treeview')

        self.tree_carrito.heading('Producto', text='Producto')
        self.tree_carrito.heading('Cantidad', text='Cantidad')
        self.tree_carrito.heading('Precio', text='Precio Unit.')
        self.tree_carrito.heading('Subtotal', text='Subtotal')
        self.tree_carrito.column('Producto', width=150)
        self.tree_carrito.column('Cantidad', width=80)
        self.tree_carrito.column('Precio', width=100)
        self.tree_carrito.column('Subtotal', width=100)

        scrollbar_carrito = ttk.Scrollbar(frame_derecho, orient='vertical', command=self.tree_carrito.yview)
        self.tree_carrito.configure(yscrollcommand=scrollbar_carrito.set)
        self.tree_carrito.pack(fill='both', expand=True)
        scrollbar_carrito.pack(side='right', fill='y')

        frame_total = ttk.Frame(frame_derecho)
        frame_total.pack(fill='x', pady=10)

        ttk.Label(frame_total, text="TOTAL:", font=('Arial', 12, 'bold')).pack(side='left', padx=5)
        self.label_total = ttk.Label(frame_total, text="$0.00", font=('Arial', 12, 'bold'))
        self.label_total.pack(side='left', padx=5)

        frame_botones_carrito = ttk.Frame(frame_derecho)
        frame_botones_carrito.pack(side='right', fill='y', padx=10, pady=10)

        self.btn_quitar_producto_carrito = ttk.Button(frame_botones_carrito, text="❌Quitar Producto", width=20)
        self.btn_quitar_producto_carrito.pack(pady=5)
        self.btn_limpiar_carrito = ttk.Button(frame_botones_carrito, text="🗑️Limpiar Carrito", width=20)
        self.btn_limpiar_carrito.pack(pady=5)
        self.btn_realizar_venta = ttk.Button(frame_botones_carrito, text="✅Realizar Venta", style='Accent.TButton', width=20)
        self.btn_realizar_venta.pack(pady=5)
        
    def configurar_pestaña_detalle_ventas(self):
        frame_principal = ttk.Frame(self.frame_detalle_ventas)

        frame_principal.pack(fill='both', expand=True, padx=10, pady=10)
        frame_filtros = ttk.LabelFrame(frame_principal, text="Filtros")
        frame_filtros.pack(fill='x', padx=5, pady=5)

        ttk.Label(frame_filtros, text="Fecha desde:").grid(row=0, column=0, padx=5, pady=5)
        self.entry_fecha_desde = DateEntry(frame_filtros, width=12, date_pattern='y-mm-dd',
                                           background='#003366', foreground='white', borderwidth=2)
        self.entry_fecha_desde.grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(frame_filtros, text="Fecha hasta:").grid(row=0, column=2, padx=5, pady=5)
        self.entry_fecha_hasta = DateEntry(frame_filtros, width=12, date_pattern='y-mm-dd',
                                           background='#003366', foreground='white', borderwidth=2)
        self.entry_fecha_hasta.grid(row=0, column=3, padx=5, pady=5)

        self.btn_buscar_ventas = ttk.Button(frame_filtros, text="Buscar")
        self.btn_buscar_ventas.grid(row=0, column=4, padx=5, pady=5)
        self.btn_exportar_ventas_excel = ttk.Button(frame_filtros, text="Exportar a Excel")
        self.btn_exportar_ventas_excel.grid(row=0, column=5, padx=5, pady=5)
        self.btn_exportar_ventas_pdf = ttk.Button(frame_filtros, text="Exportar a PDF")
        self.btn_exportar_ventas_pdf.grid(row=0, column=6, padx=5, pady=5)
        frame_tree = ttk.LabelFrame(frame_principal, text="Ventas Realizadas", style='Dark.TLabelframe')
        frame_tree.pack(fill='both', expand=True, padx=5, pady=5)

        self.tree_ventas = ttk.Treeview(frame_tree, columns=('ID', 'Fecha', 'Cliente', 'Total'), show='headings', style='Dark.Treeview')
        self.tree_ventas.heading('ID', text='ID Venta')
        self.tree_ventas.heading('Fecha', text='Fecha')
        self.tree_ventas.heading('Cliente', text='Cliente')
        self.tree_ventas.heading('Total', text='Total')
        self.tree_ventas.column('ID', width=80)
        self.tree_ventas.column('Fecha', width=150)
        self.tree_ventas.column('Cliente', width=200)
        self.tree_ventas.column('Total', width=100)

        scrollbar_ventas = ttk.Scrollbar(frame_tree, orient='vertical', command=self.tree_ventas.yview)
        self.tree_ventas.configure(yscrollcommand=scrollbar_ventas.set)
        self.tree_ventas.pack(side='left', fill='both', expand=True)
        scrollbar_ventas.pack(side='right', fill='y')
        # El bind se hará en el controlador

        frame_detalle = ttk.LabelFrame(frame_principal, text="Detalle de Venta", style='Dark.TLabelframe')
        frame_detalle.pack(fill='x', padx=5, pady=5)

        self.tree_detalle_venta = ttk.Treeview(frame_detalle, columns=('Producto', 'Cantidad', 'Precio', 'Subtotal'), show='headings', style='Dark.Treeview')
        self.tree_detalle_venta.heading('Producto', text='Producto')
        self.tree_detalle_venta.heading('Cantidad', text='Cantidad')
        self.tree_detalle_venta.heading('Precio', text='Precio Unit.')
        self.tree_detalle_venta.heading('Subtotal', text='Subtotal')

        for col in ('Producto', 'Cantidad', 'Precio', 'Subtotal'):
            self.tree_detalle_venta.column(col, width=120)
        self.tree_detalle_venta.pack(fill='x')

    def actualizar_combo_clientes(self, clientes):
        self.combo_cliente['values'] = clientes

    def actualizar_combo_productos(self, productos):
        self.combo_producto['values'] = productos

    def actualizar_labels_info_producto(self, precio, stock):
        self.label_precio.config(text=f"${precio:.2f}")
        self.label_stock.config(text=str(stock))

    def obtener_cantidad_venta(self):
        return int(self.spin_cantidad.get())

    def actualizar_tree_carrito(self, carrito, total_venta):
        for item in self.tree_carrito.get_children():
            self.tree_carrito.delete(item)
        
        for item in carrito:
            subtotal = item['cantidad'] * item['precio']
            self.tree_carrito.insert('', 'end', values=(item['nombre'], item['cantidad'], f"${item['precio']:.2f}", f"${subtotal:.2f}"))
        
        self.label_total.config(text=f"${total_venta:.2f}")

    def obtener_producto_seleccionado_carrito(self):
        seleccion = self.tree_carrito.selection()
        if seleccion:
            return self.tree_carrito.item(seleccion[0])['values'][0]
        return None

    def obtener_cliente_seleccionado_venta(self):
        return self.combo_cliente.get()

    def obtener_fechas_filtro_historial(self):
        return {
            "desde": self.entry_fecha_desde.get(),
            "hasta": self.entry_fecha_hasta.get()
        }

    def mostrar_ventas_en_treeview(self, ventas):
        for item in self.tree_ventas.get_children():
            self.tree_ventas.delete(item)
        for venta in ventas:
            self.tree_ventas.insert('', 'end', values=venta)

    def obtener_id_venta_seleccionada(self):
        seleccion = self.tree_ventas.selection()
        return self.tree_ventas.item(seleccion[0])['values'][0] if seleccion else None

    def mostrar_detalle_venta_en_treeview(self, detalles):
        self.limpiar_tree_detalle_venta()
        for detalle in detalles:
            self.tree_detalle_venta.insert('', 'end', values=detalle)

    def limpiar_tree_detalle_venta(self):
        for item in self.tree_detalle_venta.get_children():
            self.tree_detalle_venta.delete(item)

    def exportar_ventas_excel(self, ventas):
        df = pd.DataFrame(ventas, columns=['ID Venta', 'Fecha', 'Cliente', 'Total'])
        df.to_excel("reporte_ventas.xlsx", index=False, engine='openpyxl')

    def exportar_ventas_pdf(self, ventas):
        filepath = "reporte_ventas.pdf"
        doc = SimpleDocTemplate(filepath, pagesize=letter)
        elements = []

        data = [['ID Venta', 'Fecha', 'Cliente', 'Total']]
        for v in ventas:
            fecha = v[1].strftime('%Y-%m-%d %H:%M:%S') if isinstance(v[1], datetime) else v[1]
            total = f"${v[3]:.2f}"
            data.append([v[0], fecha, v[2], total])

        table = Table(data)
        style = TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ])
        table.setStyle(style)
        elements.append(table)
        doc.build(elements)
            
    def __del__(self):
        # ...existing code...
        pass
