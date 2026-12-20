rm -f mt_*.wav; BASS_REL=5.0 python3 arrange_mt.py mt_raw.mp3 && LIM_ATK=10 LIM_REL=300 python3 master_std.py mt_full.wav /tmp/claude-0/mt.mp3 -12
echo EXIT
