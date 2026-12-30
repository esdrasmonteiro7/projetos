import OpenEXR,numpy as np
def read(p):
    """RGBA float32 (premultiplicado), ordem BGR A"""
    with OpenEXR.File(p) as f:
        ch=f.channels()
        for k in ch:
            if k.split('.')[-1] in('RGBA','RGB'): a=ch[k].pixels; return np.ascontiguousarray(a[...,[2,1,0,3]]).astype(np.float32)
        g=lambda c:[ch[k].pixels for k in ch if k.split('.')[-1]==c][0]
        return np.stack([g('B'),g('G'),g('R'),g('A')],-1).astype(np.float32)
