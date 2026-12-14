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


def mostrar_erro(resposta):
    print('Ocorreu um erro!')
    print('Mensagem do servidor:', resposta['mensagem'])


def ler_mercadoria():
    """Pergunta os campos da mercadoria e devolve um dicionário."""
    return {
        'referencia': input('Referência: ').strip(),
        'nome': input('Nome: ').strip(),
        'quantidade': input('Quantidade: ').strip(),
        'preco': input('Preço (ex.: 25,90): ').strip(),
        'login_lojista': input('Login do lojista (pedro, joao ou lucas): ').strip()
    }


cliente = None
leitor = None

ip = input('IP do servidor (Enter para 127.0.0.1): ').strip() or '127.0.0.1'

try:
    cliente = socket.create_connection((ip, 5000), timeout=5)
    print('Conectado ao servidor')
    leitor = cliente.makefile('r', encoding='utf-8')

    while True:
        print('\n1 - Listar')
        print('2 - Cadastrar')
        print('3 - Atualizar')
        print('4 - Excluir')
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
                mostrar_erro(resposta)

        elif opcao in ('2', '3', '4'):
            if opcao == '2':
                pedido = {'acao': 'criar', 'dados': ler_mercadoria()}
                sucesso = 'Mercadoria cadastrada!'
            elif opcao == '3':
                print('Informe a referência existente e os novos dados.')
                pedido = {'acao': 'atualizar', 'dados': ler_mercadoria()}
                sucesso = 'Mercadoria atualizada!'
            else:
                referencia = input('Referência: ').strip()
                if input(f'Excluir {referencia}? (s/n): ').strip().lower() != 's':
                    continue
                pedido = {'acao': 'excluir', 'referencia': referencia}
                sucesso = 'Mercadoria excluída!'

            resposta = enviar_pedido(cliente, leitor, pedido)

            if resposta is None:
                break

            if resposta['status'] == 'ok':
                print(sucesso)
            else:
                mostrar_erro(resposta)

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