-- Inicialización de base de datos PostgreSQL para Asistente Virtual 3CB
-- Versión: 2.0

-- Crear base de datos (esto se hace antes, aquí solo las tablas)
-- CREATE DATABASE chatbot_db;

-- Conectar a la base de datos
\c chatbot_db;

-- Tabla para conversaciones
CREATE TABLE IF NOT EXISTS conversaciones (
    id SERIAL PRIMARY KEY,
    session_id VARCHAR(255) NOT NULL,
    user_message TEXT NOT NULL,
    bot_response TEXT NOT NULL,
    idioma VARCHAR(10) DEFAULT 'es',
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    metadata JSONB
);

-- Índices para mejor performance
CREATE INDEX IF NOT EXISTS idx_conversaciones_session ON conversaciones(session_id);
CREATE INDEX IF NOT EXISTS idx_conversaciones_timestamp ON conversaciones(timestamp);

-- Tabla para leads capturados
CREATE TABLE IF NOT EXISTS leads (
    id SERIAL PRIMARY KEY,
    nombre VARCHAR(255),
    email VARCHAR(255),
    consulta TEXT,
    idioma VARCHAR(10) DEFAULT 'es',
    fuente VARCHAR(100) DEFAULT 'chatbot_3cb',
    procesado BOOLEAN DEFAULT FALSE,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    n8n_webhook_url VARCHAR(500),
    email_enviado BOOLEAN DEFAULT FALSE
);

-- Índices para leads
CREATE INDEX IF NOT EXISTS idx_leads_email ON leads(email);
CREATE INDEX IF NOT EXISTS idx_leads_timestamp ON leads(timestamp);
CREATE INDEX IF NOT EXISTS idx_leads_procesado ON leads(procesado);

-- Tabla para configuración del sistema
CREATE TABLE IF NOT EXISTS configuracion (
    id SERIAL PRIMARY KEY,
    clave VARCHAR(255) UNIQUE NOT NULL,
    valor TEXT,
    descripcion TEXT,
    actualizado TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Insertar configuración inicial
INSERT INTO configuracion (clave, valor, descripcion) VALUES 
('version', '2.0', 'Versión del sistema'),
('ollama_model', 'llama3.2:3b', 'Modelo principal de Ollama'),
('ollama_embedding_model', 'llama3.2:1b', 'Modelo de embeddings'),
('max_conversation_length', '10', 'Máximo número de intercambios por sesión'),
('languages_supported', 'es,en,fr,pt', 'Idiomas soportados'),
('email_notifications', 'true', 'Habilitar notificaciones por email'),
('auto_processing', 'true', 'Procesamiento automático de leads')
ON CONFLICT (clave) DO NOTHING;

-- Tabla para métricas del sistema
CREATE TABLE IF NOT EXISTS metricas (
    id SERIAL PRIMARY KEY,
    fecha DATE DEFAULT CURRENT_DATE,
    total_conversaciones INTEGER DEFAULT 0,
    total_leads INTEGER DEFAULT 0,
    emails_enviados INTEGER DEFAULT 0,
    idiomas_usados JSONB DEFAULT '{}',
    errores_sistema INTEGER DEFAULT 0
);

-- Función para limpiar datos antiguos (opcional)
CREATE OR REPLACE FUNCTION limpiar_conversaciones_antiguas()
RETURNS void AS $$
BEGIN
    -- Eliminar conversaciones más antiguas de 30 días
    DELETE FROM conversaciones 
    WHERE timestamp < CURRENT_DATE - INTERVAL '30 days';
    
    -- Eliminar leads más antiguos de 90 días
    DELETE FROM leads 
    WHERE timestamp < CURRENT_DATE - INTERVAL '90 days';
END;
$$ LANGUAGE plpgsql;

-- Vista para resumen diario
CREATE OR REPLACE VIEW resumen_diario AS
SELECT 
    fecha,
    total_conversaciones,
    total_leads,
    emails_enviados,
    errores_sistema,
    CASE 
        WHEN total_conversaciones > 0 THEN 
            ROUND((total_leads::float / total_conversaciones::float) * 100, 2)
        ELSE 0 
    END as tasa_conversion_pct
FROM metricas
ORDER BY fecha DESC;

-- Vista para leads recientes
CREATE OR REPLACE VIEW leads_recientes AS
SELECT 
    id,
    nombre,
    email,
    LEFT(consulta, 100) as consulta_preview,
    idioma,
    fuente,
    procesado,
    email_enviado,
    timestamp
FROM leads
ORDER BY timestamp DESC
LIMIT 100;

-- Trigger para actualizar métricas automáticamente
CREATE OR REPLACE FUNCTION actualizar_metricas()
RETURNS TRIGGER AS $$
BEGIN
    -- Actualizar o insertar métricas del día
    INSERT INTO metricas (fecha, total_conversaciones)
    VALUES (CURRENT_DATE, 1)
    ON CONFLICT (fecha) 
    DO UPDATE SET 
        total_conversaciones = metricas.total_conversaciones + 1;
    
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trigger_actualizar_metricas_conversaciones
    AFTER INSERT ON conversaciones
    FOR EACH ROW EXECUTE FUNCTION actualizar_metricas();

-- Trigger para leads
CREATE OR REPLACE FUNCTION actualizar_metricas_leads()
RETURNS TRIGGER AS $$
BEGIN
    INSERT INTO metricas (fecha, total_leads, emails_enviados)
    VALUES (CURRENT_DATE, 1, CASE WHEN NEW.email_enviado THEN 1 ELSE 0 END)
    ON CONFLICT (fecha)
    DO UPDATE SET
        total_leads = metricas.total_leads + 1,
        emails_enviados = metricas.emails_enviados + (CASE WHEN NEW.email_enviado THEN 1 ELSE 0 END);
    
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trigger_actualizar_metricas_leads
    AFTER INSERT ON leads
    FOR EACH ROW EXECUTE FUNCTION actualizar_metricas_leads();

-- Permisos para el usuario chatbot_user
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO chatbot_user;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO chatbot_user;
GRANT USAGE ON SCHEMA public TO chatbot_user;

-- Comentarios para documentación
COMMENT ON TABLE conversaciones IS 'Almacena el historial completo de conversaciones del chatbot';
COMMENT ON TABLE leads IS 'Captura y seguimiento de leads generados por el chatbot';
COMMENT ON TABLE configuracion IS 'Configuración del sistema y parámetros';
COMMENT ON TABLE metricas IS 'Métricas diarias del sistema para monitoreo';

-- Mostrar confirmación
DO $$
BEGIN
    RAISE NOTICE '✅ Base de datos inicializada correctamente para Asistente Virtual 3CB v2.0';
    RAISE NOTICE '📊 Tablas creadas: conversaciones, leads, configuracion, metricas';
    RAISE NOTICE '🔍 Vistas creadas: resumen_diario, leads_recientes';
    RAISE NOTICE '⚡ Triggers configurados para actualización automática de métricas';
    RAISE NOTICE '🔧 Permisos otorgados a chatbot_user';
END $$;
