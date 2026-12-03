"""Part dimensions used by the generator and the validator: LDraw id -> (studs wide, studs deep, height in plates, name).
Bricks are 3 plates (24 LDU) tall, plates 1 (8 LDU). Stud pitch 20 LDU."""
PARTS = {
 "3001": (4, 2, 3, "Brick 2 x 4"), "3003": (2, 2, 3, "Brick 2 x 2"), "3004": (2, 1, 3, "Brick 1 x 2"), "3005": (1, 1, 3, "Brick 1 x 1"),
 "3010": (4, 1, 3, "Brick 1 x 4"), "3020": (4, 2, 1, "Plate 2 x 4"), "3022": (2, 2, 1, "Plate 2 x 2"), "3023": (2, 1, 1, "Plate 1 x 2"),
 "3024": (1, 1, 1, "Plate 1 x 1"), "3710": (4, 1, 1, "Plate 1 x 4"), "3062b": (1, 1, 3, "Brick 1 x 1 Round"), "4073": (1, 1, 1, "Plate 1 x 1 Round"),
 "3070b": (1, 1, 1, "Tile 1 x 1"), "98138": (1, 1, 1, "Tile 1 x 1 Round"), "3069b": (2, 1, 1, "Tile 1 x 2"), "3795": (6, 2, 1, "Plate 2 x 6"),
}
TILES = {"3070b", "98138", "3069b"}          # no studs on top: nothing can attach above
# LDraw colour code -> (name, BrickLink colour id)
COLORS = {0: ("Black", 11), 1: ("Blue", 7), 4: ("Red", 5), 14: ("Yellow", 3), 15: ("White", 1), 71: ("Light Bluish Gray", 86), 72: ("Dark Bluish Gray", 85), 25: ("Orange", 4)}
