#!/usr/bin/env python3
"""Genera las 37 tiras de bits RV32I en SVG (estilo 05-encoding.svg)."""

from __future__ import annotations

import pathlib
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

# Paleta replicada de figstyle / 05-encoding.svg
PAPER = "#fcfbf9"
PANEL = "#f2f0ea"
INK = "#1f1d1a"
MUTED = "#6e6a64"
BLUE = "#2b6cb0"
BLUE_FILL = "#dfeaf5"
AMBER = "#c06c14"
AMBER_FILL = "#f9ead7"

# Cambiá a True si preferís fondo transparente
TRANSPARENT = False

# Carpeta de salida (se crea automáticamente junto al script)
OUT_DIR = pathlib.Path(__file__).resolve().parent / "rv32i_svg"

COLORS = {
    "fixed": (PANEL, MUTED),
    "reg": (BLUE_FILL, BLUE),
    "imm": (AMBER_FILL, AMBER),
}

Field = tuple[int, int, str, str, str | None]


# ---------------------------------------------------------------------------
# Constructores de campos por formato
# ---------------------------------------------------------------------------
def r_fields(funct7: str, funct3: str, opcode: str = "0110011") -> list[Field]:
    return [
        (31, 25, "fixed", funct7, "funct7"),
        (24, 20, "reg",   "rs2",  None),
        (19, 15, "reg",   "rs1",  None),
        (14, 12, "fixed", funct3, "funct3"),
        (11,  7, "reg",   "rd",   None),
        ( 6,  0, "fixed", opcode, "opcode"),
    ]


def i_fields(funct3: str, opcode: str) -> list[Field]:
    return [
        (31, 20, "imm",   "imm[11:0]", None),
        (19, 15, "reg",   "rs1",       None),
        (14, 12, "fixed", funct3,      "funct3"),
        (11,  7, "reg",   "rd",        None),
        ( 6,  0, "fixed", opcode,      "opcode"),
    ]


def i_shift_fields(funct7: str, funct3: str, opcode: str = "0010011") -> list[Field]:
    return [
        (31, 25, "fixed", funct7, "funct7"),
        (24, 20, "imm",   "shamt", None),
        (19, 15, "reg",   "rs1",  None),
        (14, 12, "fixed", funct3, "funct3"),
        (11,  7, "reg",   "rd",   None),
        ( 6,  0, "fixed", opcode, "opcode"),
    ]


def s_fields(funct3: str, opcode: str = "0100011") -> list[Field]:
    return [
        (31, 25, "imm",   "imm[11:5]", None),
        (24, 20, "reg",   "rs2",       None),
        (19, 15, "reg",   "rs1",       None),
        (14, 12, "fixed", funct3,      "funct3"),
        (11,  7, "imm",   "imm[4:0]",  None),
        ( 6,  0, "fixed", opcode,      "opcode"),
    ]


def b_fields(funct3: str, opcode: str = "1100011") -> list[Field]:
    return [
        (31, 31, "imm",   "12",        None),
        (30, 25, "imm",   "imm[10:5]", None),
        (24, 20, "reg",   "rs2",       None),
        (19, 15, "reg",   "rs1",       None),
        (14, 12, "fixed", funct3,      "funct3"),
        (11,  8, "imm",   "imm[4:1]",  None),
        ( 7,  7, "imm",   "11",        None),
        ( 6,  0, "fixed", opcode,      "opcode"),
    ]


def u_fields(opcode: str) -> list[Field]:
    return [
        (31, 12, "imm",   "imm[31:12]", None),
        (11,  7, "reg",   "rd",         None),
        ( 6,  0, "fixed", opcode,       "opcode"),
    ]


def j_fields(opcode: str = "1101111") -> list[Field]:
    return [
        (31, 31, "imm",   "20",         None),
        (30, 21, "imm",   "imm[10:1]",  None),
        (20, 20, "imm",   "11",         None),
        (19, 12, "imm",   "imm[19:12]", None),
        (11,  7, "reg",   "rd",         None),
        ( 6,  0, "fixed", opcode,       "opcode"),
    ]


