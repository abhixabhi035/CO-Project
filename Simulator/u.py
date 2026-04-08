def execute_u_type(instr, pc):

    rd = int(instr[20:25], 2)
    opcode = instr[25:32]

    imm = int(instr[0:20], 2) << 12

    #LUI
    if opcode == "0110111":
        write_reg(rd, imm & 0xFFFFFFFF)

    #AUIPC
    elif opcode == "0010111":
        write_reg(rd, (pc + imm) & 0xFFFFFFFF)

    return pc + 4