from .nodes.prores_4444 import ProRes4444VideoFromImages
from .nodes.prores_to_hevc_alpha import ProRes4444ToHEVCAlpha
from .nodes.hevc_alpha_video import HEVCAlphaVideo

NODE_CLASS_MAPPINGS = {
    "ProRes4444VideoFromImages": ProRes4444VideoFromImages,
    "ProRes4444ToHEVCAlpha": ProRes4444ToHEVCAlpha,
    "HEVCAlphaVideo": HEVCAlphaVideo,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "ProRes4444VideoFromImages": "🎥ProRes 4444 Video (Images)",
    "ProRes4444ToHEVCAlpha": "🎥ProRes 4444 to HEVC Alpha",
    "HEVCAlphaVideo": "🎥HEVC Alpha Video (Images)",
}
