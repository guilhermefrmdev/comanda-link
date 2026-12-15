# Padrão Observador: `Observador` e `Cozinha`

Este documento explica como conectar uma classe que produz eventos (por exemplo,
uma `Comanda`) à `Cozinha`, que recebe pedidos para preparação.

## Ideia geral

`Observador` é o contrato. Qualquer classe interessada em eventos deve herdar
dela e implementar `atualizar(evento: str, dados: dict) -> None`.

```text
Comanda -- evento + dados --> Observador.atualizar()
                                  |
                                  +--> Cozinha (fila de Pedido)
```

O parâmetro `evento` é o nome estável da ocorrência, como `"pedido_criado"`.
O parâmetro `dados` contém o contexto. Para eventos de pedido, use a chave
`"pedido"`, cujo valor deve ser uma instância de `Pedido`.

## Implementando um observador

```python
from comanda_link.domain.observer.observador import Observador


class MeuObservador(Observador):
    def atualizar(self, evento: str, dados: dict) -> None:
        # tratar o evento
        pass
```

Não altere a assinatura de `atualizar`; o método deve retornar `None`.

## Implementação da `Cozinha`

A cozinha deve manter uma fila FIFO: o primeiro pedido recebido é o primeiro a
ser preparado.

```python
from collections import deque

from comanda_link.domain.observer.observador import Observador
from comanda_link.domain.pedido.pedido import Pedido


class Cozinha(Observador):
    def __init__(self):
        self.fila_pedidos = deque()

    def atualizar(self, evento: str, dados: dict) -> None:
        if evento != "pedido_criado":
            return

        pedido = dados.get("pedido")
        if not isinstance(pedido, Pedido):
            raise ValueError("O evento deve conter um Pedido na chave 'pedido'.")

        self.fila_pedidos.append(pedido)

    def proximo_pedido(self) -> Pedido | None:
        if not self.fila_pedidos:
            return None
        return self.fila_pedidos.popleft()
```

Use `append()` para inserir e `popleft()` para remover o pedido mais antigo.
Não use `pop()` se a regra for FIFO.

## Publicando um evento

O sujeito mantém seus observadores e chama `atualizar` para cada um:

```python
class Comanda:
    def __init__(self):
        self.observadores = []

    def adicionar_observador(self, observador: Observador) -> None:
        self.observadores.append(observador)

    def notificar(self, evento: str, dados: dict) -> None:
        for observador in self.observadores:
            observador.atualizar(evento, dados)

    def registrar_pedido(self, pedido) -> None:
        # Persistir ou associar o pedido antes de notificar.
        self.notificar("pedido_criado", {"pedido": pedido})
```

Uso:

```python
cozinha = Cozinha()
comanda = Comanda()
comanda.adicionar_observador(cozinha)
comanda.registrar_pedido(pedido)

pedido_para_preparar = cozinha.proximo_pedido()
```

## Eventos recomendados

| Evento | Conteúdo de `dados` | Reação da `Cozinha` |
| --- | --- | --- |
| `pedido_criado` | `{"pedido": pedido}` | Adiciona à fila |
| `pedido_cancelado` | `{"pedido": pedido}` | Não adiciona |
| `pedido_pronto` | `{"pedido": pedido}` | Não adiciona |

Neste fluxo, a `Cozinha` reage somente a `pedido_criado`. Novos eventos devem
ser documentados e testados antes de serem usados.

## Regras importantes

1. Envie o objeto na chave `"pedido"`, não apenas o ID, pois a cozinha precisa
   dos itens do pedido.
2. Valide o tipo recebido antes de inserir na fila.
3. Não crie uma segunda cópia do pedido no observador.
4. Quem publica o evento não deve acessar a fila diretamente.
5. Teste tanto a reação esperada quanto a não alteração da fila para eventos
   irrelevantes.
