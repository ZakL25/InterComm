"""Convert the installed Segoe UI Bold glyphs used by InterComm to SVG paths.
No font file is embedded or redistributed. Only the nine required simple glyphs are read.
"""
import struct
from functools import lru_cache
from reportlab.pdfbase.ttfonts import TTFont

@lru_cache(maxsize=1)
def face():return TTFont('InterCommWordmark','C:/Windows/Fonts/segoeuib.ttf').face

@lru_cache(maxsize=16)
def outline(char):
    f=face();data=f.get_table('glyf');idx=f.charToGlyph[ord(char)];offset=f.glyphPos[idx]
    contours=struct.unpack_from('>h',data,offset)[0]
    if contours<=0:raise ValueError('Expected a simple nonempty glyph: '+char)
    at=offset+10;ends=list(struct.unpack_from('>'+str(contours)+'H',data,at));at+=2*contours
    instructions=struct.unpack_from('>H',data,at)[0];at+=2+instructions
    flags=[]
    while len(flags)<=ends[-1]:
        flag=data[at];at+=1;flags.append(flag)
        if flag&8:
            repeat=data[at];at+=1;flags.extend([flag]*repeat)
    assert len(flags)==ends[-1]+1
    axes=[]
    for short_bit,same_bit in [(2,16),(4,32)]:
        coords=[];total=0
        for flag in flags:
            if flag&short_bit:
                delta=data[at];at+=1
                if not flag&same_bit:delta=-delta
            elif flag&same_bit:delta=0
            else:delta=struct.unpack_from('>h',data,at)[0];at+=2
            total+=delta;coords.append(total)
        axes.append(coords)
    points=[(axes[0][i],axes[1][i],bool(flag&1)) for i,flag in enumerate(flags)]
    parts=[];begin=0
    for end in ends:
        pts=points[begin:end+1];begin=end+1
        if pts[0][2]:start=pts[0][:2];seq=pts[1:]
        elif pts[-1][2]:start=pts[-1][:2];seq=pts[:-1]
        else:start=((pts[0][0]+pts[-1][0])/2,(pts[0][1]+pts[-1][1])/2);seq=pts
        parts.append(f'M{start[0]:g} {start[1]:g}');pending=None
        for x,y,on in seq:
            if on:
                if pending:parts.append(f'Q{pending[0]:g} {pending[1]:g} {x:g} {y:g}');pending=None
                else:parts.append(f'L{x:g} {y:g}')
            else:
                if pending:parts.append(f'Q{pending[0]:g} {pending[1]:g} {(pending[0]+x)/2:g} {(pending[1]+y)/2:g}')
                pending=(x,y)
        if pending:parts.append(f'Q{pending[0]:g} {pending[1]:g} {start[0]:g} {start[1]:g}')
        parts.append('Z')
    return ''.join(parts)

def build_wordmark(first,second):
    f=face();size=68;scale=size/f.unitsPerEm;x=117;pieces=[]
    for i,char in enumerate('InterComm'):
        pieces.append(f'<path d="{outline(char)}" transform="translate({x:.4f} 76) scale({scale:.8f} {-scale:.8f})" fill="{first if i<5 else second}"/>')
        x+=f.charWidths[ord(char)]*size/1000-.35
    return '<g aria-label="InterComm">'+''.join(pieces)+'</g>'