# ---------------------------------------------------------------------------
# Tabla de las 37 instrucciones: (archivo, mnemónico, etiqueta_formato, campos)
# ---------------------------------------------------------------------------
INSTRUCTIONS: list[tuple[str, str, str, list[Field]]] = [
    # R-Type (10)
    ("R_Type_Format_add.svg",   "add",   "R-Type", r_fields("0000000", "000")),
    ("R_Type_Format_sub.svg",   "sub",   "R-Type", r_fields("0100000", "000")),
    ("R_Type_Format_and.svg",   "and",   "R-Type", r_fields("0000000", "111")),
    ("R_Type_Format_or.svg",    "or",    "R-Type", r_fields("0000000", "110")),
    ("R_Type_Format_xor.svg",   "xor",   "R-Type", r_fields("0000000", "100")),
    ("R_Type_Format_sll.svg",   "sll",   "R-Type", r_fields("0000000", "001")),
    ("R_Type_Format_srl.svg",   "srl",   "R-Type", r_fields("0000000", "101")),
    ("R_Type_Format_sra.svg",   "sra",   "R-Type", r_fields("0100000", "101")),
    ("R_Type_Format_slt.svg",   "slt",   "R-Type", r_fields("0000000", "010")),
    ("R_Type_Format_sltu.svg",  "sltu",  "R-Type", r_fields("0000000", "011")),

    # I-Type ALU (6)
    ("I_Type_Format_addi.svg",  "addi",  "I-Type", i_fields("000", "0010011")),
    ("I_Type_Format_andi.svg",  "andi",  "I-Type", i_fields("111", "0010011")),
    ("I_Type_Format_ori.svg",   "ori",   "I-Type", i_fields("110", "0010011")),
    ("I_Type_Format_xori.svg",  "xori",  "I-Type", i_fields("100", "0010011")),
    ("I_Type_Format_slti.svg",  "slti",  "I-Type", i_fields("010", "0010011")),
    ("I_Type_Format_sltiu.svg", "sltiu", "I-Type", i_fields("011", "0010011")),

    # I-Type Shifts (3)
    ("I_Type_Format_slli.svg",  "slli",  "I-Type", i_shift_fields("0000000", "001")),
    ("I_Type_Format_srli.svg",  "srli",  "I-Type", i_shift_fields("0000000", "101")),
    ("I_Type_Format_srai.svg",  "srai",  "I-Type", i_shift_fields("0100000", "101")),

    # I-Type Loads (5)
    ("I_Type_Format_lw.svg",    "lw",    "I-Type", i_fields("010", "0000011")),
    ("I_Type_Format_lh.svg",    "lh",    "I-Type", i_fields("001", "0000011")),
    ("I_Type_Format_lhu.svg",   "lhu",   "I-Type", i_fields("101", "0000011")),
    ("I_Type_Format_lb.svg",    "lb",    "I-Type", i_fields("000", "0000011")),
    ("I_Type_Format_lbu.svg",   "lbu",   "I-Type", i_fields("100", "0000011")),

    # I-Type Jump Register (1)
    ("I_Type_Format_jalr.svg",  "jalr",  "I-Type", i_fields("000", "1100111")),

    # S-Type (3)
    ("S_Type_Format_sw.svg",    "sw",    "S-Type", s_fields("010")),
    ("S_Type_Format_sh.svg",    "sh",    "S-Type", s_fields("001")),
    ("S_Type_Format_sb.svg",    "sb",    "S-Type", s_fields("000")),

    # B-Type (6)
    ("B_Type_Format_beq.svg",   "beq",   "B-Type", b_fields("000")),
    ("B_Type_Format_bne.svg",   "bne",   "B-Type", b_fields("001")),
    ("B_Type_Format_blt.svg",   "blt",   "B-Type", b_fields("100")),
    ("B_Type_Format_bge.svg",   "bge",   "B-Type", b_fields("101")),
    ("B_Type_Format_bltu.svg",  "bltu",  "B-Type", b_fields("110")),
    ("B_Type_Format_bgeu.svg",  "bgeu",  "B-Type", b_fields("111")),

    # U-Type (2)
    ("U_Type_Format_lui.svg",   "lui",   "U-Type", u_fields("0110111")),
    ("U_Type_Format_auipc.svg", "auipc", "U-Type", u_fields("0010111")),

    # J-Type (1)
    ("J_Type_Format_jal.svg",   "jal",   "J-Type", j_fields()),
]


