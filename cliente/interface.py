import customtkinter as ctk
import socket
import json
from tkinter import messagebox

cliente = None
leitor = None


# ---------- conexão ----------
def desconectar():
    """Fecha a conexão (se existir) e volta o status para 'Desconectado'."""
    global cliente, leitor
    for item in (leitor, cliente):
        try:
            if item is not None:
                item.close()
        except OSError:
            pass
    cliente = None
    leitor = None
    status_conexao.configure(text="Desconectado", text_color="red")


def conectar_servidor():
    global cliente, leitor

    if cliente is not None:
        desconectar()

    ip = campo_ip.get().strip() or "127.0.0.1"
    porta = campo_porta.get().strip() or "5000"

    if not porta.isdecimal() or not 1 <= int(porta) <= 65535:
        messagebox.showwarning("Atenção", "A porta deve ser um número entre 1 e 65535.")
        return

    status_conexao.configure(text="Conectando...", text_color="orange")
    janela.update_idletasks()

    try:
        cliente = socket.create_connection((ip, int(porta)), timeout=5)
        leitor = cliente.makefile("r", encoding="utf-8")
    except OSError:
        cliente = None
        leitor = None
        status_conexao.configure(text="Desconectado", text_color="red")
        messagebox.showwarning(
            "Atenção",
            f"Não foi possível conectar em {ip}:{porta}.\n"
            "Confira se o servidor está ligado, se o IP está certo e o firewall."
        )
        return

    status_conexao.configure(text=f"Conectado a {ip}:{porta}", text_color="green")
    carregar_lojistas()
    listar_mercadorias()


def enviar_pedido(pedido):
    """Envia o pedido e devolve a resposta (dict), ou None se algo deu errado."""
    if cliente is None or leitor is None:
        messagebox.showwarning("Atenção", "Conecte-se ao servidor primeiro.")
        return None

    try:
        mensagem = json.dumps(pedido) + "\n"
        cliente.sendall(mensagem.encode("utf-8"))

        linha = leitor.readline()
        if not linha:
            desconectar()
            messagebox.showerror("Erro", "O servidor fechou a conexão.\nClique em Conectar para tentar de novo.")
            return None

        return json.loads(linha)

    except json.JSONDecodeError:
        messagebox.showerror("Erro", "O servidor enviou uma resposta inválida.")
        return None
    except OSError:
        desconectar()
        messagebox.showerror("Erro", "Conexão com o servidor perdida.\nClique em Conectar para tentar de novo.")
        return None


def mostrar_erro(resposta):
    messagebox.showerror("Erro", resposta.get("mensagem", "Erro desconhecido."))


# ---------- ações ----------
def carregar_lojistas():
    resposta = enviar_pedido({"acao": "lojistas"})   # nome da ação no PROTOCOLO.md

    if resposta is None:
        return

    if resposta["status"] == "ok":
        opcoes = [f'{l["login"]} - {l["nome"]}' for l in resposta["dados"]]
        campo_lojista.configure(values=opcoes)
        campo_lojista.set(opcoes[0] if opcoes else "Nenhum lojista encontrado")
    else:
        mostrar_erro(resposta)


def listar_mercadorias():
    resposta = enviar_pedido({"acao": "listar"})

    if resposta is None:
        return

    if resposta["status"] == "ok":
        lista_mercadorias.configure(state="normal")
        lista_mercadorias.delete("1.0", "end")

        if not resposta["dados"]:
            lista_mercadorias.insert("end", "Nenhuma mercadoria cadastrada.")
        else:
            lista_mercadorias.insert(
                "end", f'{"REF":<10}{"NOME":<28}{"QTD":>5}  {"PREÇO (R$)":>11}  LOJISTA\n'
            )
            lista_mercadorias.insert("end", "-" * 70 + "\n")
            for m in resposta["dados"]:
                lista_mercadorias.insert(
                    "end",
                    f'{m["referencia"]:<10}{m["nome"]:<28}{m["quantidade"]:>5}  '
                    f'{m["preco"]:>11}  {m["login_lojista"]}\n'
                )

        lista_mercadorias.configure(state="disabled")
    else:
        mostrar_erro(resposta)


def montar_dados():
    """Lê os campos da tela. Devolve None (e avisa) se não escolheu lojista."""
    lojista = campo_lojista.get()
    if " - " not in lojista:
        messagebox.showwarning("Atenção", "Conecte-se e escolha um lojista.")
        return None

    return {
        "referencia": campo_referencia.get().strip(),
        "nome": campo_nome.get().strip(),
        "quantidade": campo_quantidade.get().strip(),
        "preco": campo_preco.get().strip(),
        "login_lojista": lojista.split(" - ")[0].strip()
    }


def limpar_campos():
    for campo in (campo_referencia, campo_nome, campo_quantidade, campo_preco):
        campo.delete(0, "end")


def cadastrar_mercadoria():
    dados = montar_dados()
    if dados is None:
        return

    resposta = enviar_pedido({"acao": "criar", "dados": dados})
    if resposta is None:
        return

    if resposta["status"] == "ok":
        messagebox.showinfo("Sucesso", "Mercadoria cadastrada!")
        limpar_campos()
        listar_mercadorias()
    else:
        mostrar_erro(resposta)


