from registers.registers import bin_registers

U_OPCODE = {
    "lui": "0110111",
    "auipc": "0010111"
}


def to_signed_binary(value, bits):
    if value < 0:
        value = (1 << bits) + value
    return format(value, f'0{bits}b')


def encode_u_type(instruction, rd, immediate):

    opcode = U_OPCODE[instruction]
    rd_bits = bin_registers[rd]

    imm_20 = to_signed_binary(immediate, 20)
    upper_20 = imm_20
    ins_bin = upper_20 + rd_bits + opcode

    return ins_bin