/* Direct forward runs at feasible B. Compares all hit counts, including nonzero counts. */
#define main originalmain
#include "../collatz-m130-k23-records/src/terras_super_ladder.c"
#undef main

static long long direct_small(int r, int B, int M) {
    long long hits = 0;
    for (uint64_t start = 1; start < (UINT64_C(1) << B); start += 2) {
        __uint128_t x = start;
        int prev = -1, runs = 0;
        for (int i = 0; i < M; ++i) {
            int bit = (int)(x & 1);
            runs += bit != prev;
            if (runs > 2*r - 1) break;
            prev = bit;
            x = bit ? (3*x+1)/2 : x/2;
        }
        hits += runs <= 2*r-1;
    }
    return hits;
}

/* Enumerate boundary positions for every word of <=3 runs. Calculate the
   starting residue with the single-odd-bit inverse sum: the jth odd bit at
   position d_j contributes -2^d_j * 3^-j. No grouped-run formula is used. */
static long long direct_r2_gmp(int B, int M) {
    mpz_t mod, inv, partial, term, residue, limit;
    mpz_inits(mod, inv, partial, term, residue, limit, NULL);
    mpz_setbit(mod, M);
    mpz_setbit(limit, B);
    mpz_set_ui(inv, 3);
    mpz_invert(inv, inv, mod);
    long long hits = 0;
    for (int k = 1; k <= M; ++k) {
        mpz_set_ui(partial, 0);
        for (int d = 0; d < k; ++d) {
            mpz_powm_ui(term, inv, d+1, mod);
            mpz_mul_2exp(term, term, d);
            mpz_sub(partial, partial, term);
        }
        /* k=M is the single all-odd run, already represented just once. */
        mpz_fdiv_r_2exp(residue, partial, M);
        hits += mpz_cmp(residue, limit) < 0;
        for (int e = 1; k+e < M; ++e) {
            mpz_set(residue, partial);
            for (int d = k+e; d < M; ++d) {
                mpz_powm_ui(term, inv, d-e+1, mod);
                mpz_mul_2exp(term, term, d);
                mpz_sub(residue, residue, term);
            }
            mpz_fdiv_r_2exp(residue, residue, M);
            hits += mpz_cmp(residue, limit) < 0;
        }
    }
    mpz_clears(mod, inv, partial, term, residue, limit, NULL);
    return hits;
}
int main(void) {
    int cases = 0;
    int bms[][2] = {{9,14},{12,19},{12,25},{16,25},{16,34},{18,38}};
    for (unsigned i = 0; i < sizeof bms/sizeof bms[0]; ++i) {
        int B = bms[i][0], M = bms[i][1];
        for (int r = 2; r <= 5; ++r) {
            long long a = direct_small(r,B,M), b = count_hits_exact(r,B,M,1);
            printf("forward r=%d B=%d M=%d direct=%lld production=%lld\n", r,B,M,a,b);
            if (a != b) return 1;
            ++cases;
        }
    }
    int big[][2] = {{58,63},{59,64},{60,65},{65,70},{84,95},{121,128},{125,133}};
    for (unsigned i = 0; i < sizeof big/sizeof big[0]; ++i) {
        int B = big[i][0], M = big[i][1];
        long long a = direct_r2_gmp(B,M), b = count_hits_exact(2,B,M,1);
        printf("bitwise-inverse r=2 B=%d M=%d direct=%lld production=%lld\n",B,M,a,b);
        if (a != b) return 1;
        ++cases;
    }
    printf("passed %d differential cases\n", cases);
    return 0;
}
