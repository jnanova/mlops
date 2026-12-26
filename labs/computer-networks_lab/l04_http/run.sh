#!/bin/sh
# run.sh: the experiment of Lab 4 (given; make run runs it).
./httpd 8080 &
pid=$!
sleep 0.3
U=http://127.0.0.1:8080
echo "== two files on one connection (curl -v, the lines that matter)"
curl -sv $U/ $U/style.css -o /dev/null -o /dev/null 2>&1 \
    | grep -E '^[<>*] (GET|HTTP|Content-|ETag|Connection|Re-using|Connected)'
tag=$(curl -sI $U/ | tr -d '\r' | sed -n 's/^ETag: //p')
echo "== again, with If-None-Match: $tag"
curl -s -o /dev/null -w '%{http_code}\n' -H "If-None-Match: $tag" $U/
echo "== a product"
curl -s $U/api/product/8904004400762
echo "== outside www"
curl -s --path-as-is $U/../Makefile
echo "== a stream of tokens, as they arrive"
curl -sN $U/api/stream | grep -v '^$' | tr '\n' ' '
echo
echo "== typed by hand, with HTTP/1.0"
printf 'GET /api/product/0000000000000 HTTP/1.0\r\n\r\n' | nc -q 1 127.0.0.1 8080
kill $pid
