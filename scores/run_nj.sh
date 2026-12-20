rm -f nj_*.wav; BASS_REL=5.0 python3 arrange_nj.py nj_raw.mp3 && LIM_ATK=10 LIM_REL=300 python3 master_std.py nj_full.wav /tmp/claude-0/nj.mp3 -12
echo EXIT
