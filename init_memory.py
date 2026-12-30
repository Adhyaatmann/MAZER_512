#FRESH MEMORY 512 version
from pickle import dump
"""
states:(last move: 0=forward wrt previous move, 1=backward wrt previous move, 2=turn left wrt previous move, 3=turn right wrt previous move;
        current square: 0=old, 1=new;
        last square: 0=old, 1=new;
        wall up: 0=False, 1=True;
        #THERE IS NEVER A WALL BEHIND YOU CUZ OF RELATIVE VIEW 
        wall left: 0=False, 1=True;
        wall right: 0=False, 1=True;
        prev wall up: 0=False, 1=True;
        #THERE WAS NEVER A WALL BEHIND YOU CUZ OF RELATIVE VIEW
        prev wall left: 0=False, 1=True;   #previous wall directions are relative to bot facing direction which is dependent on second last move
        prev wall right: 0=False, 1=True)  #wall directions are relative to bot facing direction which is dependent on last move
weights=[move a step,turn back and move a step,turn left and move a step,turn right and move a step] #facing direction depends on last move
memory={state:weights}
"""
memory={(lm,ts,ls,u,l,r,lu,ll,lr):[1-u,1,1-l,1-r] 
        for lm in range(4) for ts in range(2) for ls in range(2) for u in range(2) for l in range(2) for r in range(2) for lu in range(2) for ll in range(2) for lr in range(2) 
        if not((lm==0 and lu) or (lm==2 and ll) or (lm==3 and lr)) and not(lm==1 and ts)}
with open('mazer_memory_512.bin','wb') as fh:
    dump(memory,fh)
print(memory,len(memory),sep='\n')
