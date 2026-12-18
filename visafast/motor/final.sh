# Uso: bash final.sh <video> <salida.mp4>   (renderiza con render3.py, que incluye todas las escenas)
set -e
M="$(cd "$(dirname "$0")" && pwd)"; v=$1; out=$2
ffmpeg -y -loglevel error -i ${v}_raw.wav -af "highpass=f=75,afftdn=nf=-30,equalizer=f=3000:t=q:w=1.2:g=2,acompressor=threshold=-20dB:ratio=3:attack=4:release=90:makeup=3,loudnorm=I=-15:TP=-1.5:LRA=7,aresample=44100" ${v}_voz.wav
ST=$(python3 -c "import json,numpy as np;m=json.load(open('${v}_meta.json'));s=np.cumsum([0]+[x['dur'] for x in m]);print(json.dumps([round(x,3) for x in s[:-1]]))")
TOT=$(python3 -c "import json;print(sum(x['dur'] for x in json.load(open('${v}_meta.json'))))")
python3 "$M/render3.py" ${v}_meta.json ${v}_v.mp4
python3 "$M/music2.py" $TOT "$ST" ${v}_mus.wav
ffmpeg -y -loglevel error -i ${v}_v.mp4 -i ${v}_voz.wav -i ${v}_mus.wav -filter_complex "[1:a]asplit=2[a1][sc];[2:a]volume=0.32[m];[m][sc]sidechaincompress=threshold=0.04:ratio=6:attack=20:release=300[md];[a1][md]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[a]" -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -shortest "$out"
