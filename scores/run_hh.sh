rm -f hh_*.wav; BASS_REL=5.0 python3 arrange_hh.py hh_raw.mp3 && python3 drums_hh.py && REMIX=1 BASS_REL=5.0 python3 arrange_hh.py hh_raw.mp3 && LIM_ATK=10 LIM_REL=300 python3 master_std.py hh_full.wav /tmp/claude-0/hh.mp3 -12
echo EXIT
