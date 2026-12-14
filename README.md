# PP8 – CRUD Cliente-Servidor com Sockets (Mercadoria)

**_Aviso, esse readme ainda será atualizado!_**

Sistema em que um **cliente** (CustomTkinter) conversa por **TCP/JSON** com um **servidor** que guarda as mercadorias no **MySQL**. Só o servidor acessa o banco.

## 👥 Integrantes
- Josué Calebe Alves Santos (cliente) – @Calebebatera
- Felipe Fialho Cardoso (cliente) – @fialhocardosof08
- Rafael Sodré Nunes Marques Dourado(servidor) – @RafinhaTeclados
- Kauã da Silva Lopes (servidor) – @Lopes180

## 🧱 Estrutura
```
servidor/
  servidor.py          # tudo do servidor: socket, validação e MySQL
  teste_cliente.py     # cliente de teste (sem tela)
  database/            # banco.sql e seed.sql
cliente/               # tela CustomTkinter (aluno A)
PROTOCOLO.md           # contrato das mensagens
```

## ▶️ Como rodar o servidor
1. MySQL 8.0.16+ instalado. No Workbench, execute `servidor/database/banco.sql` e depois `servidor/database/seed.sql`.
2. `pip install mysql-connector-python`
3. Abra `servidor/servidor.py` e troque `SUA_SENHA` pela senha do seu MySQL (**não faça commit com a senha real**).
4. Na pasta `servidor/`: `python servidor.py` — o terminal mostra o **IP** e a porta (5000).

Teste rápido sem tela: `python teste_cliente.py` (ou `python teste_cliente.py manual`).

## ▶️ Como rodar o cliente
Veja `cliente/README.md`. Informe o IP mostrado pelo servidor, porta 5000 e clique em **Conectar**.

## 🌐 Testando em dois computadores
- Os dois na **mesma rede** (Wi-Fi/cabo). Redes de faculdade podem bloquear; se precisar, use o celular como roteador.
- No computador do servidor, `ipconfig` mostra o IPv4. Use esse IP no cliente.
- Na primeira execução o **Firewall do Windows** pergunta se libera o Python: permita em rede privada.

## 🛡️ Tratamento de erros
- Dados inválidos → resposta `erro` com a mensagem (o servidor continua).
- JSON inválido, ação desconhecida ou campo faltando → resposta `erro`.
- MySQL fora do ar → resposta `erro` e traceback no terminal do servidor.
- Cliente que some → o servidor volta a esperar nova conexão.
- Servidor desligado → o cliente mostra aviso sem fechar.

## 🤖 Uso de IA
A estrutura inicial de pastas e diretórios, Readme e Protocolo (com instruções para o cliente) foi feito com ajuda do Claude (Anthropic).
