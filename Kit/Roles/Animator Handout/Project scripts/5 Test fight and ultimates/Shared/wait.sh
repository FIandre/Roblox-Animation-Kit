# waits until no other render runs (background Blender). Ends with an error if it takes too long, so nothing is drawn beside it
for i in $(seq 1 ${1:-100}); do n=$(powershell -NoProfile -c "@(Get-CimInstance Win32_Process -Filter \"name='blender.exe'\" | ? { \$_.CommandLine -match ' -b ' }).Count" | tr -d '\r'); [ "$n" = 0 ] && exit 0; sleep 5; done; echo "another render is still running"; exit 1
