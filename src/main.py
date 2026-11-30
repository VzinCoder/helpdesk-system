import sqlite3

from rich.console import Console
from rich.panel import Panel

from src.db import get_connection
from src.presentation.main_menu import menu_principal
from src.repositories.atendimento_repository import AtendimentoRepository
from src.repositories.chamado_repository import ChamadoRepository
from src.repositories.funcionario_repository import FuncionarioRepository
from src.repositories.tecnico_repository import TecnicoRepository
from src.services.atendimento_service import AtendimentoService
from src.services.chamado_service import ChamadoService
from src.services.funcionario_service import FuncionarioService
from src.services.tecnico_service import TecnicoService


def main() -> None:
    """Inicializa a conexão, monta os serviços e inicia o menu principal."""
    console = Console()

    try:
        with get_connection() as conn:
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

            menu_principal(
                console,
                funcionario_service,
                tecnico_service,
                chamado_service,
                atendimento_service,
            )
            console.print("[bold cyan]Até logo![/bold cyan]")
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
    except (KeyboardInterrupt, EOFError):
        console.print("\n[bold cyan]Encerrando aplicação...[/bold cyan]")


if __name__ == "__main__":
    main()
