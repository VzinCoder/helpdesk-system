from rich import box
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Confirm, IntPrompt, Prompt
from rich.table import Table

from src.entities.atendimento import Atendimento
from src.presentation.chamado_menu import exibir_tabela_chamados
from src.presentation.tecnico_menu import exibir_tabela_tecnicos
from src.services.atendimento_service import AtendimentoService
from src.services.chamado_service import ChamadoService
from src.services.tecnico_service import TecnicoService


def exibir_tabela_atendimentos(
    console: Console,
    atendimentos: list[Atendimento],
    titulo: str = "Atendimentos Registrados",
) -> None:
    """Renderiza uma tabela estilizada com os dados dos atendimentos."""
    if not atendimentos:
        console.print(
            Panel(
                "[yellow]Nenhum atendimento encontrado.[/yellow]",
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
    tabela.add_column("Chamado", style="bold white")
    tabela.add_column("Técnico", style="green")
    tabela.add_column("Início", style="blue")
    tabela.add_column("Fim", style="yellow")
    tabela.add_column("Resultado", style="white")

    for atendimento in atendimentos:
        chamado_txt = (
            f"#{atendimento.id_chamado} - {atendimento.titulo_chamado}"
            if atendimento.titulo_chamado
            else f"#{atendimento.id_chamado}"
        )
        tecnico_txt = (
            f"{atendimento.nome_tecnico} (ID {atendimento.id_tecnico})"
            if atendimento.nome_tecnico
            else f"ID {atendimento.id_tecnico}"
        )
        fim_txt = atendimento.data_fim or "[yellow]Em andamento[/yellow]"
        tabela.add_row(
            str(atendimento.id_atendimento or "-"),
            chamado_txt,
            tecnico_txt,
            atendimento.data_inicio,
            fim_txt,
            atendimento.resultado or "-",
        )

    console.print(tabela)


def exibir_detalhes_atendimento(
    console: Console, atendimento: Atendimento
) -> None:
    """Exibe um painel detalhado de um único atendimento."""
    chamado_txt = (
        f"#{atendimento.id_chamado} - {atendimento.titulo_chamado}"
        if atendimento.titulo_chamado
        else f"#{atendimento.id_chamado}"
    )
    tecnico_txt = (
        f"{atendimento.nome_tecnico} (ID {atendimento.id_tecnico})"
        if atendimento.nome_tecnico
        else f"ID {atendimento.id_tecnico}"
    )
    conteudo = (
        f"[bold]ID:[/bold] {atendimento.id_atendimento}\n"
        f"[bold]Chamado:[/bold] {chamado_txt}\n"
        f"[bold]Técnico:[/bold] {tecnico_txt}\n"
        f"[bold]Data de início:[/bold] {atendimento.data_inicio}\n"
        f"[bold]Data de fim:[/bold] {atendimento.data_fim or 'Em andamento'}\n"
        f"[bold]Observação:[/bold] {atendimento.observacao or '-'}\n"
        f"[bold]Resultado:[/bold] {atendimento.resultado or '-'}"
    )
    console.print(
        Panel(
            conteudo,
            title="[bold cyan]Detalhes do Atendimento[/bold cyan]",
            border_style="cyan",
            expand=False,
        )
    )


def _registrar(
    console: Console,
    service: AtendimentoService,
    tecnico_service: TecnicoService,
    chamado_service: ChamadoService,
) -> None:
    console.rule("[bold cyan]Registrar Atendimento[/bold cyan]")
    tecnicos = tecnico_service.listar_todos()
    if not tecnicos:
        console.print(
            Panel(
                "[yellow]Cadastre ao menos um técnico antes de registrar um atendimento.[/yellow]",
                border_style="yellow",
                expand=False,
            )
        )
        return

    chamados = chamado_service.listar_todos()
    if not chamados:
        console.print(
            Panel(
                "[yellow]Abra ao menos um chamado antes de registrar um atendimento.[/yellow]",
                border_style="yellow",
                expand=False,
            )
        )
        return

    exibir_tabela_tecnicos(console, tecnicos, titulo="Técnicos Disponíveis")
    id_tecnico = IntPrompt.ask("ID do técnico responsável", console=console)

    exibir_tabela_chamados(console, chamados, titulo="Chamados Disponíveis")
    id_chamado = IntPrompt.ask("ID do chamado", console=console)

    observacao = Prompt.ask("Observação inicial (opcional)", default="", console=console)

    novo = Atendimento(
        id_tecnico=id_tecnico,
        id_chamado=id_chamado,
        observacao=observacao,
    )
    salvo = service.registrar(novo)
    console.print("[bold green]Atendimento registrado com sucesso![/bold green]")
    exibir_detalhes_atendimento(console, salvo)


def _listar(console: Console, service: AtendimentoService) -> None:
    console.rule("[bold cyan]Lista de Atendimentos[/bold cyan]")
    exibir_tabela_atendimentos(console, service.listar_todos())


def _buscar_por_id(console: Console, service: AtendimentoService) -> None:
    console.rule("[bold cyan]Buscar Atendimento por ID[/bold cyan]")
    id_atendimento = IntPrompt.ask("ID do atendimento", console=console)
    atendimento = service.buscar_por_id(id_atendimento)
    exibir_detalhes_atendimento(console, atendimento)


def _listar_por_chamado(console: Console, service: AtendimentoService) -> None:
    console.rule("[bold cyan]Atendimentos por Chamado[/bold cyan]")
    id_chamado = IntPrompt.ask("ID do chamado", console=console)
    atendimentos = service.listar_por_chamado(id_chamado)
    exibir_tabela_atendimentos(
        console,
        atendimentos,
        titulo=f"Atendimentos do Chamado #{id_chamado}",
    )


def _listar_por_tecnico(console: Console, service: AtendimentoService) -> None:
    console.rule("[bold cyan]Atendimentos por Técnico[/bold cyan]")
    id_tecnico = IntPrompt.ask("ID do técnico", console=console)
    atendimentos = service.listar_por_tecnico(id_tecnico)
    exibir_tabela_atendimentos(
        console,
        atendimentos,
        titulo=f"Atendimentos do Técnico ID {id_tecnico}",
    )


def _finalizar(console: Console, service: AtendimentoService) -> None:
    console.rule("[bold cyan]Finalizar Atendimento[/bold cyan]")
    id_atendimento = IntPrompt.ask("ID do atendimento", console=console)
    atual = service.buscar_por_id(id_atendimento)
    exibir_detalhes_atendimento(console, atual)

    if atual.data_fim is not None:
        raise ValueError("Este atendimento já foi finalizado.")

    resultado = Prompt.ask("Resultado do atendimento", console=console)
    observacao = Prompt.ask(
        "Observação",
        default=atual.observacao,
        console=console,
    )
    resolver_chamado = Confirm.ask(
        "Deseja marcar o chamado como resolvido?",
        default=True,
        console=console,
    )

    finalizado = service.finalizar(
        id_atendimento=id_atendimento,
        resultado=resultado,
        observacao=observacao,
        resolver_chamado=resolver_chamado,
    )
    console.print("[bold green]Atendimento finalizado com sucesso![/bold green]")
    exibir_detalhes_atendimento(console, finalizado)


def _atualizar(console: Console, service: AtendimentoService) -> None:
    console.rule("[bold cyan]Atualizar Atendimento[/bold cyan]")
    id_atendimento = IntPrompt.ask(
        "ID do atendimento que deseja atualizar", console=console
    )
    atual = service.buscar_por_id(id_atendimento)
    exibir_detalhes_atendimento(console, atual)
    console.print("[dim]Pressione Enter para manter o valor atual.[/dim]")

    observacao = Prompt.ask("Observação", default=atual.observacao, console=console)
    resultado = Prompt.ask(
        "Resultado",
        default=atual.resultado or "",
        console=console,
    )

    editado = Atendimento(
        id_atendimento=atual.id_atendimento,
        id_tecnico=atual.id_tecnico,
        id_chamado=atual.id_chamado,
        data_inicio=atual.data_inicio,
        data_fim=atual.data_fim,
        observacao=observacao,
        resultado=resultado or None,
    )
    salvo = service.atualizar(editado)
    console.print("[bold green]Atendimento atualizado com sucesso![/bold green]")
    exibir_detalhes_atendimento(console, salvo)


def _remover(console: Console, service: AtendimentoService) -> None:
    console.rule("[bold red]Remover Atendimento[/bold red]")
    id_atendimento = IntPrompt.ask(
        "ID do atendimento que deseja remover", console=console
    )
    atendimento = service.buscar_por_id(id_atendimento)
    exibir_tabela_atendimentos(
        console, [atendimento], titulo="Atendimento Selecionado"
    )

    if Confirm.ask(
        "Tem certeza que deseja remover este atendimento?",
        default=False,
        console=console,
    ):
        service.remover(id_atendimento)
        console.print("[bold green]Atendimento removido com sucesso![/bold green]")
    else:
        console.print("[yellow]Operação cancelada.[/yellow]")


def menu_atendimentos(
    console: Console,
    service: AtendimentoService,
    tecnico_service: TecnicoService,
    chamado_service: ChamadoService,
) -> None:
    """Executa o menu interativo de gerenciamento de atendimentos."""
    menu_texto = (
        "[bold cyan]1[/bold cyan] - Registrar atendimento\n"
        "[bold cyan]2[/bold cyan] - Listar atendimentos\n"
        "[bold cyan]3[/bold cyan] - Buscar atendimento por ID\n"
        "[bold cyan]4[/bold cyan] - Listar atendimentos por chamado\n"
        "[bold cyan]5[/bold cyan] - Listar atendimentos por técnico\n"
        "[bold cyan]6[/bold cyan] - Finalizar atendimento\n"
        "[bold cyan]7[/bold cyan] - Atualizar atendimento\n"
        "[bold cyan]8[/bold cyan] - Remover atendimento\n"
        "[bold red]0[/bold red] - Voltar"
    )

    while True:
        console.print()
        console.print(
            Panel(
                menu_texto,
                title="[bold white]Atendimentos[/bold white]",
                border_style="cyan",
                expand=False,
            )
        )
        try:
            opcao = Prompt.ask(
                "[bold]Escolha uma opção[/bold]",
                choices=["0", "1", "2", "3", "4", "5", "6", "7", "8"],
                default="2",
                console=console,
            )
            if opcao == "0":
                break
            if opcao == "1":
                _registrar(console, service, tecnico_service, chamado_service)
            elif opcao == "2":
                _listar(console, service)
            elif opcao == "3":
                _buscar_por_id(console, service)
            elif opcao == "4":
                _listar_por_chamado(console, service)
            elif opcao == "5":
                _listar_por_tecnico(console, service)
            elif opcao == "6":
                _finalizar(console, service)
            elif opcao == "7":
                _atualizar(console, service)
            elif opcao == "8":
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
