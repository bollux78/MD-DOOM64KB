#!/usr/bin/env python3
"""R39f-cheats end-to-end control-pad tests on the shipping ROM via BlastEm RSP.
Only the SGDK pad word is injected; cheats are activated through ordinary menus.
Player offsets come from a separate target-ABI object, never a test ROM.
"""
import argparse, hashlib, json, os, re, struct, subprocess
from pathlib import Path
from r39fc_rsp import RSP, symbols
UP,DOWN,LEFT,RIGHT,B,A,START=1,2,4,8,16,64,128
class Play:
 def __init__(self, args):
  self.syms=symbols(args.elf)
  self.offsets=dict(zip(('mo','playerstate','health','armor','armortype','powers','cards','backpack','weapons','ammo','maxammo','cheats','size','boolsize','statesize','numpowers','numcards','numweapons','numammo','x','y','mflags'),struct.unpack('>22H',Path(args.layout).read_bytes())))
  self.joy=self.sym('joyState')
  asm=subprocess.check_output([os.environ.get('M68K_OBJDUMP',str(Path.home()/'mars/m68k-elf/bin/m68k-elf-objdump')),'-d','--disassemble=I_StartTic',args.elf],text=True)
  reads=re.findall(r'^\s*([0-9a-f]+):.*\b(?:movew|move\.w)\s+[0-9a-f]+ <joyState[^>]*>,%d[0-7]$',asm,re.M)
  assert len(reads)==1,('pad polling instruction',reads,asm)
  self.poll=int(reads[0],16);self.error=self.sym('I_Error')
  self.rsp=RSP(args.blastem,args.rom,10000,60)
  self.frames=0;self.out=Path(args.out);self.out.mkdir(parents=True,exist_ok=True)
 def sym(self,n):
  if n in self.syms:return self.syms[n]&0xffffff
  matches=[v for k,v in self.syms.items() if k.startswith(n+'.')]
  assert len(matches)==1,(n,matches)
  return matches[0]&0xffffff
 def read(self,a,n):return self.rsp.readmem(a&0xffffff,n)
 def number(self,n,size=2):return int.from_bytes(self.read(self.sym(n),size),'big')
 def p(self,field,size=2):
  return int.from_bytes(self.read(self.sym('_g_player')+self.offsets[field],size),'big')
 def array(self,field,n,size=2):
  raw=self.read(self.sym('_g_player')+self.offsets[field],n*size)
  return [int.from_bytes(raw[i*size:(i+1)*size],'big') for i in range(n)]
 def bp(self,a,on=True):assert self.rsp.req(f"{'Z' if on else 'z'}0,{a:x},2")=='OK'
 def next(self,*targets):
  self.rsp.cont();regs=self.rsp.req('g');pc=int(regs[136:144],16)&0xffffff
  if pc==self.error:
   sp=int(regs[120:128],16);ptr=int.from_bytes(self.read(sp+4,4),'big')
   raise AssertionError('I_Error: '+self.read(ptr,120).split(b'\0')[0].decode(errors='replace'))
  assert pc in targets,('unexpected PC',hex(pc),targets)
  return pc
 def boot(self):
  self.rsp.req('qSupported');self.bp(self.poll);self.bp(self.error);self.next(self.poll);self.step(0,24)
 def step(self,mask=0,count=1):
  for _ in range(count):
   assert self.rsp.req(f'M{self.joy:x},2:{mask:04x}')=='OK'
   self.next(self.poll)
 def tap(self,mask):
  self.step(mask,2);self.step(0,2)
 def wait(self,predicate,limit=150):
  for _ in range(limit):
   if predicate():return
   self.step()
  raise AssertionError('game state wait expired')
 def menu_is(self,name):return self.number('currentMenu',4)&0xffffff==self.sym(name)
 def select(self,row,count):
  current=self.number('itemOn')
  for _ in range((row-current)%count):self.tap(DOWN)
  assert self.number('itemOn')==row
  self.tap(A)
 def main(self):
  if not self.number('_g_menuactive',self.offsets['boolsize']):self.tap(START)
  if self.menu_is('LevelDef'):self.tap(B)
  if self.menu_is('CheatsDef') or self.menu_is('OptionsDef'):self.tap(B)
  assert self.menu_is('MainDef')
 def cheats(self):
  self.main();self.select(3,4);assert self.menu_is('CheatsDef')
 def action(self,row):
  assert self.menu_is('CheatsDef');self.select(row,13)
 def start_level(self,index=1):
  self.main();self.select(1,4);assert self.menu_is('LevelDef');self.select(index-1,9)
  assert self.menu_is('NewDef');self.tap(A)
  self.wait(lambda:self.number('_g_gamestate',self.offsets['statesize'])==0 and self.number('_g_usergame',self.offsets['boolsize']) and not self.number('_g_menuactive',self.offsets['boolsize']))
  assert self.number('_g_gamemap')==index
  self.step(0,8)
 def capture(self,name):
  frame=self.sym('I_FinishUpdate');self.bp(self.poll,False);self.bp(frame)
  self.next(frame)
  words=self.read(self.sym('_s_screen'),38*28*2)
  (self.out/(name+'.tilemap')).write_bytes(words)
  self.bp(frame,False);self.bp(self.poll);self.next(self.poll)
  return hashlib.sha256(words).hexdigest()
 def close(self):self.rsp.close()
