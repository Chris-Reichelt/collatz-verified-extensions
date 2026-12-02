#define main originalmain
#include "../collatz-m130-k23-records/src/terras_super_ladder.c"
#undef main
#include <sys/resource.h>
#include <errno.h>
typedef struct { int r, B, M, Bn; } Step;
static const Step lad81[] = {
    {5, 81, 120, 144}, {5, 144, 188, 247}, {5, 247, 298, 414},
    {4, 414, 459, 677}, {4, 677, 724, 1095}, {4, 1095, 1146, 1760},
    {3, 1760, 1800, 2809}, {3, 2809, 2851, 4472}, {3, 4472, 4518, 7111},
    {3, 7111, 7158, 11294}, {3, 11294, 11344, 17926},
    {2, 17926, 17952, 28425}, {2, 28425, 28454, 45067}, {2, 45067, 45098, 71445},
    {2, 71445, 71479, 113255}, {2, 113255, 113285, 179520}, {2, 179520, 179555, 284550},
    {2, 284550, 284585, 451019}, {2, 451019, 451055, 714867}, {2, 714867, 714906, 1133058}
};

int main(int argc, char **argv) {
    if (argc != 3) {
        fprintf(stderr, "Usage: %s row_1_to_20 threads_1_to_4\n", argv[0]);
        return 2;
    }
    char *end;
    long row = strtol(argv[1], &end, 10);
    if (*end || row < 1 || row > 20) return 2;
    long threads = strtol(argv[2], &end, 10);
    if (*end || threads < 1 || threads > 4) return 2;
    Step s = lad81[row-1];
    printf("start row=%ld r=%d B=%d M=%d Bnext=%d threads=%ld\n", row, s.r, s.B, s.M, s.Bn, threads);
    fflush(stdout);
    double start = omp_get_wtime();
    long long hits = count_hits_exact(s.r, s.B, s.M, (int)threads);
    struct rusage usage;
    if (getrusage(RUSAGE_SELF, &usage)) { perror("getrusage"); return 2; }
    printf("done row=%ld hits=%lld elapsed_s=%.6f maxrss_kib=%ld\n", row, hits, omp_get_wtime()-start, usage.ru_maxrss);
    return hits != 0;
}
