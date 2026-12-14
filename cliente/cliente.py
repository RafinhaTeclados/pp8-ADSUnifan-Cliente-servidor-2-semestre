import socket
import json


def enviar_pedido(cliente, leitor, pedido):
    """Envia o pedido e devolve a resposta, ou None se não der para continuar."""
    try:
        mensagem = json.dumps(pedido) + '\n'
        cliente.sendall(mensagem.encode('utf-8'))

        linha = leitor.readline()          # lê até o \n

        if linha == '':
            print('Servidor fechou a conexão')
            return None

        return json.loads(linha)           # texto -> dicionário

    except OSError:
        print('Conexão com o servidor perdida')
    except json.JSONDecodeError:
        print('Resposta do servidor nao é um JSON válido')
    return None


cliente = None
leitor = None

ip = input('IP do servidor (Enter para 127.0.0.1): ').strip() or '127.0.0.1'

try:
    cliente = socket.create_connection((ip, 5000), timeout=5)
    print('Conectado ao servidor')
    leitor = cliente.makefile('r', encoding='utf-8')

    while True:
        print('\n1 - Listar')
        print('0 - Sair')
        opcao = input('Opção: ').strip()

        if opcao == '1':
            resposta = enviar_pedido(cliente, leitor, {'acao': 'listar'})

            if resposta is None:
                break

            if resposta['status'] == 'ok':
                print('Operação realizada com sucesso')

                for m in resposta['dados']:
                    print(f"{m['referencia']} | {m['nome']} | "
                          f"Qtd: {m['quantidade']} | R$ {m['preco']} | "
                          f"Lojista: {m['login_lojista']}")
            else:
                print('Ocorreu um erro!')
                print('Mensagem do servidor:', resposta['mensagem'])

        elif opcao == '0':
            enviar_pedido(cliente, leitor, {'acao': 'sair'})
            break

        else:
            print('Opção inválida')

except OSError:
    print('Nao foi possivel falar com o servidor')
finally:
    if leitor is not None:
        leitor.close()
    if cliente is not None:
        cliente.close()
        print('Conexão encerrada')