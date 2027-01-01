#!/usr/bin/env python3
"""Complemento temporal para AntiMicroX en Xubuntu X11. Ctrl+C para salir."""
import os, sys, struct, select, time, fcntl, shutil, subprocess as sp
from pathlib import Path

ARROWS = {544:'Up',545:'Down',546:'Left',547:'Right'}
HATS = {16:('Left','Right'),17:('Up','Down')}
class Stick:
    def __init__(self):
        self.x=self.y=0
        self.blocked=False
        self.since=None
        self.sign=0
    def update(self,axis,value,now):
        if axis==3: self.x=value
        if axis==4: self.y=value
        x,y=abs(self.x),abs(self.y)
        if max(x,y)<9000:
            self.blocked=False
            self.since=None
        if y>8192: self.blocked=True
        if self.blocked or x<26214:
            self.since=None
            return
        sign=1 if self.x>0 else -1
        if self.since is None or self.sign!=sign:
            self.since,self.sign=now,sign
        if now-self.since>=.25:
            self.blocked=True
            return sign

def key(direction):
    sp.run(['xdotool','key',direction],check=False)

def keyboard():
    result=sp.run(['dbus-send','--session','--type=method_call','--print-reply',
        '--dest=org.onboard.Onboard','/org/onboard/Onboard/Keyboard',
        'org.onboard.Onboard.Keyboard.ToggleVisible'],capture_output=True)
    if result.returncode:
        sp.Popen(['onboard'],start_new_session=True)

def volume(sign):
    sp.run(['wpctl','set-volume','-l','1.0','@DEFAULT_AUDIO_SINK@','5%+' if sign>0 else '5%-'])

def run(fd,axes,buttons):
    stick=Stick()
    pressed={}
    repeat={}
    lastkeyboard=-1
    while True:
        ready,_,_=select.select([fd],[],[],.025)
        if ready:
            data=os.read(fd,4096)
            if not data: return
            for _,v,t,i in struct.iter_unpack('=IhBB',data):
                now=time.monotonic()
                init=t&128
                kind=t&127
                if kind==2:
                    code=axes[i]
                    if code in (3,4):
                        stick.update(code,v,now) if init else None
                        if not init:
                            step=stick.update(code,v,now)
                            if step: volume(step)
                        continue
                    if code not in HATS or init: continue
                    direction=HATS[code][int(v>0)] if abs(v)>12000 else None
                elif kind==1 and not init:
                    code=buttons[i]
                    if code==316 and v==1:
                        sp.Popen([os.path.expanduser("~/.local/bin/mostrar-escritorio")])
                        continue
                    if code==317 and v and now-lastkeyboard>.35:
                        lastkeyboard=now
                        keyboard()
                    if code not in ARROWS: continue
                    direction=ARROWS[code] if v else None
                else: continue
                if direction:
                    if direction not in pressed.values():
                        key(direction)
                        repeat[direction]=now+.42
                    pressed[code]=direction
                else: pressed.pop(code,None)
        now=time.monotonic()
        for direction in set(pressed.values()):
            if now>=repeat[direction]:
                key(direction)
                repeat[direction]=now+.105
        step=stick.update(None,0,now)
        if step: volume(step)

def main():
    if os.getenv('XDG_SESSION_TYPE')=='wayland' or not os.getenv('DISPLAY'):
        sys.exit('Este complemento necesita una sesión gráfica X11.')
    deps=['xdotool','wpctl','onboard','dbus-send']
    missing=[d for d in deps if not shutil.which(d)]
    if missing: sys.exit('Faltan programas: '+', '.join(missing))
    runtime=Path(os.environ['XDG_RUNTIME_DIR'])
    locks=[]
    for name in ['nacon-complemento.lock','volumen-mando.lock']:
        f=(runtime/name).open('a')
        try: fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB)
        except BlockingIOError: sys.exit('Suelta el stick y cierra cualquier otra copia del complemento.')
        locks.append(f)
    for p in sorted(Path('/dev/input').glob('js[0-9]*')):
        name=Path('/sys/class/input',p.name,'device/name').read_text().strip()
        vid=Path('/sys/class/input',p.name,'device/id/vendor').read_text().strip()
        if vid!='3285' and 'nacon' not in name.lower() and 'pro compact' not in name.lower(): continue
        with p.open('rb',buffering=0) as dev:
            fd=dev.fileno()
            axes=fcntl.ioctl(fd,0x80406a32,bytes(64))
            buttons=struct.unpack('=512H',fcntl.ioctl(fd,0x84006a34,bytes(1024)))
            print(name,p,'— Activo. Ctrl+C para salir.',flush=True)
            if 317 not in buttons: print('El controlador no anuncia L3.')
            if not {3,4}.issubset(axes): print('No se detectan los dos ejes del stick derecho.')
            if 16 not in axes and 546 not in buttons: print('Cruceta no identificada.')
            run(fd,axes,buttons)
            return
    sys.exit('No se detecta el Nacon. Comprueba el cable y vuelve a ejecutar.')
if __name__=='__main__':
    try: main()
    except KeyboardInterrupt: pass
    except OSError as e: sys.exit(str(e))
