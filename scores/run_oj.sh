rm -f oj_*.wav; BASS_REL=5.0 python3 arrange_oj.py oj_raw.mp3 && python3 dyn_env.py oj_ 80 arrange_oj.py 14 34 42 && LIM_ATK=10 LIM_REL=300 python3 master_std.py oj_full.wav /tmp/claude-0/oj.mp3 -12
echo EXIT