def run(args):
 game=Play(args);report={'base':'R39f e396c1c','scope':'shipping PLAY ROM, real menu/pad events; not a full campaign playthrough','stage':'boot'}
 try:
  game.boot()
  # Cheats cannot run while the title is displayed.
  report['stage']='title guard';game.main();game.select(3,4)
  assert not game.menu_is('CheatsDef');assert game.p('cheats')==0
  game.tap(A);game.start_level(1)
  report['stage']='cheat menu';game.cheats()
  report['menu_tilemap_sha256']=game.capture('cheats-menu')
  game.action(0);assert game.p('cheats')&2
  game.action(0);assert not game.p('cheats')&2
  game.action(1);assert game.p('cheats')&1
  game.action(1);assert not game.p('cheats')&1
  report['god_and_noclip']='toggle on and off PASS'
  game.action(3)
  weapons=game.array('weapons',9);ammo=game.array('ammo',4);maximum=game.array('maxammo',4)
  assert all(weapons[i] for i in (0,1,2,3,4,7)) and not any(weapons[i] for i in (5,6,8)),weapons
  assert ammo[:3]==maximum[:3] and all(ammo[:3]),(ammo,maximum)
  assert not any(game.array('cards',3,game.offsets['boolsize']))
  assert game.p('armor')==200
  game.action(2);assert all(game.array('cards',3,game.offsets['boolsize']))
  report['ammo_weapons_keys_armor']='PASS'
  game.action(4);assert game.array('weapons',9)[7]
  for row,power in ((5,0),(6,1),(7,2),(8,3),(9,4),(10,5)):
   game.action(row);assert game.array('powers',6)[power]>0,(row,power)
  report['chainsaw_and_all_six_powers']='PASS'
  # The existing dither and audio controls remain accessible.
  game.tap(B);assert game.menu_is('MainDef');assert game.number('itemOn')==3
  game.select(2,4);assert game.menu_is('OptionsDef')
  modes=[]
  for _ in range(3):
   game.select(3,7);modes.append(game.number('r39f_dither_mode'))
  assert modes==[2,0,1],modes
  report['dithering_cycle']=modes
  game.select(4,7);assert game.number('r39e_music_enabled')==0
  game.select(4,7);assert game.number('r39e_music_enabled')==1
  game.select(5,7);assert game.number('r39e_sfx_enabled')==0
  game.select(5,7);assert game.number('r39e_sfx_enabled')==1
  report['music_and_sfx']='toggle PASS'
  game.tap(START);game.step(UP,12);game.step(0,4)
  # Re-enter and use original next-level and finale actions.
  game.cheats();game.action(11)
  game.wait(lambda:game.number('_g_gamestate',game.offsets['statesize'])==1)
  assert not game.number('_g_menuactive',game.offsets['boolsize'])
  report['next_level_intermission']='PASS'
  # Starting a map through the existing selector is intentionally independent of intermission input timing.
  game.start_level(8);game.cheats();game.action(12)
  game.wait(lambda:game.number('_g_gamestate',game.offsets['statesize'])==2)
  report['show_ending']='PASS';report['stage']='complete'
 finally:
  game.close();(Path(args.out)/'R39F-CHEATS-RUNTIME.json').write_text(json.dumps(report,indent=2)+'\n')
 print(json.dumps(report,indent=2))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--blastem',required=True);p.add_argument('--rom',required=True);p.add_argument('--elf',required=True);p.add_argument('--layout',required=True);p.add_argument('--out',required=True)
 run(p.parse_args())

