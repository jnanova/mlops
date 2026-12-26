#!/bin/sh
# run.sh: the experiment of Lab 15 (given; make run runs it with sudo). tlsd on h2 (port 8443, and port 8444 with
# mutual TLS), tlsget on h1, over a link of 100 Mbit/s with a round trip of 40 ms.
N="ip netns exec"
mkdir -p out
../common/net2.sh up --rate 100 --delay 20 --queue 100 >/dev/null || exit 1
$N h2 ./tlsd -v 2> out/tlsd.txt &
$N h2 ./tlsd -p 8444 -C out/certs/ca.crt -v 2> out/tlsd_mtls.txt &
sleep 0.5
$N h1 ping -c 1 10.0.0.2 >/dev/null                   # so that h1 knows h2's MAC address before it is timed
echo "== three requests from h1, each on a new connection: a full handshake, then two resumed (tcpdump listens)"
echo "   (a round trip is 40 ms: TCP's handshake, TLS's, and the request and its reply make 3)"
$N h1 tcpdump -i eth0 -s 0 -U -w out/tls.pcap tcp port 8443 2>/dev/null &
sleep 0.5
$N h1 ./tlsget -r 3 10.0.0.2 8443 8901058000290
sleep 0.3
pkill -x tcpdump
sleep 0.3
echo "== what anyone on the path can read: the server name in each ClientHello, and nothing of the certificate"
echo "   packets that show 'food.test': $(tcpdump -r out/tls.pcap -A 2>/dev/null | grep -c 'food.test')"
echo "   packets that show 'Network Lab CA': $(tcpdump -r out/tls.pcap -A 2>/dev/null | grep -c 'Network Lab CA')"
echo "   (TLS 1.3 encrypts the certificate; Encrypted Client Hello (ECH) would hide the name too)"
echo "== the same server, by openssl s_client"
$N h1 openssl s_client -connect 10.0.0.2:8443 -servername food.test -CAfile out/certs/ca.crt -brief \
    </dev/null 2>&1 | grep -E "Protocol|Ciphersuite|Peer cert|Verification|Negotiated" | sed 's/^/   /'
echo "== certificates that must fail: a name the certificate is not for, and a CA we do not trust"
$N h1 ./tlsget -n www.food.test 10.0.0.2 8443 8901058000290
$N h1 ./tlsget -C out/certs/other-ca.crt 10.0.0.2 8443 8901058000290
echo "== mutual TLS on port 8444: without a certificate of ours, then with client.crt"
$N h1 ./tlsget 10.0.0.2 8444 8901058000290
$N h1 ./tlsget -c out/certs/client.crt -k out/certs/client.key 10.0.0.2 8444 8901058000290 | tail -1
echo "== the firewall of firewall.nft on h2"
t0=$(date +%s.%N)
$N h1 curl -s -m 3 http://10.0.0.2:8080/ >/dev/null
echo "   before: curl to port 8080 (nothing listens): exit $? after $(echo "$(date +%s.%N) - $t0" | bc | cut -c 1-4) s"
$N h2 nft -f firewall.nft
t0=$(date +%s.%N)
$N h1 curl -s -m 3 http://10.0.0.2:8080/ >/dev/null
echo "   after:  curl to port 8080: exit $? after $(echo "$(date +%s.%N) - $t0" | bc | cut -c 1-4) s"
echo "   (exit 7: refused at once, by a RST; exit 28: no answer at all, the SYN was dropped)"
$N h1 ./tlsget 10.0.0.2 8443 8901058000290 | tail -1
$N h1 ping -c 1 -W 1 10.0.0.2 | grep -E "packets"
echo "   the counters of the rules:"
$N h2 nft list ruleset | grep counter | sed -e 's/^[ \t]*/      /'
pkill -x tlsd
sleep 0.2
echo "== what tlsd on h2 reported"
cat out/tlsd.txt out/tlsd_mtls.txt | sed 's/^/   /'
../common/net2.sh down >/dev/null
