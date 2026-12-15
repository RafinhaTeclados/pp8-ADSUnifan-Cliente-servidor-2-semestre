import mysql.connector
from mysql.connector import Error, IntegrityError
import socket
import json
from decimal import Decimal, InvalidOperation
import os
from dotenv import load_dotenv

load_dotenv()

HOST = "0.0.0.0"
PORTA = 5000



DB_CONFIG = {
    "host": os.getenv("DB_HOST"),
    "user": os.getenv("DB_USER"),
    "password": os.getenv("DB_PASSWORD"),
    "database": os.getenv("DB_NAME")
}


def conectar_banco():
    try:
        conexao = mysql.connector.connect(**DB_CONFIG)

        if conexao.is_connected():
            return conexao

    except Error as erro:
        print(f"Erro ao conectar ao banco: {erro}")

    return None


def consultar(sql, parametros=None):
    conexao = conectar_banco()

    if conexao is None:
        raise Error("Não foi possível conectar ao banco (MySQL desligado ou senha errada).")

    try:
        cursor = conexao.cursor(dictionary=True)
        cursor.execute(sql, parametros or ())
        resultado = cursor.fetchall()

        return resultado

    finally:
        cursor.close()
        conexao.close()


def executar(sql, parametros=None):
    conexao = conectar_banco()

    if conexao is None:
        raise Error("Não foi possível conectar ao banco (MySQL desligado ou senha errada).")

    try:
        cursor = conexao.cursor()
        cursor.execute(sql, parametros or ())
        conexao.commit()

        return cursor.rowcount

    finally:
        cursor.close()
        conexao.close()



def buscar(referencia):
    resultado = consultar(
        "SELECT referencia, nome, quantidade, preco, login_lojista "
        "FROM mercadoria WHERE referencia = %s",
        (referencia,)
    )

    return resultado[0] if resultado else None



def para_dict(mercadoria):
    return {
        "referencia": mercadoria["referencia"],
        "nome": mercadoria["nome"],
        "quantidade": mercadoria["quantidade"],
        "preco": f'{mercadoria["preco"]:.2f}',
        "login_lojista": mercadoria["login_lojista"]
    }



def validar(dados):
    campos = [
        "referencia",
        "nome",
        "quantidade",
        "preco",
        "login_lojista"
    ]

    for campo in campos:
        if campo not in dados:
            raise ValueError(f"Campo obrigatório ausente: {campo}.")

    referencia = str(dados["referencia"]).strip()
    nome = str(dados["nome"]).strip()
    login = str(dados["login_lojista"]).strip()

    if not referencia or len(referencia) > 20:
        raise ValueError("Referência deve ter até 20 caracteres.")

    if len(nome) < 3 or len(nome) > 100:
        raise ValueError("Nome deve ter entre 3 e 100 caracteres.")

    try:
        if isinstance(dados["quantidade"], (bool, float)):
            raise ValueError()
        quantidade = int(dados["quantidade"])
    except (ValueError, TypeError):
        raise ValueError("Quantidade deve ser um número inteiro.")

    if quantidade < 0:
        raise ValueError("Quantidade não pode ser negativa.")

    try:
        preco_texto = str(dados["preco"]).replace(",", ".")
        preco = Decimal(preco_texto)
    except (InvalidOperation, ValueError):
        raise ValueError("Preço inválido.")

    if not preco.is_finite() or preco < 0:
        raise ValueError("Preço não pode ser negativo ou inválido.")

    if preco.as_tuple().exponent < -2:
        raise ValueError("Preço deve ter no máximo duas casas decimais.")

    if preco >= Decimal("100000000"):
        raise ValueError("Preço excede o limite permitido.")

    lojistas = consultar(
        "SELECT login FROM lojista WHERE login = %s",
        (login,)
    )

    if not lojistas:
        raise ValueError("Lojista não encontrado.")

    return {
        "referencia": referencia,
        "nome": nome,
        "quantidade": quantidade,
        "preco": preco,
        "login_lojista": login
    }



def ok(dados=None):
    return {
        "status": "ok",
        "dados": dados
    }


def erro(mensagem):
    return {
        "status": "erro",
        "mensagem": mensagem
    }



