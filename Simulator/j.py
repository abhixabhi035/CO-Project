def execute_j_type(instr, pc):

    rd = int(instr[20:25], 2)

    #Reconstructing immediate
    imm_bits = instr[0] + instr[12:20] + instr[11] + instr[1:11] + '0'
    imm = sign_extend(int(imm_bits, 2), 21)

    #JAL
    write_reg(rd, (pc + 4) & 0xFFFFFFFF)

    return (pc + imm) & 0xFFFFFFFF