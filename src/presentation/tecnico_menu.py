from rich import box
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Confirm, IntPrompt, Prompt
from rich.table import Table

from src.entities.tecnico import Tecnico
from src.presentation.funcionario_menu import exibir_tabela_funcionarios
from src.services.funcionario_service import FuncionarioService
from src.services.tecnico_service import TecnicoService


def exibir_tabela_tecnicos(
    console: Console,
    tecnicos: list[Tecnico],
    titulo: str = "Técnicos Cadastrados",
) -> None:
    """Renderiza uma tabela estilizada com os dados dos técnicos."""
    if not tecnicos:
        console.print(
            Panel(
                "[yellow]Nenhum técnico encontrado.[/yellow]",
                border_style="yellow",
                expand=False,
            )
        )
        return

    tabela = Table(
        title=f"[bold cyan]{titulo}[/bold cyan]",
        box=box.ROUNDED,
        header_style="bold magenta",
        show_lines=True,
    )
    tabela.add_column("ID", justify="right", style="cyan", no_wrap=True)
    tabela.add_column("Nome", style="bold white")
    tabela.add_column("Especialidade", style="green")
    tabela.add_column("CPF", style="white", no_wrap=True)
    tabela.add_column("E-mail", style="blue")
    tabela.add_column("Telefone", style="yellow", no_wrap=True)

    for tecnico in tecnicos:
        tabela.add_row(
            str(tecnico.id_funcionario),
            tecnico.nome,
            tecnico.especialidade,
            tecnico.cpf,
            tecnico.email,
            tecnico.telefone,
        )

    console.print(tabela)


def _cadastrar(
    console: Console,
    service: TecnicoService,
    funcionario_service: FuncionarioService,
) -> None:
    console.rule("[bold cyan]Cadastrar Técnico[/bold cyan]")
    funcionarios = funcionario_service.listar_todos()
    if not funcionarios:
        console.print(
            Panel(
                "[yellow]Cadastre ao menos um funcionário antes de criar um técnico.[/yellow]",
                border_style="yellow",
                expand=False,
            )
        )
        return

    exibir_tabela_funcionarios(console, funcionarios, titulo="Funcionários Disponíveis")
    id_func = IntPrompt.ask("ID do funcionário que será técnico", console=console)
    especialidade = Prompt.ask("Especialidade", console=console)

    novo = Tecnico(id_funcionario=id_func, especialidade=especialidade)
    salvo = service.cadastrar(novo)
    console.print("[bold green]Técnico cadastrado com sucesso![/bold green]")
    exibir_tabela_tecnicos(console, [salvo], titulo="Técnico Cadastrado")


def _listar(console: Console, service: TecnicoService) -> None:
    console.rule("[bold cyan]Lista de Técnicos[/bold cyan]")
    exibir_tabela_tecnicos(console, service.listar_todos())


def _buscar_por_id(console: Console, service: TecnicoService) -> None:
    console.rule("[bold cyan]Buscar Técnico por ID[/bold cyan]")
    id_func = IntPrompt.ask("ID do técnico (ID do funcionário)", console=console)
    tecnico = service.buscar_por_id(id_func)
    exibir_tabela_tecnicos(console, [tecnico], titulo="Resultado da Busca")


def _buscar_por_especialidade(console: Console, service: TecnicoService) -> None:
    console.rule("[bold cyan]Buscar Técnicos por Especialidade[/bold cyan]")
    especialidade = Prompt.ask("Especialidade (ou parte dela)", console=console)
    tecnicos = service.buscar_por_especialidade(especialidade)
    exibir_tabela_tecnicos(console, tecnicos, titulo="Resultado da Busca")


def _atualizar(console: Console, service: TecnicoService) -> None:
    console.rule("[bold cyan]Atualizar Especialidade do Técnico[/bold cyan]")
    id_func = IntPrompt.ask("ID do técnico que deseja atualizar", console=console)
    atual = service.buscar_por_id(id_func)

    exibir_tabela_tecnicos(console, [atual], titulo="Dados Atuais")
    console.print("[dim]Pressione Enter para manter o valor atual.[/dim]")

    especialidade = Prompt.ask(
        "Especialidade",
        default=atual.especialidade,
        console=console,
    )
    editado = Tecnico(id_funcionario=atual.id_funcionario, especialidade=especialidade)
    salvo = service.atualizar(editado)
    console.print("[bold green]Técnico atualizado com sucesso![/bold green]")
    exibir_tabela_tecnicos(console, [salvo], titulo="Dados Atualizados")


def _remover(console: Console, service: TecnicoService) -> None:
    console.rule("[bold red]Remover Técnico[/bold red]")
    id_func = IntPrompt.ask("ID do técnico que deseja remover", console=console)
    tecnico = service.buscar_por_id(id_func)

    exibir_tabela_tecnicos(console, [tecnico], titulo="Técnico Selecionado")
    console.print(
        "[dim]Obs.: o registro como funcionário será preservado.[/dim]"
    )
    if Confirm.ask(
        "Tem certeza que deseja remover este técnico?",
        default=False,
        console=console,
    ):
        service.remover(id_func)
        console.print("[bold green]Técnico removido com sucesso![/bold green]")
    else:
        console.print("[yellow]Operação cancelada.[/yellow]")


def menu_tecnicos(
    console: Console,
    service: TecnicoService,
    funcionario_service: FuncionarioService,
) -> None:
    """Executa o menu interativo de gerenciamento de técnicos."""
    menu_texto = (
        "[bold cyan]1[/bold cyan] - Cadastrar técnico\n"
        "[bold cyan]2[/bold cyan] - Listar técnicos\n"
        "[bold cyan]3[/bold cyan] - Buscar técnico por ID\n"
        "[bold cyan]4[/bold cyan] - Buscar técnicos por especialidade\n"
        "[bold cyan]5[/bold cyan] - Atualizar especialidade\n"
        "[bold cyan]6[/bold cyan] - Remover técnico\n"
        "[bold red]0[/bold red] - Voltar"
    )

    while True:
        console.print()
        console.print(
            Panel(
                menu_texto,
                title="[bold white]Técnicos[/bold white]",
                border_style="cyan",
                expand=False,
            )
        )
        try:
            opcao = Prompt.ask(
                "[bold]Escolha uma opção[/bold]",
                choices=["0", "1", "2", "3", "4", "5", "6"],
                default="2",
                console=console,
            )
            if opcao == "0":
                break
            if opcao == "1":
                _cadastrar(console, service, funcionario_service)
            elif opcao == "2":
                _listar(console, service)
            elif opcao == "3":
                _buscar_por_id(console, service)
            elif opcao == "4":
                _buscar_por_especialidade(console, service)
            elif opcao == "5":
                _atualizar(console, service)
            elif opcao == "6":
                _remover(console, service)
        except ValueError as err:
            console.print(
                Panel(
                    f"[bold red]{err}[/bold red]",
                    title="Erro de Validação",
                    border_style="red",
                    expand=False,
                )
            )
