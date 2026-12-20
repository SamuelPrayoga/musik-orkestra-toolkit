rm -f ls_*.wav; BASS_REL=5.0 python3 arrange_ls.py ls_raw.mp3 && python3 drums_ls.py && REMIX=1 BASS_REL=5.0 python3 arrange_ls.py ls_raw.mp3 && LIM_ATK=10 LIM_REL=300 python3 master_std.py ls_full.wav /tmp/claude-0/ls.mp3 -12
echo EXIT