def tratar(pedido):
    acao = pedido.get("acao")

    try:
        if acao == "listar":
            mercadorias = consultar(
                "SELECT referencia, nome, quantidade, preco, login_lojista "
                "FROM mercadoria ORDER BY nome"
            )

            dados = [para_dict(m) for m in mercadorias]
            return ok(dados)

        elif acao == "lojistas":
            lojistas = consultar(
                "SELECT login, CONCAT(prenome, ' ', sobrenome) AS nome "
                "FROM lojista ORDER BY prenome"
            )

            return ok(lojistas)

        elif acao == "criar":
            dados = validar(pedido.get("dados") or {})

            executar(
                "INSERT INTO mercadoria "
                "(referencia, nome, quantidade, preco, login_lojista) "
                "VALUES (%s, %s, %s, %s, %s)",
                (
                    dados["referencia"],
                    dados["nome"],
                    dados["quantidade"],
                    dados["preco"],
                    dados["login_lojista"]
                )
            )

            return ok(para_dict(buscar(dados["referencia"])))

        elif acao == "atualizar":
            # quando digita "null", agora indica o erro correto ("Campo obrigatório ausente: referencia.")
            dados = validar(pedido.get("dados") or {})

            existente = buscar(dados["referencia"])

            if not existente:
                return erro(
                    f"Mercadoria '{dados['referencia']}' não encontrada."
                )

            executar(
                "UPDATE mercadoria SET nome = %s, quantidade = %s, "
                "preco = %s, login_lojista = %s WHERE referencia = %s",
                (
                    dados["nome"],
                    dados["quantidade"],
                    dados["preco"],
                    dados["login_lojista"],
                    dados["referencia"]
                )
            )

            return ok(para_dict(buscar(dados["referencia"])))

        elif acao == "excluir":
            referencia = str(pedido.get("referencia", "")).strip()

            if not referencia:
                return erro("Informe a referência da mercadoria.")

            existente = buscar(referencia)

            if not existente:
                return erro(f"Mercadoria '{referencia}' não encontrada.")

            executar(
                "DELETE FROM mercadoria WHERE referencia = %s",
                (referencia,)
            )

            return ok({"referencia": referencia})

        elif acao == "sair":
            return ok("Até logo!")

        else:
            return erro("Ação desconhecida.")

    except ValueError as e:
        return erro(str(e))

    except IntegrityError:
        return erro(
            "Não foi possível excluir ou cadastrar: "
            "a referência já existe ou a mercadoria está vinculada a um atendimento."
        )

    except Error as e:
        return erro(f"Erro no banco de dados: {e}")

    except Exception as e:
        print(f"Erro inesperado: {e}")
        return erro("Ocorreu um erro interno no servidor.")


def enviar(conexao, resposta):
    mensagem = json.dumps(resposta, ensure_ascii=False)
    conexao.sendall((mensagem + "\n").encode("utf-8"))



def atender(conexao, endereco):
    print(f"Cliente conectado: {endereco}")

    arquivo = conexao.makefile("r", encoding="utf-8")

    try:
        for linha in arquivo:
            print(f"Requisição recebida: {linha.strip()}")   # imprime TODA requisição, até a inválida
            try:
                pedido = json.loads(linha)

                if not isinstance(pedido, dict):
                    enviar(conexao, erro("A mensagem deve ser um objeto JSON."))
                    continue

                resposta = tratar(pedido)
                enviar(conexao, resposta)

                if pedido.get("acao") == "sair":
                    break

            except json.JSONDecodeError:
                enviar(conexao, erro("Mensagem JSON inválida."))

    except Exception as e:
        print(f"Erro na comunicação com o cliente: {e}")

    finally:
        arquivo.close()
        conexao.close()
        print(f"Cliente desconectado: {endereco}")



def main():
    servidor = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    servidor.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

    try:
        servidor.bind((HOST, PORTA))
        servidor.listen()

        print(f"Servidor iniciado em {HOST}:{PORTA}")
        print("Aguardando conexões...")

        while True:
            conexao, endereco = servidor.accept()
            atender(conexao, endereco)

    except KeyboardInterrupt:
        print("\nServidor encerrado.")

    except OSError as e:
        print(f"Erro ao iniciar o servidor: {e}")

    finally:
        servidor.close()

if __name__ == "__main__":
    main()