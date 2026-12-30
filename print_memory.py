from pickle import load
with open('mazer_memory_512.bin','rb') as fh:
    print(load(fh))
