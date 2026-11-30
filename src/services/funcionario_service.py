import sqlite3

from src.entities.funcionario import Funcionario
from src.repositories.funcionario_repository import FuncionarioRepository


class FuncionarioService:

    def __init__(self, repo: FuncionarioRepository):
        self.repo = repo

    def cadastrar(self, func: Funcionario) -> Funcionario:
        self._garantir_cpf_unico(func.cpf)
        self._garantir_email_unico(func.email)
        return self.repo.criar(func)

    def buscar_por_id(self, id_funcionario: int) -> Funcionario:
        func = self.repo.buscar_por_id(id_funcionario)
        if not func:
            raise ValueError("Funcionário não encontrado.")
        return func

    def buscar_por_cpf(self, cpf: str) -> Funcionario:
        func = self.repo.buscar_por_cpf(cpf.strip())
        if not func:
            raise ValueError("Funcionário não encontrado.")
        return func

    def listar_todos(self) -> list[Funcionario]:
        return self.repo.listar()

    def atualizar(self, func: Funcionario) -> Funcionario:
        if func.id_funcionario is None:
            raise ValueError("ID do funcionário é obrigatório para atualizar.")

        self.buscar_por_id(func.id_funcionario)
        self._garantir_cpf_unico(func.cpf, ignorar_id=func.id_funcionario)
        self._garantir_email_unico(func.email, ignorar_id=func.id_funcionario)
        return self.repo.atualizar(func)

    def remover(self, id_funcionario: int) -> None:
        self.buscar_por_id(id_funcionario)
        try:
            self.repo.deletar(id_funcionario)
        except sqlite3.IntegrityError as exc:
            raise ValueError(
                "Não é possível remover funcionário com chamados ou registros vinculados."
            ) from exc

    def _garantir_cpf_unico(self, cpf: str, ignorar_id: int | None = None) -> None:
        existente = self.repo.buscar_por_cpf(cpf)
        if existente and existente.id_funcionario != ignorar_id:
            raise ValueError("Já existe um funcionário com este CPF.")

    def _garantir_email_unico(self, email: str, ignorar_id: int | None = None) -> None:
        existente = self.repo.buscar_por_email(email)
        if existente and existente.id_funcionario != ignorar_id:
            raise ValueError("Já existe um funcionário com este e-mail.")
