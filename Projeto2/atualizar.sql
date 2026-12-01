USE streaming_novo;

CREATE TABLE IF NOT EXISTS credenciais (
    usuario_id INT PRIMARY KEY,
    senha_hash VARCHAR(255) NOT NULL,
    FOREIGN KEY (usuario_id) REFERENCES usuarios(id)
);
