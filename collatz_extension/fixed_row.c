/* Run a fixed prefix query with the reviewed upstream counter. */
#define main upstream_main
#include "../collatz-m130-k23-records/src/terras_super_ladder.c"
#undef main
#include <errno.h>
#include <limits.h>
#include <sys/resource.h>

static int read_integer(const char *s, int *out) {
    char *end;
    errno = 0;
    long n = strtol(s, &end, 10);
    if (errno || end == s || *end || n < 1 || n > INT_MAX - 64) return 0;
    *out = (int)n;
    return 1;
}

int main(int argc, char **argv) {
    int r, B, M, threads;
    if (argc != 5 || !read_integer(argv[1], &r) || !read_integer(argv[2], &B)
        || !read_integer(argv[3], &M) || !read_integer(argv[4], &threads)
        || r < 2 || r > 5 || B >= M || threads > 4
        || (r == 2 && (M-B > 58 || M > 10000000))
        || (r == 3 && M > 11344) || (r == 4 && M > 1146)
        || (r == 5 && M > 298) || (r > 2 && M-B < 2)) {
        fprintf(stderr, "Usage: %s r B M threads (supported r=2..5, threads=1..4)\n", argv[0]);
        return 2;
    }
    printf("start r=%d B=%d M=%d threads=%d\n", r, B, M, threads);
    fflush(stdout);
    double start = omp_get_wtime();
    long long hits = count_hits_exact(r, B, M, threads);
    struct rusage usage;
    if (getrusage(RUSAGE_SELF, &usage) != 0) { perror("getrusage"); return 2; }
    printf("done hits=%lld elapsed_s=%.6f maxrss_kib=%ld\n",
           hits, omp_get_wtime()-start, usage.ru_maxrss);
    return hits != 0;
}
