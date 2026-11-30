import sqlite3

from src.entities.tecnico import Tecnico

_SELECT_TECNICO = """
    SELECT
        t.id_funcionario,
        t.especialidade,
        f.nome,
        f.cpf,
        f.email,
        f.telefone
    FROM tecnico t
    INNER JOIN funcionario f ON f.id_funcionario = t.id_funcionario
"""


def _row_to_entity(row: sqlite3.Row) -> Tecnico:
    return Tecnico(
        id_funcionario=row["id_funcionario"],
        especialidade=row["especialidade"],
        nome=row["nome"],
        cpf=row["cpf"],
        email=row["email"],
        telefone=row["telefone"],
    )


class TecnicoRepository:
    def __init__(self, conn: sqlite3.Connection):
        self.conn = conn

    def criar(self, tecnico: Tecnico) -> Tecnico:
        self.conn.execute(
            """
            INSERT INTO tecnico (id_funcionario, especialidade)
            VALUES (?, ?)
            """,
            (tecnico.id_funcionario, tecnico.especialidade),
        )
        self.conn.commit()
        criado = self.buscar_por_id(tecnico.id_funcionario)
        return criado if criado else tecnico

    def buscar_por_id(self, id_funcionario: int) -> Tecnico | None:
        row = self.conn.execute(
            f"{_SELECT_TECNICO} WHERE t.id_funcionario = ?",
            (id_funcionario,),
        ).fetchone()
        return _row_to_entity(row) if row else None

    def listar(self) -> list[Tecnico]:
        rows = self.conn.execute(
            f"{_SELECT_TECNICO} ORDER BY f.nome"
        ).fetchall()
        return [_row_to_entity(row) for row in rows]

    def buscar_por_especialidade(self, especialidade: str) -> list[Tecnico]:
        termo = f"%{especialidade.strip()}%"
        rows = self.conn.execute(
            f"{_SELECT_TECNICO} WHERE LOWER(t.especialidade) LIKE LOWER(?) ORDER BY f.nome",
            (termo,),
        ).fetchall()
        return [_row_to_entity(row) for row in rows]

    def atualizar(self, tecnico: Tecnico) -> Tecnico:
        self.conn.execute(
            """
            UPDATE tecnico
            SET especialidade = ?
            WHERE id_funcionario = ?
            """,
            (tecnico.especialidade, tecnico.id_funcionario),
        )
        self.conn.commit()
        atualizado = self.buscar_por_id(tecnico.id_funcionario)
        return atualizado if atualizado else tecnico

    def deletar(self, id_funcionario: int) -> bool:
        cursor = self.conn.execute(
            "DELETE FROM tecnico WHERE id_funcionario = ?",
            (id_funcionario,),
        )
        self.conn.commit()
        return cursor.rowcount > 0