def atualizar_mercadoria():
    dados = montar_dados()
    if dados is None:
        return

    resposta = enviar_pedido({"acao": "atualizar", "dados": dados})
    if resposta is None:
        return

    if resposta["status"] == "ok":
        messagebox.showinfo("Sucesso", "Mercadoria atualizada!")
        listar_mercadorias()
    else:
        mostrar_erro(resposta)


def excluir_mercadoria():
    referencia = campo_referencia.get().strip()

    if not referencia:
        messagebox.showwarning("Atenção", "Digite a referência da mercadoria.")
        return

    if not messagebox.askyesno("Confirmar exclusão", f"Deseja excluir a mercadoria {referencia}?"):
        return

    resposta = enviar_pedido({"acao": "excluir", "referencia": referencia})
    if resposta is None:
        return

    if resposta["status"] == "ok":
        messagebox.showinfo("Sucesso", "Mercadoria excluída!")
        limpar_campos()
        listar_mercadorias()
    else:
        mostrar_erro(resposta)


def fechar_janela():
    """Avisa o servidor que está saindo (se estiver conectado) e fecha."""
    if cliente is not None:
        try:
            cliente.sendall((json.dumps({"acao": "sair"}) + "\n").encode("utf-8"))
        except OSError:
            pass
        desconectar()
    janela.destroy()


# ---------- tela ----------
ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")

janela = ctk.CTk()
janela.title("techHome - Sistema de mercadorias")
janela.geometry("900x640")
janela.minsize(760, 560)

titulo = ctk.CTkLabel(janela, text="TECHHOME", font=("Arial", 26, "bold"))
titulo.pack(pady=(15, 0))

subtitulo = ctk.CTkLabel(janela, text="Sistema de Gerenciamento de Mercadorias", font=("Arial", 14))
subtitulo.pack(pady=(0, 10))

# --- conexão: IP, porta, botão e status (tudo com grid dentro do mesmo frame) ---
area_conexao = ctk.CTkFrame(janela)
area_conexao.pack(padx=20, pady=5, fill="x")

campo_ip = ctk.CTkEntry(area_conexao, placeholder_text="IP do servidor (ex.: 192.168.0.10)", width=260)
campo_ip.grid(row=0, column=0, padx=10, pady=10)
campo_ip.insert(0, "127.0.0.1")

campo_porta = ctk.CTkEntry(area_conexao, placeholder_text="Porta", width=80)
campo_porta.grid(row=0, column=1, padx=10, pady=10)
campo_porta.insert(0, "5000")

botao_conectar = ctk.CTkButton(area_conexao, text="Conectar", width=120, command=conectar_servidor)
botao_conectar.grid(row=0, column=2, padx=10, pady=10)

status_conexao = ctk.CTkLabel(area_conexao, text="Desconectado", text_color="red")
status_conexao.grid(row=0, column=3, padx=10, pady=10)

# --- formulário: 2 colunas ---
formulario = ctk.CTkFrame(janela)
formulario.pack(padx=20, pady=5, fill="x")
formulario.grid_columnconfigure((0, 1), weight=1)

campo_referencia = ctk.CTkEntry(formulario, placeholder_text="Referência da mercadoria")
campo_referencia.grid(row=0, column=0, padx=10, pady=6, sticky="ew")

campo_nome = ctk.CTkEntry(formulario, placeholder_text="Nome da mercadoria")
campo_nome.grid(row=0, column=1, padx=10, pady=6, sticky="ew")

campo_quantidade = ctk.CTkEntry(formulario, placeholder_text="Quantidade")
campo_quantidade.grid(row=1, column=0, padx=10, pady=6, sticky="ew")

campo_preco = ctk.CTkEntry(formulario, placeholder_text="Preço (ex.: 25,90)")
campo_preco.grid(row=1, column=1, padx=10, pady=6, sticky="ew")

campo_lojista = ctk.CTkComboBox(formulario, values=["Conecte-se para carregar os lojistas"], state="readonly")
campo_lojista.grid(row=2, column=0, columnspan=2, padx=10, pady=6, sticky="ew")
campo_lojista.set("Conecte-se para carregar os lojistas")

# --- botões em uma linha ---
area_botoes = ctk.CTkFrame(janela, fg_color="transparent")
area_botoes.pack(pady=8)

ctk.CTkButton(area_botoes, text="Listar", width=140, command=listar_mercadorias).grid(row=0, column=0, padx=8)
ctk.CTkButton(area_botoes, text="Cadastrar", width=140, command=cadastrar_mercadoria).grid(row=0, column=1, padx=8)
ctk.CTkButton(area_botoes, text="Atualizar", width=140, command=atualizar_mercadoria).grid(row=0, column=2, padx=8)
ctk.CTkButton(area_botoes, text="Excluir", width=140, fg_color="#922B21", hover_color="#7B241C",
              command=excluir_mercadoria).grid(row=0, column=3, padx=8)

# --- lista de mercadorias (ocupa o espaço que sobrar) ---
lista_mercadorias = ctk.CTkTextbox(janela, font=("Courier New", 13))
lista_mercadorias.pack(padx=20, pady=(5, 15), fill="both", expand=True)
lista_mercadorias.configure(state="disabled")

janela.protocol("WM_DELETE_WINDOW", fechar_janela)
janela.mainloop()
