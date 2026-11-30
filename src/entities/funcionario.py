from dataclasses import dataclass

@dataclass
class Funcionario:
    cpf: str
    email: str
    nome: str
    telefone: str
    id_funcionario: int | None = None


    def __post_init__(self):
        self.cpf = self.cpf.strip()
        self.email = self.email.strip().lower()
        self.nome = self.nome.strip()
        self.telefone = self.telefone.strip()

        if not self.nome:
            raise ValueError("Nome é obrigatório.")
        if not self.cpf.isdigit() or len(self.cpf) != 11:
            raise ValueError("CPF deve conter 11 dígitos numéricos.")
        if "@" not in self.email or "." not in self.email:
            raise ValueError("E-mail inválido.")
        if not self.telefone:
            raise ValueError("Telefone é obrigatório.")