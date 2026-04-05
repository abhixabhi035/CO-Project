
def execute_b_type(instr, pc):
    rs1    = int(instr[12:17], 2)
    rs2    = int(instr[7:12],  2)
    funct3 = instr[17:20]
    imm_bits = instr[0] + instr[24] + instr[1:7] + instr[20:24] + '0'
    imm      = sign_extend(int(imm_bits, 2), 13)

    a, b = to_signed32(registers[rs1]), to_signed32(registers[rs2])
    ua, ub = (registers[rs1] & 0xFFFFFFFF), (registers[rs2] & 0xFFFFFFFF)

    if funct3 == "000" and rs1 == 0 and rs2 == 0 and imm == 0:
        return None 

    taken = False
    if   funct3 == "000": taken = (a == b)    
    elif funct3 == "001": taken = (a != b)    
    elif funct3 == "100": taken = (a <  b)    
    elif funct3 == "101": taken = (a >= b)    
    elif funct3 == "110": taken = (ua <  ub)  
    elif funct3 == "111": taken = (ua >= ub)  

    return (pc + imm) if taken else (pc + 4)