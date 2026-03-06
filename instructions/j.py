from registers.registers import bin_registers

J_OPCODE = "1101111"

def to_signed_binary(value, bits):
    if value < 0:
        value = (1 << bits) + value
    return format(value, f'0{bits}b')


def encode_j_type(rd, current_pc, target_address):
    
    offset = target_address-current_pc
    imm = to_signed_binary(offset, 21)

    bit20 = imm[0]
    bits10_1 = imm[10:20]
    bit11 = imm[9]
    bits19_12 = imm[1:9]
    rd_bits = bin_registers[rd]
    instruction_bin = bit20 + bits10_1 + bit11 + bits19_12 + rd_bits + J_OPCODE

    return instruction_bin