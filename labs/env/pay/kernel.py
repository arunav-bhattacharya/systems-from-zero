"""Look into the kernel of the server: how many bytes wait there, and no program has read them?"""
wait = 0
for name in ("/proc/net/tcp", "/proc/net/tcp6"):
    for line in open(name).read().splitlines()[1:]:
        f = line.split(); port = int(f[1].split(":")[1], 16)
        if port == 8080 and f[3] != "0A": wait += int(f[4].split(":")[1], 16)   # 0A: the door itself, no connection
print("in the kernel of the server, not read by the program:", wait, "bytes")
