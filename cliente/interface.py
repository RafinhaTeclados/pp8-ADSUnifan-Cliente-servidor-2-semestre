import customtkinter as ctk
import socket
import json
from tkinter import messagebox

HOST = "127.0.0.1"
PORTA = 5000

cliente = None
leitor = None

def enviar_pedido(pedido):
    global cliente, leitor

    if cliente is None or leitor is None:
        messagebox.showwarning(
            "Atenção",
            "Conecte-se ao servidor primeiro."
        )
        return None
    try:
        mensagem = json.dumps(pedido) + "\n"
        cliente.sendall(mensagem.encode("utf-8"))

        linha = leitor.readline()
        if not linha:
            return None

        return json.loads(linha)
    except (OSError, json.JSONDecodeError) as erro:
        messagebox.showerror("Erro", str(erro))
        return None
        
def conectar_servidor():
    global cliente, leitor
    try:
        cliente = socket.create_connection((HOST, PORTA), timeout=5)
        leitor = cliente.makefile("r", encoding="utf-8")

        carregar_lojistas()

        status_conexao.configure(
            text="Conectado ao servidor!",
            text_color="green"
        )

    except OSError:
        status_conexao.configure(
            text="Não foi possível conectar ao servidor",
            text_color="red"
        )

def carregar_lojistas():
    resposta = enviar_pedido({"acao": "listar_lojistas"})

    if resposta is None:
        return 

    if resposta["status"] == "ok":
        lojistas = resposta["dados"]

        opcoes = [
            f'{lojista["login"]} - {lojista["nome"]}'
            for lojista in lojistas
        ]

        campo_lojista.configure(values=opcoes)

        if opcoes:
            campo_lojista.set(opcoes[0])
        else:
            campo_lojista.set("Nenhum lojista encontrado")

    else:
        messagebox.showerror("Erro", resposta["mensagem"])


def listar_mercadorias():
    resposta = enviar_pedido({"acao": "listar"})

    if resposta is None:
        return

    if resposta["status"] == "ok":
        listar_mercadorias.configure(state="normal")
        listar_mercadorias.delete("1.0", "end")

        for mercadoria in resposta["dados"]:
            texto = (
                f'Referência: {mercadoria["referencia"]}\n'
                f'Nome: {mercadoria["nome"]}\n'
                f'Quantidade: {mercadoria["quantidade"]}\n'
                f'Preço: R$ {mercadoria["preco"]}\n'
                f'Lojista: {mercadoria["login_lojista"]}\n'
                '------------------------------\n'
            )

            listar_mercadorias.insert("end", texto)

        listar_mercadorias.configure(state="disabled")

    else:
        messagebox.showerror("Erro", resposta["mensagem"])
        
def cadastrar_mercadoria():
    dados = {
        "referencia": campo_referencia.get().strip(),
        "nome": campo_nome.get().strip(),
        "quantidade": campo_quantidade.get().strip(),
        "preco": campo_preco.get().strip(),
        "login_lojista": campo_lojista.get().split(" - ")[0].strip()
    }

    resposta = enviar_pedido({
        "acao": "criar",
        "dados": dados
    })

    if resposta is None:
        return

    if resposta["status"] == "ok":
        messagebox.showinfo("Sucesso", "Mercadoria cadastrada!")
        listar_mercadorias()
    else:
        messagebox.showerror("Erro", resposta["mensagem"])  

def atualizar_mercadoria():
    dados = {
        "referencia": campo_referencia.get().strip(),
        "nome": campo_nome.get().strip(),
        "quantidade": campo_quantidade.get().strip(),
        "preco": campo_preco.get().strip(),
        "login_lojista": campo_lojista.get().split(" - ")[0].strip()
    }

    resposta = enviar_pedido({
        "acao": "atualizar",
        "dados": dados
    })

    if resposta is None:
        return

    if resposta["status"] == "ok":
        messagebox.showinfo("Sucesso", "Mercadoria atualizada!")
        listar_mercadorias()
    else:
        messagebox.showerror("Erro", resposta["mensagem"]) 

