# Git Hooks (`pre-commit`)

Este documento explica o que são **Git Hooks**, por que o projeto utiliza a pasta versionada `.githooks/`, como o hook `pre-commit` funciona internamente e o passo a passo para ativá-lo na sua máquina.

---

## O que são Git Hooks?

**Git Hooks** são scripts executados automaticamente pelo Git quando determinados eventos acontecem no fluxo de trabalho (como criar um commit, validar uma mensagem de commit ou fazer `push`).

Neste repositório, utilizamos o hook **`pre-commit`**, localizado em [`.githooks/pre-commit`](../.githooks/pre-commit), que é disparado sempre que você executa `git commit`.

---

## Por que usar?

1. **Feedback rápido antes do `push`:** você descobre falhas em menos de 1 segundo na própria máquina, sem precisar enviar commits para o GitHub e esperar o CI rodar.
2. **Histórico mais limpo:** evita registrar commits quebrados na branch e reduz commits corretivos do tipo `"fix: ajusta teste que quebrou no commit anterior"`.
3. **Padronização no grupo:** como a pasta padrão `.git/hooks/` não é versionada pelo Git, centralizamos o script em `.githooks/` para que todos os integrantes usem exatamente a mesma verificação.

### Por que o Git não ativa o hook sozinho no `clone` ou `pull`?

Por uma questão de **segurança do próprio Git**, nenhum repositório pode ativar hooks nem executar scripts automaticamente quando alguém faz `git clone` ou `git pull`. Se isso existisse, qualquer repositório poderia rodar comandos arbitrários na máquina de quem clonou o código.

Por isso:
- Cada pessoa do grupo precisa ativar o `core.hooksPath` **uma única vez** no seu clone local.
- O hook local funciona como **primeira linha de defesa** na sua máquina, mas a garantia obrigatória do repositório continua no CI ([`.github/workflows/ci.yml`](../.github/workflows/ci.yml)) combinado com a proteção da branch `main` no GitHub.

---

## Como o `.githooks/pre-commit` funciona

Quando você executa `git commit`:

1. O Git verifica a configuração `core.hooksPath` e encontra o arquivo `.githooks/pre-commit`.
2. Antes de gravar o commit, o Git executa o script usando o shell (`sh` no Linux/macOS ou o Git Bash no Windows).
3. Dentro do script:
   - `#!/bin/sh` indica o interpretador POSIX padrão para rodar em qualquer sistema operacional.
   - `set -e` faz o script parar imediatamente caso o comando de teste retorne erro.
   - O script identifica automaticamente qual executor de Python válido está disponível na sua máquina (ignorando atalhos falsos da Microsoft Store no Windows), nesta ordem:
     1. `uv run pytest -q` (se o `uv` estiver instalado no `PATH`);
     2. `.venv/Scripts/python.exe -m pytest -q` (ambiente virtual local no Windows);
     3. `.venv/bin/python -m pytest -q` (ambiente virtual local no Linux/macOS);
     4. `python -m pytest -q` (Python no `PATH`);
     5. `py -m pytest -q` (Python Launcher no Windows);
     6. `python3 -m pytest -q` (padrão no Linux/macOS).
4. O Git analisa o **código de saída** (*exit code*) do script:
   - **Código `0`** (todos os testes passaram): o commit é concluído normalmente.
   - **Código diferente de `0`** (algum teste falhou, erro de importação ou sintaxe): o Git **aborta o commit** na hora, mantendo suas alterações na *staging area* para você corrigir antes de tentar commitar novamente.

---

## Passo a passo para ativar

Execute os passos abaixo **uma única vez** em cada clone local do repositório (funciona em Windows, Linux e macOS).

### 1. Abra o terminal na raiz do projeto

Certifique-se de estar na pasta principal do repositório (onde ficam `pyproject.toml` e `.githooks/`).

### 2. Aponte os hooks do Git para a pasta `.githooks`

```bash
git config core.hooksPath .githooks
```

### 3. Confirme que a configuração foi aplicada

```bash
git config --get core.hooksPath
```

A saída esperada é:

```text
.githooks
```

### 4. (Apenas Linux/macOS, se necessário) Verifique a permissão de execução

O arquivo já deve vir com permissão de execução no repositório. Caso o sistema informe *Permission denied* ao commitar, execute:

```bash
chmod +x .githooks/pre-commit
```

---

## Como testar se está funcionando

Você pode validar o hook diretamente antes mesmo de fazer um commit:

- **No Linux/macOS ou Git Bash (Windows):**
  ```sh
  sh .githooks/pre-commit
  ```
- **No fluxo normal do Git:** ao rodar `git commit -m "..."`, a mensagem `Executando testes antes do commit...` aparecerá no terminal seguida do resultado do `pytest`.

---

## Perguntas frequentes

- **E se o `pytest` não estiver instalado no Python global?**  
  Sincronize as dependências do projeto com `uv sync` (ou ative/crie o `.venv` na raiz do repositório) para que o script encontre o `pytest`.
- **Preciso fazer um commit temporário mesmo com testes falhando, como proceder?**  
  Em casos excepcionais (como salvar trabalho em andamento localmente antes de corrigir), é possível pular o hook pontualmente com:
  ```bash
  git commit --no-verify -m "wip: ..."
  ```
  > Lembre-se de corrigir os testes antes de abrir ou finalizar o Pull Request, pois o CI no GitHub continuará bloqueando o merge na `main`.
- **Como desativar o hook local?**  
  ```bash
  git config --unset core.hooksPath
  ```
