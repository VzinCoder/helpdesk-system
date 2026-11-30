from rich import box
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Confirm, IntPrompt, Prompt
from rich.table import Table

from src.entities.funcionario import Funcionario
from src.services.funcionario_service import FuncionarioService


def exibir_tabela_funcionarios(
    console: Console,
    funcionarios: list[Funcionario],
    titulo: str = "Funcionários Cadastrados",
) -> None:
    """Renderiza uma tabela estilizada com os dados dos funcionários."""
    if not funcionarios:
        console.print(
            Panel(
                "[yellow]Nenhum funcionário encontrado.[/yellow]",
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
    tabela.add_column("CPF", style="green", no_wrap=True)
    tabela.add_column("E-mail", style="blue")
    tabela.add_column("Telefone", style="yellow", no_wrap=True)

    for func in funcionarios:
        tabela.add_row(
            str(func.id_funcionario or "-"),
            func.nome,
            func.cpf,
            func.email,
            func.telefone,
        )

    console.print(tabela)


def _cadastrar(console: Console, service: FuncionarioService) -> None:
    console.rule("[bold cyan]Cadastrar Funcionário[/bold cyan]")
    nome = Prompt.ask("Nome", console=console)
    cpf = Prompt.ask("CPF (11 dígitos)", console=console)
    email = Prompt.ask("E-mail", console=console)
    telefone = Prompt.ask("Telefone", console=console)

    novo = Funcionario(cpf=cpf, email=email, nome=nome, telefone=telefone)
    salvo = service.cadastrar(novo)
    console.print("[bold green]Funcionário cadastrado com sucesso![/bold green]")
    exibir_tabela_funcionarios(console, [salvo], titulo="Funcionário Cadastrado")


def _listar(console: Console, service: FuncionarioService) -> None:
    console.rule("[bold cyan]Lista de Funcionários[/bold cyan]")
    exibir_tabela_funcionarios(console, service.listar_todos())


def _buscar_por_id(console: Console, service: FuncionarioService) -> None:
    console.rule("[bold cyan]Buscar por ID[/bold cyan]")
    id_func = IntPrompt.ask("ID do funcionário", console=console)
    func = service.buscar_por_id(id_func)
    exibir_tabela_funcionarios(console, [func], titulo="Resultado da Busca")


def _buscar_por_cpf(console: Console, service: FuncionarioService) -> None:
    console.rule("[bold cyan]Buscar por CPF[/bold cyan]")
    cpf = Prompt.ask("CPF do funcionário", console=console)
    func = service.buscar_por_cpf(cpf)
    exibir_tabela_funcionarios(console, [func], titulo="Resultado da Busca")


def _atualizar(console: Console, service: FuncionarioService) -> None:
    console.rule("[bold cyan]Atualizar Funcionário[/bold cyan]")
    id_func = IntPrompt.ask("ID do funcionário que deseja atualizar", console=console)
    atual = service.buscar_por_id(id_func)

    exibir_tabela_funcionarios(console, [atual], titulo="Dados Atuais")
    console.print("[dim]Pressione Enter para manter o valor atual.[/dim]")

    nome = Prompt.ask("Nome", default=atual.nome, console=console)
    cpf = Prompt.ask("CPF", default=atual.cpf, console=console)
    email = Prompt.ask("E-mail", default=atual.email, console=console)
    telefone = Prompt.ask("Telefone", default=atual.telefone, console=console)

    editado = Funcionario(
        id_funcionario=atual.id_funcionario,
        cpf=cpf,
        email=email,
        nome=nome,
        telefone=telefone,
    )
    salvo = service.atualizar(editado)
    console.print("[bold green]Funcionário atualizado com sucesso![/bold green]")
    exibir_tabela_funcionarios(console, [salvo], titulo="Dados Atualizados")


def _remover(console: Console, service: FuncionarioService) -> None:
    console.rule("[bold red]Remover Funcionário[/bold red]")
    id_func = IntPrompt.ask("ID do funcionário que deseja remover", console=console)
    func = service.buscar_por_id(id_func)

    exibir_tabela_funcionarios(console, [func], titulo="Funcionário Selecionado")
    if Confirm.ask(
        "Tem certeza que deseja remover este funcionário?",
        default=False,
        console=console,
    ):
        service.remover(id_func)
        console.print("[bold green]Funcionário removido com sucesso![/bold green]")
    else:
        console.print("[yellow]Operação cancelada.[/yellow]")


def menu_funcionarios(console: Console, service: FuncionarioService) -> None:
    """Executa o menu interativo de gerenciamento de funcionários."""
    acoes = {
        "1": _cadastrar,
        "2": _listar,
        "3": _buscar_por_id,
        "4": _buscar_por_cpf,
        "5": _atualizar,
        "6": _remover,
    }
    menu_texto = (
        "[bold cyan]1[/bold cyan] - Cadastrar funcionário\n"
        "[bold cyan]2[/bold cyan] - Listar funcionários\n"
        "[bold cyan]3[/bold cyan] - Buscar funcionário por ID\n"
        "[bold cyan]4[/bold cyan] - Buscar funcionário por CPF\n"
        "[bold cyan]5[/bold cyan] - Atualizar funcionário\n"
        "[bold cyan]6[/bold cyan] - Remover funcionário\n"
        "[bold red]0[/bold red] - Voltar"
    )

    while True:
        console.print()
        console.print(
            Panel(
                menu_texto,
                title="[bold white]Funcionários[/bold white]",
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
            acoes[opcao](console, service)
        except ValueError as err:
            console.print(
                Panel(
                    f"[bold red]{err}[/bold red]",
                    title="Erro de Validação",
                    border_style="red",
                    expand=False,
                )
            )
