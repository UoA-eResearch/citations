#!/bin/sh
# bulk downloads for the device-recall study (raw collection only; nothing linked)
cd "$1" || exit 1
UA="research-lab bulk download"
curl -s -f -L -A "$UA" -o device-recall.json.zip https://download.open.fda.gov/device/recall/device-recall-0001-of-0001.json.zip || echo "FAIL recall"
curl -s -f -L -A "$UA" -o download.json https://api.fda.gov/download.json || echo "FAIL index"
curl -s -f -L -A "$UA" -o HCRSAMOpenData.csv https://recalls-rappels.canada.ca/sites/default/files/opendata-donneesouvertes/HCRSAMOpenData.csv || echo "FAIL hc"
curl -s -f -L -A "$UA" -o pharmac_devices_2026-12.xlsx https://www.pharmac.govt.nz/assets/Devices-Schedule-Updated-Effective-1-December-2026-All-Products.xlsx || echo "FAIL pharmac"
python3 -I -c "
import json; d=json.load(open('download.json'))['results']['device']['enforcement']; print('enforcement parts', len(d['partitions'])); open('enforcement_urls.txt','w').write('\n'.join(p['file'] for p in d['partitions']))"
for u in $(cat enforcement_urls.txt); do curl -s -f -L -A "$UA" -O "$u" || echo "FAIL $u"; done
ls -la; echo DONE
