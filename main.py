import json,os
W=' \t'
try:s,d=os.sys.argv[1:3]
except:
 x,y=map(os.getenv,('MAKEFUN_INPUT_DIR','MAKEFUN_OUTPUT_DIR'));f,=os.listdir(x);s=x+'/'+f;d=y+'/'+f[:-2]+'out'
t=open(s,newline='').read()+'\n';i=h=0;o=[]
while t[i:]:
 r=[]
 while 1:
  while t[i]in W:i+=1
  k=i
  if t[i]=='"':
   k+=1
   while t[k]!='"'or t[k+1]=='"':k+=1+(t[k]=='"')
   v=t[i+1:k].replace('""','"');i=k+1
   while t[i]in W:i+=1
  else:
   while t[i]not in',\r\n':i+=1
   v=t[k:i].strip(W)
  r+=v or None,
  if t[i]!=',':i+=1+(t[i]>'\n');break
  i+=1
 if any(r):
  if h:o+=dict(zip(h,r+[None]*99)),
  else:h=[(v or'').strip(W)for v in r]
json.dump(o,open(d,'w'),ensure_ascii=0,separators=(',',':'))
