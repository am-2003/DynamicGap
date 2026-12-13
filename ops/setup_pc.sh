#!/bin/bash
# One-time setup of the ops loop on a lab PC. Run as the normal user (not root), interactively:
#   curl -fsSL https://raw.githubusercontent.com/am-2003/DynamicGap/ops/ops/setup_pc.sh -o /tmp/setup_pc.sh
#   bash /tmp/setup_pc.sh <pc>          # pc: jazz or silverbolt
# Does: an SSH deploy key for this repo only (you add it on GitHub with write access), a clone of
# the ops branch in ~/ops_dynamicgap, a Claude Code check, and the loop in tmux session "ops".
# Safe to rerun: keeps an existing key and clone.
set -u
PC=${1:?usage: setup_pc.sh <pc>}
host=$(hostname -s)
if [ "$PC" != "$host" ]; then
    read -r -p "This machine is '$host' but you gave '$PC'. It would run $PC's tasks here. Continue? [y/N] " a
    case "$a" in y|Y|yes) ;; *) echo "stopped; rerun with: bash $0 $host"; exit 1;; esac
fi
REPO=am-2003/DynamicGap
KEY=$HOME/.ssh/ops_dynamicgap_ed25519
DIR=$HOME/ops_dynamicgap

echo "== 1. deploy key"
mkdir -p "$HOME/.ssh" && chmod 700 "$HOME/.ssh"
[ -f "$KEY" ] || ssh-keygen -q -t ed25519 -N "" -C "ops-$PC@$(hostname)" -f "$KEY"
echo
echo "Add this public key at https://github.com/$REPO/settings/keys/new"
echo "  Title: ops-$PC    Key: (the line below)    tick 'Allow write access'"
echo
cat "$KEY.pub"
echo
read -r -p "Press Enter once it is added ... " _
SSHCMD="ssh -i $KEY -o IdentitiesOnly=yes -o StrictHostKeyChecking=accept-new"
if ! GIT_SSH_COMMAND="$SSHCMD" git ls-remote "git@github.com:$REPO.git" ops >/dev/null 2>&1; then
    echo "GitHub refused the key (not added yet, or added to another repo). Fix it and rerun."; exit 1
fi
echo "key works"

echo "== 2. clone of the ops branch in $DIR"
if [ ! -d "$DIR/.git" ]; then
    GIT_SSH_COMMAND="$SSHCMD" git clone -q -b ops "git@github.com:$REPO.git" "$DIR" || exit 1
fi
git -C "$DIR" config core.sshCommand "$SSHCMD"
git -C "$DIR" config user.name "ops-$PC"
git -C "$DIR" config user.email "ops-$PC@users.noreply.github.com"
git -C "$DIR" config pull.rebase true
git -C "$DIR" pull -q origin ops && echo "clone ok: $(git -C "$DIR" log --oneline -1)"

echo "== 3. Claude Code"
if ! command -v claude >/dev/null; then
    echo "Claude Code (claude) is not installed for $(whoami). Install it, log in once with 'claude', then rerun:"
    echo "  curl -fsSL https://claude.ai/install.sh | bash"
    exit 1
fi
out=$(cd "$DIR" && timeout 120 claude -p "Reply with exactly: OPS_OK" --max-turns 1 2>&1)
if echo "$out" | grep -q OPS_OK; then echo "claude ok"; else
    echo "claude -p did not answer (not logged in?). Run 'claude' once, log in, then rerun."; echo "$out" | tail -3; exit 1
fi

echo "== 4. the loop"
if pgrep -f "ops/poll.sh" >/dev/null; then
    echo "a loop is already running: $(pgrep -af ops/poll.sh | head -1)"
elif command -v tmux >/dev/null; then
    tmux new-session -d -s ops "cd $DIR && bash ops/poll.sh $PC 2>&1 | tee -a $HOME/ops_poll_$PC.log"
    echo "started in tmux session 'ops' (tmux attach -t ops; Ctrl+B then D to leave it)"
else
    (cd "$DIR" && setsid nohup bash ops/poll.sh "$PC" >> "$HOME/ops_poll_$PC.log" 2>&1 < /dev/null &)
    sleep 1
    pgrep -af "ops/poll.sh" | head -1 | sed 's/^/started in the background: /'
    echo "log: tail -f $HOME/ops_poll_$PC.log    stop: touch $DIR/STOP (or pkill -f ops/poll.sh)"
fi
echo
echo "Done. Tasks for this PC go in ops/$PC/tasks/; reports appear in ops/$PC/done/."
