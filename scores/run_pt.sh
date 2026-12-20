rm -f pt_*.wav; BASS_REL=5.0 python3 arrange_pt.py pt_raw.mp3 && LIM_ATK=10 LIM_REL=300 python3 master_std.py pt_full.wav /tmp/claude-0/pt.mp3 -12
echo EXIT
