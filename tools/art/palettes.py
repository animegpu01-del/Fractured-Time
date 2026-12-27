"""Master colour palettes for FRACTURED TIME (original palette design)."""
from .pixelkit import hexc

def P(**kw):
    return {k: hexc(v) for k, v in kw.items()}

# ---------------------------------------------------------------------------
# Core cast
# ---------------------------------------------------------------------------
NOX = P(
    OUT="#060711",
    CLOAK0="#0a0d1b", CLOAK1="#111729", CLOAK2="#1a2340", CLOAK3="#28365b", CLOAK_EDGE="#3d4f7d",
    ARMOR0="#1a2038", ARMOR1="#2a3455", ARMOR2="#435482", ARMOR3="#7689b8", ARMOR4="#b4c4e4",
    HAIR0="#7384a8", HAIR1="#a9b9d8", HAIR2="#dbe7fb", HAIR3="#ffffff",
    SKIN0="#9d6e67", SKIN1="#d9aa8d", SKIN2="#f3cfb4",
    EYE="#39b5ff", EYE2="#8beeff", EYE3="#e9fdff",
    GOLD0="#7a5629", GOLD1="#c19343", GOLD2="#f1d384",
    STEEL0="#56688d", STEEL1="#9db3d6", STEEL2="#e7f1ff",
    CYAN0="#124c86", CYAN1="#258bd2", CYAN2="#55d4ff", CYAN3="#b1f3ff",
    VIOLET0="#3f2470", VIOLET1="#7343bd", VIOLET2="#b784f2", VIOLET3="#e8d4ff",
    MAGENTA0="#5c195e", MAGENTA1="#9a2f97", MAGENTA2="#e45fd4", MAGENTA3="#ffc2f2",
    RED0="#622032", RED1="#a63349", RED2="#df5c6a",
    SHADOW="#04050c",
)

LYRA = P(
    OUT="#080713",
    HAIR0="#6a5b93", HAIR1="#9b87c4", HAIR2="#cdbcec", HAIR3="#f4ecff",
    SKIN0="#9e6f70", SKIN1="#e3b39e", SKIN2="#f7d6c2",
    HOOD0="#101a2e", HOOD1="#172846", HOOD2="#223a63", HOOD3="#355686",
    DRESS0="#b7b2cc", DRESS1="#e6e1f2", DRESS2="#ffffff",
    GOLD0="#805a2a", GOLD1="#cf9d43", GOLD2="#f5da86",
    EYE0="#ffcf5a", EYE1="#fff0a8",
    TEAL0="#135c68", TEAL1="#25a6a6", TEAL2="#66e3d4",
    VIOLET0="#43236b", VIOLET1="#7b43b8", VIOLET2="#b77cf0",
    SHADOW="#060611",
)

# ---------------------------------------------------------------------------
# Regions
# ---------------------------------------------------------------------------
FORGOTTEN = P(
    NIGHT0="#090a17", NIGHT1="#10132a", NIGHT2="#191e3d", NIGHT3="#252c55",
    DUSK0="#3a3764", DUSK1="#5a4d82", DUSK2="#8a6fa6", DUSK3="#c59cc6",
    MOON="#d9e8ff", MOON2="#93b8de",
    STONE0="#1b1c2e", STONE1="#2b2d46", STONE2="#404463", STONE3="#5c6184", STONE4="#7f86a6", STONE5="#a9b0c9",
    MOSS0="#1d3630", MOSS1="#2c5748", MOSS2="#4a8060", MOSS3="#7faf72",
    BANNER0="#2a1838", BANNER1="#4a275d", BANNER2="#713c86", BANNER3="#9f62ad",
    GOLD0="#6f4e26", GOLD1="#b58a3e", GOLD2="#e6c56f",
    CYAN0="#164a78", CYAN1="#2f8fbf", CYAN2="#68d3ec", CYAN3="#c6f5ff",
    EMBER0="#8a3c26", EMBER1="#df7a32", EMBER2="#ffd27a",
    SKIN0="#7d5548", SKIN1="#b9896d", SKIN2="#e0b091",
    WOOD0="#2b1c18", WOOD1="#4a2f24", WOOD2="#6f4a35",
    OUT="#070811",
)

FOREST = P(
    NIGHT0="#050d12", NIGHT1="#0a1a1d", NIGHT2="#112a28", NIGHT3="#1a3c34",
    LEAF0="#0f2b24", LEAF1="#1b4634", LEAF2="#2c6846", LEAF3="#4a8d58", LEAF4="#7fb86b", LEAF5="#bfe08a",
    BARK0="#1a1512", BARK1="#2d2119", BARK2="#463224", BARK3="#654a33", BARK4="#8c6b49", BARK5="#b59469",
    MOSS0="#223c25", MOSS1="#3d6134", MOSS2="#668f4a", MOSS3="#99bd6d",
    GLOW0="#1b5a55", GLOW1="#2ca59a", GLOW2="#73e6cd", GLOW3="#d2fff2",
    SPORE0="#6a4a16", SPORE1="#c58e2e", SPORE2="#ffd76a", SPORE3="#fff3b8",
    WATER0="#123844", WATER1="#1e6272", WATER2="#45a3b0", WATER3="#9de3e6",
    DUSK="#2a3650",
    OUT="#050b10",
)

