#!/bin/sh
# tools/view.sh NAME 'beat=..&auto=..' 3,5 ...   -> one sheet of stills, two across
S=${OUT:-build/shots}; rm -rf "$S/$1"; mkdir -p "$S"; n=$1; shift
timeout 55 python3 tools/shoot.py "$S/$n" "$@" | grep -i "pageerr\|missing" | cut -c1-600
python3 - "$S/$n" <<'PY'
import sys,glob; from PIL import Image
f=[x for x in sorted(glob.glob(sys.argv[1]+'/*.png')) if 'sheet' not in x]; print([x.split('/')[-1][:-4] for x in f]); s=Image.new('RGB',(1920,540*-(-len(f)//2)))
[s.paste(Image.open(x).convert('RGB').resize((960,540)),(i%2*960,i//2*540)) for i,x in enumerate(f)]; s.save(sys.argv[1]+'.png')
PY
