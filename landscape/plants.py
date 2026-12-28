"""Landscape styles and their plant palettes.

Zones are approximate USDA hardiness zones. `light` lists the conditions a plant
tolerates: full sun, part shade, shade. `toxic` marks plants widely listed as
toxic to cats or dogs; a missing flag does NOT mean a plant is known to be safe.
"""

F, P, S = "full", "part", "shade"
FIELDS = ("name", "botanical", "type", "zone_min", "zone_max", "light", "water", "note", "toxic")


def _p(name, botanical, kind, zmin, zmax, light, water, note, toxic=False):
    return dict(zip(FIELDS, (name, botanical, kind, zmin, zmax, light, water, note, toxic)))


STYLES = {
    "tropical": {
        "name": "Tropical", "emoji": "🌴",
        "blurb": "Lush layers, big leaves and bright flowers",
        "look": "a lush resort-like tropical garden with layered bold foliage, vivid flowers, "
                "natural stone stepping paths and dark mulch",
        "plants": [
            _p("Pygmy date palm", "Phoenix roebelenii", "Tree", 10, 11, [F, P], "Medium", "Small feature palm; has sharp spines"),
            _p("Windmill palm", "Trachycarpus fortunei", "Tree", 7, 11, [F, P], "Medium", "One of the most cold-hardy palms"),
            _p("Hardy banana", "Musa basjoo", "Tree", 5, 11, [F, P], "High", "Mulch heavily in cold zones; regrows each spring"),
            _p("White bird of paradise", "Strelitzia nicolai", "Shrub", 9, 11, [F, P], "Medium", "Tall screen with banana-like leaves", True),
            _p("Tropical hibiscus", "Hibiscus rosa-sinensis", "Shrub", 9, 11, [F, P], "High", "Large flowers through warm months"),
            _p("Hardy hibiscus", "Hibiscus moscheutos", "Shrub", 5, 9, [F, P], "High", "Dinner-plate flowers where winters are cold"),
            _p("Croton", "Codiaeum variegatum", "Shrub", 9, 11, [F, P], "Medium", "Red, orange and yellow leaves", True),
            _p("Ti plant", "Cordyline fruticosa", "Shrub", 10, 11, [F, P], "Medium", "Pink to burgundy accent", True),
            _p("Elephant ear", "Colocasia esculenta", "Perennial", 8, 11, [F, P], "High", "Huge leaves; spreads aggressively near water, check local rules", True),
            _p("Canna lily", "Canna × generalis", "Perennial", 7, 11, [F], "High", "Fast colour; lift the roots in colder zones"),
            _p("Cast iron plant", "Aspidistra elatior", "Perennial", 7, 11, [P, S], "Low", "Reliable greenery in deep shade"),
            _p("Large-leaf hosta", "Hosta 'Sum and Substance'", "Perennial", 3, 9, [P, S], "Medium", "Tropical look for cold, shady yards", True),
            _p("Holly fern", "Cyrtomium falcatum", "Perennial", 7, 11, [P, S], "Medium", "Glossy evergreen fronds"),
            _p("Philodendron 'Xanadu'", "Thaumatophyllum xanadu", "Shrub", 9, 11, [F, P, S], "Medium", "Neat mounds of deeply cut leaves", True),
            _p("Ostrich fern", "Matteuccia struthiopteris", "Perennial", 3, 7, [P, S], "High", "Tall, lush fern for cool climates"),
        ],
    },
    "xeric": {
        "name": "Xeric / Xeriscape", "emoji": "🌵",
        "blurb": "Low-water, low-care and drought-tough",
        "look": "a refined low-water xeriscape with gravel mulch, boulders, a dry creek bed "
                "and well-spaced drought-tolerant planting",
        "plants": [
            _p("Desert willow", "Chilopsis linearis", "Tree", 7, 11, [F], "Low", "Airy small tree with orchid-like flowers"),
            _p("Red yucca", "Hesperaloe parviflora", "Shrub", 5, 11, [F, P], "Low", "Coral flower spikes that hummingbirds visit"),
            _p("Adam's needle", "Yucca filamentosa", "Shrub", 4, 10, [F, P], "Low", "Spiky evergreen structure", True),
            _p("Parry's agave", "Agave parryi", "Succulent", 5, 10, [F], "Low", "Blue rosette; sharp tips, keep off paths", True),
            _p("Golden barrel cactus", "Kroenleinia grusonii", "Succulent", 9, 11, [F, P], "Low", "Best planted in groups of three or more"),
            _p("Prickly pear", "Opuntia humifusa", "Succulent", 4, 10, [F], "Low", "Native cactus with yellow flowers; has spines"),
            _p("Autumn sage", "Salvia greggii", "Shrub", 7, 10, [F, P], "Low", "Long bloom from spring to frost"),
            _p("Russian sage", "Salvia yangii", "Perennial", 4, 9, [F], "Low", "Haze of violet-blue in late summer"),
            _p("Blanket flower", "Gaillardia × grandiflora", "Perennial", 3, 9, [F], "Low", "Red and yellow flowers for months"),
            _p("Blue grama grass", "Bouteloua gracilis", "Grass", 3, 10, [F], "Low", "Native grass with eyelash seed heads"),
            _p("Prairie dropseed", "Sporobolus heterolepis", "Grass", 3, 9, [F, P], "Low", "Soft, fine-textured mounds"),
            _p("Oregon grape", "Berberis aquifolium", "Shrub", 5, 9, [P, S], "Low", "Evergreen for dry shade once established"),
            _p("Cast iron plant", "Aspidistra elatior", "Perennial", 7, 11, [P, S], "Low", "Tough greenery for dry shade"),
            _p("Snake plant", "Dracaena trifasciata", "Succulent", 10, 11, [F, P, S], "Low", "Upright leaves for frost-free dry shade", True),
            _p("Bigroot geranium", "Geranium macrorrhizum", "Groundcover", 3, 8, [F, P, S], "Low", "Fragrant cover that copes with dry shade"),
        ],
    },
    "mediterranean": {
        "name": "Mediterranean", "emoji": "🫒",
        "blurb": "Olive trees, lavender and warm stone",
        "look": "a sunny Mediterranean garden with warm limestone paving, pale gravel, "
                "terracotta pots and silvery aromatic planting",
        "plants": [
            _p("Fruitless olive", "Olea europaea 'Swan Hill'", "Tree", 8, 11, [F], "Low", "Silver canopy without the fruit mess"),
            _p("Italian cypress", "Cupressus sempervirens", "Tree", 7, 11, [F], "Low", "Narrow vertical accent"),
            _p("Skyrocket juniper", "Juniperus scopulorum 'Skyrocket'", "Tree", 4, 9, [F], "Low", "Cypress look for cold climates"),
            _p("English lavender", "Lavandula angustifolia", "Shrub", 5, 9, [F], "Low", "Needs sharp drainage", True),
            _p("Rosemary", "Salvia rosmarinus", "Shrub", 7, 11, [F], "Low", "Edible evergreen hedge"),
            _p("Rockrose", "Cistus × purpureus", "Shrub", 8, 10, [F], "Low", "Papery pink flowers in poor soil"),
            _p("Bougainvillea", "Bougainvillea glabra", "Vine", 9, 11, [F], "Low", "Vivid wall cover; thorny"),
            _p("Bear's breeches", "Acanthus mollis", "Perennial", 7, 10, [P, S], "Medium", "Sculptural leaves for shade; can spread"),
            _p("Garden sage", "Salvia officinalis", "Perennial", 4, 8, [F], "Low", "Soft grey edible leaves"),
            _p("Catmint", "Nepeta × faassenii", "Perennial", 4, 8, [F, P], "Low", "Easy lavender substitute"),
            _p("Creeping thyme", "Thymus serpyllum", "Groundcover", 4, 9, [F], "Low", "Fragrant between paving stones"),
            _p("Lenten rose", "Helleborus × hybridus", "Perennial", 4, 9, [P, S], "Low", "Winter flowers in dry shade", True),
        ],
    },
    "japanese": {
        "name": "Japanese / Zen", "emoji": "🎋",
        "blurb": "Calm, green, simple and balanced",
        "look": "a serene Japanese garden with raked gravel, mossy boulders, stepping stones, "
                "restrained planting and a simple stone lantern",
        "plants": [
            _p("Japanese maple", "Acer palmatum", "Tree", 5, 8, [F, P], "Medium", "The focal point; shelter from hot afternoon sun"),
            _p("Japanese black pine", "Pinus thunbergii", "Tree", 5, 9, [F], "Low", "Can be cloud-pruned"),
            _p("Mugo pine", "Pinus mugo", "Shrub", 3, 7, [F, P], "Low", "Compact evergreen mound"),
            _p("Japanese camellia", "Camellia japonica", "Shrub", 7, 9, [P, S], "Medium", "Winter and spring flowers; acid soil"),
            _p("Satsuki azalea", "Rhododendron indicum", "Shrub", 7, 9, [P], "Medium", "Clip into soft mounds", True),
            _p("Clumping bamboo", "Bambusa multiplex", "Grass", 8, 11, [F, P], "Medium", "Screening without running roots"),
            _p("Podocarpus", "Podocarpus macrophyllus", "Shrub", 8, 11, [F, P, S], "Medium", "Clipped evergreen screen", True),
            _p("Japanese forest grass", "Hakonechloa macra", "Grass", 5, 9, [P, S], "Medium", "Flowing golden-green mounds"),
            _p("Siberian iris", "Iris sibirica", "Perennial", 3, 8, [F, P], "Medium", "Elegant upright spring flowers", True),
            _p("Autumn fern", "Dryopteris erythrosora", "Perennial", 5, 9, [P, S], "Medium", "Coppery new fronds"),
            _p("Mondo grass", "Ophiopogon japonicus", "Groundcover", 7, 11, [F, P, S], "Medium", "Moss-like carpet between stones"),
            _p("Hosta", "Hosta sieboldiana", "Perennial", 3, 8, [P, S], "Medium", "Blue-green leaves for cool shade", True),
        ],
    },
    "modern": {
        "name": "Modern minimalist", "emoji": "◼️",
        "blurb": "Clean lines and a few strong plants",
        "look": "a crisp contemporary landscape with large-format concrete pavers, steel edging, "
                "geometric beds, repeated massed planting and subtle path lighting",
        "plants": [
            _p("Serviceberry", "Amelanchier × grandiflora", "Tree", 4, 9, [F, P], "Medium", "Multi-stem tree with four-season interest"),
            _p("Crape myrtle 'Natchez'", "Lagerstroemia 'Natchez'", "Tree", 7, 10, [F], "Medium", "White flowers and sculptural bark"),
            _p("Slender Hinoki cypress", "Chamaecyparis obtusa 'Gracilis'", "Tree", 4, 8, [F, P], "Medium", "Slim evergreen accent"),
            _p("Foxtail agave", "Agave attenuata", "Succulent", 9, 11, [F, P], "Low", "Soft, spineless rosettes", True),
            _p("Boxwood 'Green Velvet'", "Buxus 'Green Velvet'", "Shrub", 4, 9, [F, P], "Medium", "Clipped spheres or low hedging", True),
            _p("Coast rosemary", "Westringia fruticosa", "Shrub", 9, 11, [F, P], "Low", "Takes tight clipping in heat"),
            _p("Feather reed grass", "Calamagrostis × acutiflora 'Karl Foerster'", "Grass", 4, 9, [F, P], "Medium", "Strong vertical rows"),
            _p("Blue fescue", "Festuca glauca", "Grass", 4, 8, [F], "Low", "Steel-blue tufts in a grid"),
            _p("Dwarf mat rush", "Lomandra longifolia 'Breeze'", "Grass", 8, 11, [F, P], "Low", "Tidy evergreen massing"),
            _p("Snake plant", "Dracaena trifasciata", "Perennial", 10, 11, [F, P, S], "Low", "Upright blades for frost-free shade", True),
            _p("Coral bells", "Heuchera villosa", "Perennial", 3, 9, [P, S], "Medium", "Blocks of burgundy or lime leaves"),
            _p("Cast iron plant", "Aspidistra elatior", "Perennial", 7, 11, [P, S], "Low", "Simple dark leaves for shade"),
        ],
    },
    "cottage": {
        "name": "English cottage", "emoji": "🌸",
        "blurb": "Full, romantic and packed with flowers",
        "look": "an abundant English cottage garden with overflowing mixed flower borders, "
                "a winding brick path and a simple wooden arbor",
        "plants": [
            _p("Flowering crabapple", "Malus 'Prairifire'", "Tree", 4, 8, [F], "Medium", "Spring blossom and small fruit"),
            _p("Shrub rose 'Knock Out'", "Rosa 'Radrazz'", "Shrub", 5, 10, [F], "Medium", "Repeat flowers with little care"),
            _p("Panicle hydrangea", "Hydrangea paniculata", "Shrub", 3, 8, [F, P], "Medium", "Large late-summer flower heads", True),
            _p("Oakleaf hydrangea", "Hydrangea quercifolia", "Shrub", 5, 9, [P, S], "Medium", "White flowers and red autumn leaves", True),
            _p("Clematis", "Clematis 'Jackmanii'", "Vine", 4, 9, [F, P], "Medium", "Purple cover for an arbor", True),
            _p("Garden phlox", "Phlox paniculata", "Perennial", 4, 8, [F, P], "Medium", "Fragrant summer colour"),
            _p("Shasta daisy", "Leucanthemum × superbum", "Perennial", 5, 9, [F], "Medium", "Classic white daisies", True),
            _p("Purple coneflower", "Echinacea purpurea", "Perennial", 3, 9, [F, P], "Low", "Feeds bees, butterflies and birds"),
            _p("Foxglove", "Digitalis purpurea", "Perennial", 4, 8, [F, P], "Medium", "Tall spires; poisonous to people and pets", True),
            _p("Pentas", "Pentas lanceolata", "Perennial", 10, 11, [F, P], "Medium", "Cottage colour for hot climates"),
            _p("Plumbago", "Plumbago auriculata", "Shrub", 8, 11, [F, P], "Medium", "Sky-blue flowers in the heat"),
            _p("Mexican heather", "Cuphea hyssopifolia", "Shrub", 9, 11, [F, P], "Medium", "Fine-textured edging, long bloom"),
            _p("Astilbe", "Astilbe × arendsii", "Perennial", 4, 8, [P, S], "High", "Feathery plumes for damp shade"),
        ],
    },
    "native": {
        "name": "Natural / pollinator", "emoji": "🦋",
        "blurb": "Meadow feel for bees and butterflies",
        "look": "a naturalistic pollinator garden with drifts of North American wildflowers and "
                "grasses, a mown-edge path and a small rustic seating spot",
        "plants": [
            _p("Eastern redbud", "Cercis canadensis", "Tree", 4, 9, [F, P], "Medium", "Pink spring flowers on bare stems"),
            _p("Sweetbay magnolia", "Magnolia virginiana", "Tree", 5, 10, [F, P], "High", "Fragrant; good in damp ground"),
            _p("Beautyberry", "Callicarpa americana", "Shrub", 6, 10, [F, P], "Medium", "Bright purple berries for birds"),
            _p("Coontie", "Zamia integrifolia", "Shrub", 8, 11, [F, P, S], "Low", "Florida native; seriously toxic to pets", True),
            _p("Firebush", "Hamelia patens", "Shrub", 9, 11, [F, P], "Medium", "Hummingbird magnet for hot climates"),
            _p("Butterfly weed", "Asclepias tuberosa", "Perennial", 3, 9, [F], "Low", "Monarch butterfly host plant", True),
            _p("Black-eyed Susan", "Rudbeckia fulgida", "Perennial", 3, 9, [F, P], "Medium", "Golden late-summer drifts"),
            _p("Bee balm", "Monarda didyma", "Perennial", 4, 9, [F, P], "Medium", "Red flowers for hummingbirds"),
            _p("Little bluestem", "Schizachyrium scoparium", "Grass", 3, 9, [F], "Low", "Copper colour through winter"),
            _p("Muhly grass", "Muhlenbergia capillaris", "Grass", 6, 11, [F, P], "Low", "Pink clouds in autumn"),
            _p("Christmas fern", "Polystichum acrostichoides", "Perennial", 3, 9, [P, S], "Medium", "Evergreen fern for woodland shade"),
            _p("Foamflower", "Tiarella cordifolia", "Groundcover", 4, 9, [P, S], "Medium", "Spring flowers under trees"),
            _p("Sunshine mimosa", "Mimosa strigillosa", "Groundcover", 8, 11, [F, P], "Low", "Pink puffs; can replace some lawn"),
        ],
    },
}


def pick_plants(style, zone=None, light=None, limit=8):
    """Plants from a style that suit the zone and light, mixing plant types."""
    groups = {}
    for plant in STYLES[style]["plants"]:
        if zone is not None and not plant["zone_min"] <= zone <= plant["zone_max"]:
            continue
        if light and light not in plant["light"]:
            continue
        groups.setdefault(plant["type"], []).append(plant)
    picked = []
    while len(picked) < limit and any(groups.values()):
        for group in groups.values():
            if group and len(picked) < limit:
                picked.append(group.pop(0))
    return picked
