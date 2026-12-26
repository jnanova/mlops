"""sheets.py: the product sheets and the questions of the course, made from the rows of data/food.csv.gz.

Every product of the food data set can be written as text in two ways:

    sheet(row)                the PRODUCT SHEET: one line per fact, always in the same order and the same words
                              ("Product: ...", "Brand: ...", ..., "Nutrition per 100 g: ..."); the documents of the
                              search labs and the context of the open-book questions
    description(row, k)       a DESCRIPTION in sentences, in one of several wordings (k chooses), as a person might
                              write it; the product text of the pretraining corpus (Lab 10)

and asked about in a fixed set of ways:

    FACTS                     the kinds of fact that a question can ask for
    fact(row, kind)           the true answer of that kind for the product, as text (None when the data do not say)
    question(row, kind, k)    a question of that kind about the product, in one of several wordings
    ABSTAIN_SHEET             the answer when the sheet does not say: "The sheet does not say."
    ABSTAIN_MEMORY            the answer of a question without a sheet when the model should not guess:
                              "I do not know."
    same_answer(a, b)         True when two answers say the same thing (numbers compared as numbers)

Numbers are written the same way everywhere: energy in whole kcal, salt with two decimals, the other nutrients with
one decimal, so that an answer can be copied from a sheet exactly.
"""
import math
import re

NUTRIENT_WORDS = [("energy_kcal", "energy"), ("fat", "fat"), ("saturated_fat", "saturated fat"),
                  ("carbohydrates", "carbohydrate"), ("sugars", "sugars"), ("added_sugars", "added sugars"),
                  ("fibre", "fibre"), ("protein", "protein"), ("salt", "salt")]
NOVA_WORDS = {1: "unprocessed or minimally processed", 2: "a processed culinary ingredient", 3: "processed",
              4: "ultra-processed"}
FACTS = ["energy", "fat", "saturated_fat", "sugars", "protein", "salt", "nova", "nutriscore", "food_group",
         "brand", "first_ingredient"]
ABSTAIN_SHEET = "The sheet does not say."
ABSTAIN_MEMORY = "I do not know."
MAX_INGREDIENTS = 200          # characters of the list of ingredients kept in a sheet


def given(v):
    """True when a value of a row is present (not None, not NaN, not an empty string)."""
    if v is None:
        return False
    if isinstance(v, float) and math.isnan(v):
        return False
    return str(v).strip() != "" and str(v) != "<NA>"


def num(col, v):
    """A nutrient as the course writes it: kcal whole, salt with 2 decimals, the rest with 1."""
    v = float(v)
    if col == "energy_kcal":
        return "%d" % round(v)
    if col == "salt":
        return "%.2f" % v
    return "%.1f" % v


def short_list(text, limit=MAX_INGREDIENTS):
    """The list of ingredients cut at the last comma before limit characters, with "..." when cut."""
    text = re.sub(r"\s+", " ", str(text)).strip().rstrip(".,;")
    if len(text) <= limit:
        return text
    cut = text[:limit]
    i = cut.rfind(",")
    return (cut[:i] if i > 40 else cut).rstrip(" ,;") + ", ..."


def first_ingredient(row):
    """The first ingredient of the list: the text before the first comma or bracket, lower case, without a
    percentage or a leading "ingredients:"."""
    if not given(row.get("ingredients")):
        return None
    s = re.sub(r"^\W*(i?n?gr?e?di?e?n?ts?|ingredient list)\b\s*[:\-]?\s*", "", row["ingredients"])
    s = re.split(r"[,(\[{;:.]", s, maxsplit=1)[0]
    s = re.sub(r"\d+(\.\d+)?\s*%", "", s).strip(" -*&")
    s = re.sub(r"\s+", " ", s)
    ok = 2 <= len(s) <= 40 and re.search(r"[a-z]{2}", s) and "ingred" not in s and len(s.split()) <= 4
    return s if ok else None


def sheet(row):
    """The product sheet of a row (a dict or a pandas Series): one line per fact that the data give."""
    out = ["Product: " + row["product_name"]]
    if given(row.get("brand")):
        out.append("Brand: " + row["brand"])
    if given(row.get("quantity")):
        out.append("Pack size: " + row["quantity"])
    if given(row.get("food_group")):
        g = row["food_group"]
        if given(row.get("food_subgroup")):
            g += " (" + row["food_subgroup"] + ")"
        out.append("Food group: " + g)
    if given(row.get("ingredients_raw")):
        out.append("Ingredients: " + short_list(row["ingredients_raw"]))
    if given(row.get("additives")):
        adds = row["additives"].split("; ")
        out.append("Additives: " + ", ".join(a.split(" ")[0] for a in adds[:8]) + (", ..." if len(adds) > 8 else ""))
    parts = []
    for col, word in NUTRIENT_WORDS:
        if given(row.get(col)):
            parts.append("%s %s %s" % (word, num(col, row[col]), "kcal" if col == "energy_kcal" else "g"))
    out.append("Nutrition per 100 g: " + "; ".join(parts))
    if given(row.get("nova_group")):
        n = int(float(row["nova_group"]))
        out.append("Processing: NOVA group %d (%s)" % (n, NOVA_WORDS[n]))
    if given(row.get("nutriscore_grade")):
        out.append("Nutri-Score: " + row["nutriscore_grade"])
    if given(row.get("labels")):
        labs = [x for x in row["labels"].split(",") if x in ("vegetarian", "vegan", "non-vegetarian", "organic",
                                                             "no-added-sugar", "no-gluten", "no-preservatives")]
        if labs:
            out.append("Labels: " + ", ".join(x.replace("-", " ") for x in labs))
    return "\n".join(out)


