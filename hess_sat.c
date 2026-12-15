/* Copyright (c) 2026 Oscar Riveros. All rights reserved.
 * This source code is proprietary. Unauthorized use, distribution, or
 * modification is prohibited without explicit written permission from the
 * copyright holder. See LICENSE.txt.
 *
 * hess_sat.c -- HESS-SAT en C (un solo archivo, C11, sin dependencias).
 *
 * Implementacion de referencia en C de HESS-SAT:
 *   parser DIMACS 3-CNF
 *   linealizacion de Fourier de MAX-3SAT a MAX-LIN2 (dos constantes fijas)
 *   motor HESS con movimientos de orden 1..3 y variantes classic/inf/inf-break
 *   umbral B = W - 4 * sum_C gamma_C  (U == B  <=>  la CNF es satisfecha)
 *   pulido lineal (primer mejora)
 *   reparacion WalkSAT sobre la CNF
 *   pulido CNF con cola FIFO (Chained Local Search)
 *   verificacion del modelo devuelto contra la CNF original
 *
 * Referencia en Python equivalente bit a bit: hess_sat.py, en esta misma
 * carpeta. Reproduce el mismo parser, las mismas estructuras (ocurrencias CSR,
 * lista de insatisfechas con borrado por intercambio, cola circular), el mismo
 * generador (splitmix64 para sembrar y xorshift64* para la secuencia) y el
 * mismo orden de operaciones: para una misma instancia y las mismas opciones
 * sin presupuesto de reloj, ambos producen el mismo estado, los mismos pasos,
 * los mismos reinicios usados y el mismo modelo (hess/equiv_test.py).
 *
 * Frente a la iteracion anterior del solver (retirada del repositorio; su
 * registro es la entrada 14 de PEER_REVIEW.md) este binario mantiene tres
 * diferencias declaradas:
 *   (D1) las clausulas tautologicas se descartan en la normalizacion y no
 *        cuentan en m (aquella version las conservaba en m; son siempre
 *        satisfechas);
 *   (D2) el presupuesto de tiempo se comprueba tambien dentro de hess_maxlin
 *        (una vez por barrido como maximo), no solo entre reinicios;
 *   (D3) el generador aleatorio es xorshift64* con semilla splitmix64, no el
 *        Mersenne Twister de aquella version: la secuencia de bits difiere, la
 *        ley es uniforme sobre {0,1}^n igual que random.getrandbits(1).
 *
 * Banco de pruebas, datos, figuras e instrucciones: carpeta hess/
 * (hess/README.md). Articulo: HESS.pdf (espanol) y HESS_EN.pdf (ingles).
 *
 * Uso:
 *   hess_sat_c instancia.cnf [opciones]
 *   hess_sat_c --selftest
 *
 * Salida: formato DIMACS estandar (s SATISFIABLE / s UNKNOWN) y, con
 * --stats, lineas 'c stat clave=valor' legibles por maquina.
 *
 * Codigos de salida: 10 SAT, 0 UNKNOWN, 20 UNSAT trivial, 2 error.
 */

#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <inttypes.h>
#include <time.h>

#if defined(_WIN32)
#  define WIN32_LEAN_AND_MEAN
#  include <windows.h>
static double wall_seconds(void) {
    static LARGE_INTEGER freq;
    static int init = 0;
    LARGE_INTEGER c;
    if (!init) { QueryPerformanceFrequency(&freq); init = 1; }
    QueryPerformanceCounter(&c);
    return (double)c.QuadPart / (double)freq.QuadPart;
}
#else
static double wall_seconds(void) {
    struct timespec ts;
    clock_gettime(CLOCK_MONOTONIC, &ts);
    return (double)ts.tv_sec + 1e-9 * (double)ts.tv_nsec;
}
#endif

/* ==================================================================== */
/* Generador aleatorio determinista: splitmix64 (semilla) + xorshift64* */
/* ==================================================================== */

typedef struct { uint64_t s; } Rng;

static uint64_t rng_next(Rng *r) {
    uint64_t x = r->s;
    x ^= x >> 12;
    x ^= x << 25;
    x ^= x >> 27;
    r->s = x;
    return x * 2685821657736338717ULL;
}

static void rng_seed(Rng *r, uint64_t seed) {
    uint64_t z = seed + 0x9E3779B97F4A7C15ULL;
    z = (z ^ (z >> 30)) * 0xBF58476D1CE4E5B9ULL;
    z = (z ^ (z >> 27)) * 0x94D049BB133111EBULL;
    z = z ^ (z >> 31);
    r->s = z ? z : 0x2545F4914F6CDD1DULL;
    for (int i = 0; i < 8; i++) (void)rng_next(r);
}

static uint32_t rng_u32(Rng *r) { return (uint32_t)(rng_next(r) >> 32); }
static int rng_int(Rng *r, int bound) {
    return bound <= 1 ? 0 : (int)(rng_u32(r) % (uint32_t)bound);
}
static int rng_bit(Rng *r) { return (int)((rng_next(r) >> 63) & 1ULL); }

/* ==================================================================== */
/* Instancia                                                            */
/* ==================================================================== */

typedef struct {
    int n;                /* variables originales */
    int m;                /* clausulas (sin tautologicas) */
    int *cl;              /* 3*m literales DIMACS, ranuras sobrantes = 0 */
    uint8_t *cw;          /* ancho de cada clausula (1..3) */
    int tautologies;      /* clausulas tautologicas descartadas */
    int empty_clauses;    /* clausulas vacias encontradas */
    int trivial_unsat;    /* clausula vacia / unidades contradictorias */
    const char *unsat_reason;

    /* ocurrencias en la CNF (CSR) */
    int *cocc_start;      /* n+1 */
    int *cocc_ci;         /* indice de clausula */
    int *cocc_pos;        /* posicion del literal en la clausula */

    /* linealizacion */
    int q;                /* numero de ecuaciones */
    uint8_t *eq_len;      /* 1..3 variables por ecuacion */
    int *eq_vars;         /* 3*q variables (base 0) */
    uint8_t *eq_rhs;      /* lado derecho */
    int64_t *eq_w;        /* peso */
    int64_t W;            /* peso total */
    int64_t B;            /* umbral: W - 4m */

    /* ocurrencias en la linealizacion (CSR) */
    int *occ_start;       /* n+1 */
    int *occ_eq;          /* indice de ecuacion */
    int64_t *occ_w;       /* peso de la ecuacion */
} Instance;

static void *xmalloc(size_t sz) {
    void *p = malloc(sz ? sz : 1);
    if (!p) { fprintf(stderr, "error: sin memoria\n"); exit(2); }
    return p;
}
static void *xcalloc(size_t k, size_t sz) {
    void *p = calloc(k ? k : 1, sz ? sz : 1);
    if (!p) { fprintf(stderr, "error: sin memoria\n"); exit(2); }
    return p;
}

