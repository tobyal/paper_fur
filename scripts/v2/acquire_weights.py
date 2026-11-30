"""Fetch official public checkpoint folders; record failures without substituting weights."""
from pathlib import Path
import sys,json,hashlib,subprocess
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/"src"))
import gdown
from fur.io import dump
folders={"CAGE":"https://drive.google.com/drive/folders/1jajjRamJ7SVgCWB-Tihp-ToqPsv0GmE7", "PolyRoom":"https://drive.google.com/drive/folders/186SLocs6jPzCKq9B5419HfMV2TIMBz2I"}
records=[]
for name,url in folders.items():
    destination=ROOT/"third_party/v2/weights"/name
    destination.mkdir(parents=True,exist_ok=True)
    try:
        files=gdown.download_folder(url,output=str(destination),quiet=False,resume=True,remaining_ok=True)
        records.append({"method":name,"url":url,"status":"downloaded","files":files})
    except Exception as e:
        records.append({"method":name,"url":url,"status":"failed","error":repr(e)})
    dump(ROOT/"references/v2/weight_download_status.json",records)
    print(records[-1],flush=True)
