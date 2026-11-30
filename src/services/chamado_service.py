import sqlite3

from src.entities.chamado import (
    Chamado,
    agora_formatado,
    normalizar_prioridade,
    normalizar_status,
)
from src.repositories.chamado_repository import ChamadoRepository
from src.repositories.funcionario_repository import FuncionarioRepository


class ChamadoService:
    def __init__(
        self,
        repo: ChamadoRepository,
        funcionario_repo: FuncionarioRepository,
    ):
        self.repo = repo
        self.funcionario_repo = funcionario_repo

    def abrir(self, chamado: Chamado) -> Chamado:
        self._garantir_funcionario_existe(chamado.id_funcionario)
        chamado_ajustado = self._ajustar_data_resolucao(chamado)
        return self.repo.criar(chamado_ajustado)

    def buscar_por_id(self, id_chamado: int) -> Chamado:
        chamado = self.repo.buscar_por_id(id_chamado)
        if not chamado:
            raise ValueError("Chamado não encontrado.")
        return chamado

    def listar_todos(self) -> list[Chamado]:
        return self.repo.listar()

    def listar_por_status(self, status: str) -> list[Chamado]:
        status_valido = normalizar_status(status)
        return self.repo.listar_por_status(status_valido)

    def listar_por_prioridade(self, prioridade: str) -> list[Chamado]:
        prioridade_valida = normalizar_prioridade(prioridade)
        return self.repo.listar_por_prioridade(prioridade_valida)

    def listar_por_funcionario(self, id_funcionario: int) -> list[Chamado]:
        self._garantir_funcionario_existe(id_funcionario)
        return self.repo.listar_por_funcionario(id_funcionario)

    def atualizar(self, chamado: Chamado) -> Chamado:
        if chamado.id_chamado is None:
            raise ValueError("ID do chamado é obrigatório para atualizar.")

        self.buscar_por_id(chamado.id_chamado)
        self._garantir_funcionario_existe(chamado.id_funcionario)
        chamado_ajustado = self._ajustar_data_resolucao(chamado)
        return self.repo.atualizar(chamado_ajustado)

    def alterar_status(self, id_chamado: int, novo_status: str) -> Chamado:
        atual = self.buscar_por_id(id_chamado)
        atualizado = Chamado(
            id_chamado=atual.id_chamado,
            id_funcionario=atual.id_funcionario,
            titulo=atual.titulo,
            descricao=atual.descricao,
            prioridade=atual.prioridade,
            status=novo_status,
            data_abertura=atual.data_abertura,
            data_resolucao=atual.data_resolucao,
        )
        return self.atualizar(atualizado)

    def remover(self, id_chamado: int) -> None:
        self.buscar_por_id(id_chamado)
        try:
            self.repo.deletar(id_chamado)
        except sqlite3.IntegrityError as exc:
            raise ValueError(
                "Não é possível remover chamado com atendimentos vinculados."
            ) from exc

    def _garantir_funcionario_existe(self, id_funcionario: int) -> None:
        if not self.funcionario_repo.buscar_por_id(id_funcionario):
            raise ValueError("Funcionário não encontrado.")

    def _ajustar_data_resolucao(self, chamado: Chamado) -> Chamado:
        data_resolucao = chamado.data_resolucao
        if chamado.status in ("resolvido", "fechado") and data_resolucao is None:
            data_resolucao = max(agora_formatado(), chamado.data_abertura)
        elif chamado.status in ("aberto", "em_andamento"):
            data_resolucao = None

        return Chamado(
            id_chamado=chamado.id_chamado,
            id_funcionario=chamado.id_funcionario,
            titulo=chamado.titulo,
            descricao=chamado.descricao,
            prioridade=chamado.prioridade,
            status=chamado.status,
            data_abertura=chamado.data_abertura,
            data_resolucao=data_resolucao,
            nome_funcionario=chamado.nome_funcionario,
        )
