from rich import box
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Confirm, IntPrompt, Prompt
from rich.table import Table

from src.entities.chamado import PRIORIDADES_VALIDAS, STATUS_VALIDOS, Chamado
from src.presentation.funcionario_menu import exibir_tabela_funcionarios
from src.services.chamado_service import ChamadoService
from src.services.funcionario_service import FuncionarioService

_COR_PRIORIDADE = {
    "baixa": "green",
    "media": "yellow",
    "alta": "dark_orange",
    "urgente": "bold red",
}

_COR_STATUS = {
    "aberto": "cyan",
    "em_andamento": "yellow",
    "resolvido": "green",
    "fechado": "dim",
}


def _formatar_prioridade(prioridade: str) -> str:
    cor = _COR_PRIORIDADE.get(prioridade, "white")
    return f"[{cor}]{prioridade}[/{cor}]"


def _formatar_status(status: str) -> str:
    cor = _COR_STATUS.get(status, "white")
    return f"[{cor}]{status}[/{cor}]"


def exibir_tabela_chamados(
    console: Console,
    chamados: list[Chamado],
    titulo: str = "Chamados Cadastrados",
) -> None:
    """Renderiza uma tabela estilizada com os dados dos chamados."""
    if not chamados:
        console.print(
            Panel(
                "[yellow]Nenhum chamado encontrado.[/yellow]",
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
    tabela.add_column("Título", style="bold white")
    tabela.add_column("Solicitante", style="white")
    tabela.add_column("Prioridade", no_wrap=True)
    tabela.add_column("Status", no_wrap=True)
    tabela.add_column("Abertura", style="blue")
    tabela.add_column("Resolução", style="green")

    for chamado in chamados:
        solicitante = (
            f"{chamado.nome_funcionario} (ID {chamado.id_funcionario})"
            if chamado.nome_funcionario
            else f"ID {chamado.id_funcionario}"
        )
        tabela.add_row(
            str(chamado.id_chamado or "-"),
            chamado.titulo,
            solicitante,
            _formatar_prioridade(chamado.prioridade),
            _formatar_status(chamado.status),
            chamado.data_abertura,
            chamado.data_resolucao or "-",
        )

    console.print(tabela)


def exibir_detalhes_chamado(console: Console, chamado: Chamado) -> None:
    """Exibe um painel detalhado de um único chamado."""
    solicitante = (
        f"{chamado.nome_funcionario} (ID {chamado.id_funcionario})"
        if chamado.nome_funcionario
        else f"ID {chamado.id_funcionario}"
    )
    conteudo = (
        f"[bold]ID:[/bold] {chamado.id_chamado}\n"
        f"[bold]Título:[/bold] {chamado.titulo}\n"
        f"[bold]Descrição:[/bold] {chamado.descricao}\n"
        f"[bold]Solicitante:[/bold] {solicitante}\n"
        f"[bold]Prioridade:[/bold] {_formatar_prioridade(chamado.prioridade)}\n"
        f"[bold]Status:[/bold] {_formatar_status(chamado.status)}\n"
        f"[bold]Data de abertura:[/bold] {chamado.data_abertura}\n"
        f"[bold]Data de resolução:[/bold] {chamado.data_resolucao or '-'}"
    )
    console.print(
        Panel(
            conteudo,
            title="[bold cyan]Detalhes do Chamado[/bold cyan]",
            border_style="cyan",
            expand=False,
        )
    )


def _abrir(
    console: Console,
    service: ChamadoService,
    funcionario_service: FuncionarioService,
) -> None:
    console.rule("[bold cyan]Abrir Chamado[/bold cyan]")
    funcionarios = funcionario_service.listar_todos()
    if not funcionarios:
        console.print(
            Panel(
                "[yellow]Cadastre ao menos um funcionário antes de abrir um chamado.[/yellow]",
                border_style="yellow",
                expand=False,
            )
        )
        return

    exibir_tabela_funcionarios(console, funcionarios, titulo="Funcionários Disponíveis")
    id_func = IntPrompt.ask("ID do funcionário solicitante", console=console)
    titulo = Prompt.ask("Título", console=console)
    descricao = Prompt.ask("Descrição", console=console)
    prioridade = Prompt.ask(
        "Prioridade",
        choices=list(PRIORIDADES_VALIDAS),
        default="media",
        console=console,
    )

    novo = Chamado(
        id_funcionario=id_func,
        titulo=titulo,
        descricao=descricao,
        prioridade=prioridade,
    )
    salvo = service.abrir(novo)
    console.print("[bold green]Chamado aberto com sucesso![/bold green]")
    exibir_detalhes_chamado(console, salvo)


def _listar(console: Console, service: ChamadoService) -> None:
    console.rule("[bold cyan]Lista de Chamados[/bold cyan]")
    exibir_tabela_chamados(console, service.listar_todos())


def _buscar_por_id(console: Console, service: ChamadoService) -> None:
    console.rule("[bold cyan]Buscar Chamado por ID[/bold cyan]")
    id_chamado = IntPrompt.ask("ID do chamado", console=console)
    chamado = service.buscar_por_id(id_chamado)
    exibir_detalhes_chamado(console, chamado)


def _filtrar(console: Console, service: ChamadoService) -> None:
    console.rule("[bold cyan]Filtrar Chamados[/bold cyan]")
    console.print(
        "[bold cyan]1[/bold cyan] - Por status\n"
        "[bold cyan]2[/bold cyan] - Por prioridade\n"
        "[bold cyan]3[/bold cyan] - Por funcionário solicitante\n"
        "[bold red]0[/bold red] - Voltar"
    )
    escolha = Prompt.ask(
        "[bold]Escolha o filtro[/bold]",
        choices=["0", "1", "2", "3"],
        default="1",
        console=console,
    )
    if escolha == "0":
        return
    if escolha == "1":
        status = Prompt.ask(
            "Status",
            choices=list(STATUS_VALIDOS),
            default="aberto",
            console=console,
        )
        exibir_tabela_chamados(
            console,
            service.listar_por_status(status),
            titulo=f"Chamados com status '{status}'",
        )
    elif escolha == "2":
        prioridade = Prompt.ask(
            "Prioridade",
            choices=list(PRIORIDADES_VALIDAS),
            default="alta",
            console=console,
        )
        exibir_tabela_chamados(
            console,
            service.listar_por_prioridade(prioridade),
            titulo=f"Chamados com prioridade '{prioridade}'",
        )
    elif escolha == "3":
        id_func = IntPrompt.ask("ID do funcionário", console=console)
        exibir_tabela_chamados(
            console,
            service.listar_por_funcionario(id_func),
            titulo=f"Chamados do Funcionário ID {id_func}",
        )


def _atualizar(console: Console, service: ChamadoService) -> None:
    console.rule("[bold cyan]Atualizar Chamado[/bold cyan]")
    id_chamado = IntPrompt.ask("ID do chamado que deseja atualizar", console=console)
    atual = service.buscar_por_id(id_chamado)

    exibir_detalhes_chamado(console, atual)
    console.print("[dim]Pressione Enter para manter o valor atual.[/dim]")

    titulo = Prompt.ask("Título", default=atual.titulo, console=console)
    descricao = Prompt.ask("Descrição", default=atual.descricao, console=console)
    prioridade = Prompt.ask(
        "Prioridade",
        choices=list(PRIORIDADES_VALIDAS),
        default=atual.prioridade,
        console=console,
    )
    status = Prompt.ask(
        "Status",
        choices=list(STATUS_VALIDOS),
        default=atual.status,
        console=console,
    )

    editado = Chamado(
        id_chamado=atual.id_chamado,
        id_funcionario=atual.id_funcionario,
        titulo=titulo,
        descricao=descricao,
        prioridade=prioridade,
        status=status,
        data_abertura=atual.data_abertura,
        data_resolucao=atual.data_resolucao,
    )
    salvo = service.atualizar(editado)
    console.print("[bold green]Chamado atualizado com sucesso![/bold green]")
    exibir_detalhes_chamado(console, salvo)


def _alterar_status(console: Console, service: ChamadoService) -> None:
    console.rule("[bold cyan]Alterar Status do Chamado[/bold cyan]")
    id_chamado = IntPrompt.ask("ID do chamado", console=console)
    atual = service.buscar_por_id(id_chamado)

    exibir_tabela_chamados(console, [atual], titulo="Chamado Selecionado")
    novo_status = Prompt.ask(
        "Novo status",
        choices=list(STATUS_VALIDOS),
        default=atual.status,
        console=console,
    )
    salvo = service.alterar_status(id_chamado, novo_status)
    console.print("[bold green]Status alterado com sucesso![/bold green]")
    exibir_detalhes_chamado(console, salvo)


def _remover(console: Console, service: ChamadoService) -> None:
    console.rule("[bold red]Remover Chamado[/bold red]")
    id_chamado = IntPrompt.ask("ID do chamado que deseja remover", console=console)
    chamado = service.buscar_por_id(id_chamado)

    exibir_tabela_chamados(console, [chamado], titulo="Chamado Selecionado")
    if Confirm.ask(
        "Tem certeza que deseja remover este chamado?",
        default=False,
        console=console,
    ):
        service.remover(id_chamado)
        console.print("[bold green]Chamado removido com sucesso![/bold green]")
    else:
        console.print("[yellow]Operação cancelada.[/yellow]")


def menu_chamados(
    console: Console,
    service: ChamadoService,
    funcionario_service: FuncionarioService,
) -> None:
    """Executa o menu interativo de gerenciamento de chamados."""
    menu_texto = (
        "[bold cyan]1[/bold cyan] - Abrir chamado\n"
        "[bold cyan]2[/bold cyan] - Listar chamados\n"
        "[bold cyan]3[/bold cyan] - Buscar chamado por ID\n"
        "[bold cyan]4[/bold cyan] - Filtrar chamados\n"
        "[bold cyan]5[/bold cyan] - Atualizar chamado\n"
        "[bold cyan]6[/bold cyan] - Alterar status do chamado\n"
        "[bold cyan]7[/bold cyan] - Remover chamado\n"
        "[bold red]0[/bold red] - Voltar"
    )

    while True:
        console.print()
        console.print(
            Panel(
                menu_texto,
                title="[bold white]Chamados[/bold white]",
                border_style="cyan",
                expand=False,
            )
        )
        try:
            opcao = Prompt.ask(
                "[bold]Escolha uma opção[/bold]",
                choices=["0", "1", "2", "3", "4", "5", "6", "7"],
                default="2",
                console=console,
            )
            if opcao == "0":
                break
            if opcao == "1":
                _abrir(console, service, funcionario_service)
            elif opcao == "2":
                _listar(console, service)
            elif opcao == "3":
                _buscar_por_id(console, service)
            elif opcao == "4":
                _filtrar(console, service)
            elif opcao == "5":
                _atualizar(console, service)
            elif opcao == "6":
                _alterar_status(console, service)
            elif opcao == "7":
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
