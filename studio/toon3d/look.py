# Shared "sunny storybook" look for Cycles: sun + sky, AgX, mild grade, camera helper.
import bpy, math
from mathutils import Vector
from core import rgb

def use_gpu():
    """Render on a GPU when one exists (env DEVICE=CPU forces CPU). Same scene, same samples, same look:
    Cycles GPU and CPU give matching images; only the time changes. Tries OptiX > CUDA > HIP > Metal > oneAPI."""
    import os
    if os.environ.get('DEVICE', 'AUTO').upper() == 'CPU': return 'CPU'
    try:
        prefs = bpy.context.preferences.addons['cycles'].preferences
    except Exception:
        return 'CPU'
    for kind in ('OPTIX', 'CUDA', 'HIP', 'METAL', 'ONEAPI'):
        try:
            prefs.compute_device_type = kind; prefs.get_devices()
        except Exception:
            continue
        gpus = [d for d in prefs.devices if d.type == kind]
        if gpus:
            for d in prefs.devices: d.use = (d.type == kind)
            bpy.context.scene.cycles.device = 'GPU'
            # without these the GPU sits idle: denoising runs on the CPU, and every frame reloads scene and kernels
            bpy.context.scene.cycles.denoising_use_gpu = True
            bpy.context.scene.render.use_persistent_data = True
            print('[look] rendering on GPU via', kind, [d.name for d in gpus], flush=True)
            return kind
    print('[look] no GPU found, rendering on CPU', flush=True)
    return 'CPU'

def setup(res=(1080, 1920), samples=48, sun_elev=38, sun_azim=-35, strength=4.2, exposure=0.0, fast=False):
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 16 if fast else samples
    use_gpu()
    sc.cycles.use_denoising = True; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.02
    sc.cycles.max_bounces = 4; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 2; sc.cycles.transparent_max_bounces = 4
    sc.render.resolution_x, sc.render.resolution_y = res; sc.render.resolution_percentage = 50 if fast else 100
    sc.render.fps = 30; sc.render.film_transparent = False
    try: sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'
    except Exception: pass
    sc.view_settings.exposure = exposure
    # world: sky texture (sun-disc off, we add our own sun lamp)
    w = bpy.data.worlds.new('sky'); sc.world = w; w.use_nodes = True; nt = w.node_tree
    bg = nt.nodes['Background']; sky = nt.nodes.new('ShaderNodeTexSky')
    try: sky.sky_type = 'NISHITA'
    except Exception:
        try: sky.sky_type = 'MULTIPLE_SCATTERING'
        except Exception: pass
    try: sky.sun_disc = False
    except Exception: pass
    try:
        sky.sun_elevation = math.radians(sun_elev); sky.sun_rotation = math.radians(sun_azim + 180)
        sky.air_density = 1.2; sky.dust_density = 0.6
    except Exception: pass
    nt.links.new(sky.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = 0.35
    sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = strength; sun.color = rgb('#fff1dc')[:3]; sun.angle = math.radians(1.2)
    so = bpy.data.objects.new('sun', sun); sc.collection.objects.link(so)
    so.rotation_euler = (math.radians(90 - sun_elev), 0, math.radians(sun_azim))
    return so

def camera(p, look, lens=35, focus=None, fstop=None):
    sc = bpy.context.scene
    cd = bpy.data.cameras.new('cam'); cd.lens = lens; cd.sensor_width = 36; cd.sensor_fit = 'AUTO'
    c = bpy.data.objects.new('cam', cd); sc.collection.objects.link(c); sc.camera = c
    c.location = p; d = Vector(look) - Vector(p); c.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    if fstop:
        cd.dof.use_dof = True; cd.dof.aperture_fstop = fstop; cd.dof.focus_distance = focus or d.length
    return c

def aim(c, p, look):
    c.location = p; d = Vector(look) - Vector(p); c.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()

def render(path):
    bpy.context.scene.render.filepath = path; bpy.ops.render.render(write_still=True)
