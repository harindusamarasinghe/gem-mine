# -*- coding: utf-8 -*-
"""All site copy and data. Edit this file to change the site, then run build.py."""

SITE = {
    "name": "Summer Ridge Travels",
    "domain": "https://gemtour.lk",
    "tagline": "Gem mine tours in Ratnapura, Sri Lanka",
    "host": "Harindu Samarasinghe",
    "phone_display": "+94 76 890 1423",
    "phone_wa": "94768901423",
    "email": "samarasinghe.harindu@gmail.com",
    "city": "Ratnapura",
    "region": "Sabaragamuwa Province",
    "country": "LK",
    "lat": 6.6828,
    "lng": 80.3992,
}

NAV = [
    ("Tours", "/tours/"),
    ("Guides", "/guides/"),
    ("About", "/about/"),
    ("Contact", "/contact/"),
]

# ---------------------------------------------------------------- photos
# key -> (source filename, alt text, caption)
PHOTOS = {
    "rough-sapphires": ("rough-sapphires-palm.jpg",
        "Three rough sapphires — dark blue, pink and pale blue — in a miner's palm at a Ratnapura pit",
        "Rough corundum, minutes after it came out of the gravel"),
    "pit-site": ("gem-pit-site.jpg",
        "A visitor looks up at the thatched winch frame over a working gem pit while two miners watch",
        "A working pit in the Ratnapura valley"),
    "shaft-descent": ("mine-shaft-descent.jpg",
        "A visitor climbing down the timber-braced shaft of a Ratnapura gem mine",
        "The shaft is braced by hand with timber"),
    "gravel-washing": ("gravel-washing-river.jpg",
        "A miner swirls a woven basket of gem gravel in the water while a child watches from the bank",
        "Washing illam the way it has been done for centuries"),
    "miner-stones": ("miner-shows-stones.jpg",
        "A miner shows rough stones to two visitors sheltering under a colourful umbrella",
        "Sorting the day's find at the washing table"),
    "lapidary-loupe": ("lapidary-loupe.jpg",
        "A visitor examines a cut sapphire through a loupe at a lapidary workbench laid out with gem boxes",
        "At the cutting workshop, with a 10× loupe"),
    "lapidary-shop": ("guests-lapidary-shop.jpg",
        "Harindu with two guests outside the Lanka Lapidary shop in Ratnapura",
        "Outside the lapidary, end of the morning"),
    "sinharaja": ("sinharaja-stream.jpg",
        "Two walkers with binoculars beside a rock pool and small cascade in Sinharaja Rainforest",
        "A stream crossing deep inside Sinharaja"),
    "guests-harindu": ("guests-with-harindu.jpg",
        "Harindu with two guests in front of a carved wooden doorway in Ratnapura",
        "Pickup, the start of the day"),
    "bopath-ella": ("bopath-ella.jpg",
        "Bopath Ella Waterfall near Ratnapura, which falls in the shape of a bo leaf",
        "Bopath Ella"),
    "harindu": ("harindu-portrait.jpg",
        "Harindu Samarasinghe, founder and guide of Summer Ridge Travels",
        "Harindu Samarasinghe"),
}

