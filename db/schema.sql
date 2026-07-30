-- ============================================================
-- Base de Datos: SaludTotal
-- Descripción: Schema para la gestión de pacientes, citas y tratamientos
-- ============================================================

CREATE DATABASE IF NOT EXISTS saludtotal CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE saludtotal;

-- Tabla principal de pacientes
CREATE TABLE IF NOT EXISTS Pacientes (
    ID INT AUTO_INCREMENT PRIMARY KEY,
    Nombre VARCHAR(100) NOT NULL,
    Edad INT,
    Genero VARCHAR(10),
    HistorialMedico TEXT,
    Contacto VARCHAR(100),
    FechaRegistro DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- Tabla de citas médicas
CREATE TABLE IF NOT EXISTS Citas (
    ID INT AUTO_INCREMENT PRIMARY KEY,
    PacienteID INT NOT NULL,
    FechaCita DATETIME NOT NULL,
    Medico VARCHAR(100),
    Motivo TEXT,
    Estado VARCHAR(20) DEFAULT 'Pendiente',
    FOREIGN KEY (PacienteID) REFERENCES Pacientes(ID) ON DELETE CASCADE
);

-- Tabla de tratamientos y medicamentos
CREATE TABLE IF NOT EXISTS Tratamientos (
    ID INT AUTO_INCREMENT PRIMARY KEY,
    PacienteID INT NOT NULL,
    Medicamento VARCHAR(150),
    Dosis VARCHAR(100),
    Duracion VARCHAR(100),
    Observaciones TEXT,
    FechaInicio DATE,
    FOREIGN KEY (PacienteID) REFERENCES Pacientes(ID) ON DELETE CASCADE
);

-- Inserción de datos de ejemplo
INSERT INTO Pacientes (Nombre, Edad, Genero, HistorialMedico, Contacto) VALUES
('Juan Perez', 35, 'Masculino', 'Hipertensión', 'juan@example.com'),
('María López', 45, 'Femenino', 'Diabetes', 'maria@example.com'),
('Pedro García', 28, 'Masculino', 'Asma', 'pedro@example.com'),
('Ana Torres', 52, 'Femenino', 'Artritis reumatoide', 'ana.torres@example.com'),
('Carlos Mendoza', 41, 'Masculino', 'Colesterol alto', 'carlos.m@example.com');

INSERT INTO Citas (PacienteID, FechaCita, Medico, Motivo, Estado) VALUES
(1, '2026-08-01 09:00:00', 'Dr. Ramírez', 'Control de presión arterial', 'Pendiente'),
(2, '2026-08-02 10:30:00', 'Dra. Flores', 'Control de glucosa', 'Pendiente'),
(3, '2026-08-03 11:00:00', 'Dr. Vega', 'Revisión pulmonar', 'Confirmada');

INSERT INTO Tratamientos (PacienteID, Medicamento, Dosis, Duracion, Observaciones, FechaInicio) VALUES
(1, 'Losartán 50mg', '1 tableta diaria', '3 meses', 'Tomar en ayunas', '2026-07-01'),
(2, 'Metformina 850mg', '1 tableta con cada comida', '6 meses', 'Controlar dieta', '2026-06-15'),
(3, 'Salbutamol inhalador', '2 inhalaciones según necesidad', 'Indefinido', 'Siempre llevar consigo', '2026-05-20');
