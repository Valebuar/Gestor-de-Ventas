from conexion.BasededatosAdmonventasBD import DatabaseConnection, DATABASE_CONFIG

db = DatabaseConnection(**DATABASE_CONFIG)

class Cliente:
    def __init__(self, cliente_id, nombre, correo, telefono, imagen=None):
        self.cliente_id = cliente_id
        self.nombre = nombre
        self.correo = correo
        self.telefono = telefono
        self.imagen = imagen

    @staticmethod
    def obtener_todos():
        try:
            clientes = db.fetch_all("SELECT cliente_id, nombre, correo, telefono, imagen FROM Clientes")
            return [Cliente(*c) for c in clientes]
        except Exception as e:
            return []

    @staticmethod
    def insertar(nombre, correo, telefono, imagen=None):
        query = "INSERT INTO Clientes (nombre, correo, telefono, imagen) VALUES (%s, %s, %s, %s)"
        return db.execute_query(query, (nombre, correo, telefono, imagen))

    @staticmethod
    def obtener_por_id(cliente_id):
        try:
            fila = db.fetch_all("SELECT cliente_id, nombre, correo, telefono, imagen FROM Clientes WHERE cliente_id=%s", (cliente_id,))
            if fila:
                return Cliente(*fila[0])
            return None
        except Exception:
            return None

    @staticmethod
    def actualizar(cliente_id, nombre, correo, telefono, imagen=None):
        query = "UPDATE Clientes SET nombre=%s, correo=%s, telefono=%s, imagen=%s WHERE cliente_id=%s"
        return db.execute_query(query, (nombre, correo, telefono, imagen, cliente_id))

    @staticmethod
    def eliminar(cliente_id):
        query = "DELETE FROM Clientes WHERE cliente_id=%s"
        return db.execute_query(query, (cliente_id,))
