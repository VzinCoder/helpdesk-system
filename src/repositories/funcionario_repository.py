import sqlite3 
from src.entities.funcionario import Funcionario


def _row_to_entity(row: sqlite3.Row) -> Funcionario:
    return Funcionario(
        id_funcionario=row["id_funcionario"],
        cpf=row["cpf"],
        email=row["email"],
        nome=row["nome"],
        telefone=row["telefone"],
    )


class FuncionarioRepository:
    def __init__(self, conn: sqlite3.Connection):
        self.conn = conn

    def criar(self, func: Funcionario) -> Funcionario:
        cursor = self.conn.execute(
            """
            INSERT INTO funcionario (cpf, email, nome, telefone)
            VALUES (?, ?, ?, ?)
            """,
            (func.cpf, func.email, func.nome, func.telefone),
        )
        self.conn.commit()
        func.id_funcionario = cursor.lastrowid
        return func

    def buscar_por_id(self, id_funcionario: int) -> Funcionario | None:
        row = self.conn.execute(
            "SELECT * FROM funcionario WHERE id_funcionario = ?",
            (id_funcionario,),
        ).fetchone()
        return _row_to_entity(row) if row else None

    def buscar_por_cpf(self, cpf: str) -> Funcionario | None:
        row = self.conn.execute(
            "SELECT * FROM funcionario WHERE cpf = ?",
            (cpf,),
        ).fetchone()
        return _row_to_entity(row) if row else None

    def buscar_por_email(self, email: str) -> Funcionario | None:
        row = self.conn.execute(
            "SELECT * FROM funcionario WHERE email = ?",
            (email,),
        ).fetchone()
        return _row_to_entity(row) if row else None

    def listar(self) -> list[Funcionario]:
        rows = self.conn.execute(
            "SELECT * FROM funcionario ORDER BY nome"
        ).fetchall()
        return [_row_to_entity(row) for row in rows]

    def atualizar(self, func: Funcionario) -> Funcionario:
        self.conn.execute(
            """
            UPDATE funcionario
            SET cpf = ?, email = ?, nome = ?, telefone = ?
            WHERE id_funcionario = ?
            """,
            (func.cpf, func.email, func.nome, func.telefone, func.id_funcionario),
        )
        self.conn.commit()
        return func

    def deletar(self, id_funcionario: int) -> bool:
        cursor = self.conn.execute(
            "DELETE FROM funcionario WHERE id_funcionario = ?",
            (id_funcionario,),
        )
        self.conn.commit()
        return cursor.rowcount > 0