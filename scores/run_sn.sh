rm -f sn_*.wav; BASS_REL=5.0 python3 arrange_sn.py sn_raw.mp3 && python3 dyn_env.py sn_ 54 arrange_sn.py 22 && LIM_ATK=10 LIM_REL=300 python3 master_std.py sn_full.wav /tmp/claude-0/sn.mp3 -12
echo EXIT
