#!/bin/bash
# vm.sh - talk to the simulation VM from Git Bash (Windows side).
#   vm.sh run  '<shell command>'            run a command on the VM (cwd = ~/aaic535101)
#   vm.sh push <remote_subdir> <files...>   copy local files into ~/aaic535101/<remote_subdir>/ (CRLF stripped)
#   vm.sh pull <remote_subdir> <files...>   copy files from ~/aaic535101/<remote_subdir>/ into the current directory
# Key-based login only. Never ask for or type a password.
SSH="ssh -i %SSH_KEY% -o BatchMode=yes -o LogLevel=ERROR -o ConnectTimeout=10 -o UserKnownHostsFile=%SSH_KEY% user@<VM_IP>"
R=%REMOTE_ROOT%
cmd="$1"; shift
case "$cmd" in
  run)  $SSH "mkdir -p $R && cd $R && $*" ;;
  push) sub="$1"; shift
        tar cf - "$@" | $SSH "mkdir -p $R/$sub && cd $R/$sub && tar xf - 2>/dev/null; for f in $*; do case \$f in *.scs|*.py|*.sh|*.txt|*.csv|*.json|sp) sed -i 's/\r\$//' \$f;; esac; done" ;;
  pull) sub="$1"; shift
        $SSH "cd $R/$sub && tar cf - $*" | tar xf - ;;
  *) echo "usage: vm.sh run|push|pull ..." >&2; exit 2 ;;
esac
