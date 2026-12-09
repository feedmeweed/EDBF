"""Every launch-visible knob: key, kind, range, default and the words for it."""

import math

LIVE, RELAUNCH, ENVONLY = "LIVE", "RELAUNCH", "ENV ONLY"

class Knob:
    __slots__ = ("key", "kind", "section", "group", "label", "lo", "hi",
                 "default", "hint", "choices")

    def __init__(self, key, kind, section, group, label, lo, hi, default, hint, choices=()):
        self.key = key
        self.kind = kind
        self.section = section
        self.group = group
        self.label = label
        self.lo = lo
        self.hi = hi
        self.default = default
        self.hint = hint
        self.choices = choices

K = Knob

# Defaults here match the DLL when an INI key is missing. The distributed
# preset has its own artistic values, which are loaded directly from the INI.
KNOBS = [
    # Body comes first so the tuner opens on it. The three stellar controls only
    # do anything while the Star switch (EDPROBE_DISC_PHOTOSPHERE) is on.
    K("EDPROBE_DISC_MASS_MSUN", "log0", LIVE, "Body", "Central mass (M☉)", 0, 1e7, 0,
      "Solar masses. Zero uses automatic mass selection."),
    K("EDPROBE_DISC_MASS_T", "bool", LIVE, "Body", "Mass-based temperature", 0, 1, 1,
      "Peak temperature using the central mass. A larger mass gives a cooler disc."),
    K("EDPROBE_DISC_SCALE", "f", LIVE, "Body", "Distance scale", 0.25, 6, 2,
      "Apparent distance. Bigger number = smaller object."),
    K("EDPROBE_DISC_STAR_TEMP", "log0", LIVE, "Body", "Stellar temperature (K)", 0, 60000, 0,
      "Blackbody colour of the star's surface and its halo. Zero keeps the white surface."),
    K("EDPROBE_DISC_STAR_GLOW", "f", LIVE, "Body", "Stellar glow", 0, 8, 1,
      "Brightness of the camera flare around the star, and of the star's own corona. It scales "
      "the glow, the streak and the ghost, and the bloom they feed; the corona's width is a "
      "fraction of the star's radius, so it grows with the disc. The stellar surface and the "
      "light cast on the ship stay as they are."),
    K("EDPROBE_DISC_STAR_CORONA_W", "f", LIVE, "Body", "Corona width (radii)", 0, 1.5, 0.12,
      "Width of the star's own glow as a fraction of its radius, so it keeps its shape as you "
      "approach. Zero removes the corona. The camera flare is a separate, screen-space effect."),
    K("EDPROBE_DISC_STAR_SAT", "f", LIVE, "Body", "Stellar saturation", 0, 2, 1,
      "Pushes or removes the stellar hue. One is the blackbody colour; it needs a stellar temperature."),

    K("EDPROBE_DISC_ENABLED", "bool", LIVE, "Disc", "Enable accretion disc", 0, 1, 1,
      "Enables the accretion/mass disc "),
    K("EDPROBE_DISC_TILT", "f", LIVE, "Disc", "Axis tilt (°)", 0, 180, 75,
      "Tilts the disc axis. System variation can add up to eight degrees."),
    K("EDPROBE_DISC_AXIS_AZ", "f", LIVE, "Disc", "Axis azimuth (°)", 0, 360, 0,
      "Rotates the tilted axis around the vertical axis."),
    K("EDPROBE_DISC_FACE_CAMERA", "bool", LIVE, "Disc", "Face camera", 0, 1, 0,
      "Points the disc axis at the camera, so the disc stays a full circle at any angle "
      "instead of foreshortening as you near its plane. The wobble still sweeps it, and the "
      "jets and the flare follow the axis: a faced jet points at you, and a faced disc has "
      "no edge-on flare."),
    K("EDPROBE_DISC_WOBBLE", "f", LIVE, "Disc", "Axis wobble (°)", 0, 45, 0,
      "Sweeps the axis around an ellipse. Zero holds the axis still."),
    K("EDPROBE_DISC_WOBBLE_RATE", "f", LIVE, "Disc", "Wobble rate (rad/s)", -4, 4, 0.15,
      "Speed of the axis sweep."),
    K("EDPROBE_DISC_WOBBLE_PHASE", "f", LIVE, "Disc", "Wobble phase (rad)", -7, 7, 0,
      "Where the sweep starts, in radians."),
    K("EDPROBE_DISC_CORE", "f", LIVE, "Disc", "Inner radius scale", 0.05, 3, 1.25,
      "Inner disc radius."),
    K("EDPROBE_DISC_RIN", "f", LIVE, "Disc", "Inner radius (Rs)", 0.05, 8, 3,
      "Inner edge in Schwarzschild radii."),
    K("EDPROBE_DISC_ROUT", "f", LIVE, "Disc", "Outer radius (Rs)", 1, 16, 6,
      "Outer edge in Schwarzschild radii."),
    K("EDPROBE_DISC_PHOTOSPHERE", "bool", LIVE, "Disc", "White stellar surface", 0, 1, 0,
      "Draws a white stellar surface and a disc with straight light paths."),
    K("EDPROBE_DISC_TPEAK", "log", LIVE, "Disc", "Peak temperature (K)", 1000, 60000, 12000,
      "Ppeak emission temperature and the colour of the stellar flare."),
    K("EDPROBE_DISC_BRIGHT", "f", LIVE, "Disc", "Brightness", 0, 60, 10,
      "Disc emission before display mapping."),
    K("EDPROBE_DISC_EXPOSURE", "f", LIVE, "Disc", "Exposure", 0.05, 12, 2.5,
      "Raise it to bring out dim regions."),
    K("EDPROBE_DISC_TAU", "log", LIVE, "Disc", "Optical depth", 0.1, 500, 100,
      "Disc density"),
    K("EDPROBE_DISC_BEAMING", "f", LIVE, "Disc", "Doppler beaming", 0, 1, 1,
      "Controls the frequency shift that brightens the approaching side of the disc."),

    K("EDPROBE_DISC_LAYERS", "i", LIVE, "Thickness", "Disc layers", 1, 2, 1,
      "Stacks parallel planes, disable when using volumetric"),
    K("EDPROBE_DISC_LAYER_OFFSET", "f", LIVE, "Thickness", "Layer offset (Rs)", 0, 1, 0.08,
      "Distance between the two layer planes."),
    K("EDPROBE_DISC_LAYER_OPACITY", "f", LIVE, "Thickness", "Layer opacity", 0, 1, 1,
      "Per-layer weight."),
    K("EDPROBE_LAYER_BRIGHT_1", "f", LIVE, "Thickness", "Layer 1 brightness", 0, 4, 1,
      "Brightness of plane 1 of the stack."),
    K("EDPROBE_LAYER_BRIGHT_2", "f", LIVE, "Thickness", "Layer 2 brightness", 0, 4, 1,
      "Brightness of plane 2 of the stack."),
    K("EDPROBE_DISC_SHELL", "bool", LIVE, "Thickness", "Analytic shell", 0, 1, 1,
      "Volumetric disc. "),
    K("EDPROBE_DISC_SHELL_HZ", "f", LIVE, "Thickness", "Shell half-thickness (Rs)", 0.005, 2, 0.04,
      "Thickness of the shell, in disc radii."),
    K("EDPROBE_DISC_SHELL_GAIN", "f", LIVE, "Thickness", "Shell density gain", 0, 4, 1,
      "Multiplies layer opacity to set the shell density."),
    K("EDPROBE_DISC_TRAIL", "i", LIVE, "Thickness", "Trail resolution (frames)", 0, 10, 10,
      "Maximum frames blended across the trail."),
    K("EDPROBE_DISC_TRAIL_SECONDS", "f", LIVE, "Thickness", "Trail length (seconds)", 0, 1, 0.15,
      "Time in s covered by the disc exposure. The jets have their own length under Jets."),
    K("EDPROBE_DISC_TRAIL_MIX", "f", LIVE, "Thickness", "Trail mix", 0, 1, 1,
      "Frame blending"),
    K("EDPROBE_DISC_TRAIL_DECAY", "f", LIVE, "Thickness", "Trail decay", 0, 1, 1,
      "Per-frame decay."),
    K("EDPROBE_DISC_CHECKER", "bool", LIVE, "Thickness", "Checkerboard disc", 0, 1, 0,
      "Experimental checkerboard rendering"),

    K("EDPROBE_DISC_BLOOM", "f", LIVE, "Bloom", "Bloom strength", 0, 1, 0.19,
      "Zero does not mean no halo: it leaves Elite's own bloom in charge, which blurs whatever the "
      "mod drew and cannot be tuned from here. Above zero replaces that with this mod's bloom, "
      "seeded from the object's light only, so the strength and threshold below take effect."),
    K("EDPROBE_DISC_BLOOM_THRESHOLD", "f", LIVE, "Bloom", "Brightness threshold", 0, 32, 0.75,
      "Threshold in linear luminance to limit the glow to the brightest highlights."),
    K("EDPROBE_DISC_BLOOM_TEMP_ENABLED", "bool", LIVE, "Bloom", "Temperature colour", 0, 1, 0,
      "Recolours the glow with a blackbody temperature. Off leaves it the colour of the light "
      "that made it."),
    K("EDPROBE_DISC_BLOOM_TEMP", "log", LIVE, "Bloom", "Glow temperature (K)", 1000, 60000, 6500,
      "Tint of the glow when temperature colour is on. 6500 K is neutral: lower warms it "
      "(3000 K amber), higher cools it (12000 K blue-white). The halo's luminance stays with "
      "the strength and threshold."),

    K("EDPROBE_DISC_NEBULA_GAIN", "f", LIVE, "Clouds", "Cloud strength", 0, 1, 0.65,
      "Controls how strongly clouds thin the disc. Zero also skips cloud noise evaluation."),
    K("EDPROBE_DISC_NOISE", "f", LIVE, "Clouds", "Frequency (cycles/Rs)", 0.05, 12, 2.2,
      "Higher frequencies produce finer filaments. Lower values produce broader clouds."),
    K("EDPROBE_DISC_NEBULA_ALPHA", "f", LIVE, "Clouds", "Opacity modulation", 0, 1, 1,
      "Scales how much cloud structure shows through in disc opacity."),
    K("EDPROBE_DISC_SPIN_RATE", "f", LIVE, "Clouds", "Rotation (rad/s)", -8, 8, 0.35,
      "Animates the cloud pattern. Use megative to change directions"),
    K("EDPROBE_DISC_SHELL_THICK_CLOUD", "f", LIVE, "Clouds", "Shell depth from clouds", 0, 1, 0.5,
      "Multiplies the shell's half-thickness by the cloud field, so the gas slab runs deep "
      "where the clouds are dense and is pinched in their gaps instead of cutting one flat "
      "slab. 0 restores the analytic thickness and skips the noise."),
    K("EDPROBE_DISC_BUMP", "f", LIVE, "Clouds", "Bump strength", 0, 4, 0.8,
      "Fake relief on the shell surface: the cloud field is the height and the light comes "
      "from the disc's centre. 0 leaves the shell smooth and costs one compare."),
    K("EDPROBE_DISC_BUMP_LIGHT", "f", LIVE, "Clouds", "Bump light falloff", -4, 4, 1,
      "Where the relief lives. 1 is rin/rp: the light comes from the centre, so the core "
      "catches it most. 0 lights the whole disc evenly. Negative inverts it, strong rim and "
      "weak core."),

    K("EDPROBE_DISC_MAXDIST", "log", LIVE, "Distance", "Visibility range (m)", 1e4, 1e20, 1e7,
      "The disc fades from 35% of this calibrated distance to zero at the limit. "
      "1e14 m is about 333,000 ls, 1e20 m is about 10,500 ly "
      "drawn from anywhere the game still reports the lens."),
    K("EDPROBE_DISC_RS_M", "log", LIVE, "Distance", "Metres per radius", 100, 1e5, 3849,
      "Converts the angular radius estimate into metres for the distance cutoff. This is a calibration value."),

    K("EDPROBE_DISC_LOD", "bool", LIVE, "Distance", "Far LOD tier", 0, 1, 0,
      "Draws a distant disc as a lensed screen-space sprite. "),
    K("EDPROBE_DISC_LOD_PX", "log", LIVE, "Distance", "LOD switch size (pixels)", 0.25, 2048, 8,
      "On-screen radius of the disc, in pixels, where the far tier takes over."),
    K("EDPROBE_DISC_LOD_BAND_PX", "f", LIVE, "Distance", "LOD band (pixels)", 0, 512, 3,
      "Half-width of the cross-fade in pixels of disc radius."),
    K("EDPROBE_DISC_LOD_MINPX", "f", LIVE, "Distance", "LOD floor (pixels)", 0, 64, 1.5,
      "Smallest on-screen px radius the far tier will draw."),
    K("EDPROBE_DISC_LOD_OPACITY", "f", LIVE, "Distance", "LOD sprite opacity", 0, 1, 1,
      "Fades the far disc, photon ring and arc together."),
    K("EDPROBE_DISC_LOD_ALPHA_GAIN", "log", LIVE, "Distance", "LOD alpha gain", 0.125, 8, 1,
      "Raise it to hide more sky behind LOD sprite"),

    K("EDPROBE_DISC_FLARE_ENABLED", "bool", LIVE, "Flare", "Enable camera flare", 0, 1, 1,
      "Shows the optical glow, streak and ghosts in the camera."),
    K("EDPROBE_DISC_FLARE", "f", LIVE, "Flare", "Flare intensity", 0, 4, 1,
      "Scales the flare and the light it casts."),
    K("EDPROBE_DISC_FLARE_DISC_SCALE", "bool", LIVE, "Flare", "Scale with disc", 0, 1, 0,
      "Matches the halo to the apparent disc size. Disc brightness, emitting area and rotation speed scale the flare and ship light."),
    K("EDPROBE_DISC_FLARE_DREF", "log", LIVE, "Flare", "Reference distance (Rs)", 1, 200, 12,
      "Distance in Schwarzschild radii where the flare reaches full range strength. Beyond it the flare fades."),
    K("EDPROBE_DISC_FLARE_R", "f", LIVE, "Flare", "Anchor radius", 0.05, 3, 0.8,
      "Scales the offset of the streak and ghost anchor. It also moves the glow when the bright arc source is off."),
    K("EDPROBE_DISC_FLARE_SIDE", "i", LIVE, "Flare", "Flare side", -1, 1, 1,
      "Use −1 to flip the flare to the opposite side of the ring. Zero and +1 use the original side."),
    K("EDPROBE_DISC_FLARE_GHOST", "f", LIVE, "Flare", "Ghost intensity", 0, 3, 1,
      "Scales the reflected ghost images along the flare axis."),
    K("EDPROBE_DISC_FLARE_SEP", "f", LIVE, "Flare", "Ghost separation", 0, 1, 0.35,
      "Minimum displacement of the ghost chain in screen coordinates."),

    K("EDPROBE_DISC_FLARE_SRC", "bool", LIVE, "Flare source", "Use bright arc source", 0, 1, 1,
      "Places the glow and ship light at the bright point on the arc. Turn off to use the streak anchor."),
    K("EDPROBE_DISC_FLARE_SRC_K", "f", LIVE, "Flare source", "Source offset", 0.05, 4, 1.30,
      "Moves the bright point outward from the horizon centre in units of its chord radius."),
    K("EDPROBE_DISC_FLARE_LUM_SRC", "bool", LIVE, "Flare source", "Sample scene brightness", 0, 1, 1,
      "Uses scene brightness at the source to drive the flare. Affects lighting."),
    K("EDPROBE_DISC_FLARE_LUM_MIX", "f", LIVE, "Flare source", "Sample blend", 0, 1, 1,
      "With scene sampling on, zero uses the analytic brightness and one uses the sampled brightness."),
    K("EDPROBE_DISC_FLARE_LUM_K", "f", LIVE, "Flare source", "Sample gain", 0.05, 8, 1,
      "Multiplies the sampled source luminance before it is capped."),

    K("EDPROBE_DISC_FLARE_VIS", "bool", LIVE, "Flare occlusion", "Source visibility", 0, 1, 1,
      "Dims the camera flare as its source is covered or leaves the screen."),
    K("EDPROBE_DISC_FLARE_EDGE", "f", LIVE, "Flare occlusion", "Screen edge sharpness", 0.1, 32, 8,
      "Sets how quickly the visible flare fades at the screen edge. Larger values narrow the transition."),
    K("EDPROBE_DISC_FLARE_OVER", "f", LIVE, "Flare occlusion", "Ship blocking", 0, 1, 1,
      "Sets how much nearby ship geometry blocks the streak and the ghost at each pixel. One "
      "blocks fully. The glow lobes are not masked by this; Glow over geometry governs them."),
    K("EDPROBE_DISC_FLARE_BLEED", "f", LIVE, "Flare occlusion", "Glow over geometry", 0, 1, 1,
      "How much of the glow survives geometry behind it. One adds the whole glow over the hull "
      "and the sky; zero cuts it pixel by pixel. Values between share one factor across all "
      "three lobes, so raising it brightens the halo where geometry is behind."),
    K("EDPROBE_DISC_FLARE_OCCLUDE", "f", LIVE, "Flare occlusion", "Streak and ghost masking", 0, 1, 1,
      "Controls how strongly geometry masks streak and ghost pixels."),
    K("EDPROBE_DISC_SHIP_GATE", "bool", LIVE, "Flare occlusion", "Sample source area", 0, 1, 1,
      "Tests nine depth samples around the source to determine ship coverage. Turn off for a single depth sample."),
    K("EDPROBE_DISC_SHIP_LO", "f", LIVE, "Flare occlusion", "Coverage fade start", 0.01, 1, 0.15,
      "Fraction of the sampled source covered by the ship where fading begins. Keep below the fade end."),
    K("EDPROBE_DISC_SHIP_HI", "f", LIVE, "Flare occlusion", "Coverage fade end", 0.01, 1, 0.5,
      "Fraction of the sampled source covered by the ship where the flare disappears. Keep above the fade start."),

    K("EDPROBE_DISC_LIGHT_ENABLED", "bool", LIVE, "Ship lighting", "Enable ship lighting", 0, 1, 1,
      "Lights the cockpit, hull and exterior canopy using the saved flare and surface light intensities."),
    K("EDPROBE_DISC_LIGHT", "f", LIVE, "Ship lighting", "Surface light", 0, 4, 1,
      "Scales the flare light on nearby surfaces, including the cockpit, hull and exterior canopy."),
    K("EDPROBE_DISC_LIGHT_EXTERIOR", "f", LIVE, "Ship lighting", "Exterior intensity", 0, 2, 0.5,
      "Scales the external-camera hull light and canopy reflection after the main surface light setting."),
    K("EDPROBE_DISC_LIGHT_ROUGHNESS", "f", LIVE, "Ship lighting", "Roughness", 0, 1, 0.47,
      "Lower values tighten the reflection, including on exterior glass."),
    K("EDPROBE_DISC_LIGHT_METALLIC", "f", LIVE, "Ship lighting", "Metallic highlight", 0, 1, 0.65,
      "Shifts hull lighting from diffuse paint toward a polished reflection."),
    K("EDPROBE_DISC_LIGHT_SHADOW_LENGTH", "f", LIVE, "Ship lighting", "Shadow reach (m)", 0, 10, 3,
      "Distance traced from a surface toward the flare. Zero disables contact shadows and keeps the light."),
    K("EDPROBE_DISC_LIGHT_SHADOW_SOFTNESS", "f", LIVE, "Ship lighting", "Shadow softness", 0, 1, 0.65,
      "Softens the edges of contact shadows. Zero gives the sharpest edge."),

    K("EDPROBE_DISC_VARIETY", "bool", LIVE, "System variation", "Vary appearance", 0, 1, 1,
      "Uses a stable system seed to vary tilt, cloud phase and winding direction."),
    K("EDPROBE_DISC_VAR_JIT", "f", LIVE, "System variation", "Variation amount", 0, 1, 1,
      "Scales the seeded tilt and cloud phase. At full strength the tilt can vary by up to eight degrees."),
    K("EDPROBE_DISC_MASS_SRC", "bool", LIVE, "System variation", "Generate mass", 0, 1, 1,
      "Picks an artistic mass from the system seed when Central mass on the Disc panel is zero. "
      "Turn off to use the reference mass instead."),
    K("EDPROBE_DISC_MASS_MIN", "log", LIVE, "System variation", "Minimum mass (M☉)", 0.1, 1e8, 5,
      "Lower limit in solar masses for generated masses. Keep below the maximum."),
    K("EDPROBE_DISC_MASS_MAX", "log", LIVE, "System variation", "Maximum mass (M☉)", 0.1, 1e9, 1e7,
      "Upper limit in solar masses for generated masses. Keep above the minimum."),

    K("EDPROBE_JET_ENABLED", "bool", LIVE, "Jets", "Enable jets", 0, 1, 1,
      "Draws both jet cones at the saved Jet brightness. Set a positive brightness on the Jets page to see them."),
    K("EDPROBE_JET_BRIGHT", "f", LIVE, "Jets", "Jet brightness", 0, 20, 0,
      "Emissivity of the two cones on the spin axis."),
    K("EDPROBE_JET_LEN", "log", LIVE, "Jets", "Jet length (radii)", 2, 400, 60,
      "How far the beam reaches, in disc radii."),
    K("EDPROBE_JET_OPEN", "log", LIVE, "Jets", "Opening half angle (deg)", 0.5, 20, 4,
      "Half angle of the cone."),
    K("EDPROBE_JET_SPEED", "f", LIVE, "Jets", "Speed (c)", 0, 0.995, 0.30,
      "Bulk speed as a fraction of light. This drives the Doppler asymmetry."),

    K("EDPROBE_JET_PRECESS", "f", LIVE, "Jets", "Precession cone (deg)", 0, 45, 12,
      "How far the axis swings."),
    K("EDPROBE_JET_PRECESS_RATE", "f", LIVE, "Jets", "Precession rate (rad/s)", 0, 20, 1.5,
      "How fast the axis swings. "),
    K("EDPROBE_JET_PRECESS_SPEED", "f", LIVE, "Jets", "Shell travel (radii/s)", 1, 400, 60,
      "How fast the shells leave."),
    K("EDPROBE_JET_TRAIL", "i", LIVE, "Jets", "Jet trail samples", 0, 10, 4,
      "Moments of cone motion summed into the exposure, including this one. 0 or 1 leaves the jets untrailed."),
    K("EDPROBE_JET_TRAIL_SECONDS", "f", LIVE, "Jets", "Jet trail length (seconds)", 0, 1, 0.12,
      "How far back the cone's own exposure reaches. Its own length, so it can outlast the disc's."),
    K("EDPROBE_JET_TRAIL_DECAY", "f", LIVE, "Jets", "Jet trail decay", 0, 1, 1,
      "Weight each older moment keeps: 1 is a flat average."),
    K("EDPROBE_JET_TRAIL_MIX", "f", LIVE, "Jets", "Jet trail mix", 0, 1, 1,
      "1 replaces the current cone with the exposure; 0 only adds light the cone no longer emits."),

    K("EDPROBE_DISC_DEBUG", "i", LIVE, "Diagnostics", "Debug view", 0, 15, 0,
      "Off restores the normal image.",
      choices=("Off", "Lens centre depth", "Lens centre visibility", "Lens crosshair",
               "Screen-edge fade", "Pixel depth", "Lens centre status", "Flare source coverage",
               "Flare source depth", "Flare source luminance", "Renderer path",
               "Disc/horizon coverage", "Object emission", "Trail residue", "Checker decisions",
               "Trail coverage")),
    K("EDPROBE_DISC_STEPS", "i", LIVE, "Diagnostics", "Ray steps", 8, 512, 96,
      "Maximum integration steps per ray."),
    K("EDPROBE_SHADOW_INJECT", "bool", LIVE, "Diagnostics", "Early horizon mask", 0, 1, 0,
      "Turn off to use the late horizon mask."),
    K("EDPROBE_DISC_BLACKOUT", "bool", LIVE, "Diagnostics", "Late horizon mask", 0, 1, 1,
      "Draws the dark horizon in the final composite when the early horizon mask is off."),
    K("EDPROBE_DISC_DESPRITE", "f", LIVE, "Disc", "Suppress bright sprites", 0, 1, 0,
      "Replaces an isolated bright pixel in the scene sample with a local estimate."),
    K("EDPROBE_DISC_DESPRITE_PX", "f", LIVE, "Disc", "Sprite tap radius (px)", 0.5, 8, 1.5,
      "How far out the four taps sit."),
    K("EDPROBE_DISC_OCCLUDE", "f", LIVE, "Disc", "Occlude what is behind", 0, 1, 0,
      "Makes the disc bury whatever is drawn behind it."),
    K("EDPROBE_DISC_ADD", "bool", LIVE, "Diagnostics", "Additive disc blend", 0, 1, 0,
      "Allows additive blending inside the early horizon."
      "Turn off to use opacity blending throughout."),
    K("EDPROBE_DISC_PAINT_SHADOW", "bool", LIVE, "Diagnostics", "Ignore foreground depth", 0, 1, 0,
      "Bypasses the foreground depth check in the composite. Leave off to retain normal occlusion."),
    K("EDPROBE_DISC_GHOST_PIX", "bool", LIVE, "Diagnostics", "Transpose projection", 0, 1, 0,
      "Selects the transposed camera rotation for world-to-view projection."),
    K("EDPROBE_DISC_MODE", "i", RELAUNCH, "Renderer comparison", "Renderer", 0, 2, 2,
      "Geodesic is the default renderer. Select an earlier renderer to compare its output. "
      "Restart Elite to apply.", choices=("Angular annulus", "World march", "Geodesic")),
    K("EDPROBE_DISC_IN", "f", RELAUNCH, "Renderer comparison", "Inner angle scale", 0, 1.5, 0.2,
      "Inner annulus angle as a multiple of the lens angle in the angular annulus renderer. Restart Elite to apply."),
    K("EDPROBE_DISC_OUT", "f", RELAUNCH, "Renderer comparison", "Outer angle scale", 0.05, 3, 1,
      "Outer angle in the angular annulus renderer. Keep above the inner angle scale. Restart Elite to apply."),
    K("EDPROBE_DIAGNOSTICS", "bool", RELAUNCH, "Diagnostic capture", "Capture shaders and draws", 0, 1, 0,
      "Enables shader and draw capture in the standard DLL. Capture can stall rendering. "
      "Restart Elite to apply. An enabled launch variable takes precedence over this switch."),
]

