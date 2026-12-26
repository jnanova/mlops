/* thr.h: threads (Lab 10).
 *
 * The data: the 4799 products that have all seven nutrients below and a Nutri-Score grade. Each product is a
 * row of seven standardised numbers (mean 0, standard deviation 1). The question: does a product's grade match
 * the grade most common among its k nearest products (leave-one-out k-nearest neighbours)?
 *
 *   load_dataset(path, &ds)          the rows and grades from products.bin (given)
 *   knn_predict(ds, i, k)            the grade the k nearest other rows give row i                      (step 10.1)
 *   knn_rows(ds, lo, hi, k)          how many of rows lo to hi-1 are predicted correctly (given)
 *   knn_parallel(ds, k, nthreads)    the same count for all rows, with nthreads threads              (step 10.2)
 *   count_racy(nthreads, each)       nthreads threads each add 1 to a shared counter each times: wrong! (given)
 *   count_mutex(...)                 the same, each addition under a mutex                           (step 10.3)
 *   count_local(...)                 each thread counts in its own variable, and adds it in once      (step 10.4)
 *   count_atomic(...)                each addition an atomic fetch-and-add                            (step 10.5)
 */
#ifndef THR_H
#define THR_H

#define D 7                             /* energy, fat, saturated fat, carbohydrates, sugars, protein, salt */

struct dataset {
    int n;
    float *x;                           /* n rows of D numbers */
    char *grade;                        /* n grades, 'a' to 'e' */
};

int load_dataset(const char *path, struct dataset *ds);
void free_dataset(struct dataset *ds);
char knn_predict(const struct dataset *ds, int i, int k);
long knn_rows(const struct dataset *ds, int lo, int hi, int k);
long knn_parallel(const struct dataset *ds, int k, int nthreads);
long count_racy(int nthreads, long each);
long count_mutex(int nthreads, long each);
long count_local(int nthreads, long each);
long count_atomic(int nthreads, long each);
#endif
