import re
from registers.registers import bin_registers

def check_register(reg,line_no):
    if reg not in bin_registers:
        print("error on line",line_no,": invalid register",reg)
        return False
    return True

def check_immediate(value,bits,line_no):

    try:
        if value.startswith("0x"):
            num=int(value,16)
        else:
            num=int(value)
    except:
        print("error on line",line_no,": invalid immediate",value)
        return False

    low=-(2**(bits-1))
    high=(2**(bits-1))-1

    if num<low or num>high:
        print("error on line",line_no,": immediate out of range")
        return False

    return True

def check_label_name(label,line_no):

    pattern='^[A-Za-z][A-Za-z0-9_]*$'

    if not re.match(pattern,label):
        print("error on line",line_no,": invalid label",label)
        return False

    return True

def parse_offset_register(text,line_no):

    if "(" not in text or ")" not in text:
        print("error on line",line_no,": wrong memory format")
        return None,None

    parts=text.split("(")

    offset=parts[0]
    reg=parts[1].replace(")","")

    return offset.strip(),reg.strip()

def detect_duplicate_labels(label_list):

    seen=set()

    for label,line_no in label_list:

        if label in seen:
            print("error on line",line_no,": duplicate label",label)
            return False

        seen.add(label)

    return True

def check_virtual_halt(lines):

    if len(lines)==0:
        print("error: empty program")
        return False

    last=lines[-1].strip()

    if ":" in last:
        last=last.split(":")[1].strip()

    if last!="beq zero,zero,0":
        print("error: missing virtual halt")
        return False

    return True

def validate_instruction(parts,line_no,labels):

    op=parts[0]

    if op in ["add","sub","sll","slt","sltu","xor","srl","or","and"]:

        if len(parts)!=4:
            print("error on line",line_no,": wrong syntax")
            return False

        rd,rs1,rs2=parts[1],parts[2],parts[3]

        if not check_register(rd,line_no): return False
        if not check_register(rs1,line_no): return False
        if not check_register(rs2,line_no): return False


    elif op in ["addi","sltiu"]:

        if len(parts)!=4:
            print("error on line",line_no,": wrong syntax")
            return False

        rd,rs1,imm=parts[1],parts[2],parts[3]

        if not check_register(rd,line_no): return False
        if not check_register(rs1,line_no): return False
        if not check_immediate(imm,12,line_no): return False

    elif op=="lw":

        if len(parts)!=3:
            print("error on line",line_no,": wrong syntax")
            return False

        rd=parts[1]

        offset,rs1=parse_offset_register(parts[2],line_no)

        if offset is None: return False

        if not check_register(rd,line_no): return False
        if not check_register(rs1,line_no): return False
        if not check_immediate(offset,12,line_no): return False

    elif op=="sw":

        if len(parts)!=3:
            print("error on line",line_no,": wrong syntax")
            return False

        rs2=parts[1]

        offset,rs1=parse_offset_register(parts[2],line_no)

        if offset is None: return False

        if not check_register(rs2,line_no): return False
        if not check_register(rs1,line_no): return False
        if not check_immediate(offset,12,line_no): return False


    elif op=="jalr":

        if len(parts)!=4:
            print("error on line",line_no,": wrong syntax")
            return False

        rd,rs1,imm=parts[1],parts[2],parts[3]

        if not check_register(rd,line_no): return False
        if not check_register(rs1,line_no): return False
        if not check_immediate(imm,12,line_no): return False

    elif op in ["beq","bne","blt","bge","bltu","bgeu"]:

        if len(parts)!=4:
            print("error on line",line_no,": wrong syntax")
            return False

        rs1,rs2,target=parts[1],parts[2],parts[3]

        if not check_register(rs1,line_no): return False
        if not check_register(rs2,line_no): return False

        if target in labels:
            if not check_label_name(target,line_no): return False
        else:
            if not check_immediate(target,12,line_no): return False

    elif op in ["lui","auipc"]:

        if len(parts)!=3:
            print("error on line",line_no,": wrong syntax")
            return False

        rd,imm=parts[1],parts[2]

        if not check_register(rd,line_no): return False
        if not check_immediate(imm,20,line_no): return False

    elif op=="jal":

        if len(parts)!=3:
            print("error on line",line_no,": wrong syntax")
            return False

        rd,target=parts[1],parts[2]

        if not check_register(rd,line_no): return False

        if target in labels:
            if not check_label_name(target,line_no): return False
        else:
            if not check_immediate(target,20,line_no): return False

    else:

        print("error on line",line_no,": invalid instruction",op)
        return False

    return True