# ---------------------------------------------------------------------------
# Renderizado
# ---------------------------------------------------------------------------
def draw_instruction(
    mnemonic: str,
    fmt_label: str,
    fields: list[Field],
    out_path: pathlib.Path,
) -> None:
    fig, ax = plt.subplots(figsize=(9.6, 1.55))
    fig.patch.set_facecolor("none" if TRANSPARENT else PAPER)
    ax.set_facecolor("none" if TRANSPARENT else PAPER)
    ax.set_xlim(0, 11.4)
    ax.set_ylim(0, 1.85)
    ax.axis("off")

    x0, x1 = 0.95, 11.15
    bw = (x1 - x0) / 32
    y_box, h_box = 0.52, 0.56

    def bx(bit: int) -> float:
        return x0 + (31 - bit) * bw

    # Etiqueta a la izquierda
    ax.text(
        x0 - 0.18, y_box + h_box / 2 + 0.08, mnemonic,
        fontsize=10.5, color=INK, family="monospace", weight="bold",
        ha="right", va="center",
    )
    ax.text(
        x0 - 0.18, y_box + h_box / 2 - 0.15, fmt_label,
        fontsize=6.8, color=MUTED, style="italic",
        ha="right", va="center",
    )

    for hi, lo, kind, text, sub in fields:
        fc, ec = COLORS[kind]
        nbits = hi - lo + 1
        width = nbits * bw
        x_left = bx(hi)

        ax.add_patch(
            Rectangle(
                (x_left, y_box), width, h_box,
                facecolor=fc, edgecolor=ec, linewidth=1.1,
            )
        )

        # Ajuste suave de fuente para campos de 1 bit (12, 11, 20)
        text_fs = 7.2 if nbits == 1 else 8.2
        ax.text(
            x_left + width / 2, y_box + h_box / 2, text,
            fontsize=text_fs, color=INK, family="monospace",
            weight="bold" if kind == "fixed" else "normal",
            ha="center", va="center",
        )

        # Números de bit arriba
        bit_fs = 5.6
        if hi == lo:
            ax.text(
                bx(hi) + bw / 2, y_box + h_box + 0.14, str(hi),
                fontsize=bit_fs, color=MUTED, family="monospace",
                ha="center", va="bottom",
            )
        else:
            ax.text(
                bx(hi) + bw / 2, y_box + h_box + 0.14, str(hi),
                fontsize=bit_fs, color=MUTED, family="monospace",
                ha="center", va="bottom",
            )
            ax.text(
                bx(lo) + bw / 2, y_box + h_box + 0.14, str(lo),
                fontsize=bit_fs, color=MUTED, family="monospace",
                ha="center", va="bottom",
            )

        # Nombre del campo debajo (para los valores fijos)
        if sub:
            ax.text(
                x_left + width / 2, y_box - 0.13, sub,
                fontsize=6.4, color=MUTED, family="monospace",
                ha="center", va="top",
            )

    fig.savefig(
        out_path,
        format="svg",
        bbox_inches="tight",
        pad_inches=0.10,
        transparent=TRANSPARENT,
    )
    plt.close(fig)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for filename, mnemonic, fmt_label, fields in INSTRUCTIONS:
        draw_instruction(mnemonic, fmt_label, fields, OUT_DIR / filename)
    print(f"Listo: {len(INSTRUCTIONS)} archivos SVG generados en {OUT_DIR}")


if __name__ == "__main__":
    main()
