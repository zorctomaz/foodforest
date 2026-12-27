import json
d=open('data.json',encoding='utf-8').read()
src=open('sadovnjak.src.html',encoding='utf-8').read()
open('sadovnjak.html','w',encoding='utf-8').write(src.replace('/*RASTLINE*/',open('rastline.js',encoding='utf-8').read()).replace('/*DATA*/null',d))
m=open('sadovnjak.html',encoding='utf-8').read().replace('<head>','<head>\n<meta charset="UTF-8">',1)
open('model.html','w',encoding='utf-8').write(m)
print('ok')
