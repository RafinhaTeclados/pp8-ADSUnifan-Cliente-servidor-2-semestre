# 📡 Protocolo cliente ↔ servidor (Mercadoria)

Contrato entre o **servidor** (aluno B) e o **cliente** (aluno A).

- TCP, porta **5000**.
- Cada mensagem é **um JSON em uma linha**, terminando com `\n`.
- O cliente manda um **pedido**; o servidor responde **uma vez**.
- Resposta de sucesso: `{"status": "ok", "dados": ...}`
- Resposta de erro: `{"status": "erro", "mensagem": "texto para mostrar ao usuário"}`

## Campos da mercadoria

| Campo | Tipo | Regra |
|---|---|---|
| `referencia` | texto | obrigatório, até 20 caracteres. É a **chave** (no lugar do `id` do enunciado). Pode ter zero à esquerda ("007"), por isso é texto |
| `nome` | texto | 3 a 100 caracteres |
| `quantidade` | inteiro | ≥ 0 |
| `preco` | número ou texto | ≥ 0, até 2 casas. Aceita `80.5`, `"80.50"` ou `"80,50"` |
| `login_lojista` | texto | lojista que existe no banco (`josue`, `felipe`, `kaua`, `rafael`) |

> ⚠️ Nas **respostas**, `preco` vem sempre como **texto** com 2 casas (`"80.50"`), porque JSON não tem decimal exato.

## Ações

### listar
```json
{"acao": "listar"}
```
```json
{"status": "ok", "dados": [
  {"referencia": "001", "nome": "Mouse", "quantidade": 10, "preco": "80.50", "login_lojista": "josue"}
]}
```

### criar
```json
{"acao": "criar", "dados": {"referencia": "001", "nome": "Mouse", "quantidade": 10, "preco": "80,50", "login_lojista": "josue"}}
```
Ok → `dados` é a mercadoria criada (mesmo formato do listar). Erros possíveis: campos faltando, dado inválido, referência já existe.

### atualizar
```json
{"acao": "atualizar", "dados": {"referencia": "001", "nome": "Mouse Gamer", "quantidade": 8, "preco": "99.90", "login_lojista": "josue"}}
```
Ok → `dados` é a mercadoria atualizada. A `referencia` identifica qual atualizar e **não muda**. Erro se não existir.

### excluir
```json
{"acao": "excluir", "referencia": "001"}
```
Ok → `{"status":"ok","dados":{"referencia":"001"}}`. Erro se não existir ou se estiver ligada a um atendimento.

### lojistas (extra, para preencher a lista de lojistas)
```json
{"acao": "lojistas"}
```
```json
{"status": "ok", "dados": [{"login": "josue", "nome": "Josué Calebe"}]}
```

### sair
```json
{"acao": "sair"}
```
Resposta `{"status":"ok","dados":"Até logo!"}`; depois o servidor fecha a conexão e espera outro cliente.

## Exemplos de erro

```json
{"status": "erro", "mensagem": "Nome deve ter pelo menos 3 caracteres."}
{"status": "erro", "mensagem": "Mercadoria '999' não encontrada."}
{"status": "erro", "mensagem": "JSON inválido."}
{"status": "erro", "mensagem": "Erro no banco de dados: ..."}
```

## Dicas para o cliente

- Abra a conexão no botão **Conectar** com `socket.create_connection((ip, porta), timeout=5)` dentro de `try/except` (servidor desligado → `ConnectionRefusedError`/`TimeoutError` → mostrar aviso).
- Use `conn.makefile("r", encoding="utf-8")` e `readline()`; string vazia = servidor fechou.
- Sempre confira `resposta["status"]` antes de usar `dados`.
- Se der erro de rede no meio, avise o usuário e volte o botão para "Conectar".