static void instance_free(Instance *in) {
    free(in->cl); free(in->cw);
    free(in->cocc_start); free(in->cocc_ci); free(in->cocc_pos);
    free(in->eq_len); free(in->eq_vars); free(in->eq_rhs); free(in->eq_w);
    free(in->occ_start); free(in->occ_eq); free(in->occ_w);
    memset(in, 0, sizeof(*in));
}

/* ------------------------------ parser ------------------------------ */

static int is_space_ch(int c) {
    return c == ' ' || c == '\t' || c == '\r' || c == '\n' || c == '\v' || c == '\f';
}

static char *read_file(const char *path, size_t *len_out) {
    FILE *f = fopen(path, "rb");
    if (!f) return NULL;
    size_t cap = 1 << 20, len = 0;
    char *buf = (char *)xmalloc(cap);
    for (;;) {
        if (len + (1 << 16) > cap) { cap *= 2; buf = (char *)realloc(buf, cap); if (!buf) return NULL; }
        size_t got = fread(buf + len, 1, cap - len - 1, f);
        len += got;
        if (got == 0) break;
    }
    fclose(f);
    buf[len] = '\0';
    if (len_out) *len_out = len;
    return buf;
}

/* Devuelve 0 si OK, -1 si error de formato (mensaje en err). */
static int parse_dimacs(const char *text, Instance *in, char *err, size_t errsz) {
    memset(in, 0, sizeof(*in));
    int n = -1, m_declared = -1;
    int cap = 1024, m = 0;
    int *cl = (int *)xmalloc(sizeof(int) * 3 * (size_t)cap);
    uint8_t *cw = (uint8_t *)xmalloc((size_t)cap);
    int taut = 0, trivial = 0, empty_cl = 0;
    const char *reason = NULL;
    int units_pos[64], units_neg[64], nu_pos = 0, nu_neg = 0;

    const char *p = text;
    while (*p) {
        while (*p && is_space_ch((unsigned char)*p)) p++;
        if (!*p) break;
        if (*p == 'c') { while (*p && *p != '\n') p++; continue; }
        if (*p == '%') break;
        if (*p == 'p') {
            p++;
            while (*p && is_space_ch((unsigned char)*p)) p++;
            if (strncmp(p, "cnf", 3) != 0) {
                snprintf(err, errsz, "cabecera DIMACS invalida");
                goto fail;
            }
            p += 3;
            char *endp;
            long v = strtol(p, &endp, 10);
            if (endp == p) { snprintf(err, errsz, "cabecera DIMACS invalida"); goto fail; }
            n = (int)v; p = endp;
            v = strtol(p, &endp, 10);
            if (endp == p) { snprintf(err, errsz, "cabecera DIMACS invalida"); goto fail; }
            m_declared = (int)v; p = endp;
            if (n < 0 || m_declared < 0) { snprintf(err, errsz, "n y m deben ser >= 0"); goto fail; }
            while (*p && *p != '\n') p++;
            continue;
        }
        if (n < 0) { snprintf(err, errsz, "clausula antes de la cabecera p cnf"); goto fail; }
        int lits[64], nl = 0, closed = 0;
        while (*p && !closed) {
            while (*p && is_space_ch((unsigned char)*p)) p++;
            if (!*p) break;
            char *endp;
            long v = strtol(p, &endp, 10);
            if (endp == p) { snprintf(err, errsz, "literal invalido"); goto fail; }
            p = endp;
            if (v == 0) { closed = 1; break; }
            if (labs(v) > n) { snprintf(err, errsz, "literal %ld fuera de 1..%d", v, n); goto fail; }
            if (nl < 64) lits[nl++] = (int)v;
            else { nl++; }
        }
        if (!closed) { snprintf(err, errsz, "clausula sin terminador 0"); goto fail; }
        /* depurar duplicados y detectar tautologia */
        int uniq[8], nu = 0, is_taut = 0;
        for (int i = 0; i < nl; i++) {
            int lit = lits[i], dup = 0;
            for (int j = 0; j < nu; j++) {
                if (uniq[j] == lit) { dup = 1; break; }
                if (uniq[j] == -lit) { is_taut = 1; break; }
            }
            if (is_taut) break;
            if (!dup && nu < 8) uniq[nu++] = lit;
        }
        if (is_taut) { taut++; continue; }
        if (nu == 0) { trivial = 1; empty_cl++; reason = "clausula vacia"; continue; }
        if (nu > 3) {
            snprintf(err, errsz, "clausula de ancho %d: el parser es para 3-CNF", nu);
            goto fail;
        }
        if (nu == 1) {
            if (uniq[0] > 0) { if (nu_pos < 64) units_pos[nu_pos++] = uniq[0]; }
            else { if (nu_neg < 64) units_neg[nu_neg++] = -uniq[0]; }
        }
        if (m == cap) {
            cap *= 2;
            cl = (int *)realloc(cl, sizeof(int) * 3 * (size_t)cap);
            cw = (uint8_t *)realloc(cw, (size_t)cap);
            if (!cl || !cw) { snprintf(err, errsz, "sin memoria"); goto fail; }
        }
        cl[3 * m + 0] = cl[3 * m + 1] = cl[3 * m + 2] = 0;
        for (int i = 0; i < nu; i++) cl[3 * m + i] = uniq[i];
        cw[m] = (uint8_t)nu;
        m++;
    }
    if (n < 0) { snprintf(err, errsz, "falta la cabecera p cnf"); goto fail; }
    if (m_declared >= 0 && m_declared != m + taut + empty_cl) {
        snprintf(err, errsz, "la cabecera declara m=%d y hay %d clausulas",
                 m_declared, m + taut + empty_cl);
        goto fail;
    }
    for (int i = 0; i < nu_pos && !trivial; i++)
        for (int j = 0; j < nu_neg; j++)
            if (units_pos[i] == units_neg[j]) { trivial = 1; reason = "unidades contradictorias"; break; }
    in->n = n;
    in->m = m;
    in->cl = cl;
    in->cw = cw;
    in->tautologies = taut;
    in->empty_clauses = empty_cl;
    in->trivial_unsat = trivial;
    in->unsat_reason = reason;
    return 0;
fail:
    free(cl); free(cw);
    return -1;
}

/* ------------------------- estructuras auxiliares -------------------- */

static void build_cnf_occ(Instance *in) {
    int n = in->n, m = in->m;
    int *start = (int *)xcalloc((size_t)n + 1, sizeof(int));
    for (int ci = 0; ci < m; ci++)
        for (int j = 0; j < in->cw[ci]; j++)
            start[abs(in->cl[3 * ci + j])]++;          /* conteo 1-based */
    for (int v = 0; v < n; v++) start[v + 1] += start[v];
    int total = start[n];
    int *ci_arr = (int *)xmalloc(sizeof(int) * (size_t)(total ? total : 1));
    int *pos_arr = (int *)xmalloc(sizeof(int) * (size_t)(total ? total : 1));
    int *pos = (int *)xmalloc(sizeof(int) * ((size_t)n + 1));
    memcpy(pos, start, sizeof(int) * ((size_t)n + 1));
    for (int ci = 0; ci < m; ci++) {
        for (int j = 0; j < in->cw[ci]; j++) {
            int v = abs(in->cl[3 * ci + j]) - 1;
            int idx = pos[v]++;
            ci_arr[idx] = ci;
            pos_arr[idx] = j;
        }
    }
    free(pos);
    in->cocc_start = start;
    in->cocc_ci = ci_arr;
    in->cocc_pos = pos_arr;
}

