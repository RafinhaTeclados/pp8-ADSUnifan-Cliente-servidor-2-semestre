"""Cliente de TESTE do servidor (sem tela). Serve para você testar sozinho,
antes de o seu par terminar o cliente.

  python teste_cliente.py              -> roda um roteiro automático (localhost)
  python teste_cliente.py 192.168.0.10 -> roteiro contra outro computador
  python teste_cliente.py manual       -> você digita os JSONs na mão
"""
import json
import socket
import sys

PORTA = 5000
REF = "TESTE-PP8"


def conversar(leitor, conn, pedido):
    conn.sendall((json.dumps(pedido) + "\n").encode("utf-8"))
    resposta = json.loads(leitor.readline())
    print(f"  -> {json.dumps(pedido, ensure_ascii=False)}")
    print(f"  <- {json.dumps(resposta, ensure_ascii=False)}\n")
    return resposta


def roteiro(host):
    conn = socket.create_connection((host, PORTA), timeout=5)
    leitor = conn.makefile("r", encoding="utf-8")
    item = {"referencia": REF, "nome": "Item de teste", "quantidade": 3,
            "preco": "12,50", "login_lojista": "pedro"}
    print("1) Listar");                    conversar(leitor, conn, {"acao": "listar"})
    print("2) Lojistas");                  conversar(leitor, conn, {"acao": "lojistas"})
    print("3) Criar (ok)");                conversar(leitor, conn, {"acao": "criar", "dados": item})
    print("4) Criar repetido (erro)");     conversar(leitor, conn, {"acao": "criar", "dados": item})
    print("5) Criar sem nome (erro)")
    conversar(leitor, conn, {"acao": "criar", "dados": {**item, "referencia": "X1", "nome": ""}})
    print("6) Atualizar (ok)")
    conversar(leitor, conn, {"acao": "atualizar", "dados": {**item, "quantidade": 10}})
    print("7) Atualizar inexistente (erro)")
    conversar(leitor, conn, {"acao": "atualizar", "dados": {**item, "referencia": "NAO-EXISTE"}})
    print("8) Excluir (ok)");              conversar(leitor, conn, {"acao": "excluir", "referencia": REF})
    print("9) Excluir de novo (erro)");    conversar(leitor, conn, {"acao": "excluir", "referencia": REF})
    print("10) Ação desconhecida (erro)"); conversar(leitor, conn, {"acao": "voar"})
    print("11) Sair");                     conversar(leitor, conn, {"acao": "sair"})
    conn.close()


def manual(host):
    conn = socket.create_connection((host, PORTA), timeout=5)
    leitor = conn.makefile("r", encoding="utf-8")
    print("Digite um JSON por linha (ex.: {\"acao\": \"listar\"}). Linha vazia = sair.")
    while True:
        texto = input("> ").strip()
        if not texto:
            break
        conn.sendall((texto + "\n").encode("utf-8"))
        linha = leitor.readline()
        if not linha:
            print("Servidor fechou a conexão.")
            break
        print(linha.strip())
    conn.close()


if __name__ == "__main__":
    argumento = sys.argv[1] if len(sys.argv) > 1 else "127.0.0.1"
    try:
        if argumento == "manual":
            manual(sys.argv[2] if len(sys.argv) > 2 else "127.0.0.1")
        else:
            roteiro(argumento)
    except (ConnectionError, OSError) as e:
        print(f"Não consegui falar com o servidor: {e}")
