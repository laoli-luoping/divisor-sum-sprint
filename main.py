#!/usr/bin/env python3
"""sigma(X) for up to 128 integers below 2^62, fast.

Factor each X (trial division, deterministic 64-bit Miller-Rabin,
Brent's Pollard rho), then sigma is the product over prime powers
p^e of (p^(e+1) - 1) / (p - 1). Results are memoised.
"""
import os
import sys
from math import gcd

sys.setrecursionlimit(10000)


def _small_primes(limit=10000):
    sieve = bytearray(b"\x01") * (limit + 1)
    sieve[0:2] = b"\x00\x00"
    for i in range(2, int(limit ** 0.5) + 1):
        if sieve[i]:
            sieve[i * i :: i] = b"\x00" * len(sieve[i * i :: i])
    return [i for i in range(limit + 1) if sieve[i]]


SMALL = _small_primes()
BASES = (2, 325, 9375, 28178, 450775, 9780504, 1795265022)


def is_prime(n):
    if n < 2:
        return False
    for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if n % p == 0:
            return n == p
    d = n - 1
    r = 0
    while d % 2 == 0:
        d //= 2
        r += 1
    for a in BASES:
        a %= n
        if a == 0:
            continue
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(r - 1):
            x = (x * x) % n
            if x == n - 1:
                break
        else:
            return False
    return True


def _rho(n):
    """Brent's Pollard rho: returns a nontrivial factor of n."""
    if n % 2 == 0:
        return 2
    if n % 3 == 0:
        return 3
    c = 1
    m = 256
    while True:
        y = 2
        r = 1
        q = 1
        g = 1
        while g == 1:
            x = y
            for _ in range(r):
                y = (y * y + c) % n
            k = 0
            while k < r and g == 1:
                ys = y
                lim = r - k
                if lim > m:
                    lim = m
                for _ in range(lim):
                    y = (y * y + c) % n
                    q = q * (x - y) % n
                g = gcd(q, n)
                k += m
            r <<= 1
        if g == n:
            g = 1
            while g == 1:
                ys = (ys * ys + c) % n
                g = gcd(x - ys, n)
            if g == n:
                c += 1
                continue
        return g


def _factor_into(n, counts):
    if n == 1:
        return
    if is_prime(n):
        counts[n] = counts.get(n, 0) + 1
        return
    d = _rho(n)
    _factor_into(d, counts)
    _factor_into(n // d, counts)


_cache = {}


def sigma(x):
    """Sum of all positive divisors of x."""
    hit = _cache.get(x)
    if hit is not None:
        return hit
    n = x
    counts = {}
    for p in SMALL:
        if p * p > n:
            break
        while n % p == 0:
            counts[p] = counts.get(p, 0) + 1
            n //= p
        if n == 1:
            break
    if n > 1:
        _factor_into(n, counts)
    total = 1
    for p, e in counts.items():
        total *= (pow(p, e + 1) - 1) // (p - 1)
    _cache[x] = total
    return total


def solve_text(text):
    nums = text.split()
    if not nums:
        return ""
    t = int(nums[0])
    return "\n".join(str(sigma(int(v))) for v in nums[1 : 1 + t]) + "\n"


def main():
    args = sys.argv[1:]
    if len(args) >= 2:
        with open(args[0], "r", encoding="utf-8") as f:
            data = f.read()
        with open(args[1], "w", encoding="utf-8") as f:
            f.write(solve_text(data))
        return
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    if os.path.isdir(in_dir):
        os.makedirs(out_dir, exist_ok=True)
        for name in sorted(os.listdir(in_dir)):
            if name.endswith(".in"):
                with open(os.path.join(in_dir, name), "r", encoding="utf-8") as f:
                    data = f.read()
                with open(os.path.join(out_dir, name[:-3] + ".out"), "w", encoding="utf-8") as f:
                    f.write(solve_text(data))
        return
    sys.stdout.write(solve_text(sys.stdin.read()))


if __name__ == "__main__":
    main()
