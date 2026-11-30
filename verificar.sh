#!/bin/sh
# Verificação rápida sem alterar os dados versionados.
set -eu
cd "$(dirname "$0")/codigo"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
trap 'exit 1' HUP INT TERM
unset PYTHONOPTIMIZE
export PYTHONDONTWRITEBYTECODE=1
python3 verifica_forma_fechada.py 30 > "$tmp/verificacao.txt"
python3 compara_contaxor.py 60 > "$tmp/comparacao_contaxor_m60.txt"
python3 gera_tabela_membros.py 40 > "$tmp/membros_irredutiveis_m40.tex"
python3 karatsuba.py > "$tmp/karatsuba.txt"
for nome in mul19 karatsuba19; do
    "${CC:-cc}" -std=c99 -O2 -Wall -Wextra -Wpedantic -Werror -o "$tmp/$nome" "$nome.c"
    "$tmp/$nome" > "$tmp/$nome.txt"
done
for nome in comparacao_contaxor_m60.txt membros_irredutiveis_m40.tex karatsuba.txt mul19.txt karatsuba19.txt; do
    diff -u "../dados/$nome" "$tmp/$nome"
done
echo "Verificação concluída com sucesso."
