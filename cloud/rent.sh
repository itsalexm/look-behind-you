#!/bin/zsh
# STARTS BILLING. usage: rent.sh OFFER_ID --yes   (find an offer with: vastai search offers)
cd ${0:A:h}; V=vastai
[[ -n $1 && $2 == --yes ]] || { echo "usage: rent.sh OFFER_ID --yes (starts billing)"; exit 1; }
[[ -f box.env ]] && { echo "box.env exists, so a machine may already be rented:"; cat box.env; exit 1; }
r=$($V create instance $1 --image ubuntu:22.04 --disk 40 --ssh --direct --env '-e NVIDIA_DRIVER_CAPABILITIES=all' --label look-behind-you --cancel-unavail --raw 2>&1)
id=$(print -r -- $r | sed -nE 's/.*"new_contract": *([0-9]+).*/\1/p' | head -1)
[[ -n $id ]] || { echo "Not created:"; print -r -- $r | grep -v api_key | head -5; exit 1; }
echo "ID=$id\nSTART=$(date +%s)" > box.env; echo "Rented $id. Billing now. Stop it with ./destroy.sh"
for i in {1..75}; do
  u=$($V ssh-url $id 2>/dev/null); hp=${u#ssh://root@}
  [[ $hp == *:* ]] && ssh -p ${hp##*:} -o StrictHostKeyChecking=accept-new -o ConnectTimeout=10 -o LogLevel=ERROR root@${hp%:*} true 2>/dev/null && { echo "HOST=${hp%:*}\nPORT=${hp##*:}" >> box.env; echo ready; exit 0; }
  sleep 4
done; echo "Not reachable after 10 minutes. Run ./destroy.sh and pick another offer."; exit 1
