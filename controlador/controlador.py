import os
import shutil
from tkinter import messagebox, filedialog
from modelos.cliente import Cliente
from modelos.producto import Producto
from modelos.categoria import Categoria
from modelos.venta import Venta
from modelos.detalle_venta import DetalleVenta

class AppController:
    def __init__(self, view):
        """
        Inicializa el controlador.
        :param view: La instancia de la vista (SistemaVentas) que este controlador manejará.
        """
        self.view = view
        # Estado de la aplicación
        self.carrito = []
        self.total_venta = 0.0
        self.productos_disponibles = {}

    def conectar_eventos(self):
        """Conecta los widgets de la vista con los métodos de este controlador."""
        # Pestaña Clientes
        self.view.btn_guardar_cliente.config(command=self.guardar_cliente)
        self.view.btn_actualizar_cliente.config(command=self.actualizar_cliente)
        self.view.btn_eliminar_cliente.config(command=self.eliminar_cliente)
        self.view.btn_limpiar_cliente.config(command=self.limpiar_campos_cliente)
        self.view.btn_seleccionar_img_cliente.config(command=self.seleccionar_imagen_cliente)
        self.view.tree_clientes.bind('<<TreeviewSelect>>', self.seleccionar_cliente_de_lista)

        # Pestaña Productos
        self.view.btn_guardar_producto.config(command=self.guardar_producto)
        self.view.btn_actualizar_producto.config(command=self.actualizar_producto)
        self.view.btn_eliminar_producto.config(command=self.eliminar_producto)
        self.view.btn_limpiar_producto.config(command=self.limpiar_campos_producto)
        self.view.btn_seleccionar_img_producto.config(command=self.seleccionar_imagen_producto)
        self.view.tree_productos.bind('<<TreeviewSelect>>', self.seleccionar_producto_de_lista)

        # Pestaña Categorías
        self.view.btn_guardar_categoria.config(command=self.guardar_categoria)
        self.view.btn_actualizar_categoria.config(command=self.actualizar_categoria)
        self.view.btn_eliminar_categoria.config(command=self.eliminar_categoria)
        self.view.btn_limpiar_categoria.config(command=self.limpiar_campos_categoria)
        self.view.tree_categorias.bind('<<TreeviewSelect>>', self.seleccionar_categoria_de_lista)

        # Pestaña Realizar Venta
        self.view.combo_producto.bind('<<ComboboxSelected>>', self.actualizar_info_producto_venta)
        self.view.btn_agregar_carrito.config(command=self.agregar_al_carrito)
        self.view.btn_quitar_producto_carrito.config(command=self.quitar_del_carrito)
        self.view.btn_limpiar_carrito.config(command=self.limpiar_carrito)
        self.view.btn_realizar_venta.config(command=self.realizar_venta)

        # Pestaña Historial de Ventas
        self.view.btn_buscar_ventas.config(command=self.cargar_ventas)
        self.view.btn_exportar_ventas_excel.config(command=self.exportar_ventas_excel)
        self.view.btn_exportar_ventas_pdf.config(command=self.exportar_ventas_pdf)
        self.view.tree_ventas.bind('<<TreeviewSelect>>', self.mostrar_detalle_venta)

    def cargar_datos_iniciales(self):
        """Carga todos los datos necesarios al iniciar la aplicación."""
        self.cargar_clientes()
        self.cargar_productos()
        self.cargar_categorias()
        self.cargar_combo_clientes()
        self.cargar_combo_productos()
        self.cargar_ventas() # Carga inicial del historial de ventas

    # --- Lógica de Clientes (Movida desde la Vista) ---

    def cargar_clientes(self):
        try:
            clientes = Cliente.obtener_todos()
            self.view.mostrar_clientes_en_treeview(clientes)
        except Exception as e:
            messagebox.showerror("Error", f"No se pudieron cargar los clientes: {e}")

    def guardar_cliente(self):
        datos = self.view.obtener_datos_formulario_cliente()
        if not datos["nombre"]:
            messagebox.showwarning("Advertencia", "El nombre es obligatorio")
            return

        if Cliente.insertar(datos["nombre"], datos["correo"], datos["telefono"], datos["ruta_imagen"]):
            messagebox.showinfo("Éxito", "Cliente guardado correctamente")
            self.limpiar_campos_cliente()
            self.cargar_clientes()
            self.cargar_combo_clientes() # Recargar combo de ventas
        else:
            messagebox.showerror("Error", "No se pudo guardar el cliente")

    def actualizar_cliente(self):
        datos = self.view.obtener_datos_formulario_cliente()
        cliente_id = self.view.obtener_id_cliente_seleccionado()
        if not cliente_id:
            messagebox.showwarning("Advertencia", "Seleccione un cliente para actualizar")
            return
        if not datos["nombre"]:
            messagebox.showwarning("Advertencia", "El nombre es obligatorio")
            return

        if Cliente.actualizar(cliente_id, datos["nombre"], datos["correo"], datos["telefono"], datos["ruta_imagen"]):
            messagebox.showinfo("Éxito", "Cliente actualizado correctamente")
            self.limpiar_campos_cliente()
            self.cargar_clientes()
            self.cargar_combo_clientes()
        else:
            messagebox.showerror("Error", "No se pudo actualizar el cliente")

    def eliminar_cliente(self):
        cliente_id = self.view.obtener_id_cliente_seleccionado()
        if not cliente_id:
            messagebox.showwarning("Advertencia", "Seleccione un cliente para eliminar")
            return
        
        respuesta = messagebox.askyesno("Confirmar", "¿Está seguro de eliminar este cliente?")
        if respuesta:
            if Cliente.eliminar(cliente_id):
                messagebox.showinfo("Éxito", "Cliente eliminado correctamente")
                self.limpiar_campos_cliente()
                self.cargar_clientes()
                self.cargar_combo_clientes()
            else:
                messagebox.showerror("Error", "No se pudo eliminar el cliente")

    def seleccionar_imagen_cliente(self):
        ruta_archivo = self.view.abrir_dialogo_imagen()
        if ruta_archivo:
            nombre_archivo = os.path.basename(ruta_archivo)
            ruta_destino = os.path.join("imagenes_clientes", nombre_archivo)
            shutil.copy(ruta_archivo, ruta_destino)
            self.view.establecer_ruta_imagen_cliente(ruta_destino, ruta_archivo)

    def limpiar_campos_cliente(self):
        self.view.limpiar_campos_cliente()

    def seleccionar_cliente_de_lista(self, event):
        self.view.rellenar_formulario_cliente(event)

    # --- Lógica de Productos (Nueva) ---

    def cargar_productos(self):
        try:
            productos = Producto.obtener_todos()
            self.view.mostrar_productos_en_treeview(productos)
        except Exception as e:
            messagebox.showerror("Error", f"No se pudieron cargar los productos: {e}")

    def guardar_producto(self):
        datos = self.view.obtener_datos_formulario_producto()
        if not datos["nombre"] or not datos["precio"] or not datos["stock"]:
            messagebox.showwarning("Advertencia", "Nombre, precio y stock son obligatorios")
            return

        if Producto.insertar(datos["nombre"], datos["precio"], datos["stock"], datos["ruta_imagen"]):
            messagebox.showinfo("Éxito", "Producto guardado correctamente")
            self.limpiar_campos_producto()
            self.cargar_productos()
            self.cargar_combo_productos()
        else:
            messagebox.showerror("Error", "No se pudo guardar el producto")

    def actualizar_producto(self):
        datos = self.view.obtener_datos_formulario_producto()
        producto_id = self.view.obtener_id_producto_seleccionado()
        if not producto_id:
            messagebox.showwarning("Advertencia", "Seleccione un producto para actualizar")
            return
        if not datos["nombre"] or not datos["precio"] or not datos["stock"]:
            messagebox.showwarning("Advertencia", "Nombre, precio y stock son obligatorios")
            return

        if Producto.actualizar(producto_id, datos["nombre"], datos["precio"], datos["stock"], datos["ruta_imagen"]):
            messagebox.showinfo("Éxito", "Producto actualizado correctamente")
            self.limpiar_campos_producto()
            self.cargar_productos()
            self.cargar_combo_productos()
        else:
            messagebox.showerror("Error", "No se pudo actualizar el producto")

    def eliminar_producto(self):
        producto_id = self.view.obtener_id_producto_seleccionado()
        if not producto_id:
            messagebox.showwarning("Advertencia", "Seleccione un producto para eliminar")
            return
        
        respuesta = messagebox.askyesno("Confirmar", "¿Está seguro de eliminar este producto?")
        if respuesta and Producto.eliminar(producto_id):
            messagebox.showinfo("Éxito", "Producto eliminado correctamente")
            self.limpiar_campos_producto()
            self.cargar_productos()
            self.cargar_combo_productos()

    def seleccionar_imagen_producto(self):
        self.view.seleccionar_imagen_producto() # La lógica ya está bien en la vista

    def limpiar_campos_producto(self):
        self.view.limpiar_campos_producto()

    def seleccionar_producto_de_lista(self, event):
        self.view.rellenar_formulario_producto(event)

    # --- Lógica de Categorías (Nueva) ---

    def cargar_categorias(self):
        try:
            categorias = Categoria.obtener_todos()
            self.view.mostrar_categorias_en_treeview(categorias)
        except Exception as e:
            messagebox.showerror("Error", f"No se pudieron cargar las categorías: {e}")

    def guardar_categoria(self):
        nombre = self.view.obtener_datos_formulario_categoria()
        if not nombre:
            messagebox.showwarning("Advertencia", "El nombre es obligatorio")
            return

        if Categoria.insertar(nombre):
            messagebox.showinfo("Éxito", "Categoría guardada correctamente")
            self.limpiar_campos_categoria()
            self.cargar_categorias()
        else:
            messagebox.showerror("Error", "No se pudo guardar la categoría")

    def actualizar_categoria(self):
        nombre = self.view.obtener_datos_formulario_categoria()
        categoria_id = self.view.obtener_id_categoria_seleccionada()
        if not categoria_id:
            messagebox.showwarning("Advertencia", "Seleccione una categoría para actualizar")
            return
        if not nombre:
            messagebox.showwarning("Advertencia", "El nombre es obligatorio")
            return

        if Categoria.actualizar(categoria_id, nombre):
            messagebox.showinfo("Éxito", "Categoría actualizada correctamente")
            self.limpiar_campos_categoria()
            self.cargar_categorias()

    def eliminar_categoria(self):
        categoria_id = self.view.obtener_id_categoria_seleccionada()
        if not categoria_id:
            messagebox.showwarning("Advertencia", "Seleccione una categoría para eliminar")
            return
        if messagebox.askyesno("Confirmar", "¿Está seguro de eliminar esta categoría?") and Categoria.eliminar(categoria_id):
            messagebox.showinfo("Éxito", "Categoría eliminada correctamente")
            self.limpiar_campos_categoria()
            self.cargar_categorias()

    def limpiar_campos_categoria(self):
        self.view.limpiar_campos_categoria()

    def seleccionar_categoria_de_lista(self, event):
        self.view.rellenar_formulario_categoria(event)

    # --- Lógica de Ventas (Nueva) ---

    def cargar_combo_clientes(self):
        try:
            clientes = Cliente.obtener_todos()
            valores_combo = [f"{c.cliente_id} - {c.nombre}" for c in clientes]
            self.view.actualizar_combo_clientes(valores_combo)
        except Exception as e:
            messagebox.showerror("Error", f"No se pudieron cargar los clientes en ventas: {e}")

    def cargar_combo_productos(self):
        try:
            productos = [p for p in Producto.obtener_todos() if p.stock > 0]
            self.productos_disponibles = {f"{p.producto_id} - {p.nombre}": p for p in productos}
            self.view.actualizar_combo_productos(list(self.productos_disponibles.keys()))
        except Exception as e:
            messagebox.showerror("Error", f"No se pudieron cargar los productos en ventas: {e}")

    def actualizar_info_producto_venta(self, event=None):
        seleccion = self.view.combo_producto.get()
        if seleccion in self.productos_disponibles:
            producto = self.productos_disponibles[seleccion]
            self.view.actualizar_labels_info_producto(producto.precio, producto.stock)

    def agregar_al_carrito(self):
        seleccion = self.view.combo_producto.get()
        if not seleccion:
            messagebox.showwarning("Advertencia", "Seleccione un producto")
            return
        
        producto = self.productos_disponibles[seleccion]
        cantidad = self.view.obtener_cantidad_venta()

        if cantidad > producto.stock:
            messagebox.showwarning("Stock Insuficiente", f"Solo hay {producto.stock} unidades disponibles.")
            return

        # Actualizar cantidad si el producto ya está en el carrito
        for item in self.carrito:
            if item['producto_id'] == producto.producto_id:
                item['cantidad'] += cantidad
                self.actualizar_vista_carrito()
                return

        self.carrito.append({'producto_id': producto.producto_id, 'nombre': producto.nombre, 'cantidad': cantidad, 'precio': producto.precio})
        self.actualizar_vista_carrito()

    def actualizar_vista_carrito(self):
        self.total_venta = sum(item['cantidad'] * item['precio'] for item in self.carrito)
        self.view.actualizar_tree_carrito(self.carrito, self.total_venta)

    def quitar_del_carrito(self):
        nombre_producto = self.view.obtener_producto_seleccionado_carrito()
        if not nombre_producto:
            messagebox.showwarning("Advertencia", "Seleccione un producto del carrito para quitar.")
            return
        
        self.carrito = [item for item in self.carrito if item['nombre'] != nombre_producto]
        self.actualizar_vista_carrito()

    def limpiar_carrito(self):
        self.carrito = []
        self.actualizar_vista_carrito()

    def realizar_venta(self):
        if not self.carrito:
            messagebox.showwarning("Advertencia", "El carrito está vacío")
            return
        
        cliente_seleccionado = self.view.obtener_cliente_seleccionado_venta()
        if not cliente_seleccionado:
            messagebox.showwarning("Advertencia", "Seleccione un cliente")
            return
        
        try:
            cliente_id = int(cliente_seleccionado.split(' - ')[0])
            if Venta.insertar(cliente_id, self.total_venta):
                venta_id = Venta.obtener_ultima_id()
                for item in self.carrito:
                    DetalleVenta.insertar(venta_id, item['producto_id'], item['cantidad'], item['precio'])
                
                messagebox.showinfo("Éxito", f"Venta realizada correctamente!\nNúmero de venta: {venta_id}\nTotal: ${self.total_venta:.2f}")
                self.limpiar_carrito()
                self.cargar_combo_productos() # Actualiza stock en combo
                self.cargar_productos() # Actualiza stock en la pestaña de productos
                self.cargar_ventas() # Actualiza el historial de ventas
            else:
                messagebox.showerror("Error", "No se pudo registrar la venta")
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo realizar la venta: {e}")

    # --- Lógica de Historial de Ventas (Nueva) ---

    def cargar_ventas(self):
        try:
            fechas = self.view.obtener_fechas_filtro_historial()
            ventas = Venta.obtener_todas(fechas['desde'], fechas['hasta'])
            self.view.mostrar_ventas_en_treeview(ventas)
            self.view.limpiar_tree_detalle_venta() # Limpiar detalle al buscar
        except Exception as e:
            messagebox.showerror("Error", f"No se pudieron cargar las ventas: {e}")

    def mostrar_detalle_venta(self, event=None):
        try:
            venta_id = self.view.obtener_id_venta_seleccionada()
            if not venta_id:
                return
            detalles = DetalleVenta.obtener_por_venta(venta_id)
            self.view.mostrar_detalle_venta_en_treeview(detalles)
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo cargar el detalle de la venta: {e}")

    def exportar_ventas_excel(self):
        try:
            fechas = self.view.obtener_fechas_filtro_historial()
            ventas = Venta.obtener_todas(fechas['desde'], fechas['hasta'])
            if not ventas:
                messagebox.showinfo("Información", "No hay ventas en el rango de fechas seleccionado para exportar.")
                return
            self.view.exportar_ventas_excel(ventas)
            messagebox.showinfo("Éxito", "Reporte de ventas exportado a 'reporte_ventas.xlsx'")
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo exportar a Excel: {e}")

    def exportar_ventas_pdf(self):
        try:
            fechas = self.view.obtener_fechas_filtro_historial()
            ventas = Venta.obtener_todas(fechas['desde'], fechas['hasta'])
            if not ventas:
                messagebox.showinfo("Información", "No hay ventas en el rango de fechas seleccionado para exportar.")
                return
            self.view.exportar_ventas_pdf(ventas)
            messagebox.showinfo("Éxito", f"Reporte de ventas exportado a 'reporte_ventas.pdf'")
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo exportar a PDF: {e}. Asegúrate de tener 'reportlab' instalado.")