#!/bin/bash
# run_case.sh <corner> <vdd> <fin> <tstop> <nsamp> [temp]  -> results/<name>.json ; RAW deleted after measurement
c=$1; vdd=$2; fin=$3; ts=$4; ns=$5; temp=${6:-27}
name=tr${TAG}_${c}_${vdd}_${fin}_${temp}
mkdir -p results
sed "s/mos_tt.scs/mos_$c.scs/; s/vdd=0.8 fin=100k/vdd=$vdd fin=$fin/; s/tstop=40u/tstop=$ts/; s/temp=27/temp=$temp/; s/filter.spi/${FILT:-filter.spi}/" tb_tran.scs > $name.scs
SPX="+aps" ../common/sp $name.scs 30000 > results/$name.sp.txt 2>&1
python3 meas.py $name.raw/tr.tran.tran $fin $ns results/$name.json > results/$name.txt 2>&1
if [ -s results/$name.json ] && [ "$KEEPRAW" != 1 ]; then rm -rf $name.raw; fi
