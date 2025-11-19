
import tkinter as tk
from vistas.ventana import SistemaVentas
from controlador.controlador import AppController

def main():
    root = tk.Tk()
    vista = SistemaVentas(root)
    controlador = AppController(vista)
    vista.crear_interfaz()
    controlador.conectar_eventos()
    controlador.cargar_datos_iniciales()
    root.mainloop()

if __name__ == "__main__":
    main()
