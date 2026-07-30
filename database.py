"""
database.py — Módulo de conexión y operaciones con la base de datos MySQL
Clínica SaludTotal
"""

import mysql.connector
from mysql.connector import Error
from datetime import datetime


# ──────────────────────────────────────────────
# Configuración de conexión (editar según entorno)
# ──────────────────────────────────────────────
DB_CONFIG = {
    "host": "localhost",
    "user": "root",       # Cambiar por usuario MySQL
    "password": "",       # Cambiar por contraseña MySQL
    "database": "saludtotal",
    "port": 3306,
    "charset": "utf8mb4",
}


def get_connection():
    """Abre y devuelve una conexión a la base de datos."""
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        return conn
    except Error as e:
        raise ConnectionError(f"No se pudo conectar a la base de datos:\n{e}")


def _execute(sql: str, params=None, fetch: bool = False):
    """
    Método interno reutilizable.
    - fetch=True  → retorna lista de dicts con los resultados.
    - fetch=False → ejecuta INSERT/UPDATE/DELETE y retorna lastrowid.
    """
    conn = get_connection()
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute(sql, params or ())
        if fetch:
            result = cursor.fetchall()
            return result
        else:
            conn.commit()
            return cursor.lastrowid
    except Error as e:
        conn.rollback()
        raise RuntimeError(f"Error en la consulta SQL:\n{e}")
    finally:
        cursor.close()
        conn.close()


# ══════════════════════════════════════════════
# CRUD — Pacientes
# ══════════════════════════════════════════════

def agregar_paciente(nombre, edad, genero, historial, contacto):
    sql = """
        INSERT INTO Pacientes (Nombre, Edad, Genero, HistorialMedico, Contacto)
        VALUES (%s, %s, %s, %s, %s)
    """
    return _execute(sql, (nombre, edad, genero, historial, contacto))


def obtener_pacientes(filtro=""):
    """Retorna todos los pacientes, opcionalmente filtrados por nombre o contacto."""
    if filtro:
        sql = """
            SELECT ID, Nombre, Edad, Genero, HistorialMedico, Contacto, FechaRegistro
            FROM Pacientes
            WHERE Nombre LIKE %s OR Contacto LIKE %s
            ORDER BY Nombre
        """
        return _execute(sql, (f"%{filtro}%", f"%{filtro}%"), fetch=True)
    sql = """
        SELECT ID, Nombre, Edad, Genero, HistorialMedico, Contacto, FechaRegistro
        FROM Pacientes ORDER BY Nombre
    """
    return _execute(sql, fetch=True)


def obtener_paciente_por_id(pid):
    sql = "SELECT * FROM Pacientes WHERE ID = %s"
    rows = _execute(sql, (pid,), fetch=True)
    return rows[0] if rows else None


def actualizar_paciente(pid, nombre, edad, genero, historial, contacto):
    sql = """
        UPDATE Pacientes
        SET Nombre=%s, Edad=%s, Genero=%s, HistorialMedico=%s, Contacto=%s
        WHERE ID=%s
    """
    _execute(sql, (nombre, edad, genero, historial, contacto, pid))


def eliminar_paciente(pid):
    _execute("DELETE FROM Pacientes WHERE ID=%s", (pid,))


# ══════════════════════════════════════════════
# CRUD — Citas
# ══════════════════════════════════════════════

def agregar_cita(paciente_id, fecha_cita, medico, motivo, estado="Pendiente"):
    sql = """
        INSERT INTO Citas (PacienteID, FechaCita, Medico, Motivo, Estado)
        VALUES (%s, %s, %s, %s, %s)
    """
    return _execute(sql, (paciente_id, fecha_cita, medico, motivo, estado))


def obtener_citas(paciente_id=None):
    if paciente_id:
        sql = """
            SELECT c.ID, p.Nombre, c.FechaCita, c.Medico, c.Motivo, c.Estado
            FROM Citas c JOIN Pacientes p ON c.PacienteID = p.ID
            WHERE c.PacienteID = %s ORDER BY c.FechaCita
        """
        return _execute(sql, (paciente_id,), fetch=True)
    sql = """
        SELECT c.ID, p.Nombre, c.FechaCita, c.Medico, c.Motivo, c.Estado
        FROM Citas c JOIN Pacientes p ON c.PacienteID = p.ID
        ORDER BY c.FechaCita
    """
    return _execute(sql, fetch=True)


def actualizar_estado_cita(cita_id, estado):
    _execute("UPDATE Citas SET Estado=%s WHERE ID=%s", (estado, cita_id))


