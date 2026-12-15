#!/usr/bin/env bash
# Extracted from the coursework server. Run with Bash and awk.
parse_population() {
    local csv=$1 output=$2 temporary
    temporary=$(mktemp) || return 1
    # CSV fields may be quoted and contain commas/doubled quotes. This is awk,
    # invoked by Bash: Python never reads the ABS CSV.
    if ! awk '
    function fields(line, a,    i,c,q,n,v) {
        n=1; q=0; v=""
        for (i=1; i<=length(line); i++) {
            c=substr(line,i,1)
            if (c=="\"") {
                if (q && substr(line,i+1,1)=="\"") {v=v "\""; i++}
                else q=!q
            } else if (c=="," && !q) {a[n++]=v; v=""}
            else v=v c
        }
        a[n]=v; return q ? -1 : n
    }
    {sub(/\r$/, ""); n=fields($0,a); if(n<0) {bad=1; next}}
    NR==1 {for(i=1;i<=n;i++) header[i]=a[i]; next}
    a[1]=="ERP_P_20" {
        found=1
        for (i=1;i<=n;i++) if (header[i] ~ /^[0-9][0-9][0-9][0-9]$/) {
            v=a[i]; gsub(/,/,"",v); gsub(/^[[:space:]]+|[[:space:]]+$/,"",v)
            if (v=="" || v==".." || v=="np" || v=="na") continue
            if (v !~ /^[0-9]+$/ || v+0<=0) {bad=1; continue}
            print header[i] "\t" v; count++
        }
    }
    END {if (!found || !count || bad) exit 1}
    ' "$csv" > "$temporary"; then
        rm -f "$temporary"
        printf 'ERROR: NSW total population series is missing or malformed.\n' >&2
        return 1
    fi
    sort -n -k1,1 "$temporary" > "$output" || { rm -f "$temporary"; return 1; }
    rm -f "$temporary"
}

if [[ ${BASH_SOURCE[0]} == "$0" ]]; then
    [[ $# == 2 && -f $1 && ! $1 -ef $2 ]] || exit 2
    parse_population "$1" "$2"
fi
