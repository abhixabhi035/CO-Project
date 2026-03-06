from .registers.registers import bin_registers

def valid_reg(register):
    return register in bin_registers

def imm_to_binary(imm, target_bits=12):
    if imm.startswith("0x"):
        imm = int(imm, 16)
    else:
        imm = int(imm)

    if imm<0:
        imm = (1 << target_bits) + imm

    imm_bin = str(format(imm, f'0{target_bits}b'))
    return imm_bin

def b_type_encoding(operation, rs1, rs2, label_offset):
    b_funcs = {
        "beq": "000", "bne": "001", "blt": "100", 
        "bge": "101", "bltu": "110", "bgeu": "111"
    }
    if operation not in b_funcs:
        return f"Error: {operation} is not a supported B-type instruction"
    if not valid_reg(rs1) or not valid_reg(rs2):
        return f"Error: Invalid register name in {operation} {rs1}, {rs2}"
    if label_offset < -4096 or label_offset > 4094:
        return f"Error: Branch offset {label_offset} out of 13-bit range"
    if label_offset % 2 != 0:
        return f"Error: Branch offset {label_offset} must be even (2-byte aligned)"
    rs1_bin = bin_registers[rs1]
    rs2_bin = bin_registers[rs2]
    imm_bin = imm_to_binary(str(label_offset), 13)
    func3 = b_funcs[operation]
    opcode = "1100011"
    return imm_bin[0] + imm_bin[2:8] + rs2_bin + rs1_bin + func3 + imm_bin[8:12] + imm_bin[1] + opcode