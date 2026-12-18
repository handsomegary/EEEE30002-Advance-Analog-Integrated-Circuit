#!/bin/bash
# run_dbg.sh <corner> <vdd>: 4 conversions, event timing -> results/dbg_<corner>_<vdd>.txt
c=$1; vdd=$2; n=dbg_${c}_${vdd}
sed "s/mos_tt.scs/mos_$c.scs/; s/vdd=0.8/vdd=$vdd/" tb_dbg.scs > $n.scs
SPX="+preset=mx" ../common/sp $n.scs 3000 > results/$n.sp.txt 2>&1
python3 dbg.py $n.raw/tr.tran.tran > results/$n.txt 2>&1 && rm -rf $n.raw
