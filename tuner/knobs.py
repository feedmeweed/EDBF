"""Every launch-visible knob: key, kind, range, default and the words for it."""

import math

LIVE, RELAUNCH, ENVONLY = "LIVE", "RELAUNCH", "ENV ONLY"

GENERATED_VALUE = ("Generated discs supply this value. The saved value applies in manual mode "
                   "and can be inherited by a body preset.")
GENERATED_POSE = ("Generated discs choose this setting with Vary appearance on. "
                  "Turn it off to use the saved value.")
SCANNED_MASS = ("Generated discs use the mass measured in the journal. Generate mass and its limits "
                "apply to manual presets with Central mass set to zero.")
JET_PRECESSION = "Generated jets have zero precession. This setting takes effect when a preset gives the jet a precession cone."
STELLAR_SURFACE = "This setting applies with Star on. Companion properties for a generated black hole come from journal scans."

class Knob:
    __slots__ = ("key", "kind", "section", "group", "label", "lo", "hi",
                 "default", "hint", "choices", "condition_hint")

    def __init__(self, key, kind, section, group, label, lo, hi, default, hint, choices=(), *, condition_hint=""):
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
        self.condition_hint = condition_hint

K = Knob

# Defaults here match the DLL when an INI key is missing. The distributed
# preset has its own artistic values, which are loaded directly from the INI.
KNOBS = [
    # Body comes first so the tuner opens on it. The three stellar controls only
    # do anything while the Star switch (EDPROBE_DISC_PHOTOSPHERE) is on.
    K("EDPROBE_DISC_CONDITION_MODEL", "bool", LIVE, "Body", "Use system conditions", 0, 1, 1,
      "Use journal scans to choose the disc and jets. Incomplete surveys and isolated holes show only the horizon. "
      "Turn off for manual shared material. A matching body file or the Star switch uses preset material."),
    K("EDPROBE_DISC_MASS_MSUN", "log0", LIVE, "Body", "Central mass (M☉)", 0, 1e7, 0,
      "Solar masses. Zero uses automatic mass selection.",
      condition_hint=SCANNED_MASS),
    K("EDPROBE_DISC_MASS_T", "bool", LIVE, "Body", "Mass-based temperature", 0, 1, 1,
      "Peak temperature using the central mass. A larger mass gives a cooler disc.",
      condition_hint="Also applies to generated discs. Turn off to skip temperature scaling. The survey still "
                     "supplies the mass used to determine the accretion state."),
    K("EDPROBE_DISC_SCALE", "f", LIVE, "Body", "Distance scale", 0.25, 6, 2,
      "Apparent distance. Bigger number = smaller object.",
      condition_hint="The preset also sets the apparent size of generated bodies. The scan still determines their "
                     "material."),
    K("EDPROBE_DISC_STAR_TEMP", "log0", LIVE, "Body", "Stellar temperature (K)", 0, 60000, 0,
      "Blackbody colour of the star's surface and its halo. Zero keeps the white surface.",
      condition_hint=STELLAR_SURFACE),
    K("EDPROBE_DISC_STAR_GLOW", "f", LIVE, "Body", "Stellar glow", 0, 8, 1,
      "Brightness of the camera flare around the star, and of the star's own corona. It scales "
      "the glow, the streak and the ghost, and the bloom they feed; the corona's width is a "
      "fraction of the star's radius, so it grows with the disc. The stellar surface and the "
      "light cast on the ship stay as they are.",
      condition_hint=STELLAR_SURFACE),
    K("EDPROBE_DISC_STAR_CORONA_W", "f", LIVE, "Body", "Corona width (radii)", 0, 1.5, 0.12,
      "Width of the star's own glow as a fraction of its radius, so it keeps its shape as you "
      "approach. Zero removes the corona. The camera flare is a separate, screen-space effect.",
      condition_hint=STELLAR_SURFACE),
    K("EDPROBE_DISC_STAR_SAT", "f", LIVE, "Body", "Stellar saturation", 0, 2, 1,
      "Pushes or removes the stellar hue. One is the blackbody colour; it needs a stellar temperature.",
      condition_hint=STELLAR_SURFACE),

    K("EDPROBE_DISC_ENABLED", "bool", LIVE, "Disc", "Enable accretion disc", 0, 1, 1,
      "Shows the accretion disc and its opacity. Off hides both.",
      condition_hint="On allows a disc when the system has enough gas. With Scale with disc on, hiding the disc "
                     "also cuts its flare and the light it casts."),
    K("EDPROBE_DISC_TILT", "f", LIVE, "Disc", "Axis tilt (°)", 0, 180, 75,
      "Tilts the base disc axis. Face camera points that axis along the sightline.",
      condition_hint=GENERATED_POSE),
    K("EDPROBE_DISC_AXIS_AZ", "f", LIVE, "Disc", "Axis azimuth (°)", 0, 360, 0,
      "Rotates the tilted axis around the vertical axis.",
      condition_hint=GENERATED_POSE),
    K("EDPROBE_DISC_FACE_CAMERA", "bool", LIVE, "Disc", "Face camera", 0, 1, 0,
      "Points the disc axis at the camera, so the disc stays a full circle at any angle "
      "instead of foreshortening as you near its plane. The wobble still sweeps it, and the "
      "jets and the flare follow the axis: a faced jet points at you, and a faced disc has "
      "no edge-on flare.",
      condition_hint="This also points the base axis of a generated disc. Wobble and enabled shader variation can "
                     "still move it."),
    K("EDPROBE_DISC_WOBBLE", "f", LIVE, "Disc", "Axis wobble (°)", 0, 45, 0,
      "Sweeps the axis around an ellipse. Zero holds the axis still.",
      condition_hint=GENERATED_VALUE),
    K("EDPROBE_DISC_WOBBLE_RATE", "f", LIVE, "Disc", "Wobble rate (rad/s)", -4, 4, 0.15,
      "Speed of the axis sweep.",
      condition_hint=GENERATED_VALUE),
    K("EDPROBE_DISC_WOBBLE_PHASE", "f", LIVE, "Disc", "Wobble phase (rad)", -7, 7, 0,
      "Where the sweep starts, in radians.",
      condition_hint=GENERATED_POSE),
    K("EDPROBE_DISC_CORE", "f", LIVE, "Disc", "Inner radius scale", 0.05, 3, 1.25,
      "Multiplies Inner radius to set the effective inner edge.",
      condition_hint=GENERATED_VALUE),
    K("EDPROBE_DISC_RIN", "f", LIVE, "Disc", "Inner radius (Rs)", 0.05, 8, 3,
      "Inner edge in Schwarzschild radii.",
      condition_hint="Strong flows reach 3 Rs. Weaker flows recede towards 5.8 Rs, leaving at least 40% of the outer radius for gas."),
    K("EDPROBE_DISC_ROUT", "log", LIVE, "Disc", "Outer radius (Rs)", 1, 512, 6,
      "Outer edge in Schwarzschild radii. For large discs, enable Automatic LOD switch and Giant disc cloud LOD.",
      condition_hint="Generated discs span 6–24 Rs at the outer edge. Donors within 0.02 AU give the full 24 Rs."),
    K("EDPROBE_DISC_PHOTOSPHERE", "bool", LIVE, "Disc", "White stellar surface", 0, 1, 0,
      "Draws a white stellar surface and a disc with straight light paths."),
    K("EDPROBE_DISC_TPEAK", "log", LIVE, "Disc", "Peak temperature (K)", 1000, 60000, 12000,
      "Base peak temperature for disc emission, before any mass-based scaling.",
      condition_hint="Tenuous discs peak at 2,000–4,400 K after mass scaling. At comparable gas supply, "
                     "the closer donor gives a hotter disc. This input accounts for the surveyed black-hole mass."),
    K("EDPROBE_DISC_BRIGHT", "f", LIVE, "Disc", "Brightness", 0, 60, 10,
      "Disc emission before display mapping.",
      condition_hint="Generated brightness falls with the square of the inner radius. For shared and body presets, "
                     "canopy exposure lifts faint visible gas. Zero brightness stays dark."),
    K("EDPROBE_DISC_EMISSION_GAIN", "log0", LIVE, "Disc", "Disc light gain (×)", 0, 32, 1,
      "Multiplies the visible disc light and its bloom. Zero leaves only the gas opacity. "
      "A value saved on a body sets its final gain and turns off automatic canopy exposure for that body.",
      condition_hint="The shared value sets the gain in weak starlight (32× by default). "
                     "A close companion like HIP 63835 A halves it. Maia B retains the full gain."),
    K("EDPROBE_DISC_VOLUME_STAR_LIGHT", "log0", LIVE, "Disc", "Starlight on disc (×)", 0, 32, 1,
      "Sets how strongly a star lights the gas and its rim. Zero turns off starlight. "
      "A value saved on a body sets its final gain.",
      condition_hint="The shared value sets the distant-star gain (1× by default). Surveyed stellar radii and "
                     "distances from this hole increase the gain up to 32×. Moving the ship leaves the gain steady."),
    K("EDPROBE_DISC_HORIZON_SHADOW_SOFTNESS", "f", LIVE, "Disc", "Horizon shadow softness", 0, 1, .25,
      "Zero gives the cast shadow a defined round core. Higher values spread more light across its edge. "
      "At one the shadow uses the star’s full apparent size."),
    K("EDPROBE_DISC_EXPOSURE", "f", LIVE, "Disc", "Exposure", 0.05, 12, 2.5,
      "Raise it to bring out dim regions.",
      condition_hint="Exposure falls gently as generated discs get hotter. "
                     "Manual and custom body presets can set exposure directly."),
    K("EDPROBE_DISC_TAU", "log", LIVE, "Disc", "Optical depth", 0.1, 500, 100,
      "Disc density",
      condition_hint=GENERATED_VALUE),
    K("EDPROBE_DISC_BEAMING", "f", LIVE, "Disc", "Doppler beaming", 0, 1, 1,
      "Controls the frequency shift that brightens the approaching side of the disc.",
      condition_hint=GENERATED_VALUE),

    K("EDPROBE_DISC_SHELL", "bool", LIVE, "Performance", "Analytic shell", 0, 1, 1,
      "Renders the disc with finite thickness. Turn off Analytic shell and Volumetric clouds to use layer planes."),
    K("EDPROBE_DISC_LAYERS", "i", LIVE, "Performance", "Disc layers", 1, 2, 1,
      "Number of parallel planes when the disc uses layers."),
    K("EDPROBE_DISC_LAYER_OFFSET", "f", LIVE, "Performance", "Layer offset (Rs)", 0, 1, 0.08,
      "Distance between the two planes in a two-layer disc."),
    K("EDPROBE_DISC_LAYER_OPACITY", "f", LIVE, "Performance", "Layer opacity", 0, 1, 1,
      "Weights the two-layer stack and multiplies the density gain of an analytic shell."),
    K("EDPROBE_LAYER_BRIGHT_1", "f", LIVE, "Performance", "Layer 1 brightness", 0, 4, 1,
      "Brightness of plane 1 of the stack."),
    K("EDPROBE_LAYER_BRIGHT_2", "f", LIVE, "Performance", "Layer 2 brightness", 0, 4, 1,
      "Brightness of plane 2 in a two-layer disc."),
    K("EDPROBE_DISC_SHELL_HZ", "f", LIVE, "Thickness", "Shell half-thickness (Rs)", 0.005, 2, 0.04,
      "Thickness of the shell, in disc radii.",
      condition_hint=GENERATED_VALUE),
    K("EDPROBE_DISC_SHELL_GAIN", "f", LIVE, "Thickness", "Shell density gain", 0, 4, 1,
      "Multiplies layer opacity to set the shell density.",
      condition_hint=GENERATED_VALUE),
    K("EDPROBE_DISC_TRAIL", "i", LIVE, "Thickness", "Trail samples", 0, 10, 10,
      "Number of disc poses across the exposure, including the current pose."),
    K("EDPROBE_DISC_TRAIL_SCALE", "f", LIVE, "Thickness", "Trail render scale", 0.25, 4, 1,
      "With Bake trail on, scale each side of the baked map from 0.25× to 4×. At 4× each pose uses 16× the texels. "
      "With baking off, earlier poses reach full resolution at 1×."),
    K("EDPROBE_DISC_TRAIL_BAKED", "bool", LIVE, "Thickness", "Bake trail", 0, 1, 0,
      "Store all viewing directions in body space. The exposure follows the current phase and shutter. "
      "Moving the observer rebuilds the textures."),
    K("EDPROBE_DISC_TRAIL_SECONDS", "f", LIVE, "Thickness", "Trail length (seconds)", 0, 1, 0.15,
      "Time in s covered by the disc exposure. The jets have their own length under Jets."),
    K("EDPROBE_DISC_TRAIL_MIX", "f", LIVE, "Thickness", "Trail mix", 0, 1, 1,
      "Blend the current disc toward its exposure. Zero adds only lingering emission."),
    K("EDPROBE_DISC_TRAIL_DECAY", "f", LIVE, "Thickness", "Trail decay", 0, 1, 1,
      "Weight of each older pose relative to the next. Zero and one both give equal weights."),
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

    K("EDPROBE_DISC_VOLUME", "bool", LIVE, "Clouds", "Volumetric clouds", 0, 1, 0,
      "Draws gas with internal density and depth. Move through the disc to see nearby wisps pass in front of distant ones."),
    K("EDPROBE_DISC_VOLUME_MIX", "f", LIVE, "Clouds", "Volume blend", 0, 1, 1,
      "0 shows the existing disc and trail, 1 shows the volume. Intermediate values mix both materials."),
    K("EDPROBE_DISC_VOLUME_COVERAGE", "f", LIVE, "Clouds", "Cloud coverage", 0, 1, 0.5,
      "Opens gaps in the gas at low values and fills them at high values. 0 clears the volume, 0.5 is the original pattern."),
    K("EDPROBE_DISC_VOLUME_STRETCH", "f", LIVE, "Clouds", "Filament stretch", 0, 6, 0,
      "Winds clumps into longer spiral filaments. 0 uses their original shape. Frequency controls their size."),
    K("EDPROBE_DISC_VOLUME_TURBULENCE", "f", LIVE, "Clouds", "Baked wisp turbulence", 0, 1, 0,
      "Folds fine sheets through the clumps. The same baked fBm shapes density, self-shadows and the noise-driven height. "
      "At 0 the gas has its original texture."),
    K("EDPROBE_DISC_VOLUME_NOISE_U", "log", LIVE, "Clouds", "Orbital noise frequency (U)", 0.25, 4, 1,
      "Multiplies noise frequency around each orbit. Higher values fit more wisps around the disc.",
      condition_hint="Follows emitting width up to 1×. Tenuous flows use 70% of that value. A body preset can pin this axis."),
    K("EDPROBE_DISC_VOLUME_NOISE_V", "log", LIVE, "Clouds", "Radial noise frequency (V)", 0.25, 4, 1,
      "Multiplies the rate of change between noise slices from the core to the rim. Higher values give finer radial detail.",
      condition_hint="Follows emitting width up to 1.2×. Tenuous flows use 70% of that value. A body preset can pin this axis."),
    K("EDPROBE_DISC_VOLUME_SHADOW", "f", LIVE, "Clouds", "Cloud self-shadowing", 0, 3, 1,
      "Sets how strongly nearby clumps shade each wisp. The shadows are soft and follow the local light. "
      "Zero removes them and 3 gives the deepest shadows."),
    K("EDPROBE_DISC_VOLUME_FLARE_OCCLUSION", "f", LIVE, "Clouds", "Cloud flare occlusion", 0, 1, 1,
      "Sets how much gas in front of the flare source dims its glow and ghosts. Zero lets the flare shine through."),
    K("EDPROBE_DISC_VOLUME_HEIGHT", "f", LIVE, "Clouds", "Volume height", 0.25, 4, 2,
      "Multiplies the shell half-thickness to set the vertical reach of the clouds."),
    K("EDPROBE_DISC_VOLUME_HEIGHT_NOISE", "f", LIVE, "Clouds", "Height from cloud noise", 0, 1, 0,
      "At 0 noise leaves the height unchanged. At 1 the local noise multiplies Volume height. "
      "Dense clumps reach full height and gaps taper toward the middle of the gas layer."),
    K("EDPROBE_DISC_VOLUME_FAR_TAPER", "f", LIVE, "Clouds", "Far-side height taper", 0, 1, 0,
      "Shortens clouds beyond the disc centre to soften distant ridges. At 0.5 the far rim is half as tall "
      "when seen edge-on. The effect fades out face-on. 0 keeps the original height."),
    K("EDPROBE_DISC_VOLUME_RADIAL_BIAS", "f", LIVE, "Clouds", "Radial bias", -1, 1, 0,
      "Concentrates gas toward the core at negative values or toward the rim at positive values. 0 keeps the original distribution."),
    K("EDPROBE_DISC_VOLUME_OFFSET", "f", LIVE, "Clouds", "Cloud height offset", -2, 2, 0,
      "Moves the gas layer above (+) or below (−) the disc plane, in cloud half-heights. 0 centres it on the disc."),
    K("EDPROBE_DISC_VOLUME_DEPTH", "log", LIVE, "Clouds", "Cloud optical depth", 0.05, 12, 2,
      "Controls how much gas in front obscures gas and sky behind it. Lower values reveal deeper layers."),
    K("EDPROBE_DISC_VOLUME_MEMORY", "f", LIVE, "Clouds", "Cloud persistence", 0, 1, 1,
      "Fraction of the trail shutter used for gas density. Zero uses the current pose. Works with trail samples set to zero."),
    K("EDPROBE_DISC_VOLUME_SAMPLES", "i", LIVE, "Clouds", "Cloud shutter samples", 2, 6, 6,
      "Samples across the cloud persistence interval, including both ends. Two costs less for short shutters. "
      "Six retains finer structure through fast wobble or rotation. A stationary cloud uses one pose."),
    K("EDPROBE_DISC_VOLUME_SHEAR", "f", LIVE, "Clouds", "Orbital shear (rad/s)", -2, 2, 0,
      "Extra angular speed at the inner edge, tapering to zero at the rim. Negative values reverse the shear.",
      condition_hint="With Vary appearance on, generated tenuous discs use a quarter of this speed. Other flows use the full setting."),
    K("EDPROBE_DISC_VOLUME_DRIFT", "f", LIVE, "Clouds", "Radial drift (Rs/s)", -2, 2, 0,
      "Moves clumps outward (+) or inward (−), in Schwarzschild radii per second."),
    K("EDPROBE_DISC_VOLUME_EVOLUTION", "f", LIVE, "Clouds", "Shape evolution (cycles/s)", 0, 1, 0,
      "Changes the shape of individual wisps over time. 0 holds their shape, 0.25 completes a cycle in four seconds."),
    K("EDPROBE_DISC_NEBULA_GAIN", "f", LIVE, "Clouds", "Cloud strength", 0, 1, 0.65,
      "Controls contrast between clumps and gaps. Height from cloud noise can still shape the volume at zero strength.",
      condition_hint=GENERATED_VALUE),
    K("EDPROBE_DISC_NOISE_AUTO", "bool", LIVE, "Clouds", "Scale frequency with disc width", 0, 1, 0,
      "Fits the cloud pattern between the inner and outer rims. Wider discs have broader clouds. "
      "Links the base, orbital and radial frequencies.",
      condition_hint="Surveyed discs follow their emitting width. Save Off on a body for fully manual noise."),
    K("EDPROBE_DISC_NOISE", "f", LIVE, "Clouds", "Frequency (cycles/Rs)", 0.05, 12, 2.2,
      "Higher frequencies produce finer filaments. Applies when Scale frequency with disc width is off.",
      condition_hint="Emitting width sets a base of 0.05–1 cycles/Rs. Tenuous flows use 60% of that frequency for broader clouds."),
    K("EDPROBE_DISC_NEBULA_ALPHA", "f", LIVE, "Clouds", "Opacity modulation", 0, 1, 1,
      "Scales how much cloud structure shows through in disc opacity.",
      condition_hint=GENERATED_VALUE),
    K("EDPROBE_DISC_SPIN_RATE", "f", LIVE, "Clouds", "Rotation (rad/s)", -8, 8, 0.35,
      "Rotates the cloud pattern. Negative values reverse its direction.",
      condition_hint="With Vary appearance on, tenuous clouds rotate at 0.03–0.065 rad/s and denser flows at "
                     "0.13–0.41 rad/s. Turn it off to use your own speed and direction."),
    K("EDPROBE_DISC_VOLUME_RAY_MP", "log0", LIVE, "Performance", "Cloud ray budget (MP)", 0, 8, 1,
      "Millions of cloud rays per view for large projected discs. Bloom shares the results. "
      "Try 0.5 for speed or 2 for finer wisps. Zero traces every pixel at native resolution."),
    K("EDPROBE_DISC_VOLUME_LOD", "bool", LIVE, "Performance", "Giant disc cloud LOD", 0, 1, 1,
      "For discs of 32 Rs and up, share cloud samples along long rays through the gas. "
      "Keeps the foreground and horizon detailed. Off evaluates every cloud directly."),
    K("EDPROBE_DISC_VOLUME_DETAIL_RS", "log", LIVE, "Performance", "Full cloud detail (Rs)", 0.25, 32, 1,
      "With Giant disc cloud LOD on, sets the distance along each ray before it blends into cached gas. "
      "Raise it to retain more nearby detail. Lower it for faster grazing views."),
    K("EDPROBE_DISC_SHELL_THICK_CLOUD", "f", LIVE, "Performance", "Shell depth from clouds", 0, 1, 0.5,
      "Multiplies the shell's half-thickness by the cloud field, so the gas slab runs deep "
      "where the clouds are dense and is pinched in their gaps instead of cutting one flat "
      "slab. 0 restores the analytic thickness and skips the noise."),
    K("EDPROBE_DISC_BUMP", "f", LIVE, "Performance", "Bump strength", 0, 4, 0.8,
      "Adds relief to the shell surface using cloud height and light from the disc’s centre. Zero skips the relief shading."),
    K("EDPROBE_DISC_BUMP_LIGHT", "f", LIVE, "Performance", "Bump light falloff", -4, 4, 1,
      "Positive values concentrate relief lighting near the inner rim. Zero lights the disc evenly. Negative values favour the outer rim."),

    K("EDPROBE_DISC_MAXDIST", "log", LIVE, "Distance", "Visibility range (m)", 1e4, 1e20, 1e7,
      "The disc fades from 35% of this calibrated distance to zero at the limit. "
      "1e14 m is about 333,000 ls, 1e20 m is about 10,500 ly "
      "drawn from anywhere the game still reports the lens."),
    K("EDPROBE_DISC_RS_M", "log", LIVE, "Distance", "Metres per radius", 100, 1e5, 3849,
      "Converts the angular radius estimate into metres for the distance cutoff. This is a calibration value."),

    K("EDPROBE_DISC_LOD", "bool", LIVE, "Distance", "Far LOD tier", 0, 1, 0,
      "Draws distant discs with a cheaper lens model. Clouds follow the disc’s spin, tilt and wobble."),
    K("EDPROBE_DISC_LOD_AUTO", "bool", LIVE, "Distance", "Automatic LOD switch", 0, 1, 1,
      "With Far LOD tier enabled, blend before the rays run out of steps on the far side of this disc. "
      "Uses the current body dimensions, distance scale and ray steps. Turn off to set the switch and band in pixels."),
    K("EDPROBE_DISC_LOD_PX", "log", LIVE, "Distance", "LOD switch size (pixels)", 0.25, 2048, 8,
      "Manual mode only. On-screen radius of the disc where the far tier takes over."),
    K("EDPROBE_DISC_LOD_BAND_PX", "f", LIVE, "Distance", "LOD band (pixels)", 0, 512, 3,
      "Manual mode only. Half-width of the crossfade in pixels of disc radius. A positive band lets clouds switch "
      "earlier if the full renderer would run out of ray steps."),
    K("EDPROBE_DISC_LOD_MINPX", "f", LIVE, "Distance", "LOD floor (pixels)", 0, 64, 1.5,
      "Smallest on-screen px radius the far tier will draw."),
    K("EDPROBE_DISC_LOD_OPACITY", "f", LIVE, "Distance", "LOD sprite opacity", 0, 1, 1,
      "Fades the far disc, photon ring and arc together."),
    K("EDPROBE_DISC_LOD_ALPHA_GAIN", "log", LIVE, "Distance", "LOD alpha gain", 0.125, 8, 1,
      "Raise it to hide more sky behind the distant disc. Volumetric clouds use the gas density for opacity."),

    K("EDPROBE_DISC_FLARE_ENABLED", "bool", LIVE, "Flare", "Enable camera flare", 0, 1, 1,
      "Shows the optical glow, streak and ghosts in the camera.",
      condition_hint="On permits a camera flare from a luminous source. Ship lighting has its own switch."),
    K("EDPROBE_DISC_FLARE", "f", LIVE, "Flare", "Flare intensity", 0, 4, 1,
      "Scales the flare and the light it casts. Their colour follows the hottest visible disc gas.",
      condition_hint="Generated discs supply the flare intensity. Enable camera flare controls its optical effects. "
                     "Enable ship lighting controls the light on the ship."),
    K("EDPROBE_DISC_FLARE_DISC_SCALE", "bool", LIVE, "Flare", "Scale with disc", 0, 1, 0,
      "Matches the halo to the apparent disc size. Disc brightness, emitting area and rotation speed scale the flare and ship light.",
      condition_hint="Generated discs enable scaling when this setting is absent. Saving an explicit on or off "
                     "overrides that default."),
    K("EDPROBE_DISC_FLARE_DREF", "log", LIVE, "Flare", "Reference distance (Rs)", 1, 200, 12,
      "Distance in Schwarzschild radii where the flare reaches full range strength. Beyond it the flare fades."),
    K("EDPROBE_DISC_FLARE_R", "f", LIVE, "Flare", "Anchor radius", 0.05, 3, 0.8,
      "Scales the offset of the streak and ghost anchor. It also moves the glow when the bright arc source is off.",
      condition_hint=GENERATED_VALUE),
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
      "Scales the flare light on the cockpit, hull and exterior canopy. A black hole casts the colour of its visible gas."),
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
      "Uses a stable system seed to vary tilt, cloud phase and winding direction.",
      condition_hint="Off uses the preset’s tilt, azimuth, cloud rotation and wobble phase. The survey and body "
                     "seed still choose the material and whether a jet forms."),
    K("EDPROBE_DISC_VAR_JIT", "f", LIVE, "System variation", "Variation amount", 0, 1, 1,
      "Scales the seeded tilt and cloud phase. At full strength the tilt can vary by up to eight degrees.",
      condition_hint="Generated discs use 0.25 while Vary appearance is on. Turning Vary appearance off disables "
                     "this extra shader variation."),
    K("EDPROBE_DISC_MASS_SRC", "bool", LIVE, "System variation", "Generate mass", 0, 1, 1,
      "Picks an artistic mass from the system seed when Central mass on the Body page is zero. "
      "Turn off to use the reference mass instead.",
      condition_hint=SCANNED_MASS),
    K("EDPROBE_DISC_MASS_MIN", "log", LIVE, "System variation", "Minimum mass (M☉)", 0.1, 1e8, 5,
      "Lower limit in solar masses for generated masses. Keep below the maximum.",
      condition_hint=SCANNED_MASS),
    K("EDPROBE_DISC_MASS_MAX", "log", LIVE, "System variation", "Maximum mass (M☉)", 0.1, 1e9, 1e7,
      "Upper limit in solar masses for generated masses. Keep above the minimum.",
      condition_hint=SCANNED_MASS),

    K("EDPROBE_JET_ENABLED", "bool", LIVE, "Jets", "Enable jets", 0, 1, 1,
      "Allows both jet cones to draw. Off hides them. Manual presets also need a positive Jet brightness.",
      condition_hint="On permits a jet on eligible hard-state bodies. Quiet, tenuous and thermal bodies have no "
                     "generated jet."),
    K("EDPROBE_JET_BRIGHT", "f", LIVE, "Jets", "Jet brightness", 0, 20, 0,
      "Emissivity of the two cones on the spin axis.",
      condition_hint="A generated jet supplies its own brightness, including when the preset value is zero. Turn "
                     "off Enable jets to hide it."),
    K("EDPROBE_JET_LEN", "log", LIVE, "Jets", "Jet length (radii)", 2, 400, 60,
      "How far the beam reaches, in disc radii.",
      condition_hint=GENERATED_VALUE),
    K("EDPROBE_JET_OPEN", "log", LIVE, "Jets", "Opening half angle (deg)", 0.5, 20, 4,
      "Half angle of the cone.",
      condition_hint=GENERATED_VALUE),
    K("EDPROBE_JET_SPEED", "f", LIVE, "Jets", "Speed (c)", 0, 0.995, 0.30,
      "Bulk speed as a fraction of light. This drives the Doppler asymmetry.",
      condition_hint=GENERATED_VALUE),

    K("EDPROBE_JET_PRECESS", "f", LIVE, "Jets", "Precession cone (deg)", 0, 45, 12,
      "How far the axis swings.",
      condition_hint="Generated jets use a precession cone of zero. A manual preset can give the cone an angle."),
    K("EDPROBE_JET_PRECESS_RATE", "f", LIVE, "Jets", "Precession rate (rad/s)", 0, 20, 1.5,
      "How fast the axis swings. ",
      condition_hint=JET_PRECESSION),
    K("EDPROBE_JET_PRECESS_SPEED", "f", LIVE, "Jets", "Shell travel (radii/s)", 1, 400, 60,
      "How fast the shells leave.",
      condition_hint=JET_PRECESSION),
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
