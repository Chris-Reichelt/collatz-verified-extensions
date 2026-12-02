"""Exercise the production sampled C loop on deliberately positive 52-bit windows."""
from pathlib import Path
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent
B = 300
M = B + 52
HARNESS = r'''
#include <gmp.h>
#include <stdio.h>
static mpz_t seed;
static int seeded_inverse(mpz_ptr result, mpz_srcptr input, mpz_srcptr modulus) {
    /* Override initialization only for the first block; preserve all other code. */
    if (mpz_sizeinbase(modulus, 2) == 352) {
        mpz_mod(result, seed, modulus);
        return 1;
    }
    return mpz_invert(result, input, modulus);
}
#undef mpz_invert
#define mpz_invert seeded_inverse
#define main original_main
#include "sampled_r2.c"
#undef main
int main(int argc, char **argv) {
    if (argc != 2 || mpz_init_set_str(seed, argv[1], 16) != 0) return 2;
    printf("%lld\n", count(300, 352, 1));
    mpz_clear(seed);
    return 0;
}
'''


def reference(seed):
    # First block starts at k=1 and ends before 1+floor(B/16).
    first_stop = 1+B//16
    total = 0
    for k in range(1,B+1):
        N = M-k
        mod = 1<<N
        if k < first_stop:
            z = seed*pow(3, 1-k, mod) % mod
        else:
            z = pow(3, -k, mod)
        limit = 1<<(B-k)
        total += z <= limit
        for s in range(1,N):
            total += z*(1-(1<<s)) % mod <= limit
    return total


def seeds():
    b = B-1
    widthmask = (1<<52)-1
    for q in (128,160):
        for d in range(32):
            p = q-d
            s = b-p
            for borrow in (0,1):
                # Include subtraction wraparound and ordinary nonzero targets.
                target = 0 if d%2 == 0 else 0x8d0c21a75316b
                middle = (target-borrow) & widthmask
                z = 1 | (target<<b) | (middle<<p) | ((1-borrow)<<(b-1)) | (borrow<<(p-1))
                assert 0 < z*(1-(1<<s)) % (1<<(M-1)) <= 1<<b
                assert ((z << s) % (1<<b) > z % (1<<b)) == bool(borrow)
                yield z


with tempfile.TemporaryDirectory() as directory:
    root = Path(directory)
    (root/'harness.c').write_text(HARNESS)
    exe = root/'harness'
    subprocess.run(['gcc','-O3','-Wall','-Wextra','-fopenmp','-I',str(HERE),
                    str(root/'harness.c'),'-lgmp','-o',str(exe)], check=True)
    for seed in seeds():
        expected = reference(seed)
        got = int(subprocess.check_output([exe, format(seed,'x')], text=True))
        if not 0 < expected == got:
            raise RuntimeError((expected,got))
print('PASS 128 synthetic positive width-52 cases, 32 alignment offsets x 2 sample lanes x 2 borrow states')
print('Each matched a completely enumerated direct modular reference. Inputs use synthetic first-block seeds.')
