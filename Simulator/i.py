def execute_i_type(instr, pc):
    rd =int(instr[20:25], 2)
    rs1= int(instr[12:17], 2)
    funct3 = instr[17:20]
    opcode=instr[25:32]
    imm = sign_extend(int(instr[0:12], 2), 12)
 
    #For LW handle
    if opcode == "0000011" and funct3 == "010": 
        addr  = (registers[rs1] + imm) & 0xFFFFFFFF
        value = read_memory(addr)
        write_reg(rd, value)
 
    #For ADDI handle
    elif opcode == "0010011" and funct3 == "000": 
        write_reg(rd, registers[rs1] + imm)


    #For SLTIU handle
    elif opcode == "0010011" and funct3 == "011": 
        unsigned_rs1 = registers[rs1] & 0xFFFFFFFF
        unsigned_imm = imm & 0xFFFFFFFF
        write_reg(rd, 1 if unsigned_rs1 < unsigned_imm else 0)

    #For JALR handle
    elif opcode == "1100111" and funct3 == "000": 
        return_addr  = pc + 4
        jump_target  = (registers[rs1] + imm) & 0xFFFFFFFE #Making the last bit 0 to be even
        write_reg(rd, return_addr)
        return jump_target   
 
    return pc + 4