/* Linealizacion: cada clausula de ancho w produce 2^w - 1 ecuaciones de peso
 * 2^(3-w); la ecuacion del subconjunto S es  XOR_{i in S} b_{v_i} == 1 ^ XOR neg. */
static void build_linear(Instance *in) {
    int64_t qcap = 0;
    for (int ci = 0; ci < in->m; ci++) qcap += (1 << in->cw[ci]) - 1;
    int q = (int)qcap;
    in->q = q;
    in->eq_len = (uint8_t *)xcalloc((size_t)q, 1);
    in->eq_vars = (int *)xcalloc((size_t)3 * (q ? q : 1), sizeof(int));
    in->eq_rhs = (uint8_t *)xcalloc((size_t)q, 1);
    in->eq_w = (int64_t *)xcalloc((size_t)q, sizeof(int64_t));
    int64_t W = 0;
    int e = 0;
    for (int ci = 0; ci < in->m; ci++) {
        int w = in->cw[ci];
        int64_t scale = (int64_t)1 << (3 - w);
        int lits[3];
        for (int j = 0; j < w; j++) lits[j] = in->cl[3 * ci + j];
        for (int sz = 1; sz <= w; sz++) {
            int idx[3];
            for (int i = 0; i < sz; i++) idx[i] = i;
            for (;;) {
                in->eq_len[e] = (uint8_t)sz;
                uint8_t rhs = 1;
                for (int k = 0; k < sz; k++) {
                    int lit = lits[idx[k]];
                    in->eq_vars[3 * e + k] = abs(lit) - 1;
                    if (lit < 0) rhs ^= 1;
                }
                in->eq_rhs[e] = rhs;
                in->eq_w[e] = scale;
                W += scale;
                e++;
                int i = sz - 1;
                while (i >= 0 && idx[i] == w - sz + i) i--;
                if (i < 0) break;
                idx[i]++;
                for (int j = i + 1; j < sz; j++) idx[j] = idx[j - 1] + 1;
            }
        }
    }
    in->W = W;
    in->B = W - 4 * (int64_t)in->m;

    /* ocurrencias CSR sobre variables originales */
    int n = in->n;
    int *start = (int *)xcalloc((size_t)n + 1, sizeof(int));
    for (int k = 0; k < q; k++) {
        int len = in->eq_len[k];
        for (int j = 0; j < len; j++) start[in->eq_vars[3 * k + j] + 1]++;
    }
    for (int v = 0; v < n; v++) start[v + 1] += start[v];
    int total = start[n];
    int *oe = (int *)xmalloc(sizeof(int) * (size_t)(total ? total : 1));
    int64_t *ow = (int64_t *)xmalloc(sizeof(int64_t) * (size_t)(total ? total : 1));
    int *pos = (int *)xmalloc(sizeof(int) * ((size_t)n + 1));
    memcpy(pos, start, sizeof(int) * ((size_t)n + 1));
    for (int k = 0; k < q; k++) {
        int len = in->eq_len[k];
        for (int j = 0; j < len; j++) {
            int v = in->eq_vars[3 * k + j];
            int p = pos[v]++;
            oe[p] = k;
            ow[p] = in->eq_w[k];
        }
    }
    free(pos);
    in->occ_start = start;
    in->occ_eq = oe;
    in->occ_w = ow;
}

/* --------------------------- evaluacion CNF -------------------------- */

static int cnf_satisfied_count(const Instance *in, const uint8_t *bits) {
    int sat = 0;
    for (int ci = 0; ci < in->m; ci++) {
        int ok = 0;
        for (int j = 0; j < in->cw[ci]; j++) {
            int lit = in->cl[3 * ci + j];
            int v = abs(lit) - 1;
            int val = bits[v];
            if ((lit > 0 && val) || (lit < 0 && !val)) { ok = 1; break; }
        }
        sat += ok;
    }
    return sat;
}

static int cnf_verify(const Instance *in, const uint8_t *bits) {
    return cnf_satisfied_count(in, bits) == in->m;
}

/* ==================================================================== */
/* Estado lineal                                                        */
/* ==================================================================== */

typedef struct {
    const Instance *in;
    uint8_t *bits;    /* n */
    uint8_t *sat;     /* q */
    int64_t U;
} LinState;

static int eq_satisfied_direct(const Instance *in, int e, const uint8_t *bits) {
    uint8_t parity = 0;
    int len = in->eq_len[e];
    for (int j = 0; j < len; j++) parity ^= bits[in->eq_vars[3 * e + j]];
    return parity == in->eq_rhs[e];
}

static void lin_state_init(LinState *st, const Instance *in, const uint8_t *bits) {
    st->in = in;
    st->bits = (uint8_t *)xmalloc((size_t)(in->n ? in->n : 1));
    st->sat = (uint8_t *)xmalloc((size_t)(in->q ? in->q : 1));
    memcpy(st->bits, bits, (size_t)in->n);
    int64_t U = 0;
    for (int e = 0; e < in->q; e++) {
        int s = eq_satisfied_direct(in, e, st->bits);
        st->sat[e] = (uint8_t)s;
        if (!s) U += in->eq_w[e];
    }
    st->U = U;
}

static void lin_state_free(LinState *st) {
    free(st->bits);
    free(st->sat);
    st->bits = NULL;
    st->sat = NULL;
}

/* Volteo: devuelve el delta de U y NO modifica st->U (contrato del llamador). */
static inline int64_t lin_flip(LinState *st, int v) {
    const Instance *in = st->in;
    int64_t delta = 0;
    uint8_t *sat = st->sat;
    const int *oe = in->occ_eq;
    const int64_t *ow = in->occ_w;
    int s = in->occ_start[v], e = in->occ_start[v + 1];
    for (int p = s; p < e; p++) {
        int ei = oe[p];
        if (sat[ei]) { sat[ei] = 0; delta += ow[p]; }
        else { sat[ei] = 1; delta -= ow[p]; }
    }
    st->bits[v] ^= 1;
    return delta;
}

/* ==================================================================== */
/* Motor HESS                                                           */
/* ==================================================================== */

enum { VAR_CLASSIC = 0, VAR_INF = 1, VAR_INF_BREAK = 2 };

typedef struct {
    double wall_limit;   /* segundos absolutos (wall_seconds) */
    int enabled;
} Deadline;

static inline int deadline_passed(const Deadline *d) {
    return d->enabled && wall_seconds() > d->wall_limit;
}

typedef struct {
    int64_t cost;          /* mejor coste global de esta ejecucion */
    int64_t steps;
    int64_t improvements;
    int64_t hes_cost;
    int hit_baseline;
    int timed_out;
} HessResult;

