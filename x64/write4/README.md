# Challenge: write4 (64-bit)

## 1. Challenge Objective
The primary goal of this challenge is to execute `print_file("flag.txt")`. However, unlike previous challenges, the string `"flag.txt"` is nowhere to be found within the binary. We must utilize Return-Oriented Programming to manually inject this string into the process's memory before calling the target function.

## 2. Vulnerability & Mechanics
A classic buffer overflow exists, requiring 40 bytes of padding to hijack the execution flow. Since we need to perform an arbitrary memory write, we require a "Write-What-Where" primitive. 

By analyzing the binary with `readelf`, we identified the `.data` section as a stable, writable memory segment. Next, using `ROPgadget`, we extracted the necessary instructions to control registers and perform the memory write operation.

## 3. Gadget Harvesting
* **Writable Segment**: `.data` section (`__data_start`)
* **Target Function**: `print_file` (PLT entry)
* **Write Primitive Gadget**: `mov qword ptr [r14], r15 ; ret`
* **Register Control Gadget**: `pop r14 ; pop r15 ; ret`
* **Argument Passing Gadget**: `pop rdi ; ret`

## 4. The Stack Alignment Trap
During the initial exploit execution, the program crashed with an `EOF` error just before printing the flag. This occurred because modern 64-bit Ubuntu GLIBC environments enforce strict 16-byte stack alignment when executing SSE instructions (such as `movaps`) inside functions like `system()`. 

To resolve this, a simple `ret` gadget was dynamically located using `pwntools` and injected into the payload right before the final function call. This acts as a stack pointer (`RSP`) realignment mechanism, adding an 8-byte shift to satisfy the execution environment.

## 5. Exploit Chain Construction
The final ROP chain is constructed in two distinct phases:

### Phase 1: Memory Injection
We first load the address of the `.data` section into `R14` and the byte string `b"flag.txt"` into `R15`. We then execute the `mov` gadget, which dereferences `R14` and writes the 8-byte string from `R15` into the `.data` section.

### Phase 2: Function Execution
Following the 64-bit calling convention, we pop the address of the `.data` section (which now holds our string) into the `RDI` register. A `ret` gadget is executed to fix stack alignment, and finally, we return to the `print_file` function, which reads the argument and prints the flag.
