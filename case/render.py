"""Pictures of the case: python case/render.py [folder], by default docs/img"""
import sys, tempfile
import vtk
from case import *
OUT_DIR = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "docs", "img")
COLOR = {"tray": "#3c4a50", "cover": "#6f8790", "board": "#1f6b45", "plate": "#23282b", "switches": "#8a4b2a", "caps": "#e9ecec", "controller": "#2b4f8c", "battery": "#b9c2c6", "power": "#d0d0d0",
         "slider": "#d0d0d0", "button": "#d0d0d0", "leds": "#e04a3a", "port": "#b8901f", "magnets": "#d9772b", "screws": "#d0d0d0", "legs": "#c0c0c0"}
def actor(shape, color):
    f = tempfile.NamedTemporaryFile(suffix=".stl"); export_stl(shape, f.name, .05, .3); r = vtk.vtkSTLReader(); r.SetFileName(f.name); r.Update()
    n = vtk.vtkPolyDataNormals(); n.SetInputConnection(r.GetOutputPort()); n.SetFeatureAngle(25); n.SplittingOn(); m = vtk.vtkPolyDataMapper(); m.SetInputConnection(n.GetOutputPort()); m.ScalarVisibilityOff()
    a = vtk.vtkActor(); a.SetMapper(m); a.GetProperty().SetColor(*[int(color[i:i + 2], 16)/255 for i in (1, 3, 5)]); a.GetProperty().SetAmbient(.25); a.GetProperty().SetDiffuse(.75); return a
def shot(name, items, eye, focus, scale, size=(1800, 1000)):
    r = vtk.vtkRenderer(); r.SetBackground(1, 1, 1); w = vtk.vtkRenderWindow(); w.SetOffScreenRendering(1); w.SetMultiSamples(8); w.SetSize(*size); w.AddRenderer(r)
    for s, c in items: r.AddActor(actor(s, c))
    c = r.GetActiveCamera(); c.SetFocalPoint(*focus); c.SetPosition(*[f + e for f, e in zip(focus, eye)]); c.SetViewUp(0, 0, 1) if abs(eye[2]) < 900 else c.SetViewUp(0, 1, 0); c.ParallelProjectionOn(); c.SetParallelScale(scale); r.ResetCameraClippingRange()
    w.Render(); i = vtk.vtkWindowToImageFilter(); i.SetInput(w); i.ReadFrontBufferOff(); p = vtk.vtkPNGWriter(); p.SetInputConnection(i.GetOutputPort()); p.SetFileName(os.path.join(OUT_DIR, name + ".png")); p.Write()
def scene(apart, lift=0, only=None, inner=True):
    res = []
    for half in HALVES:
        if only and half.name != only: continue
        c = Case(half); parts = {"tray": (c.tray(), 0), "cover": (c.cover(), 2.1*lift)}
        if inner: parts.update({k: (s, 0 if k == "magnets" else 1.35*lift if k == "caps" else lift) for k, s in c.ghosts().items()})
        res += [(Pos(0, 0, z)*place(s, half, apart), COLOR[k]) for k, (s, z) in parts.items()]
    return res
if __name__ == "__main__":
    mid = (0, -46, 8)
    shot("case" if CASE == "flush" else "case-" + CASE, scene(14), (-70, -460, 330), (9, -48, 8), 93, (1900, 850))
    if len(sys.argv) > 1:
        shot("rear", scene(14), (-200, 520, 320), mid, 118); shot("exploded", scene(30, 38), (-200, -560, 330), (0, -46, 50), 150)
        shot("empty", scene(14, 45, inner=False), (-150, -420, 520), (0, -46, 40), 145)
        shot("under", scene(14, inner=False), (-150, -400, -450), mid, 125)
        shot("inner-left", scene(0, only="left"), (420, 220, 160), (0, -20, 8), 45); shot("rear-left", scene(0, only="left"), (120, 500, 150), (-30, 0, 8), 40)
        shot("outer-left", scene(0, only="left"), (-420, 220, 160), (-160, 0, 12), 45)