static int64_t int_pow(int n, int k) {
    int64_t r = 1;
    for (int i = 0; i < k; i++) r *= n;
    return r;
}

static inline void move_at(int n, int order, int64_t t, int *mv) {
    if (order == 1) {
        mv[0] = (int)t;
    } else if (order == 2) {
        mv[0] = (int)(t / n);
        mv[1] = (int)(t % n);
    } else {
        int64_t q = t / n;
        mv[2] = (int)(t % n);
        mv[0] = (int)(q / n);
        mv[1] = (int)(q % n);
    }
}

static void random_start_bits(int n, Rng *rng, uint8_t *bits) {
    for (int i = 0; i < n; i++) bits[i] = (uint8_t)rng_bit(rng);
}

/* HESS para MAX-LIN. `rng` puede ser NULL (sin re-muestreo en el reinicio). */
static void hess_maxlin(const Instance *in, const uint8_t *start, int order,
                        int variant, int64_t max_moves, Rng *rng,
                        const Deadline *dl, uint8_t *out_bits, HessResult *res) {
    int n = in->n;
    LinState st;
    lin_state_init(&st, in, start);
    int64_t initial = st.U;
    int64_t global_best = initial;
    int64_t hes_best = initial;
    memcpy(out_bits, st.bits, (size_t)n);
    int64_t steps = 0, improvements = 0;
    int stop = 0, hit = 0, timed = 0;

    if (initial == in->B) {
        res->cost = initial; res->steps = 0; res->improvements = 0;
        res->hes_cost = initial; res->hit_baseline = 1; res->timed_out = 0;
        lin_state_free(&st);
        return;
    }
    int64_t glb, top;
    if (variant == VAR_CLASSIC) { glb = initial; top = initial; }
    else { glb = INT64_MAX; top = INT64_MAX; }

    int64_t nmoves = int_pow(n, order);
    int mv[3];
    int64_t since_check = 0;

    while (!stop) {
        int done = 1, restart = 0;
        for (int64_t t = 0; t < nmoves; t++) {
            move_at(n, order, t, mv);
            int64_t delta = 0;
            for (int i = 0; i < order; i++) delta += lin_flip(&st, mv[i]);
            int64_t loc = st.U + delta;
            steps++;
            /* El presupuesto se comprueba ANTES de cualquier break de
             * variante: en inf-break el break por reinicio se ejecuta en la
             * primera mejora de la epoca, de modo que si el control se
             * hiciera despues, max_moves no llegaria a aplicarse nunca y el
             * bucle no terminaria. El movimiento evaluado se revierte. */
            if (max_moves > 0 && steps >= max_moves) {
                for (int i = order - 1; i >= 0; i--) (void)lin_flip(&st, mv[i]);
                stop = 1;
                break;
            }
            if (loc == in->B) {
                st.U = loc;
                if (loc < global_best) {
                    global_best = loc;
                    memcpy(out_bits, st.bits, (size_t)n);
                }
                hit = 1; stop = 1; break;
            }
            if (loc < glb) {
                glb = loc;
                st.U = loc;
                if (loc < top) {
                    done = 0; top = loc; hes_best = loc; improvements++;
                    if (loc < global_best) {
                        global_best = loc;
                        memcpy(out_bits, st.bits, (size_t)n);
                    }
                    if (variant == VAR_INF || variant == VAR_INF_BREAK) glb = INT64_MAX;
                    if (variant == VAR_INF_BREAK) { restart = 1; break; }
                }
            } else if (loc > glb) {
                for (int i = order - 1; i >= 0; i--) (void)lin_flip(&st, mv[i]);
            } else {
                st.U = loc;
            }
            if ((++since_check & 4095) == 0 && deadline_passed(dl)) { timed = 1; stop = 1; break; }
        }
        if (stop) break;
        if (restart) {
            if (rng != NULL) {
                uint8_t *fresh = (uint8_t *)xmalloc((size_t)(n ? n : 1));
                random_start_bits(n, rng, fresh);
                lin_state_free(&st);
                lin_state_init(&st, in, fresh);
                free(fresh);
                glb = INT64_MAX;
                top = INT64_MAX;
            }
            continue;
        }
        if (done) break;
        if (deadline_passed(dl)) { timed = 1; break; }
    }
    res->cost = global_best;
    res->steps = steps;
    res->improvements = improvements;
    res->hes_cost = hes_best;
    res->hit_baseline = hit;
    res->timed_out = timed;
    lin_state_free(&st);
}

/* Pulido lineal: primer volteo que reduce estrictamente U. */
static int64_t polish_maxlin(const Instance *in, uint8_t *bits) {
    LinState st;
    lin_state_init(&st, in, bits);
    int64_t steps = 0;
    while (st.U > in->B) {
        int improved = 0;
        for (int v = 0; v < in->n; v++) {
            int64_t d = lin_flip(&st, v);
            if (st.U + d < st.U) {
                st.U += d;
                steps++;
                improved = 1;
                break;
            }
            (void)lin_flip(&st, v);
        }
        if (!improved) break;
    }
    memcpy(bits, st.bits, (size_t)in->n);
    lin_state_free(&st);
    return steps;
}

/* ==================================================================== */
/* Evaluador incremental de la CNF + pulido CNF + WalkSAT               */
/* ==================================================================== */

typedef struct {
    const Instance *in;
    uint8_t *bits;
    int *cnt;
    uint8_t *csat;
    int *ulist;      /* lista de clausulas insatisfechas */
    int *upos;       /* posicion de cada clausula en ulist, -1 si sat */
    int unsat;
} CnfEval;

static void eval_init(CnfEval *ev, const Instance *in, const uint8_t *bits) {
    int n = in->n, m = in->m;
    ev->in = in;
    ev->bits = (uint8_t *)xmalloc((size_t)(n ? n : 1));
    memcpy(ev->bits, bits, (size_t)n);
    ev->cnt = (int *)xcalloc((size_t)(m ? m : 1), sizeof(int));
    ev->csat = (uint8_t *)xcalloc((size_t)(m ? m : 1), 1);
    ev->ulist = (int *)xmalloc(sizeof(int) * (size_t)(m ? m : 1));
    ev->upos = (int *)xmalloc(sizeof(int) * (size_t)(m ? m : 1));
    ev->unsat = 0;
    for (int ci = 0; ci < m; ci++) {
        int c = 0;
        for (int j = 0; j < in->cw[ci]; j++) {
            int lit = in->cl[3 * ci + j];
            int val = ev->bits[abs(lit) - 1];
            if ((lit > 0 && val) || (lit < 0 && !val)) c++;
        }
        ev->cnt[ci] = c;
        ev->csat[ci] = (uint8_t)(c > 0);
        if (c == 0) {
            ev->upos[ci] = ev->unsat;
            ev->ulist[ev->unsat++] = ci;
        } else {
            ev->upos[ci] = -1;
        }
    }
}

