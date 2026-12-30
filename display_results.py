#MAZER AFTER RUN DISPLAY
from tkinter import *
lis=input('MAZE: ')
if lis:
    MAZE=eval(lis)
lis2=input('visits:' )
if lis2:
    visits=eval(lis)
mw=Tk(className=' Mazer Studio')
mw['bg']="#5AD56A"
mw.resizable(width=False,height=False)
for i in range(len(MAZE)):
    element=Label(mw,height=2,width=4,text=visits[i])
    if MAZE[i][2]==0 and visits[i]:
        element['bg']="#F6AC2C"
    elif MAZE[i][2]==1:
        element['bg']="#B10808"
        element['fg']='white'
    elif MAZE[i][2]==2:
        element['bg']="#0B1DDE"
        element['fg']='white'
    elif MAZE[i][2]==3:
        element['bg']="#DECD0B"
        element['fg']='white'
    element.grid(row=MAZE[i][0],column=MAZE[i][1])
mainloop()
