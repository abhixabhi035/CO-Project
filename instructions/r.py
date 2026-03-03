bin_instructions = {
 
    "add":{"func7":"0000000 ", "func3":"000 ", "opcode":"0110011 "}, 
    "sub":{"func7":"0100000 ", "func3":"000 ", "opcode":"0110011 "},
    "sll":{"func7":"0000000 ", "func3":"001 ", "opcode":"0110011 "},
    "slt":{"func7":"0000000 ", "func3":"010 ", "opcode":"0110011 "},
    "sltu":{"func7":"0000000 ", "func3":"011 ", "opcode":"0110011 "},
    "xor":{"func7":"0000000 ", "func3":"100 ", "opcode":"0110011 "},
    "srl":{"func7":"0000000 ", "func3":"101 ", "opcode":"0110011 "},
    "or":{"func7":"0000000 ", "func3":"110 ", "opcode":"0110011 "},
    "and":{"func7":"0000000 ", "func3":"111 ", "opcode":"0110011 "},

}

bin_registers = {
    "zero": "00000 ",       
    "ra":   "00001 ",       
    "sp":   "00010 ",       
    "gp":   "00011 ",       
    "tp":   "00100 ",       
    "t0":   "00101 ",       
    "t1":   "00110 ",       
    "t2":   "00111 ",       
    "s0":   "01000 ",       
    "fp":   "01000 ",   
    "s1":   "01001 ",       
    "a0":   "01010 ",   
    "a1":   "01011 ",   
    "a2":   "01100 ",   
    "a3":   "01101 ",   
    "a4":   "01110 ",   
    "a5":   "01111 ",   
    "a6":   "10000 ",   
    "a7":   "10001 ",   
    "s2":   "10010 ",   
    "s3":   "10011 ",   
    "s4":   "10100 ",   
    "s5":   "10101 ",   
    "s6":   "10110 ",   
    "s7":   "10111 ",   
    "s8":   "11000 ",   
    "s9":   "11001 ",   
    "s10":  "11010 ",   
    "s11":  "11011 ",   
    "t3":   "11100 ",   
    "t4":   "11101 ",   
    "t5":   "11110 ",   
    "t6":   "11111 ",
}

def valid_reg(register):
    return register in bin_registers

def valid_instruction(operation):
    return operation in bin_instructions

def r_type_encoding(operation, rd, rs1, rs2):
    ins = bin_instructions[operation]

    rd_bin = bin_registers[rd]
    rs1_bin = bin_registers[rs1]
    rs2_bin = bin_registers[rs2]

    ins_bin = (ins["func7"]+rs2_bin+rs1_bin+ins["func3"]+rd_bin+ins["opcode"])

    return ins_bin