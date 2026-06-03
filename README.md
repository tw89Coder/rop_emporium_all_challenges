# ROP Emporium Challenges - Exploit Framework & Writeups

This repository contains verified exploit scripts (`*.py`) and comprehensive writeups (`*.md`) for the binary security challenges hosted at ROP Emporium.

This project is submitted as the Final Report for the **Secure Programming (SecProg)** course at **National Sun Yat-sen University (NSYSU)**, June 2026.

---

## 1. Directory Structure

* `x64/` - 64-bit Intel/AMD environment challenges (Primary focus, e.g., `write4`, `ret2csu`)
* `x86/` - 32-bit Intel/AMD environment challenges
* `armv5/` - 32-bit ARM environment challenges
* `mipsel/` - MIPS Little-Endian environment challenges

> **Note on Binaries:** To comply with copyright guidelines and keep this repository lightweight, the original challenge binaries and dynamic libraries are excluded via `.gitignore`. Follow the instructions below to set up the runtime environment.

---

## 2. Environment Setup & Requirements

To install dependencies and execute the prototype exploit system, follow these steps on a Linux environment (Ubuntu 20.04/22.04 LTS recommended).

### Step 1: Install System Dependencies & Tools
Ensure Python 3, `pip`, and the necessary reverse-engineering tools (`radare2`) are installed:
```bash
sudo apt update
sudo apt install -y python3 python3-pip python3-dev git radare2

```

### Step 2: Install Python Packages (pwntools)

Our exploit suite leverages the `pwntools` framework to control binary processes and orchestrate ROP logic dynamically:

```bash
pip3 install pwntools

```

---

## 3. How to Fetch Challenge Binaries

Since the executable binaries are hosted externally by the original author, you must fetch and place the respective target binaries into their corresponding directories before running the scripts.

For example, to setup the **`ret2csu`** challenge environment:

```bash
# 1. Navigate to the target directory
cd x64/ret2csu/

# 2. Download the official challenge package directly from ROP Emporium
wget [https://ropemporium.com/binary/ret2csu.zip](https://ropemporium.com/binary/ret2csu.zip)

# 3. Extract the target binary and corresponding shared library
unzip ret2csu.zip

# 4. Clean up the compressed archive
rm ret2csu.zip

# 5. Grant execution permissions to the main challenge binary
chmod +x ret2csu

```

---

## 4. How to Run the Exploits

Once the dependencies are installed and the target binary is placed in its folder, you can initiate the automated exploit script.

Each exploit script (`solve.py`) integrates dynamic binary analysis (e.g., searching ELF allocation headers via `SHF_ALLOC` in `.dynsym`) to dynamically construct the ROP payload.

### Running the `ret2csu` Exploit:

```bash
cd x64/ret2csu/
python3 solve.py

```

### Expected Output

Upon successful execution, the script will weaponize the `__libc_csu_init` universal gadgets, bypass alignment constraints, hijack control flow, and print the target flag:

```bash
[+] Starting local process './ret2csu': pid 62940
[+] Found MAPPED pointer to _fini in .dynsym at: 0x4003b0
[*] Loaded 13 cached gadgets for './ret2csu'
[*] Switching to interactive mode
Thank you!
ROPE{a_placeholder_32byte_flag!}

```