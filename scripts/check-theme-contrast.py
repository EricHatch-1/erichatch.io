#!/usr/bin/env python3
"""Check Quartz's emitted reading/link palette, not full WCAG compliance."""
from argparse import ArgumentParser
from pathlib import Path
import re

MINIMUM = 4.5
REQUIRED = ('light','highlight','dark','darkgray','gray','secondary','tertiary')
FOREGROUNDS = REQUIRED[2:]

def parse_rgb(value):
    value = value.strip()
    if re.fullmatch(r'#[0-9a-fA-F]{6}([0-9a-fA-F]{2})?', value):
        values = tuple(int(value[i:i+2],16)/255 for i in range(1,len(value),2))
        return values if len(values)==4 else (*values,1.)
    match = re.fullmatch(r'rgba?\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*(?:,\s*(\d*\.?\d+)\s*)?\)', value)
    if match:
        red,green,blue,alpha = match.groups()
        result = int(red)/255,int(green)/255,int(blue)/255,float(alpha or 1)
        if all(0<=x<=1 for x in result):
            return result
    raise ValueError(f'Unsupported palette value: {value}')

def composite(fg, bg):
    if bg[3]!=1:
        raise ValueError('Expected opaque reading background')
    return tuple(fg[3]*f+(1-fg[3])*b for f,b in zip(fg[:3],bg[:3]))+(1.,)

def luminance(rgb):
    if rgb[3]!=1:
        raise ValueError('Expected opaque composite')
    linear = [x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in rgb[:3]]
    return sum(x*y for x,y in zip(linear,(.2126,.7152,.0722)))

def ratio(a,b):
    lo,hi=sorted((luminance(a),luminance(b)))
    return (hi+.05)/(lo+.05)

def palette(css, mode):
    selector = re.escape(':root') + (r'\[saved-theme=["\']?dark["\']?\]' if mode=='dark' else '')
    matches = []
    for block in re.findall(selector+r'\s*\{([^{}]+)\}',css):
        vals=dict(re.findall(r'--([a-zA-Z]+)\s*:\s*([^;}]+)',block))
        if all(k in vals for k in REQUIRED):
            matches.append(vals)
    if len(matches)!=1:
        raise ValueError(f'Expected one complete compiled {mode} palette, got {len(matches)}')
    return {k:parse_rgb(matches[0][k]) for k in REQUIRED}

def inspect(css):
    failures=[]; result=[]
    for mode in ('light','dark'):
        p=palette(css,mode)
        # Normal prose and actual translucent internal-link background.
        for bg,background in (('page',p['light']),('tinted',composite(p['highlight'],p['light']))):
            for name in FOREGROUNDS:
                value=ratio(p[name],background)
                result.append((mode,bg,name,value))
                if value<MINIMUM:
                    failures.append((mode,bg,name,value))
    return result, failures

def main():
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('build',type=Path)
    args=parser.parse_args()
    try:
        sheets=list(args.build.glob('index-*.css'))
        if len(sheets)!=1:
            raise ValueError('Expected one hashed index CSS in a fresh Quartz build')
        result,failures=inspect(sheets[0].read_text())
        for mode,bg,fg,value in result:
            print(f'{mode:5} {bg:6} {fg:10} {value:.3f}  {"PASS" if value>=MINIMUM else "FAIL"}')
        print(f'{len(result)} palette pairs; {len(failures)} below {MINIMUM}:1')
        if failures:
            raise SystemExit(1)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))

if __name__=='__main__':
    main()
