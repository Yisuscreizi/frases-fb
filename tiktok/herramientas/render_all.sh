cd /home/claude/b3d; mkdir -p clips
i=1
for sm in glide:under hull:under dive:under tanks:under rise:under reactor:inside prop:under surface:none inside:inside below:under abyss:under; do
  s=${sm%%:*}; m=${sm##*:}; n=$(printf %02d $i)
  if [ ! -f clips/clip_$n.mp4 ]; then
    python3 sub3d.py -- $s fr_$s > log_$s.txt 2>&1
    python3 post.py fr_$s clips/tmp_$n.mp4 $m $i && mv clips/tmp_$n.mp4 clips/clip_$n.mp4
  fi
  echo "HECHO $n $s $(date +%T)" >> progreso.txt
  i=$((i+1))
done
echo FIN >> progreso.txt
