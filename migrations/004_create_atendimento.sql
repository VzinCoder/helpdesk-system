-- Create atendimento table
-- depends: 002_create_tecnico 003_create_chamado

CREATE TABLE IF NOT EXISTS atendimento (
    id_atendimento INTEGER PRIMARY KEY AUTOINCREMENT,
    id_tecnico INTEGER NOT NULL,
    id_chamado INTEGER NOT NULL,
    data_inicio TEXT NOT NULL,
    data_fim TEXT,
    observacao TEXT NOT NULL DEFAULT '',
    resultado TEXT,
    FOREIGN KEY (id_tecnico) REFERENCES tecnico(id_funcionario),
    FOREIGN KEY (id_chamado) REFERENCES chamado(id_chamado)
);
