
def execute_sw(instr, pc):
    rs1    = int(instr[12:17], 2)
    rs2    = int(instr[7:12],  2)
    imm_hi = instr[0:7]     
    imm_lo = instr[20:25]   
    imm    = sign_extend(int(imm_hi + imm_lo, 2), 12)
    addr = (registers[rs1] + imm) & 0xFFFFFFFF
    write_memory(addr, registers[rs2])
    return pc + 4