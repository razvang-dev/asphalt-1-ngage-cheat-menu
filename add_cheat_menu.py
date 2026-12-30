#!/usr/bin/env python3
"""
Asphalt: Urban GT (Nokia N-Gage, retail 1.3.4) - Cheat menu
by RazvanG - https://github.com/razvang-dev

Shows the hidden Cheats page in Options without the key code
and adds the game's unused debug switches to it.
Needs Python 3.8 or newer and your own dump of the game. Nothing else to install.

  python add_cheat_menu.py DUMP [-o OUTPUT.zip]

DUMP is a .zip or a folder. It is only read, never changed.
"""
import argparse,hashlib,os,struct,sys,zipfile

APP='system/apps/6r67/6r67.app'
ORIGINAL='ec78f043b4aff0e3468828de07374325268416b3dbae72254dd7fa5ee0d975e2'
RESULT='cc2297d629380037d45f72c7a0dc0b56ed92a76ff7760769169594dc04d8c2f9'
BASE=0x10000000;CODE=0x7c
PATCHES=[  # address, original instruction, new instruction
    (0x10086240, 0x0a000068, 0xe1a00000),  # key code: not needed
    (0x10086260, 0x1a000068, 0xe1a00000),  # key code: not needed
    (0x1007044c, 0xe59a3030, 0xea00a639),  # Cheats page: add the debug switches
]
NEW=bytes.fromhex('''
f0412de908d04de230809de5408098e5428b88e2528f88e2e8408fe20000d4e5ff0050e33300000a3000a0e30885feeb0050
50e22f00000a0160d4e5800016e30700001aed19ffeb0010a0e39337ffeb420b80e29c0290e5062180e0002092e5010000ea
8060c6e3062084e00030a0e300308de50010d4e5011088e00500a0e1529efeeb0050a0e130609ae5086086e2042096e50c30
96e5030052e11100001a003096e5037042e0200087e2de35ffeb04008de5001096e50720a0e1000057e3dd35ff1b000096e5
000050e3e635ff1b04009de5000086e5072080e0042086e5203082e20c3086e5045082e4042086e5024084e2c8ffffea08d0
8de2f041bde830309ae58359ffea0059015a03880493059aff0043616d6572612046726f6e74004869646520485544005368
6f77204d50204c6174656e6379000000
''')

def patch(data):
    digest=hashlib.sha256(data).hexdigest()
    if digest==RESULT:sys.exit('This copy already has the cheat menu.')
    if digest!=ORIGINAL:sys.exit('6r67.app is not the one from retail 1.3.4, or it is modified.')
    d=bytearray(data)
    for a,old,new in PATCHES:
        if struct.unpack_from('<I',d,CODE+a-BASE)[0]!=old:sys.exit(f'Unexpected code at {a:#x}')
        struct.pack_into('<I',d,CODE+a-BASE,new)
    size,=struct.unpack_from('<I',d,0x30)
    d[CODE+size:CODE+size]=NEW                  # new code after the old
    for o in (0x30,0x6c,0x70):                  # code size, start of the imports, start of the relocations
        struct.pack_into('<I',d,o,struct.unpack_from('<I',d,o)[0]+len(NEW))
    size+=len(NEW)                              # checksum of the code
    struct.pack_into('<I',d,0x18,sum(struct.unpack_from(f'<{size//4}I',d,CODE))&0xffffffff)
    if hashlib.sha256(d).hexdigest()!=RESULT:sys.exit('Unexpected result.')
    return bytes(d)

def dump_files(src):
    if os.path.isdir(src):
        for folder,_,names in os.walk(src):
            for n in sorted(names):
                p=os.path.join(folder,n)
                with open(p,'rb') as f:yield os.path.relpath(p,src).replace(os.sep,'/'),f.read()
    else:
        with zipfile.ZipFile(src) as z:
            for i in z.infolist():
                if not i.is_dir():yield i.filename,z.read(i)

