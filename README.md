# Redução modular em forma fechada para a segunda família de pentanômios de Banegas

Códigos e dados da dissertação de mestrado de **Marcos Tomaszewski**
(Programa de Pós-Graduação em Ciência da Computação, UFSC, 2026),
orientada pelo Prof. Ricardo Felipe Custódio (LabSEC/UFSC).

A segunda família de Banegas é formada pelos pentanômios

$$
f_{b,c}(x)=x^{b+2c}+x^{b+c}+x^b+x^c+1,\qquad b>c\geq 1,\quad m=b+2c.
$$

A dissertação deduz uma forma fechada para o quociente da divisão por f_{b,c}(x) e,
dela, um algoritmo de redução com exatamente 3m - c - 3 portas XOR e profundidade no
máximo floor((m-2)/(3c)) + 4. Os programas deste repositório verificam esses
resultados e geram as tabelas e exemplos do texto.

## Conteúdo

| Arquivo | O que faz | Onde aparece na dissertação |
|---|---|---|
| `codigo/verifica_forma_fechada.py` | Verificação simbólica do algoritmo de redução, da contagem de portas, da profundidade, da variante de baixa profundidade e da formulação em palavras | Cap. 9; Tab. 9.1 e 9.3; Cap. 7 |
| `codigo/compara_contaxor.py` | Comparação com a heurística Conta-XOR (membros genéricos) | Tab. 9.2 |
| `codigo/gera_tabela_membros.py` | Membros irredutíveis com 5 <= m <= 40 | Apêndice B |
| `codigo/karatsuba.py` | Produto escolar e de Karatsuba como circuitos simbólicos, com atraso composto com a redução | Tab. 8.1 e 8.2 |
| `codigo/mul19.c` | Multiplicação em F_{2^19} com f_{13,3}(x) e produto escolar | Cód. 7.1 |
| `codigo/karatsuba19.c` | Multiplicação em F_{2^19} com um nível de Karatsuba | Cód. 8.1 |
| `dados/` | Saídas dos programas, geradas por `reproduzir.sh` | |

## Como reproduzir

Requisitos: Python 3.8 ou superior e um compilador C (GCC ou Clang). Não há
dependências externas.

```sh
sh reproduzir.sh
```

A execução completa pode levar alguns minutos e sobrescreve os arquivos em `dados/`.
Para usar outro compilador, execute `CC=clang sh reproduzir.sh`.

Ou cada programa isoladamente, dentro de `codigo/`:

    python3 verifica_forma_fechada.py 300
    python3 compara_contaxor.py 60
    python3 gera_tabela_membros.py 40
    python3 karatsuba.py
    gcc -O2 mul19.c -o mul19 && ./mul19
    gcc -O2 karatsuba19.c -o karatsuba19 && ./karatsuba19

## Verificação rápida

```sh
sh verificar.sh
```

A verificação rápida executa os testes simbólicos até grau 30, reproduz a
comparação Conta-XOR até grau 60, a tabela de irredutíveis até grau 40 e os
exemplos de Karatsuba e C. As saídas são comparadas com os dados versionados
(exceto a verificação de grau 30, que usa um intervalo menor). O GitHub Actions
executa essa verificação automaticamente em pushes e pull requests.

Os programas Python usam `assert` para verificar identidades; não execute com
`python -O`. Os exemplos em C pressupõem operandos de 19 bits. As contagens de
portas e profundidades são métricas de circuitos, não medições de tempo de CPU.
Este repositório é material de pesquisa, não uma biblioteca criptográfica de produção.

## Como citar

TOMASZEWSKI, Marcos. **Redução modular em forma fechada para a segunda família de
pentanômios de Banegas**. 2026. Dissertação (Mestrado em Ciência da Computação),
Universidade Federal de Santa Catarina, Florianópolis, 2026.

Os resultados também fazem parte do artigo: TOMASZEWSKI, M.; CUSTÓDIO, R.;
BANEGAS, G.; PANARIO, D. *Efficient closed-form reduction for Banegas' second family
of pentanomials*. Submetido ao IEEE Access, 2026.

## Licença

MIT (ver `LICENSE`).
