cd /home/claude/stoic
for e in ep62 ep63 ep64 ep65 ep66; do
 python3 vo2.py $e >/dev/null 2>&1; python3 build2.py $e | tail -1
 rm -rf eps/$e/final.mp4; node render2.js $e > eps/$e/render.log 2>&1; echo "$e $(tail -1 eps/$e/render.log)"
done
echo ALLDONE
