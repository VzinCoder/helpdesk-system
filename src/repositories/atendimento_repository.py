import sqlite3

from src.entities.atendimento import Atendimento

_SELECT_ATENDIMENTO = """
    SELECT
        a.id_atendimento,
        a.id_tecnico,
        a.id_chamado,
        a.data_inicio,
        a.data_fim,
        a.observacao,
        a.resultado,
        f.nome AS nome_tecnico,
        c.titulo AS titulo_chamado
    FROM atendimento a
    INNER JOIN tecnico t ON t.id_funcionario = a.id_tecnico
    INNER JOIN funcionario f ON f.id_funcionario = t.id_funcionario
    INNER JOIN chamado c ON c.id_chamado = a.id_chamado
"""


def _row_to_entity(row: sqlite3.Row) -> Atendimento:
    return Atendimento(
        id_atendimento=row["id_atendimento"],
        id_tecnico=row["id_tecnico"],
        id_chamado=row["id_chamado"],
        data_inicio=row["data_inicio"],
        data_fim=row["data_fim"],
        observacao=row["observacao"],
        resultado=row["resultado"],
        nome_tecnico=row["nome_tecnico"],
        titulo_chamado=row["titulo_chamado"],
    )


class AtendimentoRepository:
    def __init__(self, conn: sqlite3.Connection):
        self.conn = conn

    def criar(self, atendimento: Atendimento) -> Atendimento:
        cursor = self.conn.execute(
            """
            INSERT INTO atendimento (
                id_tecnico,
                id_chamado,
                data_inicio,
                data_fim,
                observacao,
                resultado
            )
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                atendimento.id_tecnico,
                atendimento.id_chamado,
                atendimento.data_inicio,
                atendimento.data_fim,
                atendimento.observacao,
                atendimento.resultado,
            ),
        )
        self.conn.commit()
        atendimento.id_atendimento = cursor.lastrowid
        criado = (
            self.buscar_por_id(atendimento.id_atendimento)
            if atendimento.id_atendimento is not None
            else None
        )
        return criado if criado else atendimento

    def buscar_por_id(self, id_atendimento: int) -> Atendimento | None:
        row = self.conn.execute(
            f"{_SELECT_ATENDIMENTO} WHERE a.id_atendimento = ?",
            (id_atendimento,),
        ).fetchone()
        return _row_to_entity(row) if row else None

    def listar(self) -> list[Atendimento]:
        rows = self.conn.execute(
            f"{_SELECT_ATENDIMENTO} ORDER BY a.id_atendimento DESC"
        ).fetchall()
        return [_row_to_entity(row) for row in rows]

    def listar_por_chamado(self, id_chamado: int) -> list[Atendimento]:
        rows = self.conn.execute(
            f"{_SELECT_ATENDIMENTO} WHERE a.id_chamado = ? ORDER BY a.id_atendimento DESC",
            (id_chamado,),
        ).fetchall()
        return [_row_to_entity(row) for row in rows]

    def listar_por_tecnico(self, id_tecnico: int) -> list[Atendimento]:
        rows = self.conn.execute(
            f"{_SELECT_ATENDIMENTO} WHERE a.id_tecnico = ? ORDER BY a.id_atendimento DESC",
            (id_tecnico,),
        ).fetchall()
        return [_row_to_entity(row) for row in rows]

    def atualizar(self, atendimento: Atendimento) -> Atendimento:
        self.conn.execute(
            """
            UPDATE atendimento
            SET id_tecnico = ?,
                id_chamado = ?,
                data_inicio = ?,
                data_fim = ?,
                observacao = ?,
                resultado = ?
            WHERE id_atendimento = ?
            """,
            (
                atendimento.id_tecnico,
                atendimento.id_chamado,
                atendimento.data_inicio,
                atendimento.data_fim,
                atendimento.observacao,
                atendimento.resultado,
                atendimento.id_atendimento,
            ),
        )
        self.conn.commit()
        atualizado = (
            self.buscar_por_id(atendimento.id_atendimento)
            if atendimento.id_atendimento is not None
            else None
        )
        return atualizado if atualizado else atendimento

    def deletar(self, id_atendimento: int) -> bool:
        cursor = self.conn.execute(
            "DELETE FROM atendimento WHERE id_atendimento = ?",
            (id_atendimento,),
        )
        self.conn.commit()
        return cursor.rowcount > 0
