CREATE DATABASE streaming_novo CHARACTER SET utf8mb4;

USE streaming_novo;

CREATE TABLE usuarios (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nome VARCHAR(30) NOT NULL UNIQUE  -- nome de usuário, usado no login (não pode repetir)
);

CREATE TABLE credenciais (
    usuario_id INT PRIMARY KEY,
    senha_hash VARCHAR(255) NOT NULL,
    FOREIGN KEY (usuario_id) REFERENCES usuarios(id)
);

CREATE TABLE videos (
    id INT AUTO_INCREMENT PRIMARY KEY,
    titulo VARCHAR(150) NOT NULL,
    descricao TEXT NOT NULL,
    arquivo VARCHAR(200) NOT NULL,
    usuario_id INT NULL,  -- NULL = vídeo de exemplo, sem autor
    FOREIGN KEY (usuario_id) REFERENCES usuarios(id)
);

-- Vídeos de exemplo do catálogo. Não têm autor: todo usuário é criado pelo site.
INSERT INTO videos (titulo, descricao, arquivo, usuario_id)
VALUES
('Python - exemplo 1',
 'Clipe de demonstração para buscar Python.',
 'video1.mp4', NULL),

('Flask - exemplo 2',
 'Clipe de demonstração para buscar Flask.',
 'video2.mp4', NULL),

('Rotas - exemplo 3',
 'Clipe de demonstração de uma rota.',
 'video3.mp4', NULL),

('HTML - exemplo 4',
 'Clipe de demonstração para buscar HTML.',
 'video4.mp4', NULL),

('MySQL - exemplo 5',
 'Clipe de demonstração para buscar MySQL.',
 'video5.mp4', NULL),

('Python - exemplo 6',
 'Clipe de demonstração para testar a segunda página.',
 'video6.mp4', NULL);
