#!/bin/bash
# keep my own ramp jobs within the shared-VM budget: running solvers (all projects) <= 18
P=%REMOTE_ROOT%/.paused
while pgrep -u user -f "run_ramp.sh" >/dev/null; do
  run=$(ps -u user -o stat=,comm= | awk "\$2==\"spectre\" && \$1 !~ /^T/" | wc -l)
  if [ "$run" -lt 18 ] && [ -s $P ]; then p=$(head -1 $P); sed -i 1d $P; kill -CONT $p 2>/dev/null
  elif [ "$run" -gt 18 ]; then
    for p in $(pgrep -u user -x spectre); do
      if [ "$(readlink /proc/$p/cwd)" = %REMOTE_ROOT%/adc ] && ! pgrep -P $p >/dev/null && [ "$(ps -o stat= -p $p | cut -c1)" != T ]; then kill -STOP $p; echo $p >> $P; break; fi
    done
  fi
  sleep 30
done
while [ -s $P ]; do kill -CONT $(head -1 $P) 2>/dev/null; sed -i 1d $P; done
