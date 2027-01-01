# cmp.sh : frame 0 with the approved camera under the approved picture
cd "$PROJECT/World Builder/Moonrise/Motion/Animation/Build"
node film.cjs BG4 proof 1280 720 0 cal "still&plain" 2>&1 | tail -1
cd ../Checks; python -c "
from PIL import Image
a=Image.open('../../../Lighting/Frames/BG4.png').convert('RGB').resize((1280,720));b=Image.open('BG4-cal-000.png').convert('RGB')
o=Image.new('RGB',(1280,1440));o.paste(a,(0,0));o.paste(b,(0,720));o.save('BG4-cal.png')"
