import sqlite3

from src.entities.tecnico import Tecnico
from src.repositories.funcionario_repository import FuncionarioRepository
from src.repositories.tecnico_repository import TecnicoRepository


class TecnicoService:
    def __init__(
        self,
        repo: TecnicoRepository,
        funcionario_repo: FuncionarioRepository,
    ):
        self.repo = repo
        self.funcionario_repo = funcionario_repo

    def cadastrar(self, tecnico: Tecnico) -> Tecnico:
        func = self.funcionario_repo.buscar_por_id(tecnico.id_funcionario)
        if not func:
            raise ValueError("Funcionário não encontrado.")

        if self.repo.buscar_por_id(tecnico.id_funcionario):
            raise ValueError("Este funcionário já está cadastrado como técnico.")

        return self.repo.criar(tecnico)

    def buscar_por_id(self, id_funcionario: int) -> Tecnico:
        tecnico = self.repo.buscar_por_id(id_funcionario)
        if not tecnico:
            raise ValueError("Técnico não encontrado.")
        return tecnico

    def listar_todos(self) -> list[Tecnico]:
        return self.repo.listar()

    def buscar_por_especialidade(self, especialidade: str) -> list[Tecnico]:
        termo = especialidade.strip()
        if not termo:
            raise ValueError("Informe uma especialidade para buscar.")
        return self.repo.buscar_por_especialidade(termo)

    def atualizar(self, tecnico: Tecnico) -> Tecnico:
        self.buscar_por_id(tecnico.id_funcionario)
        return self.repo.atualizar(tecnico)

    def remover(self, id_funcionario: int) -> None:
        self.buscar_por_id(id_funcionario)
        try:
            self.repo.deletar(id_funcionario)
        except sqlite3.IntegrityError as exc:
            raise ValueError(
                "Não é possível remover técnico com atendimentos vinculados."
            ) from exc