DEPTHS = P(
    NIGHT0="#0a0608", NIGHT1="#160a0c", NIGHT2="#251014", NIGHT3="#39181b",
    ROCK0="#160f13", ROCK1="#25171d", ROCK2="#3c2229", ROCK3="#562f35", ROCK4="#754141", ROCK5="#9a5c51",
    IRON0="#131418", IRON1="#22232b", IRON2="#363844", IRON3="#565965", IRON4="#8a8b94", IRON5="#c5c0bc",
    LAVA0="#6e1a12", LAVA1="#b33012", LAVA2="#e85c16", LAVA3="#ff9924", LAVA4="#ffd25c", LAVA5="#fff3b0",
    GOLD0="#6e4516", GOLD1="#b87a26", GOLD2="#f0bb4c",
    ASH0="#2b2327", ASH1="#4d3d40", ASH2="#7f6964",
    STEAM0="#6e3a3a", STEAM1="#a56a5e",
    OUT="#0a0407",
)

FROZEN = P(
    NIGHT0="#070c1a", NIGHT1="#0c1730", NIGHT2="#13254a", NIGHT3="#1e3c6c",
    AURORA0="#164c56", AURORA1="#2b9a8f", AURORA2="#7ce6c0", AURORA3="#d3fff0",
    SKY0="#193467", SKY1="#31579a", SKY2="#6a94d0", SKY3="#b8d6f3",
    ICE0="#1a3559", ICE1="#2e5d8c", ICE2="#5595bd", ICE3="#8fd0e2", ICE4="#c8eef5", ICE5="#ffffff",
    STONE0="#151d33", STONE1="#252f4d", STONE2="#3b496b", STONE3="#5a6d90", STONE4="#8a9eb8",
    SILVER0="#5b6f93", SILVER1="#9db5cf", SILVER2="#dcecf7",
    CRYSTAL0="#24316f", CRYSTAL1="#4a66c2", CRYSTAL2="#8aa4f2", CRYSTAL3="#e0e7ff",
    VIOLET0="#28244f", VIOLET1="#514491", VIOLET2="#8a79d4",
    GOLD0="#6f562a", GOLD1="#bfa052", GOLD2="#f0df9a",
    OUT="#050a16",
)

DROWNED = P(
    DEEP0="#03121b", DEEP1="#062230", DEEP2="#0b3847", DEEP3="#125463", DEEP4="#1f7b83",
    TEAL0="#0e3038", TEAL1="#174e56", TEAL2="#267a7c", TEAL3="#46ada6", TEAL4="#86d9c9",
    CORAL0="#3c1b3e", CORAL1="#702c58", CORAL2="#b45077", CORAL3="#ed8c9c",
    GOLD0="#6a4a21", GOLD1="#bd8d3b", GOLD2="#f2cb72",
    STONE0="#0f2933", STONE1="#1a3f49", STONE2="#2a5a63", STONE3="#438082", STONE4="#74aaa3", STONE5="#b3d6c6",
    GLOW0="#16536e", GLOW1="#2a9cbc", GLOW2="#71e3f0", GLOW3="#d4fbff",
    PEARL0="#9aa8b8", PEARL1="#e3edf2",
    SAND0="#4a4436", SAND1="#7f7658",
    VIOLET0="#261b48", VIOLET1="#4d3784", VIOLET2="#8e6fc9",
    OUT="#031019",
)

FRACTURED = P(
    VOID0="#07041a", VOID1="#100a2e", VOID2="#1d1447", VOID3="#2f2070",
    GLASS0="#211a4d", GLASS1="#352c7a", GLASS2="#5447b8", GLASS3="#8278ec", GLASS4="#c3bcff",
    CYAN0="#0b3c70", CYAN1="#187fc4", CYAN2="#3ed2ff", CYAN3="#b4f6ff",
    MAGENTA0="#5a145c", MAGENTA1="#a22499", MAGENTA2="#ec4ecf", MAGENTA3="#ffb4f0",
    GOLD0="#6b4a22", GOLD1="#bd8e3d", GOLD2="#f7d67e",
    WHITE="#f4f0ff", SILVER="#a59ed0",
    CRIMSON0="#65173c", CRIMSON1="#c0365a", CRIMSON2="#ff7a8c",
    STAR="#fff6c8",
    OUT="#050318",
)

LASTHOUR = P(
    VOID0="#08050f", VOID1="#110b1c", VOID2="#1f142e", VOID3="#332044",
    MARBLE0="#1a1422", MARBLE1="#2c2234", MARBLE2="#47384d", MARBLE3="#6d596c", MARBLE4="#a08a98", MARBLE5="#d9c9cb",
    GOLD0="#6a4419", GOLD1="#b47a28", GOLD2="#eebc4c", GOLD3="#fff0a6",
    CRIMSON0="#5a1528", CRIMSON1="#a6263d", CRIMSON2="#e6505c", CRIMSON3="#ff9a8a",
    CYAN0="#124368", CYAN1="#2286b5", CYAN2="#5bd4f2", CYAN3="#c9f8ff",
    COSMIC0="#231a5c", COSMIC1="#4b3ba8", COSMIC2="#8b7ce8", COSMIC3="#e2dcff",
    STAR0="#bd9a52", STAR1="#fff3b8", STAR2="#ffffff",
    SHADOW="#06030c",
    OUT="#06030b",
)