static void eval_free(CnfEval *ev) {
    free(ev->bits); free(ev->cnt); free(ev->csat); free(ev->ulist); free(ev->upos);
    memset(ev, 0, sizeof(*ev));
}

static inline void eval_unsat_add(CnfEval *ev, int ci) {
    ev->upos[ci] = ev->unsat;
    ev->ulist[ev->unsat++] = ci;
}
static inline void eval_unsat_remove(CnfEval *ev, int ci) {
    int pos = ev->upos[ci];
    int last = ev->ulist[--ev->unsat];
    ev->ulist[pos] = last;
    ev->upos[last] = pos;
    ev->upos[ci] = -1;
}

static inline int eval_flip(CnfEval *ev, int v) {
    const Instance *in = ev->in;
    int old_unsat = ev->unsat;
    uint8_t value = ev->bits[v];
    int s = in->cocc_start[v], e = in->cocc_start[v + 1];
    for (int p = s; p < e; p++) {
        int ci = in->cocc_ci[p];
        int pos = in->cocc_pos[p];
        int lit = in->cl[3 * ci + pos];
        int was_true = (lit > 0) ? (value == 1) : (value == 0);
        int c = ev->cnt[ci];
        int nc = was_true ? c - 1 : c + 1;
        if (c == 0 && nc > 0) eval_unsat_remove(ev, ci);
        else if (c > 0 && nc == 0) eval_unsat_add(ev, ci);
        ev->cnt[ci] = nc;
        ev->csat[ci] = (uint8_t)(nc > 0);
    }
    ev->bits[v] ^= 1;
    return ev->unsat - old_unsat;
}

/* Pulido CNF con cola FIFO y buffer circular (O(1) por extraccion).
 * Misma politica de encolado que polish_cnf de hess_sat.py. */
static int64_t polish_cnf(const Instance *in, uint8_t *bits) {
    CnfEval ev;
    eval_init(&ev, in, bits);
    int n = in->n;
    int cap = n + 1;
    int *queue = (int *)xmalloc(sizeof(int) * (size_t)cap);
    uint8_t *inq = (uint8_t *)xcalloc((size_t)(n ? n : 1), 1);
    int head = 0, tail = 0, count = 0;
    for (int v = 0; v < n; v++) {
        queue[tail] = v;
        tail = (tail + 1) % cap;
        count++;
        inq[v] = 1;
    }
    int64_t steps = 0;
    while (count > 0) {
        int v = queue[head];
        head = (head + 1) % cap;
        count--;
        inq[v] = 0;
        int d = eval_flip(&ev, v);
        if (d < 0) {
            steps++;
            for (int p = in->cocc_start[v]; p < in->cocc_start[v + 1]; p++) {
                int ci = in->cocc_ci[p];
                for (int j = 0; j < in->cw[ci]; j++) {
                    int u = abs(in->cl[3 * ci + j]) - 1;
                    if (!inq[u]) {
                        inq[u] = 1;
                        queue[tail] = u;
                        tail = (tail + 1) % cap;
                        count++;
                    }
                }
            }
        } else {
            (void)eval_flip(&ev, v);
        }
    }
    memcpy(bits, ev.bits, (size_t)n);
    eval_free(&ev);
    free(queue);
    free(inq);
    return steps;
}

/* WalkSAT con ruido 0.5 y seleccion aleatoria de clausula insatisfecha. */
static int64_t walksat(const Instance *in, uint8_t *bits, Rng *rng,
                       int64_t max_flips, double noise,
                       uint8_t *best_bits, int *best_unsat) {
    CnfEval ev;
    eval_init(&ev, in, bits);
    int n = in->n;
    memcpy(best_bits, ev.bits, (size_t)n);
    *best_unsat = ev.unsat;
    int64_t steps = 0;
    for (int64_t step = 0; step < max_flips; step++) {
        if (ev.unsat == 0) break;
        int ci = ev.ulist[rng_int(rng, ev.unsat)];
        int vars[3], nv = in->cw[ci];
        for (int j = 0; j < nv; j++) vars[j] = abs(in->cl[3 * ci + j]) - 1;
        if (nv == 0) break;
        int var;
        if (noise >= 1.0 || (double)(rng_u32(rng) >> 8) / 16777216.0 < noise) {
            var = vars[rng_int(rng, nv)];
        } else {
            int best_v = vars[0], best_d = 0;
            int first = 1;
            for (int j = 0; j < nv; j++) {
                int d = eval_flip(&ev, vars[j]);
                (void)eval_flip(&ev, vars[j]);
                if (first || d < best_d) { first = 0; best_d = d; best_v = vars[j]; }
            }
            var = best_v;
        }
        (void)eval_flip(&ev, var);
        steps++;
        if (ev.unsat < *best_unsat) {
            *best_unsat = ev.unsat;
            memcpy(best_bits, ev.bits, (size_t)n);
        }
    }
    eval_free(&ev);
    return steps;
}

/* ==================================================================== */
/* Solver                                                               */
/* ==================================================================== */

typedef struct {
    int orders[3];
    int n_orders;
    int restarts;
    uint64_t seed;
    int variant;
    double time_limit;     /* <= 0: sin limite */
    int64_t max_moves;     /* <= 0: sin limite por ejecucion de hess */
    int use_repair;
    int64_t walk_flips;    /* <= 0: max(100, 20n) */
    int adaptive;
    int64_t max_clause_weight;
    int max_order_vars;
} Config;

static void config_default(Config *c) {
    memset(c, 0, sizeof(*c));
    c->orders[0] = 1; c->n_orders = 1;
    c->restarts = 3;
    c->seed = 0;
    c->variant = VAR_INF;
    c->time_limit = 0.0;
    c->max_moves = 0;
    c->use_repair = 1;
    c->walk_flips = 0;
    c->adaptive = 0;
    c->max_clause_weight = 8;
    c->max_order_vars = 30;
}

typedef struct {
    int status;            /* 1 SAT, 0 UNKNOWN, -1 UNSAT trivial */
    uint8_t *assignment;
    int best_satisfied;
    int64_t steps;
    int restarts_used;
    double time;
    int verified;
    int64_t orders_steps[3];
    int best_restart;   /* 1-based: primer reinicio que alcanza best_satisfied */
    int best_hits;      /* reinicios cuyo mejor valor iguala best_satisfied */
} SolveResult;

/* Reconstruye la instancia lineal con pesos por clausula (para adaptive). */
static void apply_clause_weights(Instance *in, const int64_t *cweight) {
    int64_t W = 0, mbar = 0;
    int e = 0;
    for (int ci = 0; ci < in->m; ci++) {
        int w = in->cw[ci];
        int64_t scale = ((int64_t)1 << (3 - w)) * cweight[ci];
        int nsub = (1 << w) - 1;
        mbar += cweight[ci];
        for (int k = 0; k < nsub; k++) {
            in->eq_w[e] = scale;
            W += scale;
            e++;
        }
    }
    in->W = W;
    /* Umbral exacto con pesos: B = W - 4 * sum_C gamma_C.
     * Con gamma_C = 1 para toda clausula, sum_C gamma_C = m y se recupera
     * B = W - 4m. Usar m en lugar de sum_C gamma_C seria incorrecto en modo
     * adaptativo (donde gamma_C > 1). */
    in->B = W - 4 * mbar;
    /* rellena occ_w */
    int n = in->n;
    int *pos = (int *)xmalloc(sizeof(int) * ((size_t)n + 1));
    memcpy(pos, in->occ_start, sizeof(int) * ((size_t)n + 1));
    for (int k = 0; k < in->q; k++) {
        int len = in->eq_len[k];
        for (int j = 0; j < len; j++) {
            int v = in->eq_vars[3 * k + j];
            int p = pos[v]++;
            in->occ_w[p] = in->eq_w[k];
        }
    }
    free(pos);
}

