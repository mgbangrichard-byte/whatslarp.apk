import os, re, sys, subprocess, shutil, unicodedata
src = sys.argv[1]
os.chdir(src)

# 1) Manifest: remove split attrs + package rename
p='AndroidManifest.xml'
s=open(p,errors='ignore').read()
s=s.replace(' android:requiredSplitTypes="base__abi,base__density"', '')
s=s.replace(' android:splitTypes=""', '')
s=s.replace('android:isSplitRequired="true"','android:isSplitRequired="false"')
s=s.replace('com.whatsapp','com.richardbanchck.app')
open(p,'w').write(s)
print('manifest ok, remaining com.whatsapp=', s.count('com.whatsapp'))

# 2) App name string
sp='res/values/strings.xml'
s=open(sp,errors='ignore').read()
s=s.replace('<string name="APKTOOL_RENAMED_0x7f125ccb">WhatsApp</string>',
            '<string name="APKTOOL_RENAMED_0x7f125ccb">QYVRO BAN CHECKER (WA EDITION)</string>',1)
# not-banned checker text
def rep(name,new):
    global s
    # aapt collapses raw whitespace/newlines inside <string>. Quote the value to
    # keep panel alignment and escape line breaks as \n so they survive the build.
    val = '"' + new.replace('\\', '\\\\').replace('"', '\\"').replace('\n', '\\n') + '"'
    pat=r'(<string name="'+re.escape(name)+r'">)(.*?)(</string>)'
    def _sub(m):
        return m.group(1) + val + m.group(3)
    s, n = re.subn(pat, _sub, s, count=1, flags=re.S)
    print(('str ' if n else 'miss ') + name)

def panel(title, rows, width=28):
    # Same box geometry as the banned screen so both results share one tab style.
    def dw(t):
        return sum(2 if unicodedata.east_asian_width(c) in 'WF' else 1 for c in t)
    inner = width - 2
    head = ' ' + title + ' '
    dashes = inner - dw(head)
    left = dashes // 2
    out = ['╭' + '─'*left + head + '─'*(dashes-left) + '╮']
    for row in rows:
        pad = inner - 2 - dw(row)
        lp = pad // 2
        out.append('│ ' + ' '*lp + row + ' '*(pad-lp) + ' │')
    out.append('╰' + '─'*inner + '╯')
    return '\n'.join(out)

not_banned = panel('BAN RESULT', ['✅ NOT BANNED']) + '\nTHIS NUMBER IS CLEAN-courtesy of qyvro'
rep('APKTOOL_RENAMED_0x7f1254a5', not_banned)
rep('APKTOOL_RENAMED_0x7f1254a9', not_banned)
rep('APKTOOL_RENAMED_0x7f120186', not_banned)
rep('APKTOOL_RENAMED_0x7f1254b3', not_banned)

# banned screen: show the ban occasion as an on-screen panel/tab
rep('APKTOOL_RENAMED_0x7f12401f',
    '╭────── BAN OCCASION ──────╮\n'
    '│  MOD / PERM / HARD BAN   │\n'
    '╰──────────────────────────╯\n'
    'THIS USER IS TAKEN OUT-courtesy of qyvro')
