# helpdesk-system

Sistema de Gerenciamento de Chamados de Suporte Técnico (**Help Desk** em terminal), desenvolvido em Python como projeto da disciplina de **Linguagem de Programação** do 2º período do curso de Tecnologia em Sistemas para Internet do **IF Sertão PE – Campus Salgueiro**.

## Sobre o projeto

O sistema organiza o atendimento de suporte técnico: funcionários abrem chamados descrevendo o problema, e técnicos acompanham, atualizam e resolvem cada um deles. Assim, nenhuma solicitação se perde e todo o histórico de atendimento fica registrado.

O projeto foi estruturado em camadas com persistência em **SQLite**, controle de migrations com **yoyo-migrations**, gerenciamento de ambiente via **uv** e interface de terminal estilizada com **Rich**.

## Tecnologias Utilizadas

- **Python 3.13+**
- **SQLite** (biblioteca padrão `sqlite3`, com `PRAGMA foreign_keys = ON`)
- **[uv](https://docs.astral.sh/uv/)** — gerenciamento de dependências e execução
- **[yoyo-migrations](https://ollycope.com/software/yoyo/latest/)** — versionamento do esquema do banco de dados
- **[Rich](https://rich.readthedocs.io/)** — menus, painéis e tabelas no terminal

## Modelo Entidade-Relacionamento (MER)

![Modelo Entidade-Relacionamento do Sistema de Help Desk](docs/brmodelo/mer_v1.png)

### Entidades e Relacionamentos

- **FUNCIONARIO**: representa qualquer colaborador da empresa (`id_funcionario`, `cpf`, `email`, `nome`, `telefone`). CPF e e-mail são únicos.
- **TECNICO**: especialização parcial de `FUNCIONARIO`, compartilhando `id_funcionario` como chave primária e estrangeira, acrescida do atributo `especialidade`.
- **CHAMADO**: solicitação de suporte aberta por exatamente um funcionário (`1:N` entre `FUNCIONARIO` e `CHAMADO`), contendo `titulo`, `descricao`, `data_abertura`, `prioridade`, `status` e `data_resolucao`.
- **ATENDIMENTO**: entidade associativa que resolve o relacionamento `N:N` entre `TECNICO` e `CHAMADO`, registrando cada atuação técnica com `data_inicio`, `data_fim`, `observacao` e `resultado`.

## Funcionalidades

Em linhas gerais, o sistema oferece:

- Cadastro de funcionários e técnicos
- Abertura de chamados com título, descrição e prioridade
- Registro e vinculação de atendimentos realizados por técnicos
- Acompanhamento do status (`Aberto`, `Em andamento`, `Resolvido`, `Fechado`)
- Histórico de atendimentos por chamado e por técnico
- Listagem e filtro de chamados por status, prioridade ou solicitante

### 1. Funcionários
- Cadastrar, listar, buscar por ID, buscar por CPF, atualizar e remover.
- Valida CPF com 11 dígitos numéricos, formato de e-mail, campos obrigatórios e unicidade de CPF e e-mail.
- Impede a remoção de funcionário que seja técnico ou possua chamados vinculados.

### 2. Técnicos
- Cadastrar técnico a partir de um funcionário já existente.
- Listar técnicos (exibindo dados pessoais do funcionário via `JOIN`), buscar por ID e buscar por especialidade.
- Atualizar especialidade e remover o papel de técnico preservando o cadastro como funcionário.
- Impede a remoção de técnico que possua atendimentos vinculados.

### 3. Chamados
- Abrir chamado vinculado a um funcionário solicitante, com prioridade (`baixa`, `media`, `alta`, `urgente`) e status inicial `aberto`.
- Listar chamados, visualizar detalhes completos por ID e filtrar por status, prioridade ou funcionário solicitante.
- Atualizar dados do chamado e alterar status (`aberto`, `em_andamento`, `resolvido`, `fechado`).
- Gerencia automaticamente `data_resolucao`: preenche ao marcar como `resolvido`/`fechado` e limpa ao voltar para `aberto`/`em_andamento`.
- Impede a remoção de chamado que possua atendimentos vinculados.

### 4. Atendimentos
- Registrar atendimento vinculando técnico e chamado existentes.
- Bloqueia novos atendimentos em chamados já `resolvido` ou `fechado`, e muda automaticamente chamados `aberto` para `em_andamento`.
- Listar todos os atendimentos, consultar detalhes por ID e listar o histórico por chamado ou por técnico.
- Finalizar atendimento registrando `resultado`, `data_fim` e oferecendo a opção de marcar o chamado como `resolvido`.
- Atualizar observação/resultado e remover atendimento.

## Pré-requisitos

- Python 3.13 ou superior
- [uv](https://docs.astral.sh/uv/) instalado

## Instalação e Execução

1. Instale as dependências do projeto:

```bash
uv sync
```

2. Aplique as migrations para criar o banco de dados local (`banco.db`):

```bash
uv run yoyo apply --batch
```

Para conferir o status das migrations aplicadas:

```bash
uv run yoyo list
```

3. *(Opcional)* Popule o banco com dados iniciais de exemplo (funcionários, técnicos, chamados e atendimentos) para facilitar testes e demonstração:

```bash
uv run seed_db
```

> O script de seed verifica se já existem registros antes de inserir, evitando duplicidade caso seja executado mais de uma vez.

4. Inicie o sistema no terminal:

```bash
uv run init_app
```

### Fluxo sugerido para demonstração

1. Em **Funcionários**, cadastre ao menos dois funcionários (um solicitante e um que atuará como técnico).
2. Em **Técnicos**, vincule um dos funcionários cadastrados e informe sua especialidade.
3. Em **Chamados**, abra um chamado para o funcionário solicitante.
4. Em **Atendimentos**, registre um atendimento para o chamado (o status do chamado muda automaticamente para `em_andamento`) e depois finalize o atendimento marcando o chamado como `resolvido`.

## Arquitetura e Estrutura do Projeto

O sistema segue uma separação em camadas, mantendo SQL restrito aos repositórios, regras de negócio nos serviços e interação com o usuário isolada na apresentação:

```text
presentation (menus Rich) -> services (regras de negócio) -> repositories (SQL) -> SQLite
                                      |
                                  entities (validações de dados)
```

```text
├── docs/
│   └── brmodelo/               # MER original (.brM3) e imagem exportada (mer_v1.png)
├── migrations/                 # Migrations SQL versionadas (yoyo-migrations)
│   ├── 001_create_funcionario.sql
│   ├── 002_create_tecnico.sql
│   ├── 003_create_chamado.sql
│   └── 004_create_atendimento.sql
├── src/
│   ├── db.py                   # Conexão SQLite com Row factory e foreign_keys ativas
│   ├── main.py                 # Ponto de entrada: instancia conexão, repositórios, serviços e menu
│   ├── seed.py                 # Script opcional para popular o banco com dados iniciais de exemplo
│   ├── entities/               # Dataclasses de domínio e validações básicas dos campos
│   ├── repositories/           # Consultas e comandos SQL no SQLite
│   ├── services/               # Regras de negócio, validações entre entidades e tratamento de integridade
│   └── presentation/           # Menus numéricos, painéis e tabelas no terminal com Rich
├── pyproject.toml
├── uv.lock
└── yoyo.ini
```
