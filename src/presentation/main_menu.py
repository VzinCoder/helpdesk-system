from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt

from src.presentation.atendimento_menu import menu_atendimentos
from src.presentation.chamado_menu import menu_chamados
from src.presentation.funcionario_menu import menu_funcionarios
from src.presentation.tecnico_menu import menu_tecnicos
from src.services.atendimento_service import AtendimentoService
from src.services.chamado_service import ChamadoService
from src.services.funcionario_service import FuncionarioService
from src.services.tecnico_service import TecnicoService


def menu_principal(
    console: Console,
    funcionario_service: FuncionarioService,
    tecnico_service: TecnicoService,
    chamado_service: ChamadoService,
    atendimento_service: AtendimentoService,
) -> None:
    """Menu principal da aplicação, ponto de entrada para todos os módulos."""
    acoes = {
        "1": lambda: menu_funcionarios(console, funcionario_service),
        "2": lambda: menu_tecnicos(console, tecnico_service, funcionario_service),
        "3": lambda: menu_chamados(console, chamado_service, funcionario_service),
        "4": lambda: menu_atendimentos(
            console, atendimento_service, tecnico_service, chamado_service
        ),
    }
    menu_texto = (
        "[bold cyan]1[/bold cyan] - Funcionários\n"
        "[bold cyan]2[/bold cyan] - Técnicos\n"
        "[bold cyan]3[/bold cyan] - Chamados\n"
        "[bold cyan]4[/bold cyan] - Atendimentos\n"
        "[bold red]0[/bold red] - Sair"
    )

    while True:
        console.print()
        console.print(
            Panel(
                menu_texto,
                title="[bold white]Sistema de Chamados — Menu Principal[/bold white]",
                border_style="cyan",
                expand=False,
            )
        )
        opcao = Prompt.ask(
            "[bold]Escolha um módulo[/bold]",
            choices=["0", "1", "2", "3", "4"],
            default="1",
            console=console,
        )
        if opcao == "0":
            break
        acoes[opcao]()