def main():
    ap=argparse.ArgumentParser(description='Cheat menu for Asphalt: Urban GT on N-Gage.')
    ap.add_argument('dump');ap.add_argument('-o','--output');a=ap.parse_args()
    src=os.path.normpath(a.dump)
    if not os.path.isdir(src) and not zipfile.is_zipfile(src):sys.exit('The dump must be a .zip or a folder.')
    out=a.output or (src[:-4] if src.lower().endswith('.zip') else src)+' (Cheat Menu).zip'
    if os.path.abspath(out)==os.path.abspath(src):sys.exit('The output cannot be the dump itself.')
    files=list(dump_files(src));hits=[n for n,_ in files if ('/'+n.lower()).endswith('/'+APP)]
    if len(hits)!=1:sys.exit('There must be exactly one '+APP+' in the dump.')
    files=[(n,patch(d) if n==hits[0] else d) for n,d in files]
    part=out+'.part'
    try:
        with zipfile.ZipFile(part,'w',zipfile.ZIP_DEFLATED) as z:
            for n,d in files:z.writestr(n,d)
        os.replace(part,out)
    except BaseException:
        if os.path.exists(part):os.remove(part)
        raise
    print('Done:',out)

if __name__=='__main__':main()

# Source of the new code (ARM), placed at 0x10099d38. It needs no relocations.
#
# cheats_page:
#  push {r4, r5, r6, r7, r8, lr}
#  sub sp, sp, #8
#  ldr r8, [sp, #0x30]
#  ldr r8, [r8, #0x40]            @ the game object
#  add r8, r8, #0x10800
#  add r8, r8, #0x148             @ the six switches
#  adr r4, list                   @ number of the switch, text
# next:
#  ldrb r0, [r4]
#  cmp r0, #0xff
#  beq done
#  mov r0, #0x30
#  bl #0x1003b18c
#  subs r5, r0, #0
#  beq done
#  ldrb r6, [r4, #1]
#  tst r6, #0x80
#  bne own                        @ the text is in this patch
#  bl #0x10060538
#  mov r1, #0
#  bl #0x10067bd8                 @ the texts of the game
#  add r0, r0, #0x10800
#  ldr r0, [r0, #0x29c]
#  add r2, r0, r6, lsl #2
#  ldr r2, [r2]
#  b make
# own:
#  bic r6, r6, #0x80
#  add r2, r4, r6
# make:
#  mov r3, #0
#  str r3, [sp]
#  ldrb r1, [r4]
#  add r1, r8, r1
#  mov r0, r5
#  bl #0x10041708                 @ new on / off entry
#  mov r5, r0
#  ldr r6, [sl, #0x30]
#  add r6, r6, #8
#  ldr r2, [r6, #4]
#  ldr r3, [r6, #0xc]
#  cmp r2, r3
#  bne room
#  ldr r3, [r6]
#  sub r7, r2, r3
#  add r0, r7, #0x20
#  bl #0x10067564                 @ the list is full: make it longer
#  str r0, [sp, #4]
#  ldr r1, [r6]
#  mov r2, r7
#  cmp r7, #0
#  blne #0x10067574
#  ldr r0, [r6]
#  cmp r0, #0
#  blne #0x100675a4
#  ldr r0, [sp, #4]
#  str r0, [r6]
#  add r2, r0, r7
#  str r2, [r6, #4]
#  add r3, r2, #0x20
#  str r3, [r6, #0xc]
# room:
#  str r5, [r2], #4
#  str r2, [r6, #4]
#  add r4, r4, #2
#  b next
# done:
#  add sp, sp, #8
#  pop {r4, r5, r6, r7, r8, lr}
#  ldr r3, [sl, #0x30]
#  b #0x10070450                  @ back to the game
# list: .byte 0, 0x59             @ Freeze Cars (text 0x59 of the game)
#  .byte 1, 0x5a                  @ Show Car Coordinates (text 0x5a of the game)
#  .byte 3, 4, 5                  @ each with 0x80 + distance to its text
#  .byte 0xff, 0
#  .asciz "Camera Front", "Hide HUD", "Show MP Latency"
