import sqlite3

from rich.console import Console
from rich.panel import Panel

from src.db import get_connection
from src.entities.atendimento import Atendimento
from src.entities.chamado import Chamado
from src.entities.funcionario import Funcionario
from src.entities.tecnico import Tecnico
from src.repositories.atendimento_repository import AtendimentoRepository
from src.repositories.chamado_repository import ChamadoRepository
from src.repositories.funcionario_repository import FuncionarioRepository
from src.repositories.tecnico_repository import TecnicoRepository
from src.services.atendimento_service import AtendimentoService
from src.services.chamado_service import ChamadoService
from src.services.funcionario_service import FuncionarioService
from src.services.tecnico_service import TecnicoService


def popular_banco(conn: sqlite3.Connection) -> dict[str, int] | None:
    """Popula o banco com dados iniciais de exemplo usando os services do sistema.

    Retorna None caso o banco já possua registros, evitando duplicidade.
    """
    funcionario_repo = FuncionarioRepository(conn)
    tecnico_repo = TecnicoRepository(conn)
    chamado_repo = ChamadoRepository(conn)
    atendimento_repo = AtendimentoRepository(conn)

    funcionario_service = FuncionarioService(funcionario_repo)
    tecnico_service = TecnicoService(tecnico_repo, funcionario_repo)
    chamado_service = ChamadoService(chamado_repo, funcionario_repo)
    atendimento_service = AtendimentoService(
        atendimento_repo, tecnico_repo, chamado_repo
    )

    if funcionario_service.listar_todos():
        return None

    # 1. Funcionários (3 solicitantes + 2 que também serão técnicos)
    ana = funcionario_service.cadastrar(
        Funcionario(
            cpf="11122233344",
            email="ana.ferreira@empresa.com",
            nome="Ana Paula Ferreira",
            telefone="(11) 98111-2233",
        )
    )
    bruno = funcionario_service.cadastrar(
        Funcionario(
            cpf="22233344455",
            email="bruno.costa@empresa.com",
            nome="Bruno Henrique Costa",
            telefone="(11) 98222-3344",
        )
    )
    carla = funcionario_service.cadastrar(
        Funcionario(
            cpf="33344455566",
            email="carla.silva@empresa.com",
            nome="Carla Mendes Silva",
            telefone="(11) 98333-4455",
        )
    )
    diego = funcionario_service.cadastrar(
        Funcionario(
            cpf="44455566677",
            email="diego.santos@empresa.com",
            nome="Diego Oliveira Santos",
            telefone="(11) 98444-5566",
        )
    )
    fernanda = funcionario_service.cadastrar(
        Funcionario(
            cpf="55566677788",
            email="fernanda.rocha@empresa.com",
            nome="Fernanda Lima Rocha",
            telefone="(11) 98555-6677",
        )
    )

    assert ana.id_funcionario is not None
    assert bruno.id_funcionario is not None
    assert carla.id_funcionario is not None
    assert diego.id_funcionario is not None
    assert fernanda.id_funcionario is not None

    # 2. Técnicos (especialização de funcionários)
    tec_diego = tecnico_service.cadastrar(
        Tecnico(
            id_funcionario=diego.id_funcionario,
            especialidade="Redes e Infraestrutura",
        )
    )
    tec_fernanda = tecnico_service.cadastrar(
        Tecnico(
            id_funcionario=fernanda.id_funcionario,
            especialidade="Hardware e Sistemas",
        )
    )

    # 3. Chamados (cobrindo prioridades e status variados)
    chamado_rede = chamado_service.abrir(
        Chamado(
            id_funcionario=ana.id_funcionario,
            titulo="Sem acesso à internet no 3º andar",
            descricao="Todos os computadores do setor financeiro perderam conexão com a rede cabeada.",
            prioridade="urgente",
        )
    )
    chamado_pc = chamado_service.abrir(
        Chamado(
            id_funcionario=bruno.id_funcionario,
            titulo="Computador não liga na recepção",
            descricao="O desktop principal da recepção não dá sinal de energia ao pressionar o botão.",
            prioridade="alta",
        )
    )
    chamado_planilha = chamado_service.abrir(
        Chamado(
            id_funcionario=carla.id_funcionario,
            titulo="Instalação do editor de planilhas",
            descricao="Solicito instalação da suíte de escritório na nova estação de trabalho.",
            prioridade="baixa",
        )
    )
    chamado_teclado = chamado_service.abrir(
        Chamado(
            id_funcionario=ana.id_funcionario,
            titulo="Troca de teclado com teclas falhando",
            descricao="As teclas Enter e Espaço estão falhando com frequência.",
            prioridade="media",
        )
    )

    assert chamado_rede.id_chamado is not None
    assert chamado_pc.id_chamado is not None
    assert chamado_planilha.id_chamado is not None
    assert chamado_teclado.id_chamado is not None

    # 4. Atendimentos
    # Em andamento (altera automaticamente o chamado_rede para 'em_andamento')
    atendimento_service.registrar(
        Atendimento(
            id_tecnico=tec_diego.id_funcionario,
            id_chamado=chamado_rede.id_chamado,
            observacao="Verificando switch e cabeamento do rack do 3º andar.",
        )
    )

    # Finalizado marcando o chamado_pc como 'resolvido'
    atend_pc = atendimento_service.registrar(
        Atendimento(
            id_tecnico=tec_fernanda.id_funcionario,
            id_chamado=chamado_pc.id_chamado,
            observacao="Teste de fonte de alimentação e cabo de força.",
        )
    )
    assert atend_pc.id_atendimento is not None
    atendimento_service.finalizar(
        id_atendimento=atend_pc.id_atendimento,
        resultado="Fonte de alimentação substituída; equipamento voltou a ligar normalmente.",
        resolver_chamado=True,
    )

    # Finalizado e chamado_teclado encerrado como 'fechado'
    atend_teclado = atendimento_service.registrar(
        Atendimento(
            id_tecnico=tec_fernanda.id_funcionario,
            id_chamado=chamado_teclado.id_chamado,
            observacao="Substituição de periférico solicitada pelo setor.",
        )
    )
    assert atend_teclado.id_atendimento is not None
    atendimento_service.finalizar(
        id_atendimento=atend_teclado.id_atendimento,
        resultado="Teclado novo entregue e testado com a usuária.",
        resolver_chamado=True,
    )
    chamado_service.alterar_status(chamado_teclado.id_chamado, "fechado")

    return {
        "funcionarios": len(funcionario_service.listar_todos()),
        "tecnicos": len(tecnico_service.listar_todos()),
        "chamados": len(chamado_service.listar_todos()),
        "atendimentos": len(atendimento_service.listar_todos()),
    }


