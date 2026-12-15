# VSC assembler in Bash

I translated text instructions into binary bytes. The assembler validates arguments, instruction syntax and operand ranges before writing output.

## Failure case
If the last line is malformed, a previous valid binary should survive. The script validates the full input and stages output in a temporary file before replacing the target. It also handles CRLF line endings and a final line without a newline.
