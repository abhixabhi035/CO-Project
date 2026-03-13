import re
import sys

# Registers
bin_registers = {
    "x0":"00000",
    "x1":"00001",
    "x2":"00010",
    "x3":"00011",
    "x4":"00100",
    "x5":"00101",
    "x6":"00110",
    "x7":"00111",
    "x8":"01000",
    "x9":"01001",
    "x10":"01010",
    "x11":"01011",
    "x12":"01100",
    "x13":"01101",
    "x14":"01110",
    "x15":"01111",
    "x16":"10000",
    "x17":"10001",
    "x18":"10010",
    "x19":"10011",
    "x20":"10100",
    "x21":"10101",
    "x22":"10110",
    "x23":"10111",
    "x24":"11000",
    "x25":"11001",
    "x26":"11010",
    "x27":"11011",
    "x28":"11100",
    "x29":"11101",
    "x30":"11110",
    "x31":"11111",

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

# R type instructions encoding
bin_instructions_r = {
    "add":{"func7":"0000000","func3":"000","opcode":"0110011"},
    "sub":{"func7":"0100000","func3":"000","opcode":"0110011"},
    "sll":{"func7":"0000000","func3":"001","opcode":"0110011"},
    "slt":{"func7":"0000000","func3":"010","opcode":"0110011"},
    "sltu":{"func7":"0000000","func3":"011","opcode":"0110011"},
    "xor":{"func7":"0000000","func3":"100","opcode":"0110011"},
    "srl":{"func7":"0000000","func3":"101","opcode":"0110011"},
    "or":{"func7":"0000000","func3":"110","opcode":"0110011"},
    "and":{"func7":"0000000","func3":"111","opcode":"0110011"},
}

def valid_reg(register):
    return register in bin_registers

def valid_instruction_r(operation):
    return operation in bin_instructions_r

def r_type_encoding(operation, rd, rs1, rs2):

    if operation not in bin_instructions_r:
        raise ValueError(f"{operation} is not a valid R-type instruction")

    if not valid_reg(rd) or not valid_reg(rs1) or not valid_reg(rs2):
        raise ValueError(f"Invalid register in {operation}")

    ins = bin_instructions_r[operation]

    rd_bin = bin_registers[rd]
    rs1_bin = bin_registers[rs1]
    rs2_bin = bin_registers[rs2]

    instruction_bin = (ins["func7"] + rs2_bin + rs1_bin + ins["func3"] + rd_bin + ins["opcode"])

    return instruction_bin

# I type enconding
bin_instructions_i = {
    "lw":   {"func3":"010", "opcode":"0000011"},
    "addi": {"func3":"000", "opcode":"0010011"},
    "sltiu":{"func3":"011", "opcode":"0010011"},
    "jalr": {"func3":"000", "opcode":"1100111"},
}

def valid_instruction_i(operation):
    return operation in bin_instructions_i

def imm_to_binary(imm, target_bits):

    if isinstance(imm,str):
        imm = imm.strip()

        if imm.lower().startswith("0x"):
            imm = int(imm,16)
        else:
            imm = int(imm)

    # Range check
    low = -(2**(target_bits-1))
    high = (2**(target_bits-1))-1

    if imm < low or imm > high:
        raise ValueError(f"Immediate {imm} out of {target_bits}-bit range")

    if imm < 0:
        imm = (1 << target_bits) + imm

    return format(imm,f'0{target_bits}b')

def i_type_encoding(operation, rd, rs1, imm):

    if operation not in bin_instructions_i:
        raise ValueError(f"{operation} is not supported")

    if not valid_reg(rd) or not valid_reg(rs1):
        raise ValueError(f"Invalid register in {operation}")

    ins = bin_instructions_i[operation]

    rd_bin = bin_registers[rd]
    rs1_bin = bin_registers[rs1]

    imm_bin = imm_to_binary(imm,12)

    return imm_bin + rs1_bin + ins["func3"] + rd_bin + ins["opcode"]

def lw_format_decoder(rs1_offset):

    rs1_offset = rs1_offset.replace(" ","")

    if "(" not in rs1_offset or ")" not in rs1_offset:
        raise ValueError("Invalid lw memory format")

    try:
        offset, base = rs1_offset.split("(",1)
        rs1_part = base.rstrip(")")
    except:
        raise ValueError("Invalid lw memory format")

    return offset, rs1_part

def lw_encoding(operation, rd, rs1_offset):

    if operation != "lw":
        raise ValueError("Invalid lw operation")

    offset, rs1 = lw_format_decoder(rs1_offset)

    return i_type_encoding(operation, rd, rs1, offset)

# J type encoding
J_OPCODE = "1101111"
def to_signed_binary(value, bits):

    if value < 0:
        value = (1 << bits) + value

    return format(value, f'0{bits}b')

def encode_j_type(rd, current_pc, target_address):

    if not valid_reg(rd):
        raise ValueError(f"Invalid register {rd}")

    offset = target_address - current_pc

    if offset < -1048576 or offset > 1048574:
        raise ValueError(f"JAL offset {offset} out of range")

    if offset % 2 != 0:
        raise ValueError(f"JAL offset {offset} must be even")

    imm = to_signed_binary(offset, 21)

    imm20 = imm[0]
    imm10_1 = imm[10:20]
    imm11 = imm[9]
    imm19_12 = imm[1:9]

    rd_bits = bin_registers[rd]

    instruction_bin_j = ( imm20 + imm10_1 + imm11 + imm19_12 + rd_bits + J_OPCODE)

    return instruction_bin_j

# U type encoding
U_OPCODE = {
    "lui": "0110111",
    "auipc": "0010111"
}

def encode_u_type(instruction, rd, immediate):

    if instruction not in U_OPCODE:
        raise ValueError(f"{instruction} is not a valid U-type instruction")

    if not valid_reg(rd):
        raise ValueError(f"Invalid register {rd}")

    if isinstance(immediate, str):

        immediate = immediate.strip()

        if immediate.lower().startswith("0x"):
            immediate = int(immediate,16)
        else:
            immediate = int(immediate)

    if immediate < -524288 or immediate > 524287:
        raise ValueError("Immediate out of 20-bit range")

    opcode = U_OPCODE[instruction]
    rd_bits = bin_registers[rd]

    imm_20 = to_signed_binary(immediate,20)

    instruction_bin_u = imm_20 + rd_bits + opcode

    return instruction_bin_u

# S type encoding
def decode_memory_operand(rs1_offset):

    rs1_offset = rs1_offset.replace(" ", "")

    if "(" not in rs1_offset or ")" not in rs1_offset:
        raise ValueError("Invalid memory format")

    try:
        offset, base = rs1_offset.split("(",1)
        rs1 = base.rstrip(")")
    except:
        raise ValueError("Invalid memory format")

    return offset, rs1

def s_type_encoding(operation, rs2, rs1_offset):

    if operation != "sw":
        raise ValueError(f"{operation} is not supported")

    offset, rs1 = decode_memory_operand(rs1_offset)

    if not valid_reg(rs1) or not valid_reg(rs2):
        raise ValueError(f"Invalid register in {operation}")

    try:
        imm_val = int(offset,0)
    except:
        raise ValueError(f"Invalid immediate '{offset}'")

    if imm_val < -2048 or imm_val > 2047:
        raise ValueError("Immediate out of 12-bit range")

    rs2_bin = bin_registers[rs2]
    rs1_bin = bin_registers[rs1]

    imm_bin = imm_to_binary(imm_val,12)

    imm11_5 = imm_bin[0:7]
    imm4_0 = imm_bin[7:12]

    instruction_bin_s = ( imm11_5 + rs2_bin + rs1_bin + "010" + imm4_0 + "0100011")

    return instruction_bin_s

# B type encoding

def b_type_encoding(operation, rs1, rs2, label_offset):

    b_funcs = {
        "beq": "000",
        "bne": "001",
        "blt": "100",
        "bge": "101",
        "bltu": "110",
        "bgeu": "111"
    }

    if operation not in b_funcs:
        raise ValueError(f"{operation} is not a supported B-type instruction")

    if not valid_reg(rs1) or not valid_reg(rs2):
        raise ValueError(f"Invalid register name in {operation} {rs1}, {rs2}")

    if label_offset < -4096 or label_offset > 4094:
        raise ValueError(f"Branch offset {label_offset} out of 13-bit range")

    if label_offset % 2 != 0:
        raise ValueError(f"Branch offset {label_offset} must be even")

    rs1_bin = bin_registers[rs1]
    rs2_bin = bin_registers[rs2]

    imm_bin = imm_to_binary(label_offset,13)

    func3 = b_funcs[operation]
    opcode = "1100011"

    imm12 = imm_bin[0]
    imm10_5 = imm_bin[2:8]
    imm4_1 = imm_bin[8:12]
    imm11 = imm_bin[1]

    binary = (imm12 +imm10_5 +rs2_bin +rs1_bin +func3 +imm4_1 +imm11 +opcode)

    return binary

# Error handlling file functions combined to main program
def check_register(reg,line_no):

    if reg not in bin_registers:
        print("error on line",line_no,": invalid register",reg)
        return False

    return True

def check_immediate(value,bits,line_no):

    try:
        value = value.strip()

        if value.lower().startswith("0x"):
            num = int(value,16)
        else:
            num = int(value)

    except:
        print("error on line",line_no,": invalid immediate",value)
        return False

    low = -(2**(bits-1))
    high = (2**(bits-1))-1

    if num < low or num > high:
        print("error on line",line_no,": immediate out of range")
        return False

    return True

def check_label_name(label,line_no):

    pattern = r'^[A-Za-z_][A-Za-z0-9_]*$'

    if not re.match(pattern,label):
        print("error on line",line_no,": invalid label",label)
        return False

    return True

def detect_duplicate_labels(label_list):

    seen = set()

    for label,line_no in label_list:

        if label in seen:
            print("error on line",line_no,": duplicate label",label)
            return False

        seen.add(label)

    return True

def check_virtual_halt(lines):

    for line in lines:

        temp = line.split("#")[0].strip()

        if ":" in temp:
            temp = temp.split(":")[1].strip()

        parts = temp.replace(",", " ").split()

        if parts == ["beq","zero","zero","0"] or parts == ["beq","x0","x0","0"]:
            return True

    print("error: missing virtual halt")
    return False

def validate_instruction(parts,line_no,labels):

    op = parts[0]


    if op in ["add","sub","sll","slt","sltu","xor","srl","or","and"]:

        if len(parts)!=4:
            print("error on line",line_no,": wrong syntax")
            return False

        rd,rs1,rs2 = parts[1],parts[2],parts[3]

        if not check_register(rd,line_no): return False
        if not check_register(rs1,line_no): return False
        if not check_register(rs2,line_no): return False

    elif op in ["addi","sltiu"]:

        if len(parts)!=4:
            print("error on line",line_no,": wrong syntax")
            return False

        rd,rs1,imm = parts[1],parts[2],parts[3]

        if not check_register(rd,line_no): return False
        if not check_register(rs1,line_no): return False
        if not check_immediate(imm,12,line_no): return False

    elif op == "lw" or op == "sw":

        if len(parts)!=3:
            print("error on line",line_no,": wrong syntax")
            return False

        reg = parts[1]
        mem = parts[2]

        if "(" not in mem or ")" not in mem:
            print("error on line",line_no,": wrong memory format")
            return False

        try:
            offset = mem.split("(")[0]
            rs1 = mem.split("(")[1].replace(")","")
        except:
            print("error on line",line_no,": wrong memory format")
            return False

        if op == "lw":
            if not check_register(reg,line_no): return False
        else:
            if not check_register(reg,line_no): return False

        if not check_register(rs1,line_no): return False
        if not check_immediate(offset,12,line_no): return False

    elif op in ["beq","bne","blt","bge","bltu","bgeu"]:

        if len(parts)!=4:
            print("error on line",line_no,": wrong syntax")
            return False

        rs1,rs2,target = parts[1],parts[2],parts[3]

        if not check_register(rs1,line_no): return False
        if not check_register(rs2,line_no): return False

    elif op in ["lui","auipc"]:

        if len(parts)!=3:
            print("error on line",line_no,": wrong syntax")
            return False

        rd,imm = parts[1],parts[2]

        if not check_register(rd,line_no): return False
        if not check_immediate(imm,20,line_no): return False

    elif op == "jal":

        if len(parts)!=3:
            print("error on line",line_no,": wrong syntax")
            return False

        rd = parts[1]

        if not check_register(rd,line_no): return False

    elif op == "jalr":

        if len(parts)!=4:
            print("error on line",line_no,": wrong syntax")
            return False

        rd,rs1,imm = parts[1],parts[2],parts[3]

        if not check_register(rd,line_no): return False
        if not check_register(rs1,line_no): return False
        if not check_immediate(imm,12,line_no): return False

    else:

        print("error on line",line_no,": invalid instruction",op)
        return False

    return True

# Main assembler logic
r_lst = {"add","sub","sll","slt","sltu","xor","srl","or","and"}
i_lst = {"addi","sltiu","jalr"}
lw_lst = {"lw"}
j_lst = {"jal"}
s_lst = {"sw"}
b_lst = {"beq","bne","blt","bge","bltu","bgeu"}
u_lst = {"lui","auipc"}

if len(sys.argv) < 3:
    print("Command: python3 Assembler.py input_file_path output_file_path")
    sys.exit()

input_file = sys.argv[1]
output_file = sys.argv[2]

readable_file = None
if len(sys.argv) > 3:
    readable_file = sys.argv[3]

try:
    with open(input_file, "r") as f:
        assembly = f.readlines()
except FileNotFoundError:
    print("Error: Input file not found.")
    sys.exit()

if not check_virtual_halt(assembly):
    sys.exit()

labels = {}
label_list = []

pc = 0
line_no = 0

for line in assembly:

    line_no += 1

    # Remove comments
    line = line.split("#")[0]

    temp_line = line.strip()

    if temp_line == "":
        continue

    if ":" in temp_line:

        label, rest = temp_line.split(":",1)
        label = label.strip()

        if not check_label_name(label, line_no):
            sys.exit()

        labels[label] = pc
        label_list.append((label,line_no))

        rest = rest.strip()

        if rest != "":
            pc += 4

    else:
        pc += 4

if not detect_duplicate_labels(label_list):
    sys.exit()

output_binary = []
pc = 0
line_no = 0


for line in assembly:

    line_no += 1

    # Remove comments
    line = line.split("#")[0]

    temp_line = line.strip()

    if temp_line == "":
        continue

    if ":" in temp_line:
        temp_line = temp_line.split(":",1)[1].strip()

        if temp_line == "":
            continue


    parts = temp_line.replace(",", " ").split()

    if len(parts) == 0:
        continue

    if not validate_instruction(parts, line_no, labels):
        sys.exit()

    op = parts[0]

    if op in r_lst:

        if len(parts) != 4:
            print(f"Error on line {line_no}: incorrect operand count")
            sys.exit()

        rd,rs1,rs2 = parts[1],parts[2],parts[3]

        binary = r_type_encoding(op,rd,rs1,rs2)

    elif op in i_lst:

        if len(parts) != 4:
            print(f"Error on line {line_no}: incorrect operand count")
            sys.exit()

        rd,rs1 = parts[1],parts[2]

        try:
            imm = int(parts[3])
        except ValueError:
            print(f"Error on line {line_no}: invalid immediate")
            sys.exit()

        binary = i_type_encoding(op,rd,rs1,imm)

    elif op in lw_lst:

        if len(parts) != 3:
            print(f"Error on line {line_no}: incorrect operand count")
            sys.exit()

        rd = parts[1]
        offset_reg = parts[2]

        binary = lw_encoding(op,rd,offset_reg)

    elif op in s_lst:

        if len(parts) != 3:
            print(f"Error on line {line_no}: incorrect operand count")
            sys.exit()

        rs2 = parts[1]
        offset_reg = parts[2]

        binary = s_type_encoding(op,rs2,offset_reg)

    elif op in b_lst:

        if len(parts) != 4:
            print(f"Error on line {line_no}: incorrect operand count")
            sys.exit()

        rs1,rs2,target = parts[1],parts[2],parts[3]

        if target in labels:
            offset = labels[target] - pc
        else:
            try:
                offset = int(target)
            except ValueError:
                print(f"Error on line {line_no}: invalid branch target '{target}'")
                sys.exit()

        binary = b_type_encoding(op,rs1,rs2,offset)

    elif op in u_lst:

        if len(parts) != 3:
            print(f"Error on line {line_no}: incorrect operand count")
            sys.exit()

        rd = parts[1]

        try:
            imm = int(parts[2])
        except ValueError:
            print(f"Error on line {line_no}: invalid immediate")
            sys.exit()

        binary = encode_u_type(op,rd,imm)

    elif op in j_lst:

        if len(parts) != 3:
            print(f"Error on line {line_no}: incorrect operand count")
            sys.exit()

        rd = parts[1]
        target = parts[2]

        if target in labels:
            target_addr = labels[target]
        else:
            try:
                target_addr = pc + int(target)
            except ValueError:
                print(f"Error on line {line_no}: invalid jump target '{target}'")
                sys.exit()

        binary = encode_j_type(rd,pc,target_addr)


    else:
        print(f"Error on line {line_no}: unknown instruction '{op}'")
        sys.exit()


    output_binary.append(binary)

    pc += 4

try:
    with open(output_file,"w") as w:
        w.write("\n".join(output_binary))

except IOError:
    print("Error writing output file.")
    sys.exit()

if readable_file:

    try:
        with open(readable_file,"w") as r:
            r.write("\n".join(output_binary))

    except IOError:
        print("Error writing readable output file.")