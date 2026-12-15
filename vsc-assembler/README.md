# VSC · encoding instructions in Bash

[Instruction encoder](encode.sh) · [Example program](example.vsc)

This extract focuses on the translation step from my assembler. It takes instructions without the coursework static-data header. Each instruction occupies two bytes. The first combines the opcode and a two-bit register. The second holds the address.

```bash
bash encode.sh example.vsc example.bin
od -An -tx1 example.bin
```

Expected bytes are `05 07 0d 08 25 00 20 00`. For example, ADD with register 1 encodes as 3 × 4 + 1 = 13, or 0d in hex.

The portfolio version fixes premature removal of old output. It validates the complete stream before writing a temporary file and replacing the destination. Tests cover CRLF, a missing final newline, invalid operands and preserving the previous binary on failure.
