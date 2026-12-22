"""What the study covers, with English names for the IBGE codes."""

# segment: (activity in the retail survey, category in the price survey)
SEGMENTS = {
    "Supermarkets": ("90672", "7171"),
    "Pharmacy and cosmetics": ("103155", "7662"),
    "Clothing": ("90673", "7558"),
    "Furniture and appliances": ("2759", "7486"),
    "Vehicle fuel": ("90671", "7656"),
}

CATEGORIES = {
    "1101": "Rice, beans and grains", "1102": "Flour and pasta", "1103": "Roots and tomatoes", "1104": "Sugar and sweets", "1105": "Leafy vegetables", "1106": "Fruit",
    "1107": "Meat", "1108": "Fish", "1109": "Processed meat", "1110": "Poultry and eggs", "1111": "Milk and dairy", "1112": "Bread and biscuits", "1113": "Oils and fats",
    "1114": "Coffee and drinks", "1115": "Canned food", "1116": "Salt and condiments", "2104": "Cleaning products", "6301": "Personal care",
}

# packaged goods sold by brands: where a manufacturer decides the price
PRODUCTS = {
    "1102006": "Pasta", "1104023": "Chocolate bars", "1104032": "Ice cream", "1104052": "Cocoa powder", "1109002": "Ham", "1109008": "Sausage", "1111004": "Long-life milk",
    "1111009": "Powdered milk", "1111011": "Cheese", "1111019": "Yogurt", "1111031": "Butter", "1112003": "Biscuits", "1112018": "Sliced bread", "1113013": "Soybean oil",
    "1113040": "Margarine", "1114022": "Ground coffee", "1114083": "Soft drinks and water", "1114084": "Beer", "1116005": "Tomato sauce", "1116033": "Mayonnaise", "2104008": "Dish soap",
    "2104009": "Laundry powder", "2104012": "Disinfectant", "6301001": "Hair products", "6301002": "Diapers", "6301006": "Skin care", "6301007": "Oral care", "6301014": "Deodorant",
    "6301016": "Bar soap", "6301017": "Toilet paper",
}
