#MAZER STUDIO
from tkinter import *
def wallrun(zz):
    global wallrunner
    wallrunner=not wallrunner
    swTitle['text']=str(wallrunner)
def waller(zz):
    self=zz.widget
    index=TKINTER_grid.index(self)
    if grid[index][3]==0:
        grid[index][3]=1
        self['bg']="#B10808"
    elif grid[index][3]==1:
        grid[index][3]=0
        self['bg']='grey'
def morph(zz):
    if wallrunner:
        waller(zz)
def goldilocks(zz):
    global medal,columns
    if medal:
        index=medal[0]*columns+medal[1]
        grid[index][3]=0
        grid[index][0]['bg']='grey'
    self=zz.widget
    index=TKINTER_grid.index(self)
    grid[index][3]=3
    self['bg']="#DECD0B"
    medal=(grid[index][1],grid[index][2])
def ignition(zz):
    global fuel,columns
    if fuel:
        index=fuel[0]*columns+fuel[1]
        grid[index][3]=0
        grid[index][0]['bg']='grey'
    self=zz.widget
    index=TKINTER_grid.index(self)
    grid[index][3]=2
    self['bg']="#0B1DDE"
    fuel=(grid[index][1],grid[index][2])
mw=Tk(className=' Mazer Studio')
mw['bg']="#5AD56A"
mw.resizable(width=False,height=False)
sw=Tk(className=' Controls')
swTitle=Label(sw,font=('Algerian',20),text='False')
swTitle.pack()
Button(sw,font=('Algerian',20),text='Save and Close',command=lambda: [x.destroy() for x in (mw,sw)]).pack(padx=2)
grid=[]
TKINTER_grid=[]
rows=15
columns=15
wallrunner=False
medal=False
fuel=False
for i in range(rows):
    for j in range(columns):
        element=Label(mw,bg='grey',height=2,width=4)
        mw.bind('<W>',wallrun)
        element.bind('<Button-1>',waller)
        element.bind('<Button-3>',ignition)
        element.bind('<Button-2>',goldilocks)   # Left-Click: toggle wall, Right-Click: set as starting, Middle-Click: set as goal 
        element.bind('<Enter>',morph)
        grid.append([element,i,j,0])    #[element,row,column,state]  state: 0=floor,1=wall,2=starting,3=goal
        TKINTER_grid.append(element)
        element.grid(row=i,column=j,padx=3,pady=3)
mainloop()
MAZE=[x[1:] for x in grid]
print(MAZE)
