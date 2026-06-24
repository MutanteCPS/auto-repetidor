"""
Auto-Repetidor de Tecla
========================
Janela simples (tkinter) para repetir uma tecla automaticamente em jogos.
Liga/desliga pelo botão OU pelo atalho global Scroll Lock, mesmo com o
jogo em foco. Sem terminal visível ao rodar (use o arquivo .pyw).

Requisitos:
    pip install keyboard pystray pillow

Observação sobre permissões (Windows):
    A biblioteca 'keyboard' precisa de privilégios elevados para
    capturar teclas globalmente em alguns sistemas. Se o atalho
    Scroll Lock não funcionar, rode como Administrador.

Observação de uso responsável:
    Verifique os termos de uso do jogo antes de utilizar qualquer
    automação de tecla, mesmo em jogos sem anti-cheat agressivo.
"""

import tkinter as tk
from tkinter import ttk, messagebox
import threading
import time
import sys

try:
    import keyboard
except ImportError:
    print("Biblioteca 'keyboard' não encontrada. Instale com: pip install keyboard")
    sys.exit(1)

try:
    import pystray
    from PIL import Image, ImageDraw
    TRAY_DISPONIVEL = True
except ImportError:
    TRAY_DISPONIVEL = False


class AutoRepetidorApp:
    SCROLL_LOCK_ATALHO = "scroll lock"

    def __init__(self):
        self.macro_ativo = False
        self.thread_repeticao = None
        self.parar_thread = threading.Event()
        self.tray_icon = None

        self._construir_janela()
        self._registrar_atalho_global()

    # ---------------------------------------------------------------
    # Interface
    # ---------------------------------------------------------------
    def _construir_janela(self):
        self.janela = tk.Tk()
        self.janela.title("Auto-Repetidor de Tecla")
        self.janela.geometry("300x260")
        self.janela.resizable(False, False)
        self.janela.attributes("-topmost", True)
        self.janela.protocol("WM_DELETE_WINDOW", self._ao_fechar)

        padding = {"padx": 14, "pady": 6}

        tk.Label(self.janela, text="Tecla a repetir:", font=("Segoe UI", 10)).pack(
            anchor="w", **padding
        )
        self.entrada_tecla = tk.Entry(self.janela, width=10, font=("Segoe UI", 10))
        self.entrada_tecla.insert(0, "1")
        self.entrada_tecla.pack(anchor="w", padx=14)

        tk.Label(self.janela, text="Intervalo (ms):", font=("Segoe UI", 10)).pack(
            anchor="w", **padding
        )
        frame_slider = tk.Frame(self.janela)
        frame_slider.pack(anchor="w", padx=14, fill="x")

        self.intervalo_ms = tk.IntVar(value=200)
        self.slider = ttk.Scale(
            frame_slider,
            from_=50,
            to=1000,
            orient="horizontal",
            variable=self.intervalo_ms,
            command=self._atualizar_label_intervalo,
            length=180,
        )
        self.slider.pack(side="left")

        self.label_intervalo = tk.Label(frame_slider, text="200 ms", font=("Segoe UI", 9))
        self.label_intervalo.pack(side="left", padx=8)

        tk.Label(
            self.janela,
            text="Atalho liga/desliga: Scroll Lock",
            font=("Segoe UI", 9),
            fg="gray",
        ).pack(anchor="w", **padding)

        self.botao_toggle = tk.Button(
            self.janela,
            text="▶  LIGAR  (Scroll Lock)",
            font=("Segoe UI", 10, "bold"),
            bg="#2e7d32",
            fg="white",
            height=2,
            command=self.alternar_macro,
        )
        self.botao_toggle.pack(fill="x", padx=14, pady=(10, 6))

        self.label_status = tk.Label(
            self.janela, text="Status: DESLIGADO", font=("Segoe UI", 9), fg="gray"
        )
        self.label_status.pack(pady=4)

    def _atualizar_label_intervalo(self, valor):
        self.label_intervalo.config(text=f"{int(float(valor))} ms")

    # ---------------------------------------------------------------
    # Atalho global
    # ---------------------------------------------------------------
    def _registrar_atalho_global(self):
        # Roda em thread separada da lib 'keyboard'; chamamos o toggle
        # via .after() para manter tudo thread-safe com o tkinter.
        keyboard.add_hotkey(
            self.SCROLL_LOCK_ATALHO,
            lambda: self.janela.after(0, self.alternar_macro),
        )

    # ---------------------------------------------------------------
    # Lógica do macro
    # ---------------------------------------------------------------
    def alternar_macro(self):
        tecla = self.entrada_tecla.get().strip()

        if not tecla:
            messagebox.showwarning("Aviso", "Digite uma tecla válida antes de ligar o macro.")
            return

        self.macro_ativo = not self.macro_ativo

        if self.macro_ativo:
            self.botao_toggle.config(text="■  DESLIGAR  (Scroll Lock)", bg="#c62828")
            self.label_status.config(text=f"Status: LIGADO — repetindo '{tecla}'", fg="#2e7d32")
            self.parar_thread.clear()
            self.thread_repeticao = threading.Thread(
                target=self._loop_repeticao, args=(tecla,), daemon=True
            )
            self.thread_repeticao.start()
        else:
            self.botao_toggle.config(text="▶  LIGAR  (Scroll Lock)", bg="#2e7d32")
            self.label_status.config(text="Status: DESLIGADO", fg="gray")
            self.parar_thread.set()

    def _loop_repeticao(self, tecla):
        while not self.parar_thread.is_set():
            keyboard.send(tecla)
            # Lê o intervalo em tempo real, permitindo ajuste durante a execução
            intervalo_atual = self.intervalo_ms.get() / 1000.0
            time.sleep(intervalo_atual)

    # ---------------------------------------------------------------
    # Bandeja do sistema (opcional)
    # ---------------------------------------------------------------
    def _ao_fechar(self):
        if TRAY_DISPONIVEL:
            self.janela.withdraw()
            self._iniciar_tray()
        else:
            self._sair()

    def _criar_imagem_icone(self):
        img = Image.new("RGB", (64, 64), "white")
        draw = ImageDraw.Draw(img)
        cor = "#2e7d32" if self.macro_ativo else "#757575"
        draw.ellipse((8, 8, 56, 56), fill=cor)
        return img

    def _iniciar_tray(self):
        menu = pystray.Menu(
            pystray.MenuItem("Mostrar janela", lambda: self.janela.after(0, self._mostrar_janela)),
            pystray.MenuItem("Liga/Desliga", lambda: self.janela.after(0, self.alternar_macro)),
            pystray.MenuItem("Sair", lambda: self.janela.after(0, self._sair)),
        )
        self.tray_icon = pystray.Icon(
            "AutoRepetidor", self._criar_imagem_icone(), "Auto-Repetidor de Tecla", menu
        )
        threading.Thread(target=self.tray_icon.run, daemon=True).start()

    def _mostrar_janela(self):
        if self.tray_icon:
            self.tray_icon.stop()
            self.tray_icon = None
        self.janela.deiconify()

    def _sair(self):
        self.parar_thread.set()
        keyboard.unhook_all_hotkeys()
        if self.tray_icon:
            self.tray_icon.stop()
        self.janela.destroy()
        sys.exit(0)

    def executar(self):
        self.janela.mainloop()


if __name__ == "__main__":
    app = AutoRepetidorApp()
    app.executar()
