from dataclasses import dataclass


@dataclass
class Tecnico:
    id_funcionario: int
    especialidade: str
    nome: str = ""
    cpf: str = ""
    email: str = ""
    telefone: str = ""

    def __post_init__(self) -> None:
        self.especialidade = self.especialidade.strip()
        self.nome = self.nome.strip()
        self.cpf = self.cpf.strip()
        self.email = self.email.strip().lower()
        self.telefone = self.telefone.strip()

        if self.id_funcionario <= 0:
            raise ValueError("ID do funcionário deve ser um número positivo.")
        if not self.especialidade:
            raise ValueError("Especialidade é obrigatória.")
