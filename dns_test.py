import socket,sys
host='api.generativeai.googleapis.com'
print('Resolving', host)
try:
    res=socket.getaddrinfo(host,443)
    print('Resolved count:', len(res))
    for r in res[:3]:
        print(r)
except Exception as e:
    print('Resolve failed:', repr(e))
    sys.exit(1)
