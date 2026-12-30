import os
os.environ['QT_QPA_PLATFORM']='offscreen'
import main
main.WIN=False
a=main.QApplication([])
a.setStyleSheet(main.STYLE)
w=main.Window()
for limit in (10,25,50,100,200,500):
    data=[]
    for j in range(limit+4):main.push(data,str(j),'',limit)
    assert len(data)==limit and data[-1]['t']=='4'
    main.push(data,'4','',limit)
    assert data[0]['t']=='4' and len(data)==limit
main.push(w.items,'text','',50)
main.push(w.items,'$x^2$','',50)
w.show();w.refresh();a.processEvents()
assert len(w.area.widget().findChildren(main.Clip))==2
w.kind.setCurrentIndex(1)
assert len(w.area.widget().findChildren(main.Clip))==1
w.search.setText('text')
assert not w.area.widget().findChildren(main.Clip)
w.remove(w.items[0]);assert len(w.items)==1
w.tab(1);assert w.stack.currentIndex()==1
print('OK history / UI')
