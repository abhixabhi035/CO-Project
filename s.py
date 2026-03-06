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

def lw_format_decoder(rs1_offset):
    rs1_offset = rs1_offset.replace(" ", "")
    offset, base = rs1_offset.split('(', 1)
    rs1_part = base.rstrip(')')
    return offset, rs1_part

def s_type_encoding(operation, rs2, rs1_offset):
    if operation != "sw":
        return f"Error: {operation} is not a supported S-type instruction"
    offset, rs1 = lw_format_decoder(rs1_offset)
    if not valid_reg(rs1) or not valid_reg(rs2):
        return f"Error: Invalid register name in {operation} {rs2}, {rs1_offset}"
    try:
        imm_val = int(offset)
        if imm_val < -2048 or imm_val > 2047:
            return f"Error: Immediate {imm_val} out of 12-bit range (-2048 to 2047)"
    except ValueError:
        return f"Error: Offset '{offset}' must be a number"
    rs2_bin = bin_registers[rs2]
    rs1_bin = bin_registers[rs1]
    imm_bin = imm_to_binary(offset, 12)
    
    return imm_bin[0:7] + rs2_bin + rs1_bin + "010" + imm_bin[7:12] + "0100011"