KIND = {"Biscuits and cakes": "biscuit or cake", "Cereals": "cereal product", "Sweetened beverages":
        "sweetened beverage", "Milk and yogurt": "milk or yogurt product", "Sweets": "sweet",
        "Appetizers": "savoury snack", "Breakfast cereals": "breakfast cereal", "Bread": "bread product",
        "Legumes": "legume product", "Dressings and sauces": "dressing or sauce", "Fats": "fat or oil",
        "Chocolate products": "chocolate product", "Ice cream": "ice cream", "Nuts": "nut product",
        "Unsweetened beverages": "unsweetened beverage", "Potatoes": "potato product", "Cheese": "cheese",
        "Dried fruits": "dried fruit product", "Fruits": "fruit product",
        "Artificially sweetened beverages": "artificially sweetened beverage",
        "Salty and fatty products": "salty and fatty product", "One-dish meals": "one-dish meal",
        "Teas and herbal teas and coffees": "tea or coffee", "Plant-based milk substitutes":
        "plant-based milk substitute", "Vegetables": "vegetable product", "Eggs": "egg product",
        "Dairy desserts": "dairy dessert", "Fruit juices": "fruit juice", "Meat": "meat product",
        "Fish and seafood": "fish or seafood product", "Pastries": "pastry", "Baby foods": "baby food",
        "Waters and flavored waters": "water or flavoured water", "Baby milks": "baby milk",
        "Pizza pies and quiches": "pizza, pie or quiche", "Sandwiches": "sandwich", "Soups": "soup",
        "Processed meat": "processed meat product",
        "Cereals and potatoes": "cereal or potato product", "Sugary snacks": "sugary snack",
        "Beverages": "beverage", "Milk and dairy products": "dairy product", "Salty snacks": "salty snack",
        "Fats and sauces": "fat or sauce", "Fruits and vegetables": "fruit or vegetable product",
        "Composite foods": "composite food", "Fish, Meat, Eggs": "fish, meat or egg product",
        "Baby foods and milks": "baby food", "Alcoholic beverages": "alcoholic beverage"}


def _a(word):
    return ("an " if word[:1].lower() in "aeiou" else "a ") + word


def _and(items):
    return items[0] if len(items) == 1 else ", ".join(items[:-1]) + " and " + items[-1]


def description(row, k=0):
    """The product in sentences, in wording k (0 to 2): the same facts as the sheet, said as a person would."""
    name, s = row["product_name"], []
    brand = row["brand"] if given(row.get("brand")) else None
    kind = "packaged food"
    for col in ("food_subgroup", "food_group"):
        if given(row.get(col)) and row[col] in KIND:
            kind = KIND[row[col]]
            break
    if k == 0:
        s.append("%s is %s%s." % (name, _a(kind), " made by " + brand if brand else ""))
    elif k == 1:
        s.append("%s%s, which is sold as %s." % (name, " comes from " + brand if brand else " is a product",
                                                _a(kind)))
    else:
        s.append("%s sells %s, %s." % (brand, name, _a(kind)) if brand else "Here is %s, %s." % (name, _a(kind)))
    if given(row.get("ingredients_raw")):
        lst = short_list(row["ingredients_raw"], 160)
        end = "" if lst.endswith("...") else "."
        s.append(["Its ingredients are: %s%s" % (lst, end), "It is made from %s%s" % (lst, end),
                  "The label lists these ingredients: %s%s" % (lst, end)][k])
    nut = {col: num(col, row[col]) for col, _ in NUTRIENT_WORDS if given(row.get(col))}
    if k == 0:
        s.append("A hundred grams of it gives %s kcal, with %s g of fat, %s g of carbohydrate and %s g of protein."
                 % (nut["energy_kcal"], nut["fat"], nut["carbohydrates"], nut["protein"]))
    elif k == 1:
        s.append("Per 100 g it has %s kcal of energy, %s g of protein, %s g of fat and %s g of carbohydrate."
                 % (nut["energy_kcal"], nut["protein"], nut["fat"], nut["carbohydrates"]))
    else:
        s.append("In every 100 g there are %s kcal: %s g of carbohydrate, %s g of fat and %s g of protein."
                 % (nut["energy_kcal"], nut["carbohydrates"], nut["fat"], nut["protein"]))
    extra = []
    if "sugars" in nut:
        extra.append("%s g of sugars" % nut["sugars"])
    if "saturated_fat" in nut:
        extra.append("%s g of saturated fat" % nut["saturated_fat"])
    if "salt" in nut:
        extra.append("%s g of salt" % nut["salt"])
    if extra:
        s.append(["It also has %s per 100 g." % _and(extra), "The same 100 g holds %s." % _and(extra),
                  "There are %s in 100 g." % _and(extra)][k])
    if given(row.get("nova_group")):
        n = int(float(row["nova_group"]))
        s.append(["It is %s (NOVA group %d)." % (NOVA_WORDS[n], n),
                  "Its NOVA group is %d: it is %s." % (n, NOVA_WORDS[n]),
                  "By the NOVA scale it is in group %d, %s." % (n, NOVA_WORDS[n])][k])
    if given(row.get("nutriscore_grade")):
        g = row["nutriscore_grade"]
        s.append(["Its Nutri-Score is %s." % g, "The Nutri-Score of %s is %s." % (name, g),
                  "It has a Nutri-Score of %s." % g][k])
    return " ".join(s)


