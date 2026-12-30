#MAZER 512
from random import choices
from pickle import load,dump
lis=input()
if lis:
    MAZE=eval(lis)  #MAZE=[[row,column,state]]  state: 0=floor,1=wall,2=starting,3=goal
cells={(x[0],x[1]):x[2] for x in MAZE}
#element=Label(mw,bg='grey',height=2,width=4)
with open('mazer_memory_512.bin','rb') as fh:
    memory=load(fh)
visits=[0]*len(MAZE)
CellCoords=list(cells.keys())
rows,columns=max([x[0] for x in CellCoords])+1,max([x[1] for x in CellCoords])+1
CellStates=list(cells.values())
medal=CellCoords[CellStates.index(3)]
fuel=CellCoords[CellStates.index(2)]
visits[CellCoords.index(fuel)]+=1
current=list(fuel)
lu=current[0]-1==-1 or cells[(current[0]-1,current[1])]==1
ld=current[0]+1==rows or cells[(current[0]+1,current[1])]==1
ll=current[1]-1==-1 or cells[(current[0],current[1]-1)]==1
lr=current[1]+1==columns or cells[(current[0],current[1]+1)]==1
lm=choices([0,1,2,3],[1-lu,1-ld,1-ll,1-lr])[0]
if lm==0:
    current[0]-=1
    u=current[0]-1==-1 or cells[(current[0]-1,current[1])]==1
    l=current[1]-1==-1 or cells[(current[0],current[1]-1)]==1
    r=current[1]+1==columns or cells[(current[0],current[1]+1)]==1
elif lm==1:
    current[0]+=1
    u=current[0]+1==rows or cells[(current[0]+1,current[1])]==1
    l=current[1]+1==columns or cells[(current[0],current[1]+1)]==1
    r=current[1]-1==-1 or cells[(current[0],current[1]-1)]==1
    ll,lr=lr,ll
elif lm==2:
    current[1]-=1
    u=current[1]-1==-1 or cells[(current[0],current[1]-1)]==1
    l=current[0]+1==rows or cells[(current[0]+1,current[1])]==1
    r=current[0]-1==-1 or cells[(current[0]-1,current[1])]==1
    ll,lr=ld,lu
elif lm==3:
    current[1]+=1
    u=current[1]+1==columns or cells[(current[0],current[1]+1)]==1
    l=current[0]-1==-1 or cells[(current[0]-1,current[1])]==1
    r=current[0]+1==rows or cells[(current[0]+1,current[1])]==1
    ll,lr=lu,ld
lu=0
ls=1
counter=0
face=lm
lm=0
HorrorsBeyondYourComprehension=({(x,0):x for x in range(4)}|{(0,x):x for x in range(4)}|{(1,1):0,(2,1):3,(3,1):2,(1,2):3,(2,2):1,(3,2):0,(1,3):2,(2,3):0,(3,3):1})    #{(face,lm):new_face}
while tuple(current)!=medal:
    ts=not visits[CellCoords.index(tuple(current))]
    state=(lm,ts,ls,u,l,r,lu,ll,lr)
    mirrored=(lm if lm in (0,1) else 5-lm,ts,ls,u,r,l,lu,lr,ll)
    m=memory[state]
    ls=ts
    visits[CellCoords.index(tuple(current))]+=1
    lu,ll,lr=u,l,r
    lm=choices([0,1,2,3],m)[0]
    face=HorrorsBeyondYourComprehension[(face,lm)]    #0=up 1=down 2=left 3=right
    if face==0:
        current[0]-=1
        u=current[0]-1==-1 or cells[(current[0]-1,current[1])]==1
        l=current[1]-1==-1 or cells[(current[0],current[1]-1)]==1
        r=current[1]+1==columns or cells[(current[0],current[1]+1)]==1
    elif face==1:
        current[0]+=1
        u=current[0]+1==rows or cells[(current[0]+1,current[1])]==1
        l=current[1]+1==columns or cells[(current[0],current[1]+1)]==1
        r=current[1]-1==-1 or cells[(current[0],current[1]-1)]==1
    elif face==2:
        current[1]-=1
        u=current[1]-1==-1 or cells[(current[0],current[1]-1)]==1
        l=current[0]+1==rows or cells[(current[0]+1,current[1])]==1
        r=current[0]-1==-1 or cells[(current[0]-1,current[1])]==1
    elif face==3:
        current[1]+=1
        u=current[1]+1==columns or cells[(current[0],current[1]+1)]==1
        l=current[0]-1==-1 or cells[(current[0]-1,current[1])]==1
        r=current[0]+1==rows or cells[(current[0]+1,current[1])]==1
    if not visits[CellCoords.index(tuple(current))]:
        memory[state][lm]+=.5
        if state!=mirrored or 2<=lm<=3:
            memory[mirrored][lm if lm in (0,1) else 5-lm]+=.5
    counter+=1
    if counter>=50000:
        break
with open('mazer_memory_512.bin','wb') as fh:
    dump(memory,fh)
print(counter)
print(visits)
