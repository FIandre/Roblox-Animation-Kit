# full.sh ID tag : body pass, ground pass, staff pass, checks
D="$PROJECT/World Builder/Moonrise/Motion/Animation"; cd "$D"
rm -f Work/$1-lift.json Work/$1-staff.json
bash Build/bl.sh $1 $2 --first >/dev/null; cd "$D"; python Build/staff.py $1
bash Build/bl.sh $1 $2 ${3} | grep -vE "lane|Recorded"; cd "$D"; python Build/touch.py $1