# ---------------------------------------------------------------- tours
TOURS = [
{
    "slug": "ratnapura-gem-mine-tour",
    "nav": "Gem Mine Tour",
    "name": "Ratnapura Gem Mine Tour with Lapidary Workshop",
    "h1": "Ratnapura Gem Mine Tour",
    "title": "Ratnapura Gem Mine Tour | Real Working Mine + Lapidary Workshop",
    "meta": "Visit a real working gem mine in Ratnapura, Sri Lanka. Wash illam gravel with the miners, see rough sapphires and watch a lapidary cut stones. $60 flat for up to 3 guests, pickup included.",
    "price": 60,
    "duration": "About 4 hours",
    "duration_iso": "PT4H",
    "effort": "Easy — climbing into the shaft is optional",
    "best_for": "Anyone curious about where sapphires actually come from",
    "photo": "rough-sapphires",
    "hero": "pit-site",
    "featured": True,
    "badge": "Most booked",
    "gyg": "https://www.getyourguide.com/ratnapura-l142751/rathnapura-gem-mine-tour-with-workshop-visit-t1176420/",
    "lede": "Ratnapura has been mined for sapphires for centuries, and almost all of it still happens the old way: a narrow shaft braced with timber, a bucket on a rope, and gravel washed by hand in a woven basket. This half day takes you to a pit that is genuinely being worked, not a demonstration set up for visitors.",
    "intro": [
        "Most gem tours in Sri Lanka end in a showroom. This one starts at the bottom of a hole in the ground.",
        "You will meet the miners who dig it, watch the gem-bearing gravel they call <i>illam</i> come up on a rope, and wash a basket of it yourself in the stream. Whatever turns up that morning, you will see it raw, wet and unpolished, before anybody has decided what it is worth.",
        "Afterwards we drive to a traditional lapidary workshop, where a cutter will put a stone on the wheel and show you how a dull grey pebble becomes something with fire in it.",
    ],
    "highlights": [
        "Go down into — or look down into — a working timber-braced gem shaft",
        "Wash a basket of illam gravel in the stream with the miners",
        "Handle rough sapphire, ruby and spinel and learn to tell them apart",
        "Watch a lapidary facet and polish a stone on a traditional wheel",
        "Zero sales pressure: no showroom stop, no pressure to buy anything",
    ],
    "itinerary": [
        ("Pickup", "Harindu collects you from your hotel or guesthouse anywhere in Ratnapura city in a private air-conditioned car. Pickup time is yours to choose — mornings are usually cooler and the pits are busiest."),
        ("At the pit", "A short drive out of town to a working mine. You will see the winch frame, the timber bracing and the pump that keeps the shaft dry, and meet the team working it. Going down the ladder is entirely optional and plenty of guests watch from the surface instead."),
        ("Washing the illam", "At the water, you take the conical wicker basket yourself. The swirling motion drives the heavy material to the centre of the base — corundum is far denser than the quartz around it, which is the whole principle the industry rests on."),
        ("Sorting the find", "The miners tip out what settled and go through it. This is the part nobody can script: some days there is a clear blue crystal in the tray, some days there is not. You will learn what they look for either way."),
        ("Lapidary workshop", "A traditional cutting room in town. You will see rough stones on the wheel, look through a 10× loupe yourself, and see the difference between heated and unheated colour."),
        ("King coconut, then back", "A cold king coconut or a cup of Ceylon tea, then drop-off wherever suits you."),
    ],
    "included": [
        "Private air-conditioned car, pickup and drop-off in Ratnapura city",
        "English-speaking local guide (Harindu)",
        "Mine site access and the miners' fee",
        "Gravel washing — you do it yourself",
        "Lapidary workshop visit",
        "King coconut or Ceylon tea",
    ],
    "excluded": [
        "Meals",
        "Anything you choose to buy (entirely optional)",
        "Pickup from outside Ratnapura — ask for a price",
    ],
    "bring": [
        "Clothes and shoes you do not mind getting muddy",
        "A hat and sunscreen",
        "A camera — the light at the washing table is good",
        "Cash if you think you may buy a stone",
    ],
    "faq": [
        ("Is going down the mine shaft safe?",
         "We only visit pits that are properly braced with timber and ventilated, and we do not go down if the owner says conditions are not right that day. Going down is completely optional — a good share of guests stay at the surface, and you will see the whole process either way."),
        ("Will I find a sapphire?",
         "Maybe, maybe not, and we will not pretend otherwise. These are working pits, and a mine can run for weeks without a stone worth cutting. What is guaranteed is that you will see the real gravel, the real method and whatever the miners actually bring up that morning."),
        ("Can I keep what I find?",
         "The stones belong to the mine owner, who has leased the land and paid the crew. If something is found while you are washing, the miners will show it to you and explain what it is. If you would like to buy a stone, that can be arranged directly and honestly, but there is never any expectation."),
        ("Is it suitable for children?",
         "Very. Washing gravel is the part children remember, and they can do it from the bank in ankle-deep water. We would not take a small child down a shaft."),
    ],
},
{
    "slug": "gem-mine-and-waterfall-day",
    "nav": "Gem Mine + Waterfall",
    "name": "Gem Mine and Bopath Ella Waterfall Day",
    "h1": "Gem Mine + Bopath Ella Waterfall",
    "title": "Gem Mine & Bopath Ella Waterfall Day Tour from Ratnapura",
    "meta": "A full day from Ratnapura: a working gem mine and lapidary workshop in the morning, then a swim at Bopath Ella Waterfall. $90 flat for up to 3 guests, private car and pickup included.",
    "price": 90,
    "duration": "Full day, about 7 hours",
    "duration_iso": "PT7H",
    "effort": "Easy",
    "best_for": "One day in Ratnapura and you want to see all of it",
    "photo": "gravel-washing",
    "hero": "gravel-washing",
    "badge": "Best value",
    "gyg": None,
    "lede": "The gem tour and the waterfall in a single day, in one car, for less than booking them separately. Mud in the morning, cold water in the afternoon.",
    "intro": [
        "If you only have one day in Ratnapura, this is the one to take.",
        "The morning is the full gem mine tour: the pit, the gravel washing, the rough stones and the lapidary workshop. By the time you are finished you will be hot and your hands will be filthy, which is exactly the right condition in which to arrive at a waterfall.",
        "Bopath Ella is a forty-minute drive from town. It falls in the shape of a bo leaf, the sacred fig, into a pool deep enough to swim in properly.",
    ],
    "highlights": [
        "The complete gem mine tour — pit, gravel washing and lapidary",
        "Bopath Ella Waterfall with entrance tickets included",
        "Time to swim in the natural pool, not a ten-minute photo stop",
        "One private car and one guide for the whole day",
        "Cheaper than booking the two half days separately",
    ],
    "itinerary": [
        ("Morning pickup", "From your hotel or guesthouse in Ratnapura city, in a private air-conditioned car."),
        ("The gem pit", "A working mine outside town: the shaft, the winch, the miners and the gravel coming up on a rope. Going down is optional."),
        ("Washing and sorting", "You take the wicker basket into the water and swirl it yourself, then go through what settles with the miners."),
        ("Lapidary workshop", "Rough stones on the cutting wheel, and a 10× loupe in your own hand."),
        ("Lunch", "A stop at a local spot in town. Lunch is not included in the price, so you order what you like — Harindu will tell you what is good."),
        ("Bopath Ella", "About forty minutes through villages and rubber smallholdings to the falls. Tickets are covered. You will have real time here: swim, sit on the rocks, dry off."),
        ("Back to Ratnapura", "Drop-off at your accommodation in the late afternoon."),
    ],
    "included": [
        "Everything in the Ratnapura Gem Mine Tour",
        "Bopath Ella Waterfall entrance tickets",
        "Unhurried time to swim at the falls",
        "One private air-conditioned car for the whole day",
    ],
    "excluded": [
        "Lunch and drinks",
        "Anything you choose to buy",
        "Pickup from outside Ratnapura — ask for a price",
    ],
    "bring": [
        "Swimwear and a towel",
        "A change of clothes — you will be muddy before you are wet",
        "Shoes with grip; the rocks at the falls are slippery",
        "Sunscreen and a camera",
    ],
    "faq": [
        ("Is there enough time to do both properly?",
         "Yes. The gem tour runs about four hours and the falls about two, with the drive and lunch in between. It is a full day but not a rushed one."),
        ("Can we do the waterfall first?",
         "We can, but the mines are more active in the morning and the water is warmer in the afternoon, so most people prefer it this way round. Tell Harindu what you would rather do."),
        ("What if it rains?",
         "Mining carries on in the rain and so do we — it is a working site, not a fair-weather attraction. The falls are a different matter: after heavy rain the water rises fast and swimming is not safe, and Harindu will say so plainly rather than let you get in."),
    ],
},
{
    "slug": "sinharaja-rainforest-tour",
    "nav": "Sinharaja Rainforest",
    "name": "Sinharaja Rainforest Tour from Ratnapura",
    "h1": "Sinharaja Rainforest from Ratnapura",
    "title": "Sinharaja Rainforest Tour from Ratnapura | Private Day Trip",
    "meta": "Private full-day trip from Ratnapura into Sinharaja, Sri Lanka's UNESCO World Heritage rainforest, with a certified naturalist guide. $70 flat for up to 3 guests.",
    "price": 70,
    "duration": "About 7 hours",
    "duration_iso": "PT7H",
    "effort": "Moderate — several hours of walking on forest trails",
    "best_for": "Birdwatchers, walkers and anyone who likes old forest",
    "photo": "sinharaja",
    "hero": "sinharaja",
    "badge": "Nature",
    "gyg": "https://www.getyourguide.com/ratnapura-l142751/from-rathnapura-sinharaja-rainforest-tour-t1215950/",
    "lede": "Sinharaja is the largest surviving stretch of primary lowland rainforest in Sri Lanka and a UNESCO World Heritage Site. Ratnapura is the closest town of any size to its northern edge, which makes this an easy day rather than an expedition.",
    "intro": [
        "Sinharaja is not a park you drive through. It is a dense, wet, closed-canopy forest that you walk into, and the things worth seeing are mostly small, well camouflaged and pointed out by somebody who knows where to look.",
        "That is why this trip is run with a certified naturalist guide from the forest side rather than with Harindu alone. Sinharaja holds a remarkable share of Sri Lanka's endemic birds, and mixed-species feeding flocks are one of the things it is genuinely famous for among birdwatchers.",
        "Expect leeches, expect to get wet, and expect the walking to be more demanding than the gem tour.",
    ],
    "highlights": [
        "A UNESCO World Heritage primary rainforest",
        "A certified naturalist guide who knows the trails and the calls",
        "Endemic birds, and mixed feeding flocks if you are lucky",
        "Forest streams and small waterfalls, with a swim if conditions allow",
        "Leech socks provided — you will want them",
    ],
    "itinerary": [
        ("Early pickup", "From Ratnapura city. An early start is worth it: the birds are active at first light and the forest gets quieter as the day warms."),
        ("Drive to the forest edge", "Through tea and rubber country to the entrance, where we meet your naturalist guide."),
        ("Into the forest", "Several hours on the trails at a slow, deliberate pace, stopping constantly. The guide carries a scope where it helps."),
        ("Stream and waterfall", "A rest at the water. If the level and the weather are right, you can swim."),
        ("Back to Ratnapura", "Returning in the afternoon."),
    ],
    "included": [
        "Private air-conditioned car, round trip from Ratnapura",
        "Certified naturalist guide inside the forest",
        "Forest entrance fee",
        "Leech socks",
    ],
    "excluded": [
        "Meals and drinks",
        "Binoculars — bring your own if you have them",
    ],
    "bring": [
        "Walking shoes with grip that you do not mind soaking",
        "Long trousers",
        "Rain jacket — it is a rainforest, in every month",
        "Binoculars and a water bottle",
        "Swimwear if you would like a dip",
    ],
    "faq": [
        ("How bad are the leeches?",
         "Present, persistent and completely harmless. Leech socks and a little salt deal with them. They are the single most common thing guests worry about beforehand and the thing they stop thinking about after an hour."),
        ("Will we see leopards or elephants?",
         "Almost certainly not, and anyone who promises otherwise is selling something. Sinharaja is about birds, endemic lizards and amphibians, old trees and the forest itself. Purple-faced langurs are common; big mammals are not what you come here for."),
        ("When is the best time to go?",
         "It rains in Sinharaja all year. The drier spells are usually around January to March and again around July and August, but the forest earns its name in every month. Go anyway and bring a jacket."),
    ],
},
{
    "slug": "bopath-ella-waterfall-tour",
    "nav": "Bopath Ella",
    "name": "Bopath Ella Waterfall Tour from Ratnapura",
    "h1": "Bopath Ella Waterfall",
    "title": "Bopath Ella Waterfall Tour from Ratnapura with Pickup",
    "meta": "Half-day trip from Ratnapura to Bopath Ella, the leaf-shaped waterfall, with time to swim in the natural pool. $40 flat for up to 3 guests, tickets and pickup included.",
    "price": 40,
    "duration": "About 4 hours",
    "duration_iso": "PT4H",
    "effort": "Easy — no hiking experience needed",
    "best_for": "An afternoon off, and a proper swim",
    "photo": "bopath-ella",
    "hero": "bopath-ella",
    "badge": "Swim day",
    "gyg": "https://www.getyourguide.com/ratnapura-l142751/rathnapura-bopath-ella-waterfall-tour-with-pickup-t1215909/",
    "lede": "A forty-minute drive from Ratnapura, Bopath Ella spreads as it falls into the shape of a bo leaf — the leaf of the sacred fig — and drops into a pool deep enough to swim in properly.",
    "intro": [
        "This is the simple one. No shafts, no mud, no hiking.",
        "We drive out through villages and rubber smallholdings, walk a few minutes from the road, and you have the afternoon at the water.",
        "It is a popular spot with Sri Lankan families at weekends, which is part of its charm, and much quieter on a weekday morning if you would rather have the rocks to yourself.",
    ],
    "highlights": [
        "The distinctive leaf-shaped fall, one of the best known in Sri Lanka",
        "A natural pool deep enough for a real swim",
        "A scenic drive through Sabaragamuwa villages",
        "Entrance tickets included, nothing to arrange on arrival",
        "Easy to combine with the gem mine tour on the same day",
    ],
    "itinerary": [
        ("Pickup", "From your accommodation in Ratnapura city."),
        ("The drive", "About forty minutes through green countryside, with a stop at a village fruit stand if you would like one."),
        ("At the falls", "A short, easy walk from the parking area to the water."),
        ("Swim and rest", "Time in the pool and on the rocks. No rush."),
        ("Back", "Return to Ratnapura."),
    ],
    "included": [
        "Pickup and drop-off in Ratnapura city",
        "Private air-conditioned car",
        "Waterfall entrance tickets",
        "Time to swim and explore",
    ],
    "excluded": ["Meals", "Personal expenses"],
    "bring": ["Swimwear and a towel", "Shoes with grip — wet rock is slippery", "Sunscreen", "A camera"],
    "faq": [
        ("Is it safe to swim?",
         "In normal conditions, yes, in the main pool. After heavy rain the flow rises quickly and it is not safe, and Harindu will tell you straight if that is the case on your day. There are no lifeguards. People have drowned at Sri Lankan waterfalls by swimming in high water, so please take the advice."),
        ("Is it suitable for non-swimmers?",
         "Not really. The pool is deep and there is nothing much to do here but get in the water. If you cannot swim, the gem mine tour is a better use of your half day."),
        ("How busy does it get?",
         "Weekends and Sri Lankan public holidays are lively, with local families picnicking. Weekday mornings are much quieter."),
    ],
},
]

