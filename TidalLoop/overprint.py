"""Supersample the animated SVG paths before their conversion into ASCII.
Keep the moving type on its independent, deterministic text rasterizer.

Skia has its own GL context. Its stencil, blend and texture state must never
leak into the film compositor. Only a resolved BGRA plane crosses between them.
"""
import os, weakref
import moderngl as gl
import skia as sk
from ink import Ink

BACKEND=os.environ.get('TIDE_VECTOR','gpu').lower()
if BACKEND not in ('cpu','gpu'):raise ValueError('TIDE_VECTOR must be cpu or gpu')

def shutdown(main,worker,api,layers):
    worker.__enter__()
    try:
        layers.clear()
        api.releaseResourcesAndAbandonContext()
    finally:
        main.__enter__()

class Press:
    def __init__(self,main):
        self.main=main
        self.layers={}
        if BACKEND=='cpu':return
        try:
            self.worker=gl.create_standalone_context(require=330)
            self.api=sk.GrDirectContext.MakeGL()
            if self.api is None:raise RuntimeError('Skia GL unavailable. Use TIDE_VECTOR=cpu.')
            self.sampling=sk.SamplingOptions(sk.FilterMode.kLinear)
            self.copy=sk.Paint(BlendMode=sk.BlendMode.kSrc)
            self.close=weakref.finalize(self,shutdown,main,self.worker,self.api,self.layers)
        finally:
            main.__enter__()

    def prepare(self,w,h):
        def target(info,aa):
            s=sk.Surface.MakeRenderTarget(self.api,sk.Budgeted.kNo,info,aa)
            if s is None:raise RuntimeError('4x MSAA unavailable. Use TIDE_VECTOR=cpu.')
            return s
        info=sk.ImageInfo.MakeN32Premul(w,h)
        large=target(sk.ImageInfo.MakeN32Premul(2*w,2*h),4)
        result=target(info,0)
        u=Ink(large.getCanvas())
        u.c.scale(2*w/1920,2*h/1080)
        return large,result,info,sk.Rect.MakeWH(w,h),u

    def write(self,pixels,draw,*args):
        h,w=pixels.shape[:2]
        if BACKEND=='cpu':
            # Keep both the pixels and SkSurface alive for the duration of use.
            key=id(pixels)
            if key not in self.layers:
                s=sk.Surface.MakeRasterDirect(sk.ImageInfo.MakeN32Premul(w,h),pixels)
                u=Ink(s.getCanvas());u.c.scale(w/1920,h/1080)
                self.layers[key]=(s,u,pixels)
            u=self.layers[key][1]
            u.c.clear(0);draw(u,*args)
            return

        self.worker.__enter__()
        try:
            key=(w,h)
            if key not in self.layers:self.layers[key]=self.prepare(w,h)
            large,result,info,rect,u=self.layers[key]
            u.c.clear(0);draw(u,*args)
            # Resolve 4x MSAA at double the delivery dimensions, then integrate
            # each exact 2 x 2 footprint with a single bilinear sample. Src,
            # not SrcOver: transparent glyphs must leave no previous exposure.
            image=large.makeImageSnapshot()
            result.getCanvas().drawImageRect(image,rect,self.sampling,self.copy)
            del image
            if not result.readPixels(info,pixels,pixels.strides[0]):
                raise RuntimeError('Skia failed to resolve a vector plate')
        finally:
            self.main.__enter__()
