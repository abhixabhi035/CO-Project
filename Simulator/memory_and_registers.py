import sys

# memory and register setup

# 32 genereal purpose registers, starts with 0
registers=[0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0]
# stack pointer (x2/sp) initialised as per spec
registers[2]=0x0000017C

# program memory : 0x00000000 - 0x000000FF
# stack memory : 0x00000100 - 0x0000017F
# data memory : 0x00010000 - 0x0001007F
program_memory={} 
data_memory={}
stack_memory={}

# prefill data memory with zeros (all 32 locations)
for i in range(32):
    data_memory[0x00010000+i*4]=0

# helper functions

'''write to registers to rd, keeping it 32 bit unsigned.
   x0 is handwired to 0 and is never written.'''

def write_reg(rd,value):
    if rd!=0:
        registers[rd]=value & 0xFFFFFFFF

'''interpret "value" (unsigned,"bits" wide) as a signed integer.'''

def sign_extend(value,bits):
    if value>=(1<<(bits-1)):
        value-=(1<<bits)
    return value

'''reinterpret a 32 bit unsigned value as signed.'''
def to_signed32(value):
    return sign_extend(value & 0xFFFFFFFF,32)

'''read a 32 bit word from the correct memory region.'''

def read_memory(address):
    address=address & 0xFFFFFFFF
    if 0x00010000<=address<=0x0001007F:
        return data_memory.get(address,0)
    elif 0x00000100<=address<=0x0000017F:
        return stack_memory.get(address,0)
    else:
        raise ValueError(f"illegal memory read at address {hex(address)}")

'''write a 32 bit word to the correct memory region.'''

def write_memory(address,value):
    address=address & 0xFFFFFFFF
    value=value & 0xFFFFFFFF
    if 0x00010000<=address<=0x0001007F:
        data_memory[address]=value
    elif 0x00000100<=address<=0x0000017F:
        stack_memory[address]=value
    else:
        raise ValueError(f"illegal memory write at address{hex(address)}")

# output function

'''print one trace line after every instruction:
    <pc-32bit> <x0-32bit> <x1-32vit>....<x31-32bit>
   all values in binary,seperated by spaces.'''

def print_state(pc,out_file):
    pc_bin=format(pc,"032b")
    reg_str=' '.join(format(r & 0xFFFFFFFF,'032b')for r in registers)
    out_file.write(pc_bin+' '+reg_str+'\n')

'''print all 32 data-memory locations after virtual halt.
   format: 0x<hex_address>:<32-bit binary value>.'''
def print_memory(out_file):
    for i in range(32):
        addr=0x00010000+i*4
        val=data_memory.get(addr,0) & 0xFFFFFFFF
        out_file.write(f"{hex(addr)}:{format(val,'032b')}\n")

# virtual halt detector

'''virtual halt= beq zero, zero, 0
   opcode = 1100011 (B-type)
   funct3 = 000 (beq)
   rs1 = 00000 (x0)
   rs2 = 00000 (x0)
   all immediate bits = 0 -> full instruction = 32 zeros'''

def is_virtual_halt(instr):
    opcode = instr[25:32]
    funct3 = instr[17:20]
    rs1 = instr[12:17]
    rs2 = instr[7:12]
    imm_hi = instr[0:7]
    imm_lo = instr[20:25]
    return (opcode == "1100011" and funct3 =="000" and 
            rs1 == "00000" and rs2 == "00000" and
            imm_hi == "0000000" and imm_lo == "00000")