static void solve(const Instance *in, const Config *cfg, SolveResult *out) {
    double t0 = wall_seconds();
    Deadline dl;
    dl.enabled = cfg->time_limit > 0.0;
    dl.wall_limit = t0 + cfg->time_limit;

    int n = in->n;
    memset(out, 0, sizeof(*out));
    out->assignment = (uint8_t *)xcalloc((size_t)(n ? n : 1), 1);
    out->status = 0;

    if (in->trivial_unsat) {
        out->status = -1;
        out->time = wall_seconds() - t0;
        return;
    }
    if (in->m == 0) {
        out->status = 1;
        out->verified = 1;
        out->time = wall_seconds() - t0;
        return;
    }

    Rng rng;
    rng_seed(&rng, cfg->seed);

    int m = in->m;
    int64_t *cweight = (int64_t *)xmalloc(sizeof(int64_t) * (size_t)m);
    for (int i = 0; i < m; i++) cweight[i] = 1;

    Instance work = *in;              /* copia de cabecera; comparte punteros */
    work.eq_w = (int64_t *)xmalloc(sizeof(int64_t) * (size_t)(in->q ? in->q : 1));
    memcpy(work.eq_w, in->eq_w, sizeof(int64_t) * (size_t)in->q);
    work.occ_w = (int64_t *)xmalloc(sizeof(int64_t) * (size_t)(in->occ_start[n] ? in->occ_start[n] : 1));
    memcpy(work.occ_w, in->occ_w, sizeof(int64_t) * (size_t)in->occ_start[n]);

    uint8_t *best_bits = (uint8_t *)xcalloc((size_t)n, 1);
    uint8_t *start = (uint8_t *)xmalloc((size_t)(n ? n : 1));
    uint8_t *cand = (uint8_t *)xmalloc((size_t)(n ? n : 1));
    uint8_t *hs = (uint8_t *)xmalloc((size_t)(n ? n : 1));
    int64_t total_steps = 0;
    int restarts_used = 0;
    int solved = 0;
    int Rmax = cfg->restarts > 0 ? cfg->restarts : 1;
    int *rs_sat = (int *)xcalloc((size_t)Rmax, sizeof(int));
    int best_sat = cnf_satisfied_count(in, best_bits);
    if (best_sat == m) {
        memcpy(out->assignment, best_bits, (size_t)n);
        out->status = 1; out->verified = 1; out->best_satisfied = m;
        out->time = wall_seconds() - t0;
        goto done;
    }

    for (int restart = 0; restart < Rmax; restart++) {
        if (dl.enabled && wall_seconds() > dl.wall_limit) break;
        restarts_used++;
        int local_best = 0;   /* mejor sat observado en este reinicio */
        random_start_bits(n, &rng, start);
        for (int oi = 0; oi < cfg->n_orders; oi++) {
            int order = cfg->orders[oi];
            if (order < 1) continue;
            if (int_pow(n, order) > 2000000LL) continue;
            if (order >= 3 && n > cfg->max_order_vars) continue;

            HessResult hr;
            hess_maxlin(&work, start, order, cfg->variant, cfg->max_moves, &rng, &dl, hs, &hr);
            total_steps += hr.steps;
            if (hr.timed_out) { solved = 0; goto finish_restart; }

            memcpy(cand, hs, (size_t)n);
            total_steps += polish_maxlin(&work, cand);
            int sat = cnf_satisfied_count(in, cand);
            if (sat > local_best) local_best = sat;
            if (sat > best_sat) { best_sat = sat; memcpy(best_bits, cand, (size_t)n); }
            if (sat == m && cnf_verify(in, cand)) {
                memcpy(out->assignment, cand, (size_t)n);
                solved = 1;
                goto finish_restart;
            }
            if (cfg->use_repair) {
                int64_t flips = cfg->walk_flips > 0 ? cfg->walk_flips
                                                    : (20 * (int64_t)n > 100 ? 20 * (int64_t)n : 100);
                int wu = 0;
                total_steps += walksat(in, cand, &rng, flips, 0.5, hs, &wu);
                memcpy(cand, hs, (size_t)n);
                sat = cnf_satisfied_count(in, cand);
                if (sat > local_best) local_best = sat;
                if (sat > best_sat) { best_sat = sat; memcpy(best_bits, cand, (size_t)n); }
                if (sat == m && cnf_verify(in, cand)) {
                    memcpy(out->assignment, cand, (size_t)n);
                    solved = 1;
                    goto finish_restart;
                }
            }
            /* pulido CNF final desde el mejor modelo observado */
            memcpy(cand, best_bits, (size_t)n);
            total_steps += polish_cnf(in, cand);
            sat = cnf_satisfied_count(in, cand);
            if (sat > local_best) local_best = sat;
            if (sat > best_sat) { best_sat = sat; memcpy(best_bits, cand, (size_t)n); }
            if (sat == m && cnf_verify(in, cand)) {
                memcpy(out->assignment, cand, (size_t)n);
                solved = 1;
                goto finish_restart;
            }
            if (cfg->adaptive) {
                for (int ci = 0; ci < m; ci++) {
                    int ok = 0;
                    for (int j = 0; j < in->cw[ci]; j++) {
                        int lit = in->cl[3 * ci + j];
                        int val = best_bits[abs(lit) - 1];
                        if ((lit > 0 && val) || (lit < 0 && !val)) { ok = 1; break; }
                    }
                    if (!ok && cweight[ci] < cfg->max_clause_weight) cweight[ci]++;
                }
                apply_clause_weights(&work, cweight);
            }
finish_restart:
            if (solved) break;
            if (dl.enabled && wall_seconds() > dl.wall_limit) break;
        }
        rs_sat[restart] = local_best;
        if (solved) break;
    }

    /* Espectro de reinicios: donde se alcanzo el mejor valor y cuantas veces. */
    int best_restart = 0, best_hits = 0;
    for (int r = 0; r < restarts_used; r++) {
        if (rs_sat[r] == best_sat) {
            if (best_restart == 0) best_restart = r + 1;
            best_hits++;
        }
    }
    out->best_restart = best_restart;
    out->best_hits = best_hits;
    out->steps = total_steps;
    out->restarts_used = restarts_used;
    out->best_satisfied = best_sat;
    if (solved) {
        out->status = 1;
        out->verified = cnf_verify(in, out->assignment);
    } else {
        memcpy(out->assignment, best_bits, (size_t)n);
        out->status = 0;
    }
    out->time = wall_seconds() - t0;

done:
    free(cweight);
    free(work.eq_w);
    free(work.occ_w);
    free(best_bits);
    free(start);
    free(cand);
    free(hs);
    free(rs_sat);
}

