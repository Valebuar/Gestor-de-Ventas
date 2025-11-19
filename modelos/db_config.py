from conexion.BasededatosAdmonventasBD import DatabaseConnection, DATABASE_CONFIG

# Instancia única de la base de datos para ser compartida por todos los modelos
db = DatabaseConnection(**DATABASE_CONFIG)