#!/bin/bash
# run_sine.sh <corner> <vdd> <mbin> [temp] -> results/sine_<corner>_<vdd>_<mbin>_<temp>.json ; RAW deleted after measurement
c=$1; vdd=$2; mb=$3; temp=${4:-27}
name=sine${TAG}_${c}_${vdd}_${mb}_${temp}
mkdir -p results
sed "s/mos_tt.scs/mos_$c.scs/; s/vdd=0.8/vdd=$vdd/; s/mbin=17/mbin=$mb/; s/nsmp=24/nsmp=${NSMP:-262}/; s/temp=27/temp=$temp/; s/adc.spi/${ADC:-adc.spi}/" tb_sine.scs > $name.scs
SPX="${SPX:-+preset=mx}" ../common/sp $name.scs 30000 > results/$name.sp.txt 2>&1
python3 sine_meas.py $name.raw/tr.tran.tran $mb $vdd results/$name.json > results/$name.txt 2>&1
if [ -s results/$name.json ]; then rm -rf $name.raw; fi