def main() -> None:
    """Executa o seed inicial do banco de dados."""
    console = Console()

    try:
        with get_connection() as conn:
            resumo = popular_banco(conn)
            if resumo is None:
                console.print(
                    Panel(
                        "[yellow]O banco de dados já possui registros. "
                        "Nenhum dado foi inserido para evitar duplicidade.[/yellow]",
                        title="Seed",
                        border_style="yellow",
                        expand=False,
                    )
                )
                return

            console.print(
                Panel(
                    "[bold green]Banco populado com sucesso![/bold green]\n"
                    f"Funcionários: [bold]{resumo['funcionarios']}[/bold]\n"
                    f"Técnicos: [bold]{resumo['tecnicos']}[/bold]\n"
                    f"Chamados: [bold]{resumo['chamados']}[/bold]\n"
                    f"Atendimentos: [bold]{resumo['atendimentos']}[/bold]",
                    title="Seed Concluído",
                    border_style="green",
                    expand=False,
                )
            )
    except sqlite3.OperationalError:
        console.print(
            Panel(
                "[bold red]Erro ao acessar o banco de dados.[/bold red]\n"
                "Verifique se as migrations foram aplicadas com: "
                "[bold]uv run yoyo apply --batch[/bold]",
                title="Banco de Dados",
                border_style="red",
                expand=False,
            )
        )


if __name__ == "__main__":
    main()
