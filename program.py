from computer import Computer
from cpu import INTERRUPT_HANDLER
from encoder import add, addi, andi, beq, blt, bne, lw, mret, or_, orn, sll, slli, sw, text_to_words

SUM_ADDRESS = 0x300
INTERRUPT_COUNT_ADDRESS = 0x304
SAVED_REGISTER_ADDRESS = 0x308
MESSAGE_OK_ADDRESS = 0x400
MESSAGE_ERROR_ADDRESS = 0x480
CURSOR_ADDRESS = 0x30C
KEYBOARD_SAVE_ADDRESS = 0x310
PROMPT_ADDRESS = 0x500

TIMER_INTERVAL = 25

MESSAGE_OK = "Grupo 13 - Simulador RISC-V\nORN OK\n"
MESSAGE_ERROR = "Grupo 13 - Simulador RISC-V\nORN ERRO\n"
PROMPT = "Digite no teclado:\n"


def build_program() -> list[int]:
    return [
        addi(8, 0, 0x4FE),
        slli(8, 8, 9),
        addi(9, 0, TIMER_INTERVAL),
        sw(9, 8, 0),

        addi(1, 0, 0),
        addi(2, 0, 1),
        addi(3, 0, 11),
        add(1, 1, 2),
        addi(2, 2, 1),
        blt(2, 3, -8),
        sw(1, 0, SUM_ADDRESS),

        addi(10, 0, 0x0F0),
        addi(11, 0, -256),
        orn(12, 10, 11),
        addi(13, 0, 0x0FF),
        addi(5, 0, MESSAGE_OK_ADDRESS),
        beq(12, 13, 8),
        addi(5, 0, MESSAGE_ERROR_ADDRESS),

        addi(6, 0, 1),
        slli(6, 6, 19),
        lw(7, 5, 0),
        sw(7, 6, 0),
        addi(5, 5, 4),
        addi(6, 6, 4),
        bne(7, 0, -16),
    ]


def build_interrupt_handler() -> list[int]:
    return [
        sw(28, 0, SAVED_REGISTER_ADDRESS),
        lw(28, 0, INTERRUPT_COUNT_ADDRESS),
        addi(28, 28, 1),
        sw(28, 0, INTERRUPT_COUNT_ADDRESS),
        lw(28, 0, SAVED_REGISTER_ADDRESS),
        mret(),
    ]


def load_test_program(computer: Computer) -> None:
    computer.load(build_program())
    computer.load(build_interrupt_handler(), INTERRUPT_HANDLER)
    computer.load(text_to_words(MESSAGE_OK), MESSAGE_OK_ADDRESS)
    computer.load(text_to_words(MESSAGE_ERROR), MESSAGE_ERROR_ADDRESS)


def build_keyboard_program() -> list[int]:
    return [
        addi(6, 0, 1),
        slli(6, 6, 19),
        addi(6, 6, len(PROMPT)),
        sw(6, 0, CURSOR_ADDRESS),

        addi(5, 0, PROMPT_ADDRESS),
        addi(6, 0, 1),
        slli(6, 6, 19),
        lw(7, 5, 0),
        sw(7, 6, 0),
        addi(5, 5, 4),
        addi(6, 6, 4),
        bne(7, 0, -16),

        beq(0, 0, 0),
    ]


def build_keyboard_handler() -> list[int]:
    saved = [27, 28, 29, 30, 31]
    save = [sw(reg, 0, KEYBOARD_SAVE_ADDRESS + i * 4) for i, reg in enumerate(saved)]
    restore = [lw(reg, 0, KEYBOARD_SAVE_ADDRESS + i * 4) for i, reg in enumerate(saved)]
    return save + [
        addi(27, 0, 0x4FE),
        slli(27, 27, 9),

        lw(28, 27, 4),
        beq(28, 0, 48),
        lw(29, 0, CURSOR_ADDRESS),
        andi(30, 29, 3),
        slli(30, 30, 3),
        sll(28, 28, 30),
        andi(30, 29, -4),
        lw(31, 30, 0),
        or_(31, 31, 28),
        sw(31, 30, 0),
        addi(29, 29, 1),
        sw(29, 0, CURSOR_ADDRESS),
        beq(0, 0, -48),
    ] + restore + [mret()]


def load_keyboard_program(computer: Computer) -> None:
    computer.load(build_keyboard_program())
    computer.load(build_keyboard_handler(), INTERRUPT_HANDLER)
    computer.load(text_to_words(PROMPT), PROMPT_ADDRESS)
