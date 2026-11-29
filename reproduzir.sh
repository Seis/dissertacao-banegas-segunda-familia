#!/bin/sh
# Reproduz os resultados da dissertação. Requer Python 3 e um compilador C.
set -eu
cd "$(dirname "$0")/codigo"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
trap 'exit 1' HUP INT TERM
unset PYTHONOPTIMIZE
export PYTHONDONTWRITEBYTECODE=1
mkdir -p ../dados
python3 verifica_forma_fechada.py 300 > "$tmp/verificacao_m300.txt"
python3 compara_contaxor.py 60 > "$tmp/comparacao_contaxor_m60.txt"
python3 gera_tabela_membros.py 40 > "$tmp/membros_irredutiveis_m40.tex"
python3 karatsuba.py > "$tmp/karatsuba.txt"
"${CC:-cc}" -std=c99 -O2 -Wall -Wextra -o "$tmp/mul19" mul19.c
"$tmp/mul19" > "$tmp/mul19.txt"
"${CC:-cc}" -std=c99 -O2 -Wall -Wextra -o "$tmp/k19" karatsuba19.c
"$tmp/k19" > "$tmp/karatsuba19.txt"
cp "$tmp"/*.txt "$tmp"/*.tex ../dados/
echo "Resultados gravados em dados/."
