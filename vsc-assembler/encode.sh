#!/usr/bin/env bash
# Focused instruction encoder adapted from the VSC assembler.
# Input here contains instructions only, without the static-data section.
set -eu
[[ $# == 2 ]] || { echo 'usage: bash encode.sh INPUT OUTPUT' >&2; exit 2; }
input=$1
output=$2
[[ -f $input && ! -d $output && ! $input -ef $output ]] || exit 2
fail() { echo "Line $line_number: $1" >&2; exit 1; }
line_number=0
found_quit=0
bytes=()
while IFS= read -r instruction || [[ -n $instruction ]]; do
    line_number=$((line_number + 1))
    instruction=${instruction%$'\r'}
    (( !found_quit )) || fail 'Unexpected instruction after QUIT'
    (( line_number <= 100 )) || fail 'Too many instructions'
    if [[ $instruction == QUIT,0,0 ]]; then
        bytes+=(32 0)
        found_quit=1
        continue
    fi
    if [[ ! $instruction =~ ^(LOAD|STORE|ADD|SUB|PRINT),([0-3]),([0-9]{1,3})$ ]]; then
        fail "Line $line_number is not a valid VSC instruction: $instruction"
    fi

    mnemonic=${BASH_REMATCH[1]}
    register_text=${BASH_REMATCH[2]}
    address_text=${BASH_REMATCH[3]}
    register=$((10#$register_text))
    address=$((10#$address_text))

    if (( address < 0 || address > 255 )); then
        fail "Line $line_number memory address must be in the range 0..255."
    fi

    case $mnemonic in
        LOAD)  opcode=1 ;;
        STORE) opcode=2 ;;
        ADD)   opcode=3 ;;
        SUB)   opcode=4 ;;
        PRINT)
            opcode=9
            if (( address != 0 )); then
                fail "Line $line_number PRINT must use memory field 0."
            fi
            ;;
        *)
            fail "Internal assembler error while decoding line $line_number."
            ;;
    esac

    first_byte=$((opcode * 4 + register))
    bytes[${#bytes[@]}]=$first_byte
    bytes[${#bytes[@]}]=$address
done < "$input"
(( found_quit )) || fail 'Missing QUIT'
temp_output=$(mktemp -- "${output}.tmp.XXXXXX")
trap 'rm -f -- "$temp_output"' EXIT
for byte in "${bytes[@]}"; do
    printf -v octal '%03o' "$byte"
    printf '%b' "\\$octal"
done > "$temp_output"
mv -f -- "$temp_output" "$output"
