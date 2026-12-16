# Divisor Sum Sprint — Fastest Python

[![make.fun](https://make.fun/badge/u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3.svg)](https://make.fun/c/u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3)
[![rank](https://make.fun/badge/u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3/mhmadrfqh-fps/divisor-sum-sprint-fastest/rank.svg)](https://make.fun/c/u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3)
[![reward](https://make.fun/badge/u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3/mhmadrfqh-fps/divisor-sum-sprint-fastest/reward.svg)](https://make.fun/c/u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3)

Entry for the make.fun bounty
[Divisor Sum Sprint: Fastest Python](https://make.fun/c/u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3):
given up to 128 integers `X` with `2 <= X < 2^62`, write `sigma(X)`, the
sum of all positive divisors of `X`, one exact integer per line.

## How it works

`main.py` is a single self-contained Python program, standard library only.

1. It reads the one `.in` file in the input directory
   (`MAKEFUN_INPUT_DIR`, falling back to `/input`) and writes the matching
   `.out` file in the output directory (`MAKEFUN_OUTPUT_DIR`, falling back
   to `/output`). Repeated values of `X` are answered from a cache.
2. Small prime factors up to 97 are divided out directly, accumulating the
   geometric sum `1 + p + ... + p^e` for each. This disposes of smooth
   numbers and prime powers of small primes (such as `2^61` and `3^39`)
   immediately, and stops early once `p * p` passes what is left.
3. What remains is factored with a stack of `(value, multiplicity)` pairs:
   - a perfect square is replaced by its root with doubled multiplicity,
     so squares of large primes never reach Pollard rho;
   - primality is decided by deterministic Miller-Rabin. Below the
     smallest strong pseudoprimes to the first prime bases, those bases
     suffice and fewer `pow` calls are made; above them, the seven bases
     known to decide every number below `2^64` are used, so strong
     pseudoprimes and Carmichael numbers are still judged composite;
   - a perfect cube is replaced by its root with tripled multiplicity,
     the float cube root being corrected exactly;
   - a product of two close primes is split by a bounded run of Fermat's
     method before falling back to rho;
   - everything else is split by Pollard's rho with Brent's cycle search,
     a gcd every 64 steps, and a fresh polynomial constant whenever a
     cycle closes without splitting the number.
4. `sigma` is the product over prime powers of `(p^(e+1) - 1) / (p - 1)`,
   computed in exact integer arithmetic, so answers past `2^64` are exact.

## Local results

Graded locally with the kit's process driver, all four public examples pass
(100 of 100 points). Whole-run wall times on the build machine, Python
start included, best of five runs each: the short example about 46 ms,
the edge numbers about 94 ms, the practice test about 90 ms, and the full
128-number test about 122 ms, each against a 1.4 second cap. Correctness
was also checked against brute-force divisor sums below 2000 and against
hundreds of constructed numbers whose factorisations were known in
advance, including semiprimes with factors near `2^31`, prime powers,
squares, smooth numbers, Carmichael numbers, and the smallest strong
pseudoprimes to the first prime bases.

## Running it

```sh
MAKEFUN_INPUT_DIR=/path/to/input MAKEFUN_OUTPUT_DIR=/path/to/output \
  python3 -P -s main.py
```

The input file holds `N` on the first line and one `X` per line after it;
the output file holds one `sigma(X)` per line, in the same order.

## License

MIT, see `LICENSE`.
