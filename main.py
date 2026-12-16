import os
from math import gcd, isqrt

_SMALL = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47,
          53, 59, 61, 67, 71, 73, 79, 83, 89, 97)
_BASES = (2, 325, 9375, 28178, 450775, 9780504, 1795265022)


def is_prime(m):
    """Deterministic Miller-Rabin for m < 2**64; m odd and > 2.

    Smaller m needs fewer bases: the thresholds are the smallest strong
    pseudoprimes to the first prime bases, so below each threshold those
    bases decide primality; above the largest, the seven bases known to
    decide every number below 2**64 are used.
    """
    if m < 1373653:
        bases = (2, 3)
    elif m < 25326001:
        bases = (2, 3, 5)
    elif m < 3215031751:
        bases = (2, 3, 5, 7)
    elif m < 2152302898747:
        bases = (2, 3, 5, 7, 11)
    elif m < 3474749660383:
        bases = (2, 3, 5, 7, 11, 13)
    elif m < 341550071728321:
        bases = (2, 3, 5, 7, 11, 13, 17)
    else:
        bases = _BASES
    d = m - 1
    s = (d & -d).bit_length() - 1
    d >>= s
    for a in bases:
        if a >= m:
            a %= m
            if a == 0:
                continue
        x = pow(a, d, m)
        if x == 1 or x == m - 1:
            continue
        for _ in range(s - 1):
            x = x * x % m
            if x == m - 1:
                break
        else:
            return False
    return True


def pollard(n):
    """Brent's Pollard rho; n odd composite, returns a nontrivial factor."""
    c = 1
    y = 2
    while True:
        r = 1
        g = 1
        x = y
        ys = y
        while g == 1:
            x = y
            for _ in range(r):
                y = (y * y + c) % n
            k = 0
            while k < r and g == 1:
                ys = y
                lim = r - k
                if lim > 64:
                    lim = 64
                q = 1
                for _ in range(lim):
                    y = (y * y + c) % n
                    q = q * (x - y) % n
                g = gcd(q, n)
                k += 64
            r <<= 1
        if g == n:
            g = 1
            while g == 1:
                ys = (ys * ys + c) % n
                g = gcd(x - ys, n)
        if g != n:
            return g
        # Cycle closed without splitting n: retry another polynomial.
        c += 1
        y = 2 + c


def sigma(n):
    result = 1
    for p in _SMALL:
        if n == 1:
            return result
        if p * p > n:
            return result * (n + 1)
        if n % p == 0:
            term = 1
            total = 1
            while n % p == 0:
                n //= p
                term *= p
                total += term
            result *= total
    if n == 1:
        return result
    factors = {}
    stack = [(n, 1)]
    while stack:
        m, mult = stack.pop()
        if m == 1:
            continue
        r = isqrt(m)
        if r * r == m:
            stack.append((r, mult * 2))
            continue
        if is_prime(m):
            factors[m] = factors.get(m, 0) + mult
            continue
        # A perfect cube (a prime cubed, say) splits at once; the float
        # cube root is within a step or two, corrected exactly below.
        r = round(m ** (1 / 3))
        while r * r * r < m:
            r += 1
        while r * r * r > m:
            r -= 1
        if r * r * r == m:
            stack.append((r, mult * 3))
            continue
        # A product of two close primes splits by Fermat's method in a
        # few steps where Pollard rho would need tens of thousands; try
        # a bounded number of steps before falling back to rho.
        if m > 1 << 44:
            a = isqrt(m) + 1
            b2 = a * a - m
            for _ in range(32):
                b = isqrt(b2)
                if b * b == b2:
                    stack.append((a - b, mult))
                    stack.append((a + b, mult))
                    break
                b2 += 2 * a + 1
                a += 1
            else:
                d = pollard(m)
                stack.append((d, mult))
                stack.append((m // d, mult))
            continue
        d = pollard(m)
        stack.append((d, mult))
        stack.append((m // d, mult))
    for p, e in factors.items():
        if e == 1:
            result *= p + 1
        else:
            result *= (pow(p, e + 1) - 1) // (p - 1)
    return result


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    name = None
    for entry in os.listdir(in_dir):
        if entry.endswith(".in"):
            name = entry
            break
    with open(os.path.join(in_dir, name), "rb") as fh:
        nums = list(map(int, fh.read().split()))
    cache = {}
    lines = []
    for x in nums[1:1 + nums[0]]:
        v = cache.get(x)
        if v is None:
            v = sigma(x)
            cache[x] = v
        lines.append(str(v))
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, name[:-3] + ".out"), "w") as fh:
        fh.write("\n".join(lines))
        fh.write("\n")


if __name__ == "__main__":
    main()