TOUR_BY_SLUG = {t["slug"]: t for t in TOURS}

# ---------------------------------------------------------------- gems
GEMS = [
    ("Blue sapphire", "sapphire-blue", "The stone Ratnapura is built on. Ceylon blue runs lighter and brighter than Burmese or Australian material, and the best of it is cornflower."),
    ("Padparadscha", "padparadscha", "Pink and orange at the same time, named for the lotus blossom. Sri Lanka is its classic source and a true one is rarer than a fine blue."),
    ("Ruby", "ruby", "Red corundum — chemically the same mineral as sapphire, coloured by chromium instead of iron and titanium."),
    ("Yellow sapphire", "sapphire-yellow", "Common in the same gravel as the blues, from pale straw to deep golden."),
    ("Cat's eye", "cats-eye", "Chrysoberyl with a band of light that slides across the dome as you turn it. Sri Lanka produces the benchmark material."),
    ("Moonstone", "moonstone", "Feldspar with a blue sheen floating under the surface. Mined mostly around Meetiyagoda rather than here, but you will see plenty of it."),
    ("Spinel", "spinel", "Mistaken for ruby for most of history, including in more than one crown jewel. Sri Lanka yields fine red, pink and blue."),
    ("Garnet & tourmaline", "garnet", "The everyday stones of the gravel — useful for learning to tell weight, lustre and colour apart before you handle anything expensive."),
]

