/* aead.c: AES-256-GCM with OpenSSL: encrypt a record, then decrypt it as sent, with one bit flipped, and with
 * the header changed */
#include <openssl/evp.h>
#include <openssl/rand.h>
#include <stdio.h>
#include <string.h>

static int seal(const unsigned char *key, const unsigned char *iv, const unsigned char *ad, int adn,
                const unsigned char *pt, int n, unsigned char *ct, unsigned char *tag) {
    EVP_CIPHER_CTX *c = EVP_CIPHER_CTX_new();
    int len, ok = EVP_EncryptInit_ex(c, EVP_aes_256_gcm(), NULL, key, iv) == 1 &&
                  EVP_EncryptUpdate(c, NULL, &len, ad, adn) == 1 &&        /* authenticated, not encrypted */
                  EVP_EncryptUpdate(c, ct, &len, pt, n) == 1 && EVP_EncryptFinal_ex(c, ct + len, &len) == 1 &&
                  EVP_CIPHER_CTX_ctrl(c, EVP_CTRL_GCM_GET_TAG, 16, tag) == 1;
    EVP_CIPHER_CTX_free(c);
    return ok;
}

static int unseal(const unsigned char *key, const unsigned char *iv, const unsigned char *ad, int adn,
                  const unsigned char *ct, int n, unsigned char *tag, unsigned char *pt) {
    EVP_CIPHER_CTX *c = EVP_CIPHER_CTX_new();
    int len, ok = EVP_DecryptInit_ex(c, EVP_aes_256_gcm(), NULL, key, iv) == 1 &&
                  EVP_DecryptUpdate(c, NULL, &len, ad, adn) == 1 && EVP_DecryptUpdate(c, pt, &len, ct, n) == 1 &&
                  EVP_CIPHER_CTX_ctrl(c, EVP_CTRL_GCM_SET_TAG, 16, tag) == 1 &&
                  EVP_DecryptFinal_ex(c, pt + len, &len) == 1;               /* checks the tag */
    EVP_CIPHER_CTX_free(c);
    return ok;
}

int main(void) {
    unsigned char key[32], iv[12], tag[16], ct[64], pt[64] = {0};
    unsigned char hdr[5] = {23, 3, 3, 0, 46};            /* a record header like TLS's: type, version, length */
    const char *msg = "8901058000290|maggi|384 kcal|e";
    int n = (int)strlen(msg);
    RAND_bytes(key, sizeof key), RAND_bytes(iv, sizeof iv);   /* a fresh key; never the same iv twice */
    seal(key, iv, hdr, 5, (const unsigned char *)msg, n, ct, tag);
    printf("plaintext  %d bytes, ciphertext %d bytes + a 16-byte tag\n", n, n);
    printf("as sent:          %s\n", unseal(key, iv, hdr, 5, ct, n, tag, pt) ? (char *)pt : "REJECTED");
    ct[7] ^= 0x01;
    memset(pt, 0, sizeof pt);
    printf("one bit flipped:  %s\n", unseal(key, iv, hdr, 5, ct, n, tag, pt) ? (char *)pt : "REJECTED");
    ct[7] ^= 0x01, hdr[4] = 45;
    printf("header changed:   %s\n", unseal(key, iv, hdr, 5, ct, n, tag, pt) ? (char *)pt : "REJECTED");
    return 0;
}