/* ==================================================================== */
/* Selftest                                                             */
/* ==================================================================== */

static const char *SELFTEST_CNF_SAT =
    "p cnf 4 6\n"
    "1 2 3 0\n"
    "-1 2 4 0\n"
    "1 -2 -3 0\n"
    "2 3 4 0\n"
    "-1 -3 4 0\n"
    "-2 -3 -4 0\n";

static int selftest_verbose = 0;
static int selftest_fail = 0;

static void st_check(const char *name, int ok) {
    if (selftest_verbose || !ok) printf("[%s] %s\n", ok ? "OK" : "FALLO", name);
    if (!ok) selftest_fail++;
}

static int selftest(void) {
    /* 1. Identidad de Fourier por enumeracion exhaustiva (n = 10) */
    {
        char text[4096];
        int posn = snprintf(text, sizeof(text), "p cnf 10 25\n");
        Rng rng; rng_seed(&rng, 12345);
        for (int i = 0; i < 25; i++) {
            int a = rng_int(&rng, 10), b = rng_int(&rng, 9), c = rng_int(&rng, 8);
            if (b >= a) b++;
            if (c >= a) c++;
            if (c >= b) c++;
            int la = rng_bit(&rng) ? a + 1 : -(a + 1);
            int lb = rng_bit(&rng) ? b + 1 : -(b + 1);
            int lc = rng_bit(&rng) ? c + 1 : -(c + 1);
            posn += snprintf(text + posn, sizeof(text) - (size_t)posn,
                             "%d %d %d 0\n", la, lb, lc);
        }
        Instance in; char err[256];
        st_check("parse_dimacs", parse_dimacs(text, &in, err, sizeof(err)) == 0);
        build_cnf_occ(&in);
        build_linear(&in);
        int ok_id = 1, ok_u = 1;
        uint8_t bits[10];
        for (int mask = 0; mask < (1 << 10); mask++) {
            for (int v = 0; v < 10; v++) bits[v] = (uint8_t)((mask >> v) & 1);
            int sat = cnf_satisfied_count(&in, bits);
            LinState st; lin_state_init(&st, &in, bits);
            if (st.U != in.B + 4 * (int64_t)(in.m - sat)) ok_u = 0;
            int64_t rec = 0;
            for (int e = 0; e < in.q; e++)
                if (!eq_satisfied_direct(&in, e, bits)) rec += in.eq_w[e];
            if (rec != st.U) ok_u = 0;
            if (in.W - st.U != 4 * (int64_t)sat) ok_id = 0;
            lin_state_free(&st);
        }
        st_check("identidad U = B + 4(m - sat) en las 2^10 asignaciones", ok_u);
        st_check("score = W - U = 4*sat en las 2^10 asignaciones", ok_id);

        /* 2. flip incremental vs evaluacion directa */
        {
            LinState st; uint8_t b0[10];
            Rng r2; rng_seed(&r2, 999);
            random_start_bits(10, &r2, b0);
            lin_state_init(&st, &in, b0);
            int64_t U = st.U;
            int ok_flip = 1;
            for (int i = 0; i < 500; i++) {
                int v = rng_int(&r2, 10);
                U += lin_flip(&st, v);
                int64_t rec = 0;
                for (int e = 0; e < in.q; e++)
                    if (!eq_satisfied_direct(&in, e, st.bits)) rec += in.eq_w[e];
                if (rec != U) { ok_flip = 0; break; }
            }
            st_check("flip incremental == evaluacion directa (500 flips)", ok_flip);
            lin_state_free(&st);
        }
        instance_free(&in);
    }

    /* 3. solve sobre instancia SAT pequena */
    {
        Instance in; char err[256];
        parse_dimacs(SELFTEST_CNF_SAT, &in, err, sizeof(err));
        build_cnf_occ(&in); build_linear(&in);
        Config c; config_default(&c);
        c.restarts = 5; c.seed = 1; c.orders[0] = 1; c.n_orders = 1;
        SolveResult r;
        solve(&in, &c, &r);
        st_check("solve SAT (n=4)", r.status == 1 && r.verified == 1);
        if (r.status == 1) st_check("modelo verificado contra la CNF", cnf_verify(&in, r.assignment));
        free(r.assignment);
        instance_free(&in);
    }

    /* 4. unpolar 3-CNF completa (8 clausulas sobre 3 variables): UNKNOWN */
    {
        Instance in; char err[256];
        const char *txt =
            "p cnf 3 8\n"
            "1 2 3 0\n1 2 -3 0\n1 -2 3 0\n1 -2 -3 0\n"
            "-1 2 3 0\n-1 2 -3 0\n-1 -2 3 0\n-1 -2 -3 0\n";
        parse_dimacs(txt, &in, err, sizeof(err));
        build_cnf_occ(&in); build_linear(&in);
        Config c; config_default(&c);
        c.restarts = 20; c.seed = 1; c.max_moves = 5000; c.orders[0] = 1; c.n_orders = 1;
        SolveResult r;
        solve(&in, &c, &r);
        st_check("UNSAT no se declara SAT (devuelve UNKNOWN)", r.status == 0);
        free(r.assignment);
        instance_free(&in);
    }

    /* 5. pulido CNF termina en maximo local debil */
    {
        char text[4096];
        int posn = snprintf(text, sizeof(text), "p cnf 30 128\n");
        Rng rng; rng_seed(&rng, 7);
        for (int i = 0; i < 128; i++) {
            int a = rng_int(&rng, 30), b = rng_int(&rng, 29), c = rng_int(&rng, 28);
            if (b >= a) b++;
            if (c >= a) c++;
            if (c >= b) c++;
            int la = rng_bit(&rng) ? a + 1 : -(a + 1);
            int lb = rng_bit(&rng) ? b + 1 : -(b + 1);
            int lc = rng_bit(&rng) ? c + 1 : -(c + 1);
            posn += snprintf(text + posn, sizeof(text) - (size_t)posn, "%d %d %d 0\n", la, lb, lc);
        }
        Instance in; char err[256];
        parse_dimacs(text, &in, err, sizeof(err));
        build_cnf_occ(&in); build_linear(&in);
        uint8_t bits[30];
        Rng r2; rng_seed(&r2, 31);
        random_start_bits(30, &r2, bits);
        int before = in.m - cnf_satisfied_count(&in, bits);
        (void)polish_cnf(&in, bits);
        int after = in.m - cnf_satisfied_count(&in, bits);
        CnfEval ev; eval_init(&ev, &in, bits);
        int weak = 1;
        for (int v = 0; v < 30; v++) {
            int d = eval_flip(&ev, v);
            (void)eval_flip(&ev, v);
            if (d < 0) weak = 0;
        }
        st_check("polish_cnf no empeora", after <= before);
        st_check("polish_cnf termina en maximo local debil", weak);
        eval_free(&ev);
        instance_free(&in);
    }

    /* 6. presupuesto max_moves respetado */
    {
        Instance in; char err[256];
        parse_dimacs(SELFTEST_CNF_SAT, &in, err, sizeof(err));
        build_cnf_occ(&in); build_linear(&in);
        uint8_t b0[4] = {0, 0, 0, 0}, outb[4];
        HessResult hr;
        Deadline dl; dl.enabled = 0; dl.wall_limit = 0;
        hess_maxlin(&in, b0, 1, VAR_INF, 7, NULL, &dl, outb, &hr);
        st_check("hess_maxlin respeta max_moves", hr.steps <= 7);
        instance_free(&in);
    }

    printf("selftest_hess_c: %s\n", selftest_fail == 0 ? "OK" : "FALLOS");
    return selftest_fail == 0 ? 0 : 1;
}

