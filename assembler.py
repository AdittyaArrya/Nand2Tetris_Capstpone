import os
import sys


class HackAssembler:
    BASE_SYMBOLS = {
        "SP": 0, "LCL": 1, "ARG": 2, "THIS": 3, "THAT": 4,
        "SCREEN": 16384, "KBD": 24576,
        **{f"R{idx}": idx for idx in range(16)},
    }

    COMP_MAP = {
        "0": "0101010", "1": "0111111", "-1": "0111010",
        "D": "0001100", "A": "0110000", "!D": "0001101",
        "!A": "0110001", "-D": "0001111", "-A": "0110011",
        "D+1": "0011111", "A+1": "0110111", "D-1": "0001110",
        "A-1": "0110010", "D+A": "0000010", "A+D": "0000010",
        "D-A": "0010011", "A-D": "0000111", "D&A": "0000000",
        "A&D": "0000000", "D|A": "0010101", "A|D": "0010101",
        "M": "1110000", "!M": "1110001", "-M": "1110011",
        "M+1": "1110111", "M-1": "1110010", "D+M": "1000010",
        "M+D": "1000010", "D-M": "1010011", "M-D": "1000111",
        "D&M": "1000000", "M&D": "1000000", "D|M": "1010101",
        "M|D": "1010101",
    }

    DEST_MAP = {
        "": "000", "M": "001", "D": "010", "MD": "011",
        "A": "100", "AM": "101", "AD": "110", "AMD": "111",
        "DM": "011", "MA": "101", "DA": "110",
    }

    JUMP_MAP = {
        "": "000", "JGT": "001", "JEQ": "010", "JGE": "011",
        "JLT": "100", "JNE": "101", "JLE": "110", "JMP": "111",
    }

    def __init__(self):
        self.symbols = dict(self.BASE_SYMBOLS)
        self.custom_symbols = {}  # Tracks labels and variables for symbols.txt
        self.ram_cursor = 16

    @staticmethod
    def sanitize(line: str) -> str:
        code = line.split("//")[0]
        return "".join(code.split())

    def first_pass(self, lines: list[str]) -> list[str]:
        cleaned_code = []
        rom_pc = 0
        for raw in lines:
            stmt = self.sanitize(raw)
            if not stmt:
                continue
            if stmt.startswith("(") and stmt.endswith(")"):
                label_name = stmt[1:-1]
                self.symbols[label_name] = rom_pc
                self.custom_symbols[label_name] = rom_pc
            else:
                cleaned_code.append(stmt)
                rom_pc += 1
        return cleaned_code

    def encode_a(self, stmt: str) -> str:
        token = stmt[1:]
        if token.isdigit():
            val = int(token)
        else:
            if token not in self.symbols:
                self.symbols[token] = self.ram_cursor
                self.custom_symbols[token] = self.ram_cursor
                self.ram_cursor += 1
            val = self.symbols[token]
        return f"0{val:015b}"

    def encode_c(self, stmt: str) -> str:
        dest_part, comp_part, jump_part = "", stmt, ""
        if "=" in comp_part:
            dest_part, comp_part = comp_part.split("=", 1)
        if ";" in comp_part:
            comp_part, jump_part = comp_part.split(";", 1)
        return "111" + self.COMP_MAP[comp_part] + self.DEST_MAP[dest_part] + self.JUMP_MAP[jump_part]

    def build(self, asm_path: str) -> str:
        with open(asm_path, "r", encoding="utf-8") as infile:
            source_lines = infile.readlines()

        commands = self.first_pass(source_lines)
        machine_code = [
            self.encode_a(cmd) if cmd.startswith("@") else self.encode_c(cmd)
            for cmd in commands
        ]

        hack_path = os.path.splitext(asm_path)[0] + ".hack"
        with open(hack_path, "w", encoding="utf-8", newline="\n") as outfile:
            outfile.write("\n".join(machine_code))

        # Extra Feature for K = 72 (K mod 3 == 0): Save labels & variables to symbols.txt
        sym_path = os.path.join(os.path.dirname(os.path.abspath(asm_path)), "symbols.txt")
        with open(sym_path, "w", encoding="utf-8", newline="\n") as symfile:
            for name, addr in self.custom_symbols.items():
                symfile.write(f"{name}: {addr}\n")

        return hack_path


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python assembler.py <file.asm>")
        sys.exit(1)

    assembler = HackAssembler()
    generated = assembler.build(sys.argv[1])
    print(f"Generated {generated} and symbols.txt")