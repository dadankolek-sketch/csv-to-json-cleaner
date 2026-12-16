import json,os,sys
W=' \t'
def p(t):
 n=len(t);i=0;R=[]
 while i<n:
  r=[]
  while 1:
   j=i
   while j<n and t[j] in W:j+=1
   if t[j:j+1]=='"':
    j+=1;k=j
    while k<n and(t[k]!='"'or t[k+1:k+2]=='"'):k+=1+(t[k]=='"')
    v=t[j:k].replace('""','"');j=k+1
    while j<n and t[j] in W:j+=1
   else:
    k=j
    while j<n and t[j] not in ',\r\n':j+=1
    v=t[k:j].strip(W)
   r+=v or None,
   i=j
   if t[i:i+1]!=',':break
   i+=1
  i+=t[i:i+1]in'\r\n'and 1+(t[i:i+2]=='\r\n')
  R+=r,
 return R
def main(a=None):
 a=a or sys.argv[1:]
 if len(a)>1:s,d=a[:2]
 else:
  x=os.environ.get('MAKEFUN_INPUT_DIR','/input')
  y=os.environ.get('MAKEFUN_OUTPUT_DIR','/output')
  f=min(f for f in os.listdir(x)if f[-3:]=='.in')
  s=x+'/'+f;d=y+'/'+f[:-2]+'out'
 R=[r for r in p(open(s,'rb').read().decode())if any(r)]
 h=[(v or'').strip(W)for v in(R or[[]])[0]]
 o=[dict(zip(h,r+[None]*len(h)))for r in R[1:]]
 open(d,'wb').write(json.dumps(o,ensure_ascii=False,separators=(',',':')).encode())
 return 0
__name__=='__main__'and main()
