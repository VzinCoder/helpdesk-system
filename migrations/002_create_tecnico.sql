-- Create tecnico table
-- depends: 001_create_funcionario

CREATE TABLE IF NOT EXISTS tecnico (
    id_funcionario INTEGER PRIMARY KEY,
    especialidade TEXT NOT NULL,
    FOREIGN KEY (id_funcionario) REFERENCES funcionario(id_funcionario)
);
