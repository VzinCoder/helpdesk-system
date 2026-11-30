from src.entities.atendimento import Atendimento
from src.entities.chamado import Chamado, agora_formatado
from src.repositories.atendimento_repository import AtendimentoRepository
from src.repositories.chamado_repository import ChamadoRepository
from src.repositories.tecnico_repository import TecnicoRepository


class AtendimentoService:
    def __init__(
        self,
        repo: AtendimentoRepository,
        tecnico_repo: TecnicoRepository,
        chamado_repo: ChamadoRepository,
    ):
        self.repo = repo
        self.tecnico_repo = tecnico_repo
        self.chamado_repo = chamado_repo

    def registrar(self, atendimento: Atendimento) -> Atendimento:
        self._garantir_tecnico_existe(atendimento.id_tecnico)
        chamado = self._obter_chamado(atendimento.id_chamado)

        if chamado.status in ("resolvido", "fechado"):
            raise ValueError(
                "Não é possível registrar atendimento para um chamado já resolvido ou fechado."
            )

        criado = self.repo.criar(atendimento)

        if chamado.status == "aberto":
            chamado_em_andamento = Chamado(
                id_chamado=chamado.id_chamado,
                id_funcionario=chamado.id_funcionario,
                titulo=chamado.titulo,
                descricao=chamado.descricao,
                prioridade=chamado.prioridade,
                status="em_andamento",
                data_abertura=chamado.data_abertura,
                data_resolucao=None,
            )
            self.chamado_repo.atualizar(chamado_em_andamento)

        return criado

    def buscar_por_id(self, id_atendimento: int) -> Atendimento:
        atendimento = self.repo.buscar_por_id(id_atendimento)
        if not atendimento:
            raise ValueError("Atendimento não encontrado.")
        return atendimento

    def listar_todos(self) -> list[Atendimento]:
        return self.repo.listar()

    def listar_por_chamado(self, id_chamado: int) -> list[Atendimento]:
        self._obter_chamado(id_chamado)
        return self.repo.listar_por_chamado(id_chamado)

    def listar_por_tecnico(self, id_tecnico: int) -> list[Atendimento]:
        self._garantir_tecnico_existe(id_tecnico)
        return self.repo.listar_por_tecnico(id_tecnico)

    def finalizar(
        self,
        id_atendimento: int,
        resultado: str,
        observacao: str | None = None,
        resolver_chamado: bool = False,
    ) -> Atendimento:
        atual = self.buscar_por_id(id_atendimento)
        if atual.data_fim is not None:
            raise ValueError("Este atendimento já foi finalizado.")

        resultado_limpo = resultado.strip()
        if not resultado_limpo:
            raise ValueError("Resultado é obrigatório para finalizar o atendimento.")

        obs_final = atual.observacao if observacao is None else observacao.strip()
        data_fim = max(agora_formatado(), atual.data_inicio)

        finalizado = Atendimento(
            id_atendimento=atual.id_atendimento,
            id_tecnico=atual.id_tecnico,
            id_chamado=atual.id_chamado,
            data_inicio=atual.data_inicio,
            data_fim=data_fim,
            observacao=obs_final,
            resultado=resultado_limpo,
        )
        salvo = self.repo.atualizar(finalizado)

        if resolver_chamado:
            chamado = self._obter_chamado(atual.id_chamado)
            if chamado.status not in ("resolvido", "fechado"):
                chamado_resolvido = Chamado(
                    id_chamado=chamado.id_chamado,
                    id_funcionario=chamado.id_funcionario,
                    titulo=chamado.titulo,
                    descricao=chamado.descricao,
                    prioridade=chamado.prioridade,
                    status="resolvido",
                    data_abertura=chamado.data_abertura,
                    data_resolucao=max(agora_formatado(), chamado.data_abertura),
                )
                self.chamado_repo.atualizar(chamado_resolvido)

        return salvo

    def atualizar(self, atendimento: Atendimento) -> Atendimento:
        if atendimento.id_atendimento is None:
            raise ValueError("ID do atendimento é obrigatório para atualizar.")

        self.buscar_por_id(atendimento.id_atendimento)
        self._garantir_tecnico_existe(atendimento.id_tecnico)
        self._obter_chamado(atendimento.id_chamado)
        return self.repo.atualizar(atendimento)

    def remover(self, id_atendimento: int) -> None:
        self.buscar_por_id(id_atendimento)
        self.repo.deletar(id_atendimento)

    def _garantir_tecnico_existe(self, id_tecnico: int) -> None:
        if not self.tecnico_repo.buscar_por_id(id_tecnico):
            raise ValueError("Técnico não encontrado.")

    def _obter_chamado(self, id_chamado: int) -> Chamado:
        chamado = self.chamado_repo.buscar_por_id(id_chamado)
        if not chamado:
            raise ValueError("Chamado não encontrado.")
        return chamado
