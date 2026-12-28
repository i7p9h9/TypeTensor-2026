/* Hot loops of router.py: claiming grid cells and the path search. Built by router.py itself. */
#include <math.h>
#include <stdlib.h>
#include <string.h>

void mark(int *arr, int nx, int ny, double g, double x, double y, double hx, double hy, double rad, int net) {
    int j0 = (int)fmax(0, (y-hy-rad)/g), j1 = (int)fmin(ny, (y+hy+rad)/g + 2);
    for (int j = j0; j < j1; j++) {
        double dy = fmax(0, fabs(j*g - y) - hy);
        if (dy >= rad) continue;
        double r = hx + sqrt(rad*rad - dy*dy) - 1e-6;
        int a = (int)fmax(0, ceil((x-r)/g)), b = (int)fmin(nx - 1, floor((x+r)/g));
        for (int i = a; i <= b; i++) { int *q = arr + j*nx + i; if (*q != net) *q = *q == 0 ? net : -1; }
    }
}

typedef struct { float f; int s; } item;
static item *heap; static int hn, hcap;
static void push(float f, int s) {
    if (hn == hcap) heap = realloc(heap, sizeof(item) * (hcap = hcap ? hcap*2 : 1 << 16));
    int i = hn++;
    while (i && heap[(i-1)/2].f > f) { heap[i] = heap[(i-1)/2]; i = (i-1)/2; }
    heap[i].f = f; heap[i].s = s;
}
static item pop(void) {
    item top = heap[0], x = heap[--hn]; int i = 0;
    for (;;) {
        int c = 2*i + 1; if (c >= hn) break;
        if (c + 1 < hn && heap[c+1].f < heap[c].f) c++;
        if (heap[c].f >= x.f) break;
        heap[i] = heap[c]; i = c;
    }
    heap[i] = x; return top;
}

/* Cells are layer*N + y*nx + x; a state is cell*9 + direction, 8 meaning none yet.
   dst and tht are byte maps. Returns the path length, written backwards into path. */
int search(int net, const int *own, const int *near_, const int *far_, const int *ownv, int nx, int ny,
           const int *src, int nsrc, const unsigned char *dst, const unsigned char *tht, const int *box,
           float turn_cost, float via_cost, int *path) {
    static const int DX[8] = {1, 1, 0, -1, -1, -1, 0, 1}, DY[8] = {0, 1, 1, 1, 0, -1, -1, -1};
    int N = nx*ny, S = 2*N*9, len = 0;
    float *dist = malloc(sizeof(float)*S); int *prev = malloc(sizeof(int)*S); unsigned char *done = calloc(S, 1);
    for (int i = 0; i < S; i++) dist[i] = 1e9f;
#define H(c) ({ int i_ = (c) % nx, j_ = (c) / nx; float a_ = fmaxf(0, fmaxf(box[0]-i_, i_-box[1])), b_ = fmaxf(0, fmaxf(box[2]-j_, j_-box[3])); fmaxf(a_, b_) + .414f*fminf(a_, b_); })
    hn = 0;
    for (int i = 0; i < nsrc; i++) { int s = src[i]*9 + 8; dist[s] = 0; prev[s] = -1; push(H(src[i] % N), s); }
    while (hn) {
        int s = pop().s; if (done[s]) continue; done[s] = 1;
        int q = s / 9, dr = s % 9, l = q / N, c = q % N, i = c % nx, j = c / nx; float d = dist[s];
        if (dst[q]) { for (; s >= 0; s = prev[s]) path[len++] = s / 9; break; }
        for (int k = 0; k < 8; k++) {
            float tc = 0;
            if (dr != 8) { int t = (k - dr + 8) % 8; if (t > 4) t = 8 - t; if (t > 2) continue; tc = t == 0 ? 0 : t == 1 ? turn_cost : 3*turn_cost; }
            int a = i + DX[k], b = j + DY[k]; if (a < 0 || b < 0 || a >= nx || b >= ny) continue;
            int t = l*N + b*nx + a; if (own[t] && own[t] != net) continue;
            float w = DX[k] && DY[k] ? 1.6f : (DY[k] == 0) == (l == 0) ? 1.f : 1.35f;
            if (near_[t] && near_[t] != net) w *= 3; else if (far_[t] && far_[t] != net) w *= 1.5f;
            int e = t*9 + k; float nd = d + w + tc;
            if (nd < dist[e]) { dist[e] = nd; prev[e] = s; push(nd + H(t % N), e); }
        }
        if (tht[c] || !ownv[c] || ownv[c] == net) {
            int t = (1-l)*N + c, e = t*9 + 8; float nd = d + (tht[c] ? 0 : via_cost);
            if ((!own[t] || own[t] == net) && nd < dist[e]) { dist[e] = nd; prev[e] = s; push(nd + H(c), e); }
        }
    }
    free(dist); free(prev); free(done); return len;
}