/* ==================================================================== */
/* CLI                                                                  */
/* ==================================================================== */

static void usage(void) {
    fprintf(stderr,
        "uso: hess_sat_c instancia.cnf [opciones]\n"
        "  --restarts R          reinicios (def. 3)\n"
        "  --seed S              semilla (def. 0)\n"
        "  --orders a,b,c        ordenes (def. 1)\n"
        "  --variant inf|classic|inf-break (def. inf)\n"
        "  --time-limit SEC      presupuesto de reloj (def. sin limite)\n"
        "  --max-moves M         presupuesto de movimientos por hess_maxlin\n"
        "  --repair 0|1          WalkSAT (def. 1)\n"
        "  --walk-flips K        volteos WalkSAT (def. max(100,20n))\n"
        "  --adaptive 0|1        pesos adaptativos (def. 0)\n"
        "  --max-cost-weight W   tope de peso adaptativo (def. 8)\n"
        "  --stats               lineas 'c stat k=v' por stdout\n"
        "  --quiet               no imprimir el modelo\n"
        "  --selftest            pruebas internas\n");
}

static void print_model(const Instance *in, const uint8_t *bits) {
    printf("v");
    for (int v = 0; v < in->n; v++) printf(" %d", bits[v] ? v + 1 : -(v + 1));
    printf(" 0\n");
}

int main(int argc, char **argv) {
    const char *path = NULL;
    Config cfg;
    config_default(&cfg);
    int stats = 0, quiet = 0;

    for (int i = 1; i < argc; i++) {
        const char *a = argv[i];
        if (!strcmp(a, "--selftest")) { selftest_verbose = 1; return selftest(); }
        else if (!strcmp(a, "--stats")) stats = 1;
        else if (!strcmp(a, "--quiet")) quiet = 1;
        else if (!strcmp(a, "--restarts") && i + 1 < argc) { cfg.restarts = atoi(argv[++i]); }
        else if (!strcmp(a, "--seed") && i + 1 < argc) { cfg.seed = (uint64_t)strtoull(argv[++i], NULL, 10); }
        else if (!strcmp(a, "--max-moves") && i + 1 < argc) { cfg.max_moves = strtoll(argv[++i], NULL, 10); }
        else if (!strcmp(a, "--walk-flips") && i + 1 < argc) { cfg.walk_flips = strtoll(argv[++i], NULL, 10); }
        else if (!strcmp(a, "--time-limit") && i + 1 < argc) { cfg.time_limit = atof(argv[++i]); }
        else if (!strcmp(a, "--max-cost-weight") && i + 1 < argc) { cfg.max_clause_weight = strtoll(argv[++i], NULL, 10); }
        else if (!strcmp(a, "--repair") && i + 1 < argc) { cfg.use_repair = atoi(argv[++i]) != 0; }
        else if (!strcmp(a, "--adaptive") && i + 1 < argc) { cfg.adaptive = atoi(argv[++i]) != 0; }
        else if (!strcmp(a, "--variant") && i + 1 < argc) {
            const char *v = argv[++i];
            if (!strcmp(v, "classic")) cfg.variant = VAR_CLASSIC;
            else if (!strcmp(v, "inf")) cfg.variant = VAR_INF;
            else if (!strcmp(v, "inf-break")) cfg.variant = VAR_INF_BREAK;
            else { fprintf(stderr, "error: variante desconocida\n"); return 2; }
        }
        else if (!strcmp(a, "--orders") && i + 1 < argc) {
            const char *s = argv[++i];
            cfg.n_orders = 0;
            while (*s && cfg.n_orders < 3) {
                cfg.orders[cfg.n_orders++] = atoi(s);
                while (*s && *s != ',') s++;
                if (*s == ',') s++;
            }
        }
        else if (a[0] == '-') { fprintf(stderr, "error: opcion %s\n", a); usage(); return 2; }
        else path = a;
    }
    if (!path) { usage(); return 2; }

    size_t len = 0;
    char *text = read_file(path, &len);
    if (!text) { fprintf(stderr, "error: no se puede leer %s\n", path); return 2; }

    Instance in;
    char err[256];
    if (parse_dimacs(text, &in, err, sizeof(err)) != 0) {
        fprintf(stderr, "error: %s\n", err);
        free(text);
        return 2;
    }
    free(text);
    build_cnf_occ(&in);
    build_linear(&in);

    if (stats) {
        printf("c stat n=%d m=%d q=%d W=%" PRId64 " B=%" PRId64
               " taut=%d restarts=%d seed=%" PRIu64 " orders=%d variant=%d\n",
               in.n, in.m, in.q, in.W, in.B, in.tautologies,
               cfg.restarts, cfg.seed, cfg.orders[0], cfg.variant);
    }

    if (in.trivial_unsat) {
        if (stats) printf("c stat status=UNSAT reason=%s time=0.000000\n",
                          in.unsat_reason ? in.unsat_reason : "trivial");
        printf("s UNSATISFIABLE\n");
        instance_free(&in);
        return 20;
    }

    SolveResult r;
    solve(&in, &cfg, &r);

    if (stats) {
        printf("c stat status=%s verified=%d sat=%d/%d deficit=%d steps=%" PRId64
               " restarts_used=%d best_restart=%d best_hits=%d"
               " unsat_candidate=%d time=%.6f\n",
               r.status == 1 ? "SAT" : (r.status < 0 ? "UNSAT" : "UNKNOWN"),
               r.verified, r.best_satisfied, in.m, in.m - r.best_satisfied,
               r.steps, r.restarts_used, r.best_restart, r.best_hits,
               r.status == 0 ? 1 : 0, r.time);
    }
    if (r.status == 1) {
        if (r.verified && !quiet) print_model(&in, r.assignment);
        printf("s SATISFIABLE\n");
        free(r.assignment);
        instance_free(&in);
        return 10;
    }
    printf("s UNKNOWN\n");
    free(r.assignment);
    instance_free(&in);
    return 0;
}