def excluir_mercadoria():
    referencia = campo_referencia.get().strip()

    if not referencia:
        messagebox.showwarning(
            "Atenção",
            "Digite a referência da mercadoria."
        )
        return

    confirmar = messagebox.askyesno(
        "Confirmar exclusão",
        f"Deseja excluir a mercadoria {referencia}?"
    )

    if not confirmar:
        return

    resposta = enviar_pedido({
        "acao": "excluir",
        "referencia": referencia
    })

    if resposta is None:
        return

    if resposta["status"] == "ok":
        messagebox.showinfo("Sucesso", "Mercadoria excluída!")
        listar_mercadorias()
    else:
        messagebox.showerror("Erro", resposta["mensagem"])                 

ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")

janela = ctk.CTk()
janela.title("techHome - Sistema de mercadorias")
janela.geometry("900x600")

titulo = ctk.CTkLabel(
    janela,
    text="TECHHOME",
    font=("Arial", 28, "bold")
)
titulo.pack(pady=(25, 5))

subtitulo = ctk.CTkLabel(
    janela,
    text="Sistema de Gerenciamento de Mercadorias",
    font=("Arial", 16)
)
subtitulo.pack(pady=(0, 20))

formulario = ctk.CTkFrame(janela)
formulario.pack(padx=30, pady=10, fill="x")

campo_referencia = ctk.CTkEntry(
    formulario,
    placeholder_text="Referência da mercadoria"
)
campo_referencia.pack(padx=20, pady=10, fill="x")

campo_nome = ctk.CTkEntry(
    formulario,
    placeholder_text="Nome da mercadoria"
)
campo_nome.pack(padx=20, pady=10, fill="x")

campo_quantidade = ctk.CTkEntry(
    formulario,
    placeholder_text="Quantidade"
)
campo_quantidade.pack(padx=20, pady=10, fill="x")
campo_preco = ctk.CTkEntry(
    formulario,
    placeholder_text="Preco (ex.: 25,90)"
)
campo_preco.pack(padx=20, pady=10, fill="x")

campo_lojista = ctk.CTkComboBox(
    formulario,
    values=["Conecte-se para carregar os lojistas"]
)
campo_lojista.pack(padx=15, pady=7, fill="x")    

campo_lojista = ctk.CTkEntry(
    formulario,
    placeholder_text="Login do lojista"
)
campo_lojista.pack(padx=20, pady=10, fill="x")

area_botoes = ctk.CTkFrame(janela, fg_color="transparent")
area_botoes.pack(pady=20)

botao_cadastrar = ctk.CTkButton(
    area_botoes,
    text="Cadastrar",
    width=150,
    command=cadastrar_mercadoria
)
botao_cadastrar.grid(row=0, column=0, padx=10, pady=10)

botao_atualizar = ctk.CTkButton(
    area_botoes,
    text="Atualizar",
    width=150,
    command=atualizar_mercadoria
)
botao_atualizar.grid(row=0, column=1, padx=10, pady=10)

botao_excluir = ctk.CTkButton(
    area_botoes,
    text="Excluir",
    width=150,
    fg_color="#922B21",
    command=excluir_mercadoria,
)
botao_excluir.grid(row=1, column=0, padx=10, pady=10)

botao_listar = ctk.CTkButton(
    area_botoes,
    text="Listar mercadorias",
    width=150,
    command=listar_mercadorias
)
botao_listar.grid(row=1, column=1, padx=10, pady=10)

botao_conectar = ctk.CTkButton(
    janela,
    text="Conectar ao servidor",
    command=conectar_servidor
)

botao_conectar.pack(pady=10)

status_conexao = ctk.CTkLabel(
    janela,
    text="Desconectado",
    text_color="red"
)

status_conexao.pack(pady=5)

lista_mercadorias = ctk.CTkTextbox(
    janela,
    width=600,
    height=250
)
lista_mercadorias.pack(padx=20, pady=15)
lista_mercadorias.configure(state="disabled")

janela.mainloop()
