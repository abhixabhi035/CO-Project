from registers.registers import bin_registers

bin_instructions = {
    "lw":   {"func3":"010", "opcode":"0000011"},
    "addi": {"func3":"000", "opcode": "0010011"},
    "sltiu":{"func3":"011", "opcode": "0010011"},
    "jalr": {"func3":"000", "opcode": "1100111"},
}

def valid_reg(register):
    return register in bin_registers

def valid_instruction(operation):
    return operation in bin_instructions

def imm_to_binary(imm, target_bits=12):
    if imm.startswith("0x"):
        imm = int(imm, 16)
    else:
        imm = int(imm)

    if imm<0:
        imm = (1 << target_bits) + imm

    imm_bin = str(format(imm, f'0{target_bits}b'))
    return imm_bin

def i_type_encoding(operation, rd, rs1, imm):
    ins = bin_instructions[operation]

    rd_bin = bin_registers[rd]
    rs1_bin = bin_registers[rs1]
    imm_bin = imm_to_binary(imm, 12)

    ins_bin = (imm_bin+rs1_bin+ins["func3"]+rd_bin+ins["opcode"])
    return ins_bin

def lw_format_decoder(rs1_offset):
    rs1_offset = rs1_offset.replace(" ", "")
    offset, base = rs1_offset.split('(', 1)
    rs1_part = base.rstrip(')')
    return offset, rs1_part

def lw_encoding(operation, rd, rs1_offset):
    if operation == "lw":
        offset, rs1 = lw_format_decoder(rs1_offset)
        return i_type_encoding(operation, rd, rs1, offset)
