import sys


#Global state
registers = [0] * 32

registers[2] = 0x0000017C

program_memory = {}
data_memory = {0x00010000 + i*4: 0 for i in range(32)}
stack_memory = {}

#Helper functions
def write_reg(rd, value):
    if rd != 0:
        registers[rd] = value & 0xFFFFFFFF

def sign_extend(value, bits):
    if value >= (1 << (bits - 1)):
        value -= (1 << bits)

    return value

def to_signed32(value):
    return sign_extend(value & 0xFFFFFFFF, 32)

def read_memory(address):
    address &= 0xFFFFFFFF

    if address % 4 != 0:
        return 0
    
    if 0x00010000 <= address <= 0x0001007F:
        return data_memory.get(address, 0)
    
    elif 0x00000100 <= address <= 0x0000017F:
        return stack_memory.get(address, 0)
    
    return 0

def write_memory(address, value):
    address &= 0xFFFFFFFF

    if address % 4 != 0:
        return
    
    if 0x00010000 <= address <= 0x0001007F:
        data_memory[address] = value & 0xFFFFFFFF

    elif 0x00000100 <= address <= 0x0000017F:

        stack_memory[address] = value & 0xFFFFFFFF

#R type executable function
def r_type_exec(instr, pc):
    rd = int(instr[20:25], 2)

    rs1 = int(instr[12:17], 2)

    rs2 = int(instr[7:12], 2)

    funct3 = instr[17:20]

    funct7 = instr[0:7]

    a = to_signed32(registers[rs1])
    b = to_signed32(registers[rs2])

    ua = registers[rs1] & 0xFFFFFFFF #ua and ub = unsigned a and unsigned b
    ub = registers[rs2] & 0xFFFFFFFF

    res = 0

    if funct3 == "000":
        res = a + b if funct7 == "0000000" else a - b #Shorthand for single line if else conditions

    elif funct3 == "001":
        res = ua << (ub & 31)

    elif funct3 == "010":
        res = 1 if a < b else 0

    elif funct3 == "011":
        res = 1 if ua < ub else 0

    elif funct3 == "100":
        res = ua ^ ub

    elif funct3 == "101":
        res = ua >> (ub & 31)

    elif funct3 == "110":
        res = ua | ub

    elif funct3 == "111":
        res = ua & ub

    write_reg(rd, res)
    return pc + 4

#I type executable function
def execute_i_type(instr, pc):
    rd = int(instr[20:25], 2)
    rs1 = int(instr[12:17], 2)
    funct3 = instr[17:20]
    opcode = instr[25:32]

    imm = sign_extend(int(instr[0:12], 2), 12)
    if opcode == "0000011":
        addr = (registers[rs1] + imm) & 0xFFFFFFFF
        write_reg(rd, read_memory(addr))

    elif opcode == "0010011":
        if funct3 == "000":
            write_reg(rd, registers[rs1] + imm)

        elif funct3 == "011":
            write_reg(rd, 1 if (registers[rs1] & 0xFFFFFFFF) < (imm & 0xFFFFFFFF) else 0)

    elif opcode == "1100111":
        target = (registers[rs1] + imm) & 0xFFFFFFFE
        write_reg(rd, pc + 4)
        return target
    
    return pc + 4

# S type exectuable function
def execute_s_type(instr, pc):
    rs1 = int(instr[12:17], 2)
    rs2 = int(instr[7:12], 2)

    imm = sign_extend(int(instr[0:7] + instr[20:25], 2), 12)
    addr = (registers[rs1] + imm) & 0xFFFFFFFF
    write_memory(addr, registers[rs2])

    return pc + 4

# B type executable function
def execute_b_type(instr, pc):
    rs1 = int(instr[12:17], 2)
    rs2 = int(instr[7:12], 2)
    funct3 = instr[17:20]
    imm = sign_extend(int(instr[0] + instr[24] + instr[1:7] + instr[20:24] + '0', 2), 13)

    if funct3 == "000" and rs1 == 0 and rs2 == 0 and imm == 0:
        return None
    
    a, b = to_signed32(registers[rs1]), to_signed32(registers[rs2])
    ua, ub = registers[rs1] & 0xFFFFFFFF, registers[rs2] & 0xFFFFFFFF
    taken = False

    if funct3 == "000": taken = (a == b)

    elif funct3 == "001": taken = (a != b)

    elif funct3 == "100": taken = (a < b)

    elif funct3 == "101": taken = (a >= b)

    elif funct3 == "110": taken = (ua < ub)

    elif funct3 == "111": taken = (ua >= ub)

    return (pc + imm) if taken else (pc + 4) #Shorthand way of writing single line if else

# U type executable function
def execute_u_type(instr, pc):
    rd = int(instr[20:25], 2)
    opcode = instr[25:32]
    imm = int(instr[0:20], 2) << 12

    if opcode == "0110111":
        write_reg(rd, imm)

    else:
        write_reg(rd, pc + imm)

    return pc + 4

# J type executable function
def execute_j_type(instr, pc):
    rd = int(instr[20:25], 2)
    imm = sign_extend(int(instr[0] + instr[12:20] + instr[11] + instr[1:11] + '0', 2), 21)

    write_reg(rd, pc + 4)

    return (pc + imm) & 0xFFFFFFFF

#Output  functions
def print_state(pc, out_file):
    values = ["0b" + format(pc & 0xFFFFFFFF, '032b')]
    values += ["0b" + format(r & 0xFFFFFFFF, '032b') for r in registers]

    out_file.write(" ".join(values) + " \n")

def print_memory(out_file):
    for i in range(32):
        addr = 0x00010000 + i*4
        val = data_memory.get(addr, 0)

        out_file.write(f"0x{addr:08X}:0b{format(val & 0xFFFFFFFF, '032b')}\n")

#Reading commandline path and then storing the output to the provided path
if len(sys.argv) == 3:
    with open(sys.argv[1], 'r') as f:
        for i, line in enumerate(f):
            if line.strip():
                program_memory[i*4] = line.strip()
    pc = 0
    with open(sys.argv[2], 'w') as out_f:
        while pc in program_memory:
            instruction = program_memory[pc]
            op = instruction[25:32]

            if op == "0110011":
                next_pc = r_type_exec(instruction, pc)

            elif op in ["0000011", "0010011", "1100111"]:
                next_pc = execute_i_type(instruction, pc)

            elif op == "0100011":
                next_pc = execute_s_type(instruction, pc)

            elif op == "1100011":
                next_pc = execute_b_type(instruction, pc)

                if next_pc is None:
                    print_state(pc, out_f)
                    break

            elif op in ["0110111", "0010111"]:
                next_pc = execute_u_type(instruction, pc)


            elif op == "1101111":
                next_pc = execute_j_type(instruction, pc)

            else:
                break

            pc = next_pc
            print_state(pc, out_f)

        print_memory(out_f)