import sys
f,l,n=sys.argv[1],int(sys.argv[2]),int(sys.argv[3])
L=open(f).read().splitlines()
for i in range(l-1,min(len(L),l-1+n)): print(i+1,L[i][:170])
