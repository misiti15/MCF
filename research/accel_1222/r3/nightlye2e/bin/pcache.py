"""Page-cache residency of the open frames files (mincore via libc mmap). Educational only."""
import ctypes, os, sys, glob
libc = ctypes.CDLL("libc.so.6", use_errno=True)
libc.mmap.restype = ctypes.c_void_p
libc.mmap.argtypes = [ctypes.c_void_p, ctypes.c_size_t, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_long]
libc.munmap.argtypes = [ctypes.c_void_p, ctypes.c_size_t]
libc.mincore.argtypes = [ctypes.c_void_p, ctypes.c_size_t, ctypes.c_void_p]
PS = os.sysconf("SC_PAGE_SIZE")
def resident(path):
    sz = os.path.getsize(path)
    if sz == 0: return 0, 0
    fd = os.open(path, os.O_RDONLY)
    try:
        a = libc.mmap(None, sz, 1, 1, fd, 0)   # PROT_READ, MAP_SHARED
        n = (sz + PS - 1) // PS
        vec = (ctypes.c_ubyte * n)()
        r = libc.mincore(a, sz, vec)
        res = sum(1 for v in vec if v & 1) if r == 0 else 0
        libc.munmap(a, sz)
    finally:
        os.close(fd)
    return res * PS, sz
def main(root):
    tot = rs = 0
    for p in glob.glob(os.path.join(root, "month=*", "*.parquet")):
        r, s = resident(p); rs += r; tot += s
    print(f"{rs/1e9:.2f}/{tot/1e9:.2f}GB={rs/max(tot,1):.3f}")
if __name__ == "__main__":
    main(sys.argv[1])