rep('APKTOOL_RENAMED_0x7f124022','╭─ BAN OCCASION: PERM BAN ─╮\nAdult products or services policy violation.\n╰──────────────────────────╯')
rep('APKTOOL_RENAMED_0x7f124023','╭─ BAN OCCASION: PERM BAN ─╮\nAlcohol policy violation.\n╰──────────────────────────╯')
rep('APKTOOL_RENAMED_0x7f124024','╭─ BAN OCCASION: PERM BAN ─╮\nAnimals policy violation.\n╰──────────────────────────╯')
rep('APKTOOL_RENAMED_0x7f124025','╭─ BAN OCCASION: PERM BAN ─╮\nBody parts and fluids policy violation.\n╰──────────────────────────╯')
rep('APKTOOL_RENAMED_0x7f124026','╭─ BAN OCCASION: PERM BAN ─╮\nDating services policy violation.\n╰──────────────────────────╯')
rep('APKTOOL_RENAMED_0x7f124027','╭─ BAN OCCASION: PERM BAN ─╮\nCommerce policy violation.\n╰──────────────────────────╯')
rep('APKTOOL_RENAMED_0x7f124028','╭─ BAN OCCASION: PERM BAN ─╮\nDigital and subscription services policy violation.\n╰──────────────────────────╯')
rep('APKTOOL_RENAMED_0x7f124029','╭─ BAN OCCASION: PERM BAN ─╮\nReal money gambling policy violation.\n╰──────────────────────────╯')
rep('APKTOOL_RENAMED_0x7f12402a','╭─ BAN OCCASION: PERM BAN ─╮\nMedical and healthcare policy violation.\n╰──────────────────────────╯')
rep('APKTOOL_RENAMED_0x7f12402b','╭─ BAN OCCASION: PERM BAN ─╮\nIllegal products or services policy violation.\n╰──────────────────────────╯')
rep('APKTOOL_RENAMED_0x7f12402c','╭─ BAN OCCASION: PERM BAN ─╮\nFraudulent or misleading business policy violation.\n╰──────────────────────────╯')
rep('APKTOOL_RENAMED_0x7f12402d','╭─ BAN OCCASION: PERM BAN ─╮\nReal, virtual or fake currency policy violation.\n╰──────────────────────────╯')
rep('APKTOOL_RENAMED_0x7f12402e','╭─ BAN OCCASION: SPAM BAN ─╮\nQuality Experience / spam policy violation.\n╰──────────────────────────╯')
rep('APKTOOL_RENAMED_0x7f12402f','╭─ BAN OCCASION: PERM BAN ─╮\nUnsafe ingestible supplements policy violation.\n╰──────────────────────────╯')
rep('APKTOOL_RENAMED_0x7f124030','╭─ BAN OCCASION: PERM BAN ─╮\nThird-party infringement policy violation.\n╰──────────────────────────╯')
rep('APKTOOL_RENAMED_0x7f124031','╭─ BAN OCCASION: PERM BAN ─╮\nTobacco policy violation.\n╰──────────────────────────╯')
rep('APKTOOL_RENAMED_0x7f124032','╭─ BAN OCCASION: PERM BAN ─╮\nUnauthorized digital media access policy violation.\n╰──────────────────────────╯')
rep('APKTOOL_RENAMED_0x7f124033','╭─ BAN OCCASION: PERM BAN ─╮\nDrugs policy violation.\n╰──────────────────────────╯')
rep('APKTOOL_RENAMED_0x7f124034','╭─ BAN OCCASION: PERM BAN ─╮\nOffensive content policy violation.\n╰──────────────────────────╯')
rep('APKTOOL_RENAMED_0x7f124035','╭─ BAN OCCASION: PERM BAN ─╮\nWeapons, ammunition or explosives policy violation.\n╰──────────────────────────╯')

# temporary bans
rep('APKTOOL_RENAMED_0x7f124925','╭─ BAN OCCASION: TEMP BAN ─╮\nTerms of service violation.\n╰──────────────────────────╯\nYou can use WhatsApp again in:')
rep('APKTOOL_RENAMED_0x7f124927','╭─ BAN OCCASION: TEMP BAN ─╮\nTerms of service violation.\n╰──────────────────────────╯\nYou can use WhatsApp again soon.')
rep('APKTOOL_RENAMED_0x7f12492a','╭─ BAN OCCASION: TEMP BAN ─╮\nToo many people blocked you.\n╰──────────────────────────╯\nYou can use WhatsApp again in:')
rep('APKTOOL_RENAMED_0x7f12492b','╭─ BAN OCCASION: TEMP BAN ─╮\nToo many groups with unknown people.\n╰──────────────────────────╯\nYou can use WhatsApp again in:')
rep('APKTOOL_RENAMED_0x7f12492c','╭─ BAN OCCASION: TEMP BAN ─╮\nToo many messages to unknown people.\n╰──────────────────────────╯\nYou can use WhatsApp again in:')
rep('APKTOOL_RENAMED_0x7f12492d','╭─ BAN OCCASION: TEMP BAN ─╮\nToo many broadcast messages.\n╰──────────────────────────╯\nYou can use WhatsApp again in:')
rep('APKTOOL_RENAMED_0x7f12492e','╭─ BAN OCCASION: TEMP BAN ─╮\nSame message sent to too many people.\n╰──────────────────────────╯\nYou can use WhatsApp again in:')
open(sp,'w').write(s)

