def r_type_exec(instr, pc):
    rd =int(instr[20:25], 2)
    rs1= int(instr[12:17], 2)
    rs2=int(instr[7:12],  2)
    funct3 = instr[17:20]
    funct7 = instr[0:7]
 
    a = to_signed32(registers[rs1])
    b = to_signed32(registers[rs2])
    a_unsigned = registers[rs1] & 0xFFFFFFFF
    b_unsigned = registers[rs2] & 0xFFFFFFFF

    #For add handling
    if  funct3 == "000" and funct7 == "0000000": 
        result = a + b          # add

    #For sub handlnig
    elif funct3 == "000" and funct7 == "0100000": 
        result = a - b          # sub

    #For sll handling
    elif funct3 == "001":                          
        result = a_unsigned << (b_unsigned & 31) # sll

    #For slt handling
    elif funct3 == "010":                          
        result = 1 if a < b else 0  # slt

    #For sltu handling
    elif funct3 == "011":                          
        result = 1 if a_unsigned < b_unsigned else 0 # sltu

    #For xor handling
    elif funct3 == "100":                          
        result = a_unsigned ^ b_unsigned        # xor

    #For srl handling
    elif funct3 == "101" and funct7 == "0000000": 
        result = a_unsigned >> (b_unsigned & 31) # srl

    #For or handling
    elif funct3 == "110":                          
        result = a_unsigned | b_unsigned        # or

    #For and handling
    elif funct3 == "111":                          
        result = a_unsigned & b_unsigned        # and

    #If the opcode doesn't match with any instruction
    else:
        raise ValueError("R-type instruction not defined")
 
    write_reg(rd, result)
    return pc + 4
 