import socket
import json

cliente = None
leitor = None

try:
    cliente = socket.create_connection(('127.0.0.1', 5000), timeout=5)
    print('Conectado ao servidor')
    leitor = cliente.makefile('r', encoding='utf-8')

    mensagem = json.dumps({'acao': 'listar'}) + '\n'
    cliente.sendall(mensagem.encode('utf-8'))

    linha = leitor.readline()          # lê até o \n

    if linha == '':
        print('Servidor fechou a conexão')
    else:
        resposta = json.loads(linha)   # texto -> dicionário
        if resposta['status'] == 'ok':
            print('Operação realizada com sucesso')
            print('Dados recebidos:', resposta['dados'])
        else:
            print('Ocorreu um erro!')
            print('Mensagem do servidor:', resposta['mensagem'])

except OSError:
    print('Nao foi possivel falar com o servidor')
except json.JSONDecodeError:
    print('Resposta do servidor nao é um JSON válido')
finally:
    if leitor is not None:
        leitor.close()
    if cliente is not None:
        cliente.close()