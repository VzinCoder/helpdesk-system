import sqlite3

from src.entities.chamado import Chamado

_SELECT_CHAMADO = """
    SELECT
        c.id_chamado,
        c.id_funcionario,
        c.titulo,
        c.descricao,
        c.data_abertura,
        c.prioridade,
        c.status,
        c.data_resolucao,
        f.nome AS nome_funcionario
    FROM chamado c
    INNER JOIN funcionario f ON f.id_funcionario = c.id_funcionario
"""


def _row_to_entity(row: sqlite3.Row) -> Chamado:
    return Chamado(
        id_chamado=row["id_chamado"],
        id_funcionario=row["id_funcionario"],
        titulo=row["titulo"],
        descricao=row["descricao"],
        data_abertura=row["data_abertura"],
        prioridade=row["prioridade"],
        status=row["status"],
        data_resolucao=row["data_resolucao"],
        nome_funcionario=row["nome_funcionario"],
    )


class ChamadoRepository:
    def __init__(self, conn: sqlite3.Connection):
        self.conn = conn

    def criar(self, chamado: Chamado) -> Chamado:
        cursor = self.conn.execute(
            """
            INSERT INTO chamado (
                id_funcionario,
                titulo,
                descricao,
                data_abertura,
                prioridade,
                status,
                data_resolucao
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                chamado.id_funcionario,
                chamado.titulo,
                chamado.descricao,
                chamado.data_abertura,
                chamado.prioridade,
                chamado.status,
                chamado.data_resolucao,
            ),
        )
        self.conn.commit()
        chamado.id_chamado = cursor.lastrowid
        criado = (
            self.buscar_por_id(chamado.id_chamado)
            if chamado.id_chamado is not None
            else None
        )
        return criado if criado else chamado

    def buscar_por_id(self, id_chamado: int) -> Chamado | None:
        row = self.conn.execute(
            f"{_SELECT_CHAMADO} WHERE c.id_chamado = ?",
            (id_chamado,),
        ).fetchone()
        return _row_to_entity(row) if row else None

    def listar(self) -> list[Chamado]:
        rows = self.conn.execute(
            f"{_SELECT_CHAMADO} ORDER BY c.id_chamado DESC"
        ).fetchall()
        return [_row_to_entity(row) for row in rows]

    def listar_por_status(self, status: str) -> list[Chamado]:
        rows = self.conn.execute(
            f"{_SELECT_CHAMADO} WHERE c.status = ? ORDER BY c.id_chamado DESC",
            (status,),
        ).fetchall()
        return [_row_to_entity(row) for row in rows]

    def listar_por_prioridade(self, prioridade: str) -> list[Chamado]:
        rows = self.conn.execute(
            f"{_SELECT_CHAMADO} WHERE c.prioridade = ? ORDER BY c.id_chamado DESC",
            (prioridade,),
        ).fetchall()
        return [_row_to_entity(row) for row in rows]

    def listar_por_funcionario(self, id_funcionario: int) -> list[Chamado]:
        rows = self.conn.execute(
            f"{_SELECT_CHAMADO} WHERE c.id_funcionario = ? ORDER BY c.id_chamado DESC",
            (id_funcionario,),
        ).fetchall()
        return [_row_to_entity(row) for row in rows]

    def atualizar(self, chamado: Chamado) -> Chamado:
        self.conn.execute(
            """
            UPDATE chamado
            SET id_funcionario = ?,
                titulo = ?,
                descricao = ?,
                data_abertura = ?,
                prioridade = ?,
                status = ?,
                data_resolucao = ?
            WHERE id_chamado = ?
            """,
            (
                chamado.id_funcionario,
                chamado.titulo,
                chamado.descricao,
                chamado.data_abertura,
                chamado.prioridade,
                chamado.status,
                chamado.data_resolucao,
                chamado.id_chamado,
            ),
        )
        self.conn.commit()
        atualizado = (
            self.buscar_por_id(chamado.id_chamado)
            if chamado.id_chamado is not None
            else None
        )
        return atualizado if atualizado else chamado

    def deletar(self, id_chamado: int) -> bool:
        cursor = self.conn.execute(
            "DELETE FROM chamado WHERE id_chamado = ?",
            (id_chamado,),
        )
        self.conn.commit()
        return cursor.rowcount > 0
