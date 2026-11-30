from dataclasses import dataclass
from datetime import datetime

PRIORIDADES_VALIDAS = ("baixa", "media", "alta", "urgente")
STATUS_VALIDOS = ("aberto", "em_andamento", "resolvido", "fechado")
FORMATO_DATA_HORA = "%Y-%m-%d %H:%M:%S"


def agora_formatado() -> str:
    """Retorna a data e hora atual formatada para armazenamento no banco."""
    return datetime.now().strftime(FORMATO_DATA_HORA)


def normalizar_prioridade(valor: str) -> str:
    normalizado = valor.strip().lower().replace("é", "e")
    if normalizado not in PRIORIDADES_VALIDAS:
        opcoes = ", ".join(PRIORIDADES_VALIDAS)
        raise ValueError(f"Prioridade inválida. Use uma das opções: {opcoes}.")
    return normalizado


def normalizar_status(valor: str) -> str:
    normalizado = valor.strip().lower().replace(" ", "_")
    if normalizado not in STATUS_VALIDOS:
        opcoes = ", ".join(STATUS_VALIDOS)
        raise ValueError(f"Status inválido. Use uma das opções: {opcoes}.")
    return normalizado


def converter_data_hora(valor: str, nome_campo: str) -> datetime:
    texto = valor.strip()
    for formato in (FORMATO_DATA_HORA, "%Y-%m-%d"):
        try:
            return datetime.strptime(texto, formato)
        except ValueError:
            continue
    raise ValueError(
        f"{nome_campo} inválida. Use o formato AAAA-MM-DD HH:MM:SS ou AAAA-MM-DD."
    )


@dataclass
class Chamado:
    id_funcionario: int
    titulo: str
    descricao: str
    prioridade: str
    status: str = "aberto"
    data_abertura: str = ""
    data_resolucao: str | None = None
    id_chamado: int | None = None
    nome_funcionario: str = ""

    def __post_init__(self) -> None:
        self.titulo = self.titulo.strip()
        self.descricao = self.descricao.strip()
        self.nome_funcionario = self.nome_funcionario.strip()

        if self.id_funcionario <= 0:
            raise ValueError("ID do funcionário deve ser um número positivo.")
        if not self.titulo:
            raise ValueError("Título é obrigatório.")
        if not self.descricao:
            raise ValueError("Descrição é obrigatória.")

        self.prioridade = normalizar_prioridade(self.prioridade)
        self.status = normalizar_status(self.status)

        if not self.data_abertura or not self.data_abertura.strip():
            self.data_abertura = agora_formatado()
        else:
            self.data_abertura = self.data_abertura.strip()

        dt_abertura = converter_data_hora(self.data_abertura, "Data de abertura")

        if self.data_resolucao is not None:
            self.data_resolucao = self.data_resolucao.strip() or None

        if self.data_resolucao is not None:
            dt_resolucao = converter_data_hora(
                self.data_resolucao, "Data de resolução"
            )
            if dt_resolucao < dt_abertura:
                raise ValueError(
                    "Data de resolução não pode ser anterior à data de abertura."
                )
