"""Same call shape as _Close.sweep: fork Pool + imap; one helper dies (as an out-of-memory kill would do)."""
import multiprocessing as mp, os, signal, time, threading
def task(i):
    if i==40 and not os.path.exists(F): open(F,"w").close(); os.kill(os.getpid(),signal.SIGKILL)
    time.sleep(.002); return i
import tempfile; F=tempfile.mktemp()
done=[]
def go():
    with mp.get_context("fork").Pool(2) as p: done.append(len(list(p.imap(task,range(400),chunksize=16))))
t=threading.Thread(target=go,daemon=True); t.start(); t.join(45)
print("finished" if done else "STILL WAITING after 45 s (all other work done); no timeout in the parent",done); os._exit(0)
