set -eu
python3 verify.py sector 1 0
python3 verify.py ring 16 0
python3 verify.py wave 16 .05
python3 verify.py fine 1 0 2
python3 verify.py peak 1 .05
python3 verify.py trough 1 -.05
python3 audit.py sector ring wave fine peak trough
python3 -c 'from verify import run; run("wave2",16,.05,2,500); run("peak2",1,.05,2,500); run("trough2",1,-.05,2,500)'
python3 audit.py wave2 peak2 trough2
python3 arc.py arc1 1 400 failed
python3 arc.py static2 1 1500 damped
python3 arc.py steady 1 3000 static
python3 arc.py steady2 2 2400 static
python3 arc.py arcT 1 500
python3 arc.py arcTf 2 800
python3 checkarc.py arc1 static2 steady steady2 arcT arcTf
# Optional capacity trials only
python3 arc.py capacity 6 6
python3 arc.py capacity3 9 2
python3 checkarc.py capacity capacity3
