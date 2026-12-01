import tkinter as tk

from computer import Computer
from program import load_keyboard_program, load_test_program

STEPS_PER_FRAME = 20
FRAME_MS = 50


class SimulatorWindow:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Simulador RISC-V - Grupo 13")
        self.running = False
        self.steps = 0

        buttons = tk.Frame(root)
        buttons.pack(fill="x", padx=8, pady=8)
        tk.Button(buttons, text="Programa de teste", takefocus=0,
                  command=lambda: self.reset(load_test_program)).pack(side="left")
        tk.Button(buttons, text="Teclado", takefocus=0,
                  command=lambda: self.reset(load_keyboard_program)).pack(side="left", padx=4)
        self.run_button = tk.Button(buttons, text="Executar", width=10, takefocus=0, command=self.toggle)
        self.run_button.pack(side="left", padx=4)
        tk.Button(buttons, text="Passo", takefocus=0, command=self.step).pack(side="left")

        body = tk.Frame(root)
        body.pack(fill="both", expand=True, padx=8)
        self.screen = tk.Text(body, width=40, height=14, bg="black", fg="#33ff33",
                              font=("Consolas", 13), state="disabled")
        self.screen.pack(side="left", fill="both", expand=True)
        self.registers = tk.Label(body, font=("Consolas", 9), justify="left", anchor="nw")
        self.registers.pack(side="left", fill="y", padx=8)

        self.status = tk.Label(root, font=("Consolas", 10), anchor="w")
        self.status.pack(fill="x", padx=8, pady=8)

        self.root.bind("<Key>", self.key_pressed)
        self.reset(load_test_program)

    def reset(self, loader) -> None:
        self.running = False
        self.run_button.config(text="Executar")
        self.computer = Computer()
        loader(self.computer)
        self.steps = 0
        self.error = None
        self.update_view()

    def toggle(self) -> None:
        self.running = not self.running
        self.run_button.config(text="Pausar" if self.running else "Executar")
        if self.running:
            self.loop()

    def run_steps(self, count: int) -> None:
        try:
            for _ in range(count):
                if self.computer.halted():
                    self.running = False
                    self.run_button.config(text="Executar")
                    return
                self.computer.step()
                self.steps += 1
        except ValueError as error:
            self.running = False
            self.run_button.config(text="Executar")
            self.error = str(error)

    def step(self) -> None:
        self.run_steps(1)
        self.update_view()

    def loop(self) -> None:
        if not self.running:
            return
        self.run_steps(STEPS_PER_FRAME)
        self.update_view()
        if self.running:
            self.root.after(FRAME_MS, self.loop)

    def key_pressed(self, event: tk.Event) -> None:
        if event.char:
            self.computer.keyboard.press(event.char)

    def update_view(self) -> None:
        self.screen.config(state="normal")
        self.screen.delete("1.0", "end")
        self.screen.insert("1.0", self.computer.read_vram())
        self.screen.config(state="disabled")

        cpu = self.computer.cpu
        lines = [f"x{i:<2} = 0x{cpu.read_register(i):08X}   x{i + 16:<2} = 0x{cpu.read_register(i + 16):08X}"
                 for i in range(16)]
        self.registers.config(text="\n".join(lines))

        cache = self.computer.cache
        if self.error:
            self.status.config(text=f"Erro: {self.error}")
        else:
            self.status.config(text=f"PC = 0x{cpu.pc:08X}   Instruções: {self.steps}   "
                                    f"Cache: {cache.hits} acertos, {cache.misses} faltas")


def main() -> None:
    root = tk.Tk()
    SimulatorWindow(root)
    root.mainloop()


if __name__ == "__main__":
    main()