# ---------------------------------------------------------------- reviews
# TODO Harindu: replace with exact wording from your GetYourGuide reviews.
REVIEWS = [
    # Wording copied from the reviews already shown on the old site.
    # TODO: re-check each against the live GetYourGuide review before launch.
    ("\u201cThe best experience in Sri Lanka! The people are very nice and it provides great insight into the history of gems. Climbing into the pit and meeting the miners was completely unforgettable.\u201d",
     "Beka", "via GetYourGuide \u00b7 Feb 2026"),
    ("\u201cHarindu took us to a genuine working mine. We climbed down the wooden shaft ourselves! The illam gravel washing and lapidary workshop were the absolute highlights of our Sri Lanka trip.\u201d",
     "David & Emma W.", "via GetYourGuide \u00b7 United Kingdom"),
    ("\u201c100% authentic, no sales pressure at the workshop. Harindu shares deep local knowledge about Ceylon gemology. Absolutely recommend to anyone visiting Sri Lanka.\u201d",
     "Markus Koch", "via GetYourGuide \u00b7 Germany"),
]

# ---------------------------------------------------------------- home FAQ
HOME_FAQ = [
    ("Is this a real mine or a demonstration for tourists?",
     "A real one. The pits we visit are leased and worked commercially by local crews, and what you see on the day is whatever is actually happening. That also means conditions change: a pit can flood, a crew can move, and occasionally we go to a different mine from the one we planned."),
    ("What does the price cover?",
     "The figure shown is the total for your group of up to three people, not a price per person. It covers the private air-conditioned car, pickup and drop-off within Ratnapura city, the guide, site access and the miners' fee, and the activities listed on each tour page."),
    ("Will I be pressured to buy gems?",
     "No. There is zero sales pressure: no showroom stop is built into the day and nobody will push you to buy. If you want to buy, he will help you do it sensibly and tell you how to get the stone certified. If you do not, nobody will mention it."),
    ("Can you pick us up from outside Ratnapura?",
     "Yes, for an additional driver's fee that depends on the distance — Colombo, Galle, Ella and Udawalawe are all regularly done. Message on WhatsApp with where you are staying and you will get a figure, not a guess."),
    ("How do we pay, and is a deposit needed?",
     "No deposit when you book direct. Pay Harindu on the day in cash, in US dollars or Sri Lankan rupees. Booking through GetYourGuide works too, with their cancellation terms."),
    ("What if the weather is bad?",
     "Mining does not stop for rain, so neither does the gem tour — bring a jacket. Waterfall swimming is weather-dependent and will not go ahead in high water."),
]

