from pathlib import Path
import shutil
from pipeline.main import validate,read,DATA,stats
root=Path(__file__).resolve().parents[1]; out=root/'dist'; validate(read(DATA/'incidents.json'))
assert stats(read(DATA/'incidents.json'))==read(DATA/'statistics.json')
if out.exists():shutil.rmtree(out)
shutil.copytree(root/'site',out); (out/'.nojekyll').touch(); print('Built static site:',out)
