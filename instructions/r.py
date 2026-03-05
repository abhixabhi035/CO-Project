from registers.registers import bin_registers

bin_instructions = {
    "add":{"func7":"0000000", "func3":"000", "opcode":"0110011"}, 
    "sub":{"func7":"0100000", "func3":"000", "opcode":"0110011"},
    "sll":{"func7":"0000000", "func3":"001", "opcode":"0110011"},
    "slt":{"func7":"0000000", "func3":"010", "opcode":"0110011"},
    "sltu":{"func7":"0000000", "func3":"011", "opcode":"0110011"},
    "xor":{"func7":"0000000", "func3":"100", "opcode":"0110011"},
    "srl":{"func7":"0000000", "func3":"101", "opcode":"0110011"},
    "or":{"func7":"0000000", "func3":"110", "opcode":"0110011"},
    "and":{"func7":"0000000", "func3":"111", "opcode":"0110011"},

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

