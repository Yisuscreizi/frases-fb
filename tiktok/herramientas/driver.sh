cd /home/claude/serie
ORDER="barco avion capsula trenbala puente tunel montana globo plataforma dron rascacielos motor portaaviones rompehielos tanque aerogenerador presa estacion gps helicoptero nuclear grua faro webb solar panama"
mode(){ t=$1; i=$2
 case "$t:$i" in barco:3|tunel:6|plataforma:2) echo under;; estacion:*|gps:*|webb:*) echo space;; capsula:0|capsula:1|capsula:2|capsula:3|capsula:7) echo space;; *) echo none;; esac; }
for t in $ORDER; do
  [ -f out/$t.mp4 ] && continue
  mkdir -p clips/$t
  for i in 0 1 2 3 4 5 6 7 8; do
    [ -f clips/$t/clip_0$i.mp4 ] && continue
    python3 /home/claude/b3d/kit.py -- $t:$i /home/claude/serie/fr/$t/$i > /dev/null 2>&1
    python3 /home/claude/b3d/post.py fr/$t/$i clips/$t/tmp.mp4 $(mode $t $i) $i && mv clips/$t/tmp.mp4 clips/$t/clip_0$i.mp4
    echo "$t $i $(date +%T)" >> prog.txt
  done
  idx=$(python3 -c "import json;T=json.load(open('temas.json'));print([x['id'] for x in T].index('$t'))")
  while [ ! -f voz/voz_$idx.wav ]; do sleep 30; done
  python3 build_p.py $t
  python3 /home/claude/frases-fb/tiktok/herramientas/hud.py p_$t.json clips/$t voz/voz_$idx.wav out/tmp_$t.mp4 out/$t.jpg > /dev/null 2>&1 && mv out/tmp_$t.mp4 out/$t.mp4
  cd /home/claude/frases-fb && mkdir -p tiktok/serie && cp /home/claude/serie/out/$t.mp4 tiktok/serie/$t.mp4 && git add tiktok/serie/$t.mp4 && git commit -qm "serie $t" && (git pull -q --rebase origin main; git push -q origin main); cd /home/claude/serie
  echo "LISTO $t $(date +%T)" >> prog.txt
done
echo FIN >> prog.txt
