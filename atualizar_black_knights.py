"""Independent Black Knights statistics; only public world data."""
import json, shutil, tempfile
from pathlib import Path
import atualizar as core

ROOT=Path(__file__).resolve().parent
CFG={"world":"pt119","tribe_name":"Hunters Anti Pest Black Knights","history_days":90}
TAG="-HAP- B"
def collect(history):
    tribes=core.parse_tribes(core.fetch(CFG["world"],"ally"))
    matches=[t for t in tribes if t["tag"].strip().casefold()==TAG.casefold()]
    if len(matches)!=1:
        raise ValueError("Black Knights: tag não identificada univocamente")
    cfg=dict(CFG,tribe_id=matches[0]["id"])
    s=core.collect(cfg,history)
    s.update(chart_name="HAP — Black Knights",family_name="Hunters Anti Pest",division_label="Black Knights",leader="Demolição2024",leader_label="Líder & Comandante")
    return s
def main():
    path=ROOT/"data"/"black-knights-history.json"
    old=json.loads(path.read_text(encoding="utf-8")) if path.exists() else []
    s=collect(old)
    hist=core.append_history(old,s,90)
    with tempfile.TemporaryDirectory(dir=ROOT) as temp:
        out=Path(temp)/"black-knights"
        core.render(hist,out)
        dst=ROOT/"public"/"black-knights"
        shutil.copytree(out,dst,dirs_exist_ok=True)
    path.parent.mkdir(exist_ok=True)
    tmp=path.with_suffix(".tmp")
    tmp.write_text(json.dumps(hist,ensure_ascii=False,separators=(",",":"))+"\n",encoding="utf-8")
    tmp.replace(path)
    print("Black Knights:",s["id"],s["time"])
if __name__=="__main__":
    main()
