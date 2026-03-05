bin_instructions = {
    "lw":   {"func3":"010", "opcode":"0000011"},
    "addi": {"func3":"000", "opcode": "0010011"},
    "sltiu":{"func3":"011", "opcode": "0010011"},
    "jalr": {"func3":"000", "opcode": "1100111"},
}

bin_registers = {
    "zero": "00000",       
    "ra":   "00001",       
    "sp":   "00010",       
    "gp":   "00011",       
    "tp":   "00100",       
    "t0":   "00101",       
    "t1":   "00110",       
    "t2":   "00111",       
    "s0":   "01000",       
    "fp":   "01000",   
    "s1":   "01001",       
    "a0":   "01010",   
    "a1":   "01011",   
    "a2":   "01100",   
    "a3":   "01101",   
    "a4":   "01110",   
    "a5":   "01111",   
    "a6":   "10000",   
    "a7":   "10001",   
    "s2":   "10010",   
    "s3":   "10011",   
    "s4":   "10100",   
    "s5":   "10101",   
    "s6":   "10110",   
    "s7":   "10111",   
    "s8":   "11000",   
    "s9":   "11001",   
    "s10":  "11010",   
    "s11":  "11011",   
    "t3":   "11100",   
    "t4":   "11101",   
    "t5":   "11110",   
    "t6":   "11111",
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

print(i_type_encoding("addi", "a0", "a7", "6"))

print(lw_encoding("lw", "a0", "-10(a7)"))