def fact(row, kind):
    """The true answer of one kind for the product, as text, or None when the data do not give it."""
    col = {"energy": "energy_kcal", "fat": "fat", "saturated_fat": "saturated_fat", "sugars": "sugars",
           "protein": "protein", "salt": "salt"}.get(kind)
    if col:
        if not given(row.get(col)):
            return None
        return num(col, row[col]) + (" kcal" if col == "energy_kcal" else " g")
    if kind == "nova":
        return "NOVA group %d" % int(float(row["nova_group"])) if given(row.get("nova_group")) else None
    if kind == "nutriscore":
        return row["nutriscore_grade"] if given(row.get("nutriscore_grade")) else None
    if kind == "food_group":
        return row["food_group"] if given(row.get("food_group")) else None
    if kind == "brand":
        return row["brand"] if given(row.get("brand")) else None
    if kind == "first_ingredient":
        return first_ingredient(row)
    raise ValueError(kind)


_Q = {
    "energy": ["How many kcal are there in 100 g of {n}?", "What is the energy of {n} per 100 g?",
               "How much energy does 100 g of {n} give?"],
    "fat": ["How much fat is there in 100 g of {n}?", "What is the fat content of {n} per 100 g?",
            "How many grams of fat does 100 g of {n} have?"],
    "saturated_fat": ["How much saturated fat is there in 100 g of {n}?",
                      "What is the saturated fat of {n} per 100 g?",
                      "How many grams of saturated fat does 100 g of {n} have?"],
    "sugars": ["How much sugar is there in 100 g of {n}?", "What are the sugars of {n} per 100 g?",
               "How many grams of sugars does 100 g of {n} have?"],
    "protein": ["How much protein is there in 100 g of {n}?", "What is the protein content of {n} per 100 g?",
                "How many grams of protein does 100 g of {n} have?"],
    "salt": ["How much salt is there in 100 g of {n}?", "What is the salt content of {n} per 100 g?",
             "How many grams of salt does 100 g of {n} have?"],
    "nova": ["What is the NOVA group of {n}?", "How processed is {n} on the NOVA scale?",
             "Which NOVA group is {n} in?"],
    "nutriscore": ["What is the Nutri-Score of {n}?", "Which Nutri-Score grade does {n} have?",
                   "What Nutri-Score is given to {n}?"],
    "food_group": ["Which food group does {n} belong to?", "What food group is {n} in?",
                   "In which food group is {n}?"],
    "brand": ["Which brand makes {n}?", "Who is the brand of {n}?", "What is the brand of {n}?"],
    "first_ingredient": ["What is the first ingredient of {n}?", "Which ingredient comes first in {n}?",
                         "What is {n} mainly made of, by its first ingredient?"],
}


def question(row, kind, k=0):
    """A question of the given kind about the product, in wording k (0 to 2)."""
    return _Q[kind][k % 3].format(n=row["product_name"])


def _numbers(s):
    return [float(x) for x in re.findall(r"-?\d+(?:\.\d+)?", s)]


def same_answer(a, b):
    """True when two answers say the same: the same text when lower-cased and stripped of a final full stop and
    of citations such as [2]; or, when both hold numbers, the same numbers and the same unit words."""
    def norm(s):
        s = re.sub(r"\[\d+\]", "", str(s)).strip().rstrip(".").strip().lower()
        return re.sub(r"\s+", " ", s)
    a, b = norm(a), norm(b)
    if a == b:
        return True
    na, nb = _numbers(a), _numbers(b)
    if na and nb and len(na) == len(nb) and all(abs(x - y) < 1e-9 for x, y in zip(na, nb)):
        return re.sub(r"[-\d.\s]", "", a) == re.sub(r"[-\d.\s]", "", b)
    return False
