from django.core.management.base import BaseCommand
from shop.models import Category, Product, Variant


CATEGORIES = [
    ("Jackets", "jackets"),
    ("Tops", "tops"),
    ("Bottoms", "bottoms"),
    ("Accessories", "accessories"),
]

PRODUCTS = [
    dict(cat="jackets", name="Vendor Jacket", slug="vendor-jacket", sku="SS-014-BLK", price="128.00",
         fabric="Waxed canvas, 12oz", construction_note="Cut in-house", fit_note="Runs true to size",
         description="The jacket every stall keeper wears on a cold night. Waxed enough to shrug off rain, cut generous enough to layer under.",
         sizes=[("S", 2), ("M", 4), ("L", 3), ("XL", 1)]),
    dict(cat="tops", name="Stall Tee", slug="stall-tee", sku="SS-002-CRM", price="38.00",
         fabric="Heavyweight cotton, 220gsm", construction_note="Garment dyed", fit_note="Pre-shrunk",
         description="A tee built to outlast the wash. Garment-dyed so the color settles in, never fades out.",
         sizes=[("S", 6), ("M", 10), ("L", 8), ("XL", 4)]),
    dict(cat="bottoms", name="Night Cargo", slug="night-cargo", sku="SS-021-OLV", price="86.00",
         fabric="Ripstop cotton twill", construction_note="6-pocket cut", fit_note="Low stock tonight",
         description="Six pockets, zero excuses. Built for carrying whatever the night calls for.",
         sizes=[("S", 1), ("M", 1), ("L", 0), ("XL", 0)]),
    dict(cat="tops", name="Tally Hoodie", slug="tally-hoodie", sku="SS-009-CHR", price="92.00",
         fabric="Brushed fleece, 380gsm", construction_note="Raglan sleeve", fit_note="Runs one size big",
         description="Heavyweight fleece with a raglan cut that moves with you, not against you.",
         sizes=[("S", 3), ("M", 5), ("L", 4), ("XL", 2)]),
    dict(cat="accessories", name="Ledger Cap", slug="ledger-cap", sku="SS-030-BRS", price="34.00",
         fabric="6-panel twill", construction_note="Brass buckle back", fit_note="One size",
         description="A cap with a brass buckle back, worn in like it's been on the job for years.",
         sizes=[("One Size", 20)]),
    dict(cat="jackets", name="Corner Coat", slug="corner-coat", sku="SS-017-NVY", price="164.00",
         fabric="Melton wool blend", construction_note="Half-lined", fit_note="Last one tonight",
         description="The coat for the stall on the corner, where the wind hits hardest.",
         sizes=[("M", 1), ("L", 0)]),
    dict(cat="tops", name="Rerun Tee", slug="rerun-tee", sku="SS-005-WHT", price="36.00",
         fabric="Slub cotton jersey", construction_note="Boxy fit", fit_note="Restocked today",
         description="A boxy rerun of a shirt that never should've gone out of stock.",
         sizes=[("S", 4), ("M", 7), ("L", 6), ("XL", 3)]),
    dict(cat="bottoms", name="Market Trousers", slug="market-trousers", sku="SS-024-BLK", price="78.00",
         fabric="Cotton twill, tapered", construction_note="Elastic waistband", fit_note="True to size",
         description="Tapered trousers that move from stall to street without missing a step.",
         sizes=[("S", 3), ("M", 5), ("L", 4), ("XL", 1)]),
]


class Command(BaseCommand):
    help = "Seeds the database with tonight's stock (SamsHop demo products)."

    def handle(self, *args, **options):
        cat_map = {}
        for name, slug in CATEGORIES:
            cat, _ = Category.objects.get_or_create(slug=slug, defaults={"name": name})
            cat_map[slug] = cat

        created_count = 0
        for p in PRODUCTS:
            product, created = Product.objects.get_or_create(
                sku=p["sku"],
                defaults=dict(
                    category=cat_map[p["cat"]],
                    name=p["name"],
                    slug=p["slug"],
                    price=p["price"],
                    fabric=p["fabric"],
                    construction_note=p["construction_note"],
                    fit_note=p["fit_note"],
                    description=p["description"],
                ),
            )
            if created:
                created_count += 1
                for size, stock in p["sizes"]:
                    Variant.objects.create(product=product, size=size, stock=stock)

        self.stdout.write(self.style.SUCCESS(f"Seeded stock. {created_count} products created."))
