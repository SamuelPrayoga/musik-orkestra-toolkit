#!/usr/bin/env bash
# Restore the orchestral church-song toolkit into ~/work/orch from this backup (scripts + configs + references)
# and the free sample libraries from GitHub.  Run from the folder that holds this file:  bash SETUP.sh
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"; W=~/work/orch; mkdir -p "$W"; cd "$W"
cp "$HERE"/scripts/*.py "$HERE"/scores/*.py .; cp "$HERE"/config/* .; mkdir -p video; cp "$HERE"/video/*.py video/
# references (converted back to the wav names the scripts read)
ffmpeg -loglevel error -y -i "$HERE/refs/Tagading_bpm_125.mp3" tg125.wav
ffmpeg -loglevel error -y -i "$HERE/refs/ref_kau_drums.mp3" ref_kau_drums.wav
ffmpeg -loglevel error -y -i "$HERE/refs/ref_kau_bass.mp3" ref_kau_bass.wav
ffmpeg -loglevel error -y -i "$HERE/refs/ref_debatangku_drums.mp3" ref_drums_sep.wav
ffmpeg -loglevel error -y -i "$HERE/refs/ref_debatangku_bass.mp3" ref_bass_sep.wav
# tools
(command -v fluidsynth >/dev/null && command -v ffmpeg >/dev/null) || (sudo apt-get update -qq && sudo apt-get install -y -qq fluidsynth ffmpeg)
pip install -q --break-system-packages numpy scipy soundfile pyloudnorm pretty_midi mido pillow opencv-contrib-python-headless 2>/dev/null || true
# sample libraries (all free / CC licences, all on GitHub)
[ -d gugs_repo ] || git clone -q --depth 1 https://github.com/mrbumpy409/GeneralUser-GS gugs_repo            # GM soundfont (pad, pizz, tutti, celesta, glock, bells)
[ -d vsco ] || git clone -q --depth 1 https://github.com/sgossner/VSCO-2-CE vsco                              # strings, winds, brass, harp, organ, timpani
[ -d avl ] || git clone -q --depth 1 https://github.com/studiorack/avl-drumkits avl                            # AVL drum kit (kick, snare, toms, hats)
[ -d salamander ] || git clone -q --depth 1 https://github.com/sfzinstruments/SalamanderGrandPiano salamander  # grand piano
if [ ! -d sso ]; then                                                                                          # Sonatina: string section sustains only
  git clone -q --depth 1 --no-checkout --filter=blob:none https://github.com/peastman/sso sso
  (cd sso && git ls-tree -r --name-only HEAD "Sonatina Symphonic Orchestra/Samples" | grep -E "/(1st Violins|2nd Violins|Violas|Celli)/.*-sus-" | tr '\n' '\0' | xargs -0 git checkout HEAD -- && rm -rf .git)
fi
if [ ! -d smd ]; then                                                                                          # SM Drums: only crash + ride (cymbals)
  git clone -q --depth 1 --no-checkout --filter=blob:none https://github.com/sfzinstruments/SMDrums smd
  (cd smd && git checkout HEAD -- Programs && python3 - <<'EOF'
import re,subprocess
p=[]
for m in ['crash16','crash17','ride20tip','ride20bell','kick','snare65reg','sidestick','tom1','tom2','tom4','closedhat','foothat','closedopenhat']:
    p+=[s.strip().replace('..\\','').replace('\\','/') for s in re.findall(r'sample=(.+\.wav)',open(f'Programs/mappings/smdrums_sfz_{m}.sfz').read())]
p=sorted(set(p))
for i in range(0,len(p),400): subprocess.run(['git','checkout','HEAD','--']+p[i:i+400],check=True)
EOF
  rm -rf .git)
fi
if [ ! -d kits/WilkinsonAudio.NakedDrums ]; then                                                               # Naked Drums (Yamaha Recording Custom, CC-BY 4.0): kit drum standar
  mkdir -p kits; git clone -q --depth 1 --filter=blob:none --no-checkout https://github.com/sfzinstruments/WilkinsonAudio.NakedDrums kits/WilkinsonAudio.NakedDrums
  (cd kits/WilkinsonAudio.NakedDrums && git config gc.auto 0 && git checkout HEAD -- "Wilkinson Audio/Naked Drums/Data" LICENSE README.md)
fi
python3 ndkit.py                                                                                               # unduh hanya sampel yang dipakai (sekitar 1150 berkas, 4-5 menit)
[ -d video/edsr ] || git clone -q --depth 1 https://github.com/Saafke/EDSR_Tensorflow video/edsr               # photo super-resolution model (HD backgrounds)
echo "toolkit restored in $W"