def eliminar_cita(cita_id):
    _execute("DELETE FROM Citas WHERE ID=%s", (cita_id,))


# ══════════════════════════════════════════════
# CRUD — Tratamientos
# ══════════════════════════════════════════════

def agregar_tratamiento(paciente_id, medicamento, dosis, duracion, observaciones, fecha_inicio):
    sql = """
        INSERT INTO Tratamientos (PacienteID, Medicamento, Dosis, Duracion, Observaciones, FechaInicio)
        VALUES (%s, %s, %s, %s, %s, %s)
    """
    return _execute(sql, (paciente_id, medicamento, dosis, duracion, observaciones, fecha_inicio))


def obtener_tratamientos(paciente_id=None):
    if paciente_id:
        sql = """
            SELECT t.ID, p.Nombre, t.Medicamento, t.Dosis, t.Duracion, t.Observaciones, t.FechaInicio
            FROM Tratamientos t JOIN Pacientes p ON t.PacienteID = p.ID
            WHERE t.PacienteID = %s ORDER BY t.FechaInicio DESC
        """
        return _execute(sql, (paciente_id,), fetch=True)
    sql = """
        SELECT t.ID, p.Nombre, t.Medicamento, t.Dosis, t.Duracion, t.Observaciones, t.FechaInicio
        FROM Tratamientos t JOIN Pacientes p ON t.PacienteID = p.ID
        ORDER BY t.FechaInicio DESC
    """
    return _execute(sql, fetch=True)


def eliminar_tratamiento(tratamiento_id):
    _execute("DELETE FROM Tratamientos WHERE ID=%s", (tratamiento_id,))


# ══════════════════════════════════════════════
# Informes / Reportes
# ══════════════════════════════════════════════

def reporte_resumen():
    """Retorna estadísticas generales de la clínica."""
    total_pacientes = _execute("SELECT COUNT(*) as total FROM Pacientes", fetch=True)[0]["total"]
    total_citas     = _execute("SELECT COUNT(*) as total FROM Citas", fetch=True)[0]["total"]
    citas_pendientes = _execute(
        "SELECT COUNT(*) as total FROM Citas WHERE Estado='Pendiente'", fetch=True
    )[0]["total"]
    total_tratamientos = _execute("SELECT COUNT(*) as total FROM Tratamientos", fetch=True)[0]["total"]

    dist_genero = _execute(
        "SELECT Genero, COUNT(*) as cantidad FROM Pacientes GROUP BY Genero", fetch=True
    )
    prom_edad = _execute(
        "SELECT ROUND(AVG(Edad),1) as promedio FROM Pacientes", fetch=True
    )[0]["promedio"]

    return {
        "total_pacientes": total_pacientes,
        "total_citas": total_citas,
        "citas_pendientes": citas_pendientes,
        "total_tratamientos": total_tratamientos,
        "distribucion_genero": dist_genero,
        "promedio_edad": prom_edad,
    }


def inicializar_bd():
    """
    Crea la base de datos y las tablas si no existen.
    Útil para la primera ejecución sin necesidad de importar el SQL.
    """
    config_sin_db = {k: v for k, v in DB_CONFIG.items() if k != "database"}
    conn = mysql.connector.connect(**config_sin_db)
    cursor = conn.cursor()
    cursor.execute(
        "CREATE DATABASE IF NOT EXISTS saludtotal CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
    )
    cursor.execute("USE saludtotal")

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS Pacientes (
            ID INT AUTO_INCREMENT PRIMARY KEY,
            Nombre VARCHAR(100) NOT NULL,
            Edad INT,
            Genero VARCHAR(10),
            HistorialMedico TEXT,
            Contacto VARCHAR(100),
            FechaRegistro DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS Citas (
            ID INT AUTO_INCREMENT PRIMARY KEY,
            PacienteID INT NOT NULL,
            FechaCita DATETIME NOT NULL,
            Medico VARCHAR(100),
            Motivo TEXT,
            Estado VARCHAR(20) DEFAULT 'Pendiente',
            FOREIGN KEY (PacienteID) REFERENCES Pacientes(ID) ON DELETE CASCADE
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS Tratamientos (
            ID INT AUTO_INCREMENT PRIMARY KEY,
            PacienteID INT NOT NULL,
            Medicamento VARCHAR(150),
            Dosis VARCHAR(100),
            Duracion VARCHAR(100),
            Observaciones TEXT,
            FechaInicio DATE,
            FOREIGN KEY (PacienteID) REFERENCES Pacientes(ID) ON DELETE CASCADE
        )
    """)
    conn.commit()
    cursor.close()
    conn.close()
