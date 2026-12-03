import json
d=open('data.json',encoding='utf-8').read()
src=open('sadovnjak.src.html',encoding='utf-8').read()
open('sadovnjak.html','w',encoding='utf-8').write(src.replace('/*DATA*/null',d))
print('ok')
