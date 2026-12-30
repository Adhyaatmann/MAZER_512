#MAZER BEFORE RUN DISPLAY
from tkinter import *
lis=input()
if lis:
    MAZE=eval(lis)
mw=Tk(className=' Mazer Studio')
mw['bg']="#5AD56A"
mw.resizable(width=False,height=False)
for i in MAZE:
    element=Label(mw,height=2,width=4)
    if i[2]==1:
        element['bg']="#B10808"
    elif i[2]==2:
        element['bg']="#0B1DDE"
    elif i[2]==3:
        element['bg']="#DECD0B"
    element.grid(row=i[0],column=i[1])
mainloop()
