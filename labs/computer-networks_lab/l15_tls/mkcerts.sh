#!/bin/sh
# mkcerts.sh: the keys and certificates of Lab 15, made with the openssl command (given; make makes them).
#
#     sh mkcerts.sh [DIR]          (DIR defaults to out/certs)
#
#   ca.crt        the lab's own certificate authority, "Network Lab CA" (an EC P-256 key; valid 10 years)
#   food.crt      the server food.test, signed by the CA; its names: food.test, localhost, IP 127.0.0.1, 10.0.0.2
#   wrong.crt     a server signed by the CA, but for wrong.test alone
#   expired.crt   food.test, signed by the CA, but valid only in January 2025
#   self.crt      food.test, signed by itself
#   client.crt    the client student-01, signed by the CA, for mutual TLS
#   other-ca.crt  another CA, which has signed none of these: a client that trusts only it trusts none of them
# Each .crt has its private key in the .key of the same name. Every key is made here: none is a secret anywhere else.
set -e
D=${1:-out/certs}
mkdir -p "$D"
cd "$D"
key() { openssl genpkey -algorithm EC -pkeyopt ec_paramgen_curve:P-256 -out "$1.key" 2>/dev/null; }
ca() {                                                 # ca NAME CN
    key "$1"
    openssl req -x509 -new -key "$1.key" -subj "/CN=$2" -days 3650 -out "$1.crt" \
        -addext "basicConstraints=critical,CA:TRUE" -addext "keyUsage=critical,keyCertSign,cRLSign"
}
signed() {                                             # signed NAME CN SAN USAGE: a certificate signed by ca
    key "$1"
    openssl req -new -key "$1.key" -subj "/CN=$2" -out "$1.csr"
    printf 'subjectAltName=%s\nextendedKeyUsage=%s\nbasicConstraints=CA:FALSE\n' "$3" "$4" > "$1.ext"
    openssl x509 -req -in "$1.csr" -CA ca.crt -CAkey ca.key -CAcreateserial -days 365 -extfile "$1.ext" \
        -out "$1.crt" 2>/dev/null
}
ca ca "Network Lab CA"
ca other-ca "Some Other CA"
signed food food.test "DNS:food.test,DNS:localhost,IP:127.0.0.1,IP:10.0.0.2" serverAuth
signed wrong wrong.test "DNS:wrong.test" serverAuth
signed client student-01 "DNS:student-01.lab" clientAuth
key self
openssl req -x509 -new -key self.key -subj "/CN=food.test" -days 365 -out self.crt \
    -addext "subjectAltName=DNS:food.test"
# the expired one: "openssl ca" can set the dates of a certificate (x509 -req counts days from now)
key expired
openssl req -new -key expired.key -subj "/CN=food.test" -addext "subjectAltName=DNS:food.test" -out expired.csr
printf '[ca]\ndefault_ca=lab\n[lab]\ndatabase=index.txt\nnew_certs_dir=.\nserial=serial\ndefault_md=sha256\n' \
    > ca.cnf
printf 'policy=any\ncopy_extensions=copy\n[any]\ncommonName=supplied\n' >> ca.cnf
: > index.txt
echo 1000 > serial
openssl ca -batch -config ca.cnf -cert ca.crt -keyfile ca.key -in expired.csr -out expired.crt -notext \
    -startdate 20250101000000Z -enddate 20250201000000Z 2>/dev/null
rm -f ./*.csr ./*.ext ./*.pem index.txt* serial* ca.srl ca.cnf
echo "mkcerts: in $D: $(ls ./*.crt | tr '\n' ' ')"
