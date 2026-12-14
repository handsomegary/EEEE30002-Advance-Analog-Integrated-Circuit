#!/bin/bash
# run_ramp.sh <corner> <vdd> <nseg> [temp]: split the ramp into nseg parallel segments, then INL/DNL
c=$1; vdd=$2; nseg=${3:-4}; temp=${4:-27}
mkdir -p results
files=""
for s in $(seq 0 $((nseg-1))); do
  a=$(( -130 + 260*s/nseg )); b=$(( -130 + 260*(s+1)/nseg + 1 ))
  name=ramp${TAG}_${c}_${vdd}_${temp}_s$s
  sed "s/mos_tt.scs/mos_$c.scs/; s/vdd=0.8/vdd=$vdd/; s/seg0=-130 seg1=130/seg0=$a seg1=$b/; s/temp=27/temp=$temp/; s/pts=8/pts=${PTS:-8}/; s/adc.spi/${ADC:-adc.spi}/" tb_ramp.scs > $name.scs
  SPX="${SPX:-+preset=mx}" ../common/sp $name.scs 40000 > results/$name.sp.txt 2>&1 &
  files="$files $name.raw/tr.tran.tran"
done
wait
out=results/ramp${TAG}_${c}_${vdd}_${temp}
python3 ramp_meas.py $vdd $out.json $files > $out.txt 2>&1
if [ -s $out.json ]; then for s in $(seq 0 $((nseg-1))); do rm -rf ramp${TAG}_${c}_${vdd}_${temp}_s$s.raw; done; fi
