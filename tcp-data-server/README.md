# TCP data server · from CSV to chart

[Original parser extract](population.sh) · [Input fixture](example.csv) · [Loopback demonstration](preview.py)

My coursework server used Bash and socat to answer data requests. The public extract parses the NSW population series with awk. It recognises quoted commas, escaped quotes and missing values, then orders observations by year. It expects one record per line. The source submission acknowledged AI assistance.

```bash
bash population.sh example.csv series.tsv
cat series.tsv
python preview.py
```

The synthetic CSV returns 1090 for 2021 and 1210 for 2023. The example skips the unavailable 2022 value.

## Check a binary response

A stray diagnostic on standard output can corrupt the image. The original server separated logs from response bytes. The standalone Python preview uses a status byte and a four-byte length, then verifies that the saved image survives a local TCP round trip. It does not download live data.

![NSW population chart from the coursework server](population.png)