# 3) Replace com.whatsapp in res/xml/assets/unknown
for base in ['res','assets','unknown','original']:
    if not os.path.isdir(base): continue
    for root,dirs,files in os.walk(base):
        for fn in files:
            if not fn.endswith(('.xml','.json','.txt')): continue
            fp=os.path.join(root,fn)
            try: t=open(fp,errors='ignore').read()
            except: continue
            if 'com.whatsapp' in t or 'com/whatsapp' in t:
                t=t.replace('com.whatsapp','com.richardbanchck.app').replace('com/whatsapp','com/richardbanchck/app')
                open(fp,'w').write(t)
print('res refs ok')

# 4) Rename smali dirs
for d in sorted(os.listdir('.')):
    if not d.startswith('smali'): continue
    wa=os.path.join(d,'com','whatsapp')
    if os.path.isdir(wa):
        dest=os.path.join(d,'com','richardbanchck','app')
        os.makedirs(dest,exist_ok=True)
        for item in os.listdir(wa):
            shutil.move(os.path.join(wa,item), os.path.join(dest,item))
        shutil.rmtree(wa, ignore_errors=True)
        # clean empty parents
        try: os.rmdir(os.path.join(d,'com','whatsapp'))
        except: pass
        print('moved',d)

# 5) Replace smali contents
for smali_dir in sorted(os.listdir('.')):
    if not smali_dir.startswith('smali'): continue
    for root,dirs,files in os.walk(smali_dir):
        for fn in files:
            if not fn.endswith('.smali'): continue
            fp=os.path.join(root,fn)
            try: t=open(fp,errors='ignore').read()
            except: continue
            if 'com/whatsapp' in t or 'com.whatsapp' in t:
                t=t.replace('com/whatsapp','com/richardbanchck/app').replace('com.whatsapp','com.richardbanchck.app')
                open(fp,'w').write(t)
print('smali refs ok')

# 5b) Checker mode: never submit the verification code. A clean number gets the
# SMS/result screen but cannot complete registration or log in; banned numbers
# are still caught earlier on the code-request response.
vp='smali_classes12/com/richardbanchck/app/registration/app/verifyphone/VerifyPhoneNumber.smali'
if os.path.exists(vp):
    t=open(vp,encoding='utf-8',errors='ignore').read()
    t2,n=re.subn(r'\.method public A5v\(Ljava/lang/String;\)V.*?\n\.end method',
                 '.method public A5v(Ljava/lang/String;)V\n    .locals 0\n\n    return-void\n.end method',
                 t,count=1,flags=re.S)
    if n:
        open(vp,'w',encoding='utf-8').write(t2)
        print('verify no-op ok')
    else:
        print('WARNING: A5v verify method not found')
else:
    print('WARNING: VerifyPhoneNumber.smali not found')

# 6) Fix $ resource names
for root,dirs,files in os.walk('res'):
    for f in files:
        if f.startswith('$'):
            new=f.lstrip('$')
            os.rename(os.path.join(root,f), os.path.join(root,new))
            print('renamed',new)
for root,dirs,files in os.walk('res'):
    for fn in files:
        if not fn.endswith('.xml'): continue
        fp=os.path.join(root,fn)
        t=open(fp,errors='ignore').read()
        n=re.sub(r'(@[a-zA-Z0-9_]+/)\$+', r'\1', t)
        if n!=t:
            open(fp,'w').write(n)
pub='res/values/public.xml'
if os.path.exists(pub):
    t=open(pub,errors='ignore').read()
    n=re.sub(r'name="\$+', 'name="', t)
    if n!=t: open(pub,'w').write(n)
print('dollar fix ok')

# 6b) Fix apktool decode artifact: invalid color value "0" on some attrs
for root,dirs,files in os.walk('res'):
    for fn in files:
        if not fn.endswith('.xml'): continue
        fp=os.path.join(root,fn)
        try: t=open(fp,errors='ignore').read()
        except: continue
        n=re.sub(r'\s+[a-zA-Z0-9_]+:APKTOOL_[A-Z0-9_]*0x7f040119="0"', '', t)
        if n!=t:
            open(fp,'w').write(n)
            print('fixed bad attr',fp)

