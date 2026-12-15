#!/usr/bin/env python3
import shutil, subprocess, threading, queue
import tkinter as tk
from tkinter import ttk
import placar

PRETO, BRANCO, CINZA = "#0b0b0b", "#ffffff", "#9a9a9a"

TITULOS = """MUNDIAL DE CLUBES (2)
2000, 2012

LIBERTADORES (1)
2012

RECOPA SUL-AMERICANA (1)
2013

CAMPEONATO BRASILEIRO (7)
1990, 1998, 1999, 2005, 2011, 2015, 2017

COPA DO BRASIL (4)
1995, 2002, 2009, 2025

SUPERCOPA DO BRASIL (2)
1991, 2026

CAMPEONATO PAULISTA (31)
O maior campeão do estado. O 31º veio em 2025.

TORNEIO RIO-SÃO PAULO (5)
1950, 1953, 1954, 1966 (dividido), 2002"""

HISTORIA = """Fundado em 1º de setembro de 1910, no bairro do Bom Retiro, em São Paulo,
por um grupo de operários. O nome homenageia o Corinthian, clube inglês
que excursionava pelo Brasil.

1977  O gol de Basílio encerra quase 23 anos sem título paulista.
1976  A Fiel invade o Maracanã na semifinal do Brasileiro.
Anos 80  Democracia Corinthiana, com Sócrates, Wladimir e Casagrande.
1990  Primeiro título brasileiro, com Neto como protagonista.
2012  Libertadores invicta e Mundial no Japão.
2014  Inauguração da arena em Itaquera (Neo Química Arena).

Apelidos: Timão, Todo Poderoso. A torcida: a Fiel."""

IDOLOS = """Sócrates          o Doutor, líder da Democracia Corinthiana
Rivellino         o Reizinho do Parque
Neto              craque de 1990
Marcelinho        o Pé de Anjo
Cássio            goleiro da Libertadores e do Mundial de 2012
Basílio           o gol de 1977
Wladimir          quem mais vestiu a camisa
Cláudio           maior artilheiro da história do clube
Ronaldo           o Fenômeno, 2009 a 2011"""

class App(tk.Tk):
    def __init__(self):
        super().__init__(className="CorinthiansOS")
        self.title("Central do Timão")
        self.geometry("820x560")
        self.configure(bg=PRETO)
        self.fila, self.gols = queue.Queue(), {}
        s = ttk.Style(self); s.theme_use("clam")
        s.configure("TNotebook", background=PRETO, borderwidth=0)
        s.configure("TNotebook.Tab", background="#222", foreground=BRANCO, padding=(18, 8))
        s.map("TNotebook.Tab", background=[("selected", BRANCO)], foreground=[("selected", PRETO)])
        tk.Label(self, text="VAI, CORINTHIANS!", bg=PRETO, fg=BRANCO,
                 font=("DejaVu Sans", 24, "bold")).pack(pady=12)
        nb = ttk.Notebook(self); nb.pack(fill="both", expand=True, padx=12, pady=(0, 12))

        aba = tk.Frame(nb, bg=PRETO); nb.add(aba, text="Placar")
        def rotulo(tam, cor=BRANCO, peso="normal"):
            l = tk.Label(aba, bg=PRETO, fg=cor, font=("DejaVu Sans", tam, peso), wraplength=760)
            l.pack(pady=4); return l
        self.liga = rotulo(12, CINZA)
        self.jogo = rotulo(20, peso="bold")
        self.status = rotulo(13)
        self.lista = tk.Listbox(aba, bg="#151515", fg=BRANCO, font=("DejaVu Sans Mono", 10),
                                borderwidth=0, highlightthickness=0)
        self.lista.pack(fill="both", expand=True, padx=10, pady=8)
        self.aviso = rotulo(9, CINZA)
        self.jogo.config(text="Buscando o Timão...")

        for nome, texto in (("Títulos", TITULOS), ("História", HISTORIA), ("Ídolos", IDOLOS)):
            t = tk.Text(nb, bg=PRETO, fg=BRANCO, font=("DejaVu Sans Mono", 11),
                        borderwidth=0, padx=20, pady=16, wrap="word")
            t.insert("1.0", texto); t.config(state="disabled"); nb.add(t, text=nome)

        self.atualizar()
        self.after(300, self.receber)

    def atualizar(self):
        threading.Thread(target=lambda: self.fila.put(placar.buscar()), daemon=True).start()

    def receber(self):
        try:
            jogos, erros = self.fila.get_nowait()
        except queue.Empty:
            self.after(300, self.receber); return
        ao_vivo = self.mostrar(jogos, erros)
        espera = 30_000 if ao_vivo else 300_000
        self.after(espera, lambda: (self.atualizar(), self.receber()))

    def mostrar(self, jogos, erros):
        j = placar.destaque(jogos)
        self.aviso.config(text=f"Falha em {len(erros)} competição(ões). Verifique a internet." if erros
                          else "Fonte: ESPN (não oficial). Atualiza a cada 30 s durante os jogos.")
        if not j:
            self.liga.config(text=""); self.status.config(text="")
            self.jogo.config(text="Sem dados agora" if erros else "Nenhum jogo no período")
            self.lista.delete(0, "end")
            return False
        meio = "x" if j["estado"] == "pre" else f'{j["gc"]}  x  {j["gf"]}'
        self.liga.config(text=j["liga"])
        self.jogo.config(text=f'{j["casa"]}   {meio}   {j["fora"]}')
        self.status.config(text={"in": "AO VIVO  " + j["detalhe"], "post": "Encerrado"}.get(
            j["estado"], f'Próximo jogo: {j["data"]:%d/%m às %H:%M} (Brasília)'))
        self.lista.delete(0, "end")
        for x in jogos:
            self.lista.insert("end", placar.linha(x))
        for x in jogos:
            antes = self.gols.get(x["id"])
            if x["estado"] == "in" and antes is not None and x["gols_timao"] > antes:
                self.gol(placar.linha(x))
            self.gols[x["id"]] = x["gols_timao"]
        return any(x["estado"] == "in" for x in jogos)

    def gol(self, texto):
        self.bell()
        if shutil.which("notify-send"):
            subprocess.Popen(["notify-send", "-u", "critical", "GOOOOL DO TIMÃO!", texto])

if __name__ == "__main__":
    App().mainloop()
