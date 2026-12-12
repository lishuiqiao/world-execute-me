"""Rebuild the release from the code, independent SRT and original local audio.
Only .h264 parts with the matching deterministic edition are resumed."""
import os,sys,subprocess
from pathlib import Path
where=Path(__file__).resolve().parent
def launch(script,*args,**env):
    return subprocess.Popen([sys.executable,'-u',str(where/script),*args],cwd=where,env=dict(os.environ,**env))
def wait(job):
    if job.wait()!=0:raise RuntimeError('Build step failed: '+str(job.args))
def blender(script,*args):
    env=dict(os.environ);env.pop('PYTHONPATH',None)
    cmd=[env.get('BLENDER_EXE','blender'),'-b','-t','8','--factory-startup','--python-exit-code','1','--python',str(where/script)]
    subprocess.run(cmd+(['--',*args] if args else []),cwd=where,env=env,check=True)
if __name__=='__main__':
    os.environ['OMP_NUM_THREADS']='1';os.environ['OPENBLAS_NUM_THREADS']='1'
    jobs=next((int(x) for x in sys.argv[1:] if x.isdigit()),3)
    if '--rebuild-instrument' in sys.argv or not (where/'orrery.npz').is_file():blender('mechanism.py')
    if '--skip-prep' not in sys.argv:
        for f in ('score.py','whale.py','motifs.py','press.py','keepsakes.py'):wait(launch(f))
    from score import CACHE
    seq=CACHE/'bending'
    if '--rebuild-disk' in sys.argv or not (seq/'camera.npy').exists() or not all((seq/f'ray-{i:04}.png').is_file() for i in range(1,302)):
        blender('umbra.py','film')
    wait(launch('lens.py'))
    wait(launch('publish.py'))
    task=launch('render.py',str(jobs),TIDE_VERSION='both')
    if task.wait()!=0:
        print('Resuming completed shots with a smaller worker pool',flush=True)
        if jobs>1:wait(launch('render.py',str(max(1,jobs//2)),TIDE_VERSION='both'))
        else:
            for v in ['lyric','bare']:wait(launch('render.py','1',TIDE_VERSION=v))
    wait(launch('preflight.py','full'))
    wait(launch('publish.py','video'))
    wait(launch('publish.py','stills'))
    atlas=launch('atlas.py')
    wait(launch('publish.py','preview'))
    wait(launch('chapter.py'))
    wait(atlas)
    for f in ('verify.py','continuity.py','probe_check.py','orbit_check.py','review.py','web_check.py'):wait(launch(f))
    wait(launch('art_check.py','--prints'))
    print('Release checked',flush=True)
