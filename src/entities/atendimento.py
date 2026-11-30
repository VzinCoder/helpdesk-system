from dataclasses import dataclass

from src.entities.chamado import agora_formatado, converter_data_hora


@dataclass
class Atendimento:
    id_tecnico: int
    id_chamado: int
    data_inicio: str = ""
    data_fim: str | None = None
    observacao: str = ""
    resultado: str | None = None
    id_atendimento: int | None = None
    nome_tecnico: str = ""
    titulo_chamado: str = ""

    def __post_init__(self) -> None:
        self.observacao = self.observacao.strip()
        self.nome_tecnico = self.nome_tecnico.strip()
        self.titulo_chamado = self.titulo_chamado.strip()

        if self.id_tecnico <= 0:
            raise ValueError("ID do técnico deve ser um número positivo.")
        if self.id_chamado <= 0:
            raise ValueError("ID do chamado deve ser um número positivo.")

        if self.resultado is not None:
            self.resultado = self.resultado.strip() or None

        if not self.data_inicio or not self.data_inicio.strip():
            self.data_inicio = agora_formatado()
        else:
            self.data_inicio = self.data_inicio.strip()

        dt_inicio = converter_data_hora(self.data_inicio, "Data de início")

        if self.data_fim is not None:
            self.data_fim = self.data_fim.strip() or None

        if self.data_fim is not None:
            dt_fim = converter_data_hora(self.data_fim, "Data de fim")
            if dt_fim < dt_inicio:
                raise ValueError(
                    "Data de fim não pode ser anterior à data de início."
                )