# ---------------------------------------------------------------- guides
GUIDES = [
{
    "slug": "gem-mining-in-ratnapura",
    "title": "How Gem Mining Works in Ratnapura | A Visitor's Guide",
    "meta": "How sapphires are actually mined in Ratnapura, Sri Lanka: illam gravel, timber-braced shafts, basket washing and the lapidary. What to expect if you visit a working pit.",
    "h1": "How gem mining actually works in Ratnapura",
    "standfirst": "Shafts dug by hand, gravel washed in a basket, and a trade that has run on the same principles for a very long time. What you are looking at when you stand at the edge of a pit.",
    "hero": "shaft-descent",
    "updated": "2026-12-08",
    "body": """
<h2>Why the gems are here</h2>
<p>Sri Lanka sits on some of the oldest rock on earth, part of the ancient Gondwana landmass, and the Highland Complex running through the centre of the island is unusually rich in gem-forming minerals. But the stones are almost never mined from the rock they formed in. Over millions of years they weathered out, were carried downhill by water, and settled in riverbeds and old floodplains.</p>
<p>Those gravel beds are what miners are after. The gem-bearing layer is called <strong>illam</strong>, and in the Ratnapura valley it typically sits several metres down under ordinary soil and clay. Corundum — the mineral family that gives us both sapphire and ruby — is hard, chemically stubborn and much denser than the quartz sand around it. That combination is why it survives the journey, why it concentrates at the bottom of the gravel, and why the entire traditional method works.</p>

<h2>The pit</h2>
<p>A traditional Ratnapura mine is a square shaft, roughly a metre across, sunk by hand. The walls are braced as the crew goes down with timber and sticks cut nearby, lashed into a frame. At the surface there is a winch, often little more than a wooden frame and a rope, and a pump running more or less constantly, because the water table here is high and a shaft fills up fast.</p>
<p>When the crew reaches the illam they stop going down and start going sideways, following the layer. The gravel goes into a basket, up the rope, and onto a pile at the surface. It is slow, wet, physically hard work, and the people doing it are usually working a share of whatever the pit produces rather than a wage.</p>
<p>There is a licensing system: gem mining in Sri Lanka is regulated by the National Gem and Jewellery Authority, and pits are supposed to be licensed and eventually backfilled. Standards vary. The pits we visit are properly braced and ventilated, and we do not go down if the owner says the day is not right.</p>

<h2>Washing</h2>
<p>This is the part visitors remember. The gravel is taken to water in a <em>kulla</em>, a shallow conical basket woven from cane. The miner lowers it, then swirls it with a particular flicking rotation that keeps the material moving in a cone.</p>
<p>Lighter sand and clay wash over the rim. The dense material — corundum, spinel, garnet, zircon — migrates to the centre of the base. After a few minutes the basket is flipped onto a flat surface in one movement, so the heavy concentrate lands on top, and the crew goes through it with their fingers and their eyes.</p>
<p>It looks easy. It is not, and your first few attempts will mostly throw gravel at your own feet. Nobody minds.</p>

<h2>Reading the rough</h2>
<p>Rough corundum does not look like a gemstone. It is usually a dull, waterworn pebble, and the colour you see when it is wet is far better than the colour when it dries. Miners sort largely by three things: weight in the hand relative to size, the greasy or glassy quality of the surface, and what happens when they hold it up to the sun.</p>
<p>A rough blue sapphire held against the light shows colour in bands or patches rather than evenly, and often a hexagonal growth structure if you know to look. Padparadscha — the pink-orange sapphire Sri Lanka is famous for — is maddening in the rough, because the balance of pink and orange that decides its value may not be apparent until it is cut.</p>

<h2>Cutting</h2>
<p>Ratnapura's lapidaries are small rooms with hand- or motor-driven horizontal laps. The cutter holds the stone on a dop stick, reads the rough for colour zoning and inclusions, and orients it so the best colour ends up facing up through the table of the finished stone. Ceylon material is often cut deep for exactly this reason, to hold colour that would wash out in a shallower stone.</p>
<p>Heat treatment is the other half of the story and it is worth understanding before you buy anything. Controlled heating can improve or change colour and clarity in corundum, it is standard practice across the industry, and it is entirely legitimate <em>provided it is disclosed</em>. An unheated stone of equal quality is worth substantially more. Ask the question directly; an honest dealer will answer it directly.</p>

<h2>What a visit is actually like</h2>
<p>Hot, muddy and unhurried. You will stand at the edge of a shaft, probably climb at least part way down a ladder if you want to, wash a basket badly, handle wet stones of no particular value, and then watch somebody with thirty years of practice do in four minutes what you could not do in an hour.</p>
<p>What you will not get is a guaranteed discovery. Mines go weeks without producing anything worth cutting. That is the honest shape of the industry, and seeing it is the point.</p>
""",
    "links": [("See the gem mine tour", "/tours/ratnapura-gem-mine-tour/"),
              ("How to buy gems in Sri Lanka without getting burned", "/guides/buying-gems-in-sri-lanka/")],
},
{
    "slug": "how-to-get-to-ratnapura",
    "title": "How to Get to Ratnapura from Colombo, Galle, Ella & Kandy",
    "meta": "Getting to Ratnapura, Sri Lanka by bus, car or private driver from Colombo, Galle, Ella, Kandy and Udawalawe, with realistic journey times and where to stay.",
    "h1": "Getting to Ratnapura",
    "standfirst": "Ratnapura is about 100 km inland from Colombo and sits on the route between the south coast and the hill country, which makes it easier to reach than most people assume.",
    "hero": "guests-harindu",
    "updated": "2026-12-08",
    "body": """
<p>Ratnapura is the capital of Sabaragamuwa Province and the centre of Sri Lanka's gem trade. It is not on the railway, so everything arrives by road. The times below are realistic door-to-door estimates rather than optimistic ones — Sri Lankan road distances are short and journey times are not.</p>

<h2>From Colombo</h2>
<p>Roughly 100 km, and usually two and a half to three and a half hours depending on traffic leaving the city. The quickest route uses the Southern Expressway to the Kahathuduwa or Kottawa interchange and then the A4 inland.</p>
<p>Intercity buses run frequently from Colombo's Pettah and Makumbura terminals and are cheap, crowded and reasonably quick. A private car costs considerably more but turns a long morning into a straightforward one, and lets you stop.</p>

<h2>From Galle and the south coast</h2>
<p>About three hours from Galle, somewhat less from Hikkaduwa or Ambalangoda. Most drivers go up through Elpitiya and Matugama. This is a genuinely scenic inland road through rubber and tea country.</p>
<p>If you are moving between the south coast and the hill country, Ratnapura is almost exactly on the way, which is the single best reason to stop here rather than make a special trip.</p>

<h2>From Ella and the hill country</h2>
<p>Four to five hours from Ella, usually via Wellawaya and Pelmadulla, or over the Haputale road. It is a long drive on winding roads and better split with a stop than done in one push.</p>

<h2>From Kandy</h2>
<p>Three to four hours, generally through Kegalle and Avissawella. The road is busy for most of its length.</p>

<h2>From Udawalawe and Yala</h2>
<p>About two and a half hours from Udawalawe. This pairs well: a morning safari and an afternoon in the gem country is a comfortable day.</p>

<h2>Getting around once you are here</h2>
<p>Ratnapura town is small enough to walk, but the mines are outside it on back roads that tuk-tuks will not reliably find. Every tour on this site includes pickup from anywhere in Ratnapura city and a private air-conditioned car, so you do not need to arrange transport separately.</p>
<p>If you are staying outside town — Pelmadulla, Kuruwita, Balangoda or further — pickup can be arranged for an extra driver's fee. Message with your address and you will get a specific figure.</p>

<h2>When to come</h2>
<p>The gem tour runs year-round and is not seasonal in any meaningful way; mining continues through the monsoon. Sabaragamuwa gets rain from both monsoons, with the heaviest periods usually around May and June and again October to December. Rain here tends to arrive as an intense afternoon downpour rather than all-day drizzle, so mornings are the safer bet in the wetter months.</p>
<p>Waterfall swimming is the one weather-dependent part. After sustained rain, water levels at Bopath Ella rise and swimming is not safe.</p>

<h2>Where to stay</h2>
<p>Ratnapura has a modest range of guesthouses and small hotels in and around town, plus a few places in the hills nearby with better views and cooler nights. Many visitors treat Ratnapura as a one-night stop between the coast and the hill country, which works well: arrive in the afternoon, do the gem tour the following morning, and drive on after lunch.</p>
""",
    "links": [("Browse the tours", "/tours/"),
              ("What gem mining is actually like", "/guides/gem-mining-in-ratnapura/")],
},
{
    "slug": "buying-gems-in-sri-lanka",
    "title": "Buying Gems in Sri Lanka: How Not to Get Burned",
    "meta": "Practical advice on buying sapphires and other gemstones in Sri Lanka: certification by the NGJA, heat treatment disclosure, common scams, and what a fair price looks like.",
    "h1": "Buying gems in Sri Lanka without getting burned",
    "standfirst": "Most visitors who overpay for a stone in Sri Lanka do so politely, in a clean showroom, after a very pleasant conversation. Here is how the trade actually works.",
    "hero": "lapidary-loupe",
    "updated": "2026-12-08",
    "body": """
<p>First, the honest disclaimer: we are a tour operator, not a gem dealer, and there is no sales pressure on our tours. That is precisely why this page can tell you things a showroom will not.</p>

<h2>Know what you are buying before you buy it</h2>
<p>Three questions settle most of it, and you should ask all three out loud:</p>
<ol>
  <li><strong>What is it, exactly?</strong> Not "sapphire" but the full picture. Natural, synthetic, or composite? Many convincing stones in tourist markets are lab-grown corundum, which is chemically identical, perfectly legitimate to sell, and worth a tiny fraction of natural material.</li>
  <li><strong>Has it been treated?</strong> Heat treatment is routine and acceptable when disclosed. Beryllium diffusion, glass filling and dyeing are different matters and dramatically affect value. "Unheated" is a claim that should appear on paper, not in conversation.</li>
  <li><strong>Where is the certificate from?</strong> The National Gem and Jewellery Authority operates a testing laboratory in Sri Lanka, and independent international labs will also certify. A certificate issued by the shop that is selling you the stone is not independent.</li>
</ol>

<h2>The scams you will actually meet</h2>
<p>They are rarely aggressive. The common ones:</p>
<ul>
  <li><strong>The friendly stranger.</strong> Someone strikes up a conversation, mentions a gem sale closing today, a government promotion, or a tax-free export window. There is no such thing. This is a long-running script, particularly around Colombo and Kandy.</li>
  <li><strong>The driver's detour.</strong> A tuk-tuk or car driver who steers you to a particular showroom is very likely earning a commission, and that comes out of the price you pay.</li>
  <li><strong>Synthetic sold as natural.</strong> Hard to spot by eye. This is what certification is for.</li>
  <li><strong>Undisclosed heat or diffusion treatment.</strong> The most common and most expensive mistake.</li>
  <li><strong>"Sell it at home for triple."</strong> Nobody is handing a stranger an arbitrage opportunity. If the margin were there, the seller would take it.</li>
</ul>

<h2>What a sensible purchase looks like</h2>
<p>Buy because you like the stone, at a price you are content with whatever it later appraises at. Treat any investment argument as a red flag.</p>
<p>Get it in writing: species, weight in carats, dimensions, treatment status, and price. Pay by a traceable method where you can. Keep the receipt for customs.</p>
<p>If you are spending a meaningful sum, have the stone independently tested before you leave the country rather than after. It is far easier to resolve a problem while you are still here.</p>

<h2>Taking it home</h2>
<p>Sri Lanka permits export of gems bought from licensed dealers, and you should keep the receipt and certificate together for customs at both ends. Rules change, so confirm the current position with the NGJA or your dealer at the time of purchase rather than relying on anything written here.</p>

<h2>Where the tour fits</h2>
<p>Our gem mine tour has no showroom stop and no shopping segment. You will see a working lapidary because cutting is part of understanding the stone, not because there is a counter at the end of it.</p>
<p>If you do want to buy, say so and Harindu will take you to dealers he knows and stay in the room while you talk price. He is not paid by them. That is a less profitable arrangement than the alternative and a considerably more useful one for you.</p>
""",
    "links": [("The gem mine tour", "/tours/ratnapura-gem-mine-tour/"),
              ("How mining works here", "/guides/gem-mining-in-ratnapura/")],
},
]