# These values describe the launch environment, not the effective INI settings.
ENV_KNOBS = [
    ("EDPROBE_DISC", "1", "Set to 0 to disable the composite. The early horizon mask has its own INI setting."),
    ("EDPROBE_JOURNAL_DIR", "", "Overrides the directory containing Elite’s Player Journal and Status.json."),
    ("EDPROBE_DISC_BODY_DIR", "", "Overrides the game’s body-profile directory. The installed tuner uses it when set in its environment."),
    ("EDPROBE_DIAGNOSTICS", "0", "Set to 1 to force shader and draw capture on. Unset or 0 lets the INI switch decide."),
    ("EDPROBE_DEPTH", "0", "Set to 1 to enable diagnostic depth capture."),
    ("EDPROBE_DISC_FOLLOW", "0", "Set to 1 to force the legacy camera-following renderer."),
    ("EDPROBE_LENS_FRAME", "", "Set to raw to bypass the lens-frame rotation."),
    ("EDPROBE_CB_ALL", "0", "Expands diagnostic constant-buffer capture to additional shaders."),
    ("EDPROBE_DEF", "0", "Enables deferred draw tracing for diagnostics."),
    ("EDPROBE_NO_CTX", "0", "Disables the D3D11 context hooks for diagnostics."),
    ("EDBF_DIAG_DIR", "", "Overrides the log folder for diagnostic telemetry builds."),
]

KNOBS_BY_KEY = {k.key: k for k in KNOBS}


# --- positioning ---

STEPS = 10000


def pos_of(knob, value):
    lo, hi = knob.lo, knob.hi
    if knob.kind == "log":
        v = min(max(value, lo), hi)
        t = (math.log(v) - math.log(lo)) / (math.log(hi) - math.log(lo))
    elif knob.kind == "log0":
        t = math.log1p(max(0, min(value, hi))) / math.log1p(hi)
    else:
        t = (value - lo) / (hi - lo) if hi != lo else 0.0
    return max(0.0, min(1.0, t)) * STEPS


def value_of(knob, pos):
    t = max(0.0, min(1.0, pos / STEPS))
    if knob.kind == "log":
        v = math.exp(math.log(knob.lo) + t * (math.log(knob.hi) - math.log(knob.lo)))
    elif knob.kind == "log0":
        return knob.hi if t == 1 else math.expm1(t * math.log1p(knob.hi))
    else:
        v = knob.lo + t * (knob.hi - knob.lo)
    if knob.kind == "i":
        return float(int(round(v)))
    if knob.kind == "bool":
        return 1.0 if t >= 0.5 else 0.0
    return v