# 7) Icons/background from dick.jpeg
dick=os.path.join(os.path.dirname(src),'..','dick.jpeg')
# try common locations
candidates=[dick, os.path.join(os.getcwd(),'..','dick.jpeg'), os.path.join(os.path.dirname(os.getcwd()),'dick.jpeg'), '/home/runner/work/whatslarp.apk/whatslarp.apk/dick.jpeg']
dick_path=None
for c in candidates:
    if os.path.exists(c):
        dick_path=c; break
# also check ROOT
if not dick_path:
    for c in ['/github/workspace/dick.jpeg']:
        if os.path.exists(c): dick_path=c
if not dick_path:
    # search upward
    here=os.path.abspath('.')
    for _ in range(5):
        cand=os.path.join(here,'dick.jpeg')
        if os.path.exists(cand): dick_path=cand; break
        here=os.path.dirname(here)
print('dick=',dick_path)
if dick_path:
    def magick(args):
        # try magick then convert
        for cmd in (['magick']+args, ['convert']+args):
            try:
                subprocess.run(cmd,check=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
                return True
            except Exception:
                continue
        # PIL fallback: args like [src,'-resize','WxH^','-gravity','center','-extent','WxH',out]
        try:
            from PIL import Image
            src_img=args[0]; out=args[-1]
            # parse size
            size=None
            for i,a in enumerate(args):
                if a=='-extent' and i+1 < len(args):
                    size=args[i+1]; break
            if size and 'x' in size:
                w,h=map(int,size.split('x'))
                im=Image.open(src_img).convert('RGBA')
                # cover
                ratio=max(w/im.size[0], h/im.size[1])
                nw,nh=int(im.size[0]*ratio), int(im.size[1]*ratio)
                im=im.resize((nw,nh), Image.LANCZOS)
                left=(nw-w)//2; top=(nh-h)//2
                im=im.crop((left,top,left+w,top+h))
                im.save(out)
                return True
        except Exception as e:
            print('PIL fallback failed',e)
        return False
    for name,size in [('hdpi',72),('xhdpi',96),('xxhdpi',144),('xxxhdpi',192)]:
        out=f'res/mipmap-{name}/icon.webp'
        os.makedirs(os.path.dirname(out),exist_ok=True)
        magick([dick_path,'-resize',f'{size}x{size}^','-gravity','center','-extent',f'{size}x{size}',out])
        print('icon',out)
    # remove adaptive icon xml to fallback to density icons
    if os.path.exists('res/mipmap-anydpi-v26/icon.xml'):
        os.remove('res/mipmap-anydpi-v26/icon.xml')
    # wa backgrounds
    for d,sz in [('mdpi-v26','108x108'),('hdpi-v26','162x162'),('xhdpi-v26','216x216'),('xxhdpi-v26','324x324'),('xxxhdpi-v26','432x432')]:
        out=f'res/mipmap-{d}/ic_wa_background.webp'
        if os.path.exists(os.path.dirname(out)):
            w,h=sz.split('x')
            magick([dick_path,'-resize',f'{w}x{h}^','-gravity','center','-extent',f'{w}x{h}',out])
            print('bg',out)
    # chat/default wallpaper
    os.makedirs('res/drawable-nodpi',exist_ok=True)
    made_bg = magick([dick_path,'-resize','1080x1920^','-gravity','center','-extent','1080x1920','res/drawable-nodpi/dick_bg.webp'])
    dw='res/drawable/default_wallpaper_themed.xml'
    if made_bg and os.path.exists('res/drawable-nodpi/dick_bg.webp') and os.path.exists(dw):
        open(dw,'w').write('''<?xml version="1.0" encoding="utf-8"?>
<bitmap xmlns:android="http://schemas.android.com/apk/res/android"
    android:src="@drawable/dick_bg"
    android:tileMode="disabled"
    android:gravity="fill" />
''')
        print('wallpaper ok')
    else:
        print('wallpaper skipped (no magick/dick_bg)')
else:
    print('WARNING: dick.jpeg not found, skipping image replacement')

print('MOD DONE')
