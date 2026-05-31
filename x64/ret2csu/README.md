# Challenge: ret2csu (64-bit)

## 1. Challenge Objective
The goal is to call the `ret2win` function and successfully pass three specific 64-bit parameters via the standard x86_64 calling convention (`RDI`, `RSI`, `RDX`). However, the binary strictly lacks a `pop rdx` gadget, making traditional ROP chaining impossible.

## 2. Universal ROP Mechanics (ret2csu)
To overcome the missing gadget, we leverage the universal gadgets inherent to the `__libc_csu_init` function found in dynamically linked GCC binaries.

* **Gadget 1 (`0x40069a`)**: Pops sequential stack values into `RBX`, `RBP`, `R12`, `R13`, `R14`, and `R15`.
* **Gadget 2 (`0x400680`)**: Moves values from `R15`, `R14`, and `R13d` into the argument registers `RDX`, `RSI`, and `EDI`, followed by a dummy call: `call qword ptr [r12+rbx*8]`.

## 3. The Three Execution Traps (And How We Bypassed Them)

### Trap 1: The 32-bit Truncation Trap
Gadget 2 uses the instruction `mov edi, r13d`. This truncates the 64-bit value passed for the first argument into a 32-bit integer. Relying on Gadget 2 for `RDI` results in an `Incorrect parameters` validation failure. 
* **Bypass**: We only use the CSU gadgets to populate `RSI` and `RDX`. We append a dedicated `pop rdi ; ret` gadget *after* the CSU chain finishes to cleanly load the full 64-bit argument.

### Trap 2: The Register Clobbering Trap
Gadget 2 forces a dummy `call`. If a standard initialization pointer (like `__init_array_start`) is used, modern Ubuntu setups execute functions that inherently utilize and clobber the `RDX` register, destroying the third argument before it reaches the target.
* **Bypass**: We target `_fini` instead of `_init`. The `_fini` function is incredibly minimal and executes a clean return without interfering with the parameter registers.

### Trap 3: The Unmapped Memory Trap (SIGSEGV)
Naively searching the ELF binary for a pointer to `_fini` often yields addresses in sections like `.symtab`. These sections are strictly file-based and are **unmapped** during runtime execution. When `call [r12]` attempts to dereference an unmapped address or a null pointer (`0x0`), it triggers a Segmentation Fault (`SIGSEGV`).
* **Bypass**: We implemented a dynamic memory scanner in our exploit script. It specifically iterates through ELF sections flagged with `SHF_ALLOC` (guaranteed to be mapped in memory at runtime). It successfully extracted a valid, memory-mapped pointer to `_fini` from the `.dynsym` section (`0x4003b0`).

## 4. Exploit Chain Construction
The final payload is constructed in distinct sequential phases:

1. **Populate RSI and RDX**: Execute Gadget 1 to load `arg2` into `R14` and `arg3` into `R15`. Set `RBX=0`, `RBP=1`, and assign `R12` to our dynamically found, safe `_fini` memory-mapped pointer.
2. **Execute Assignment**: Gadget 2 transfers the arguments and successfully executes the safe dummy call without crashing or clobbering.
3. **Junk Slide**: 56 bytes of padding absorb the stack adjustments (`add rsp, 8` and six `pop` instructions) at the end of Gadget 2.
4. **Pop RDI Correction**: A dedicated `pop rdi ; ret` loads the full 64-bit `arg1`.
5. **Execution**: The execution successfully drops into `ret2win` with perfectly intact parameters, printing the flag.