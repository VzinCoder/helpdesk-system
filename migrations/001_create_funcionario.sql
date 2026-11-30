-- Create funcionario table
-- depends:

CREATE TABLE IF NOT EXISTS funcionario (
    id_funcionario INTEGER PRIMARY KEY AUTOINCREMENT,
    cpf TEXT NOT NULL UNIQUE,
    email TEXT NOT NULL UNIQUE,
    nome TEXT NOT NULL,
    telefone TEXT NOT NULL
);