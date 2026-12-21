"""Every line the monster says in Order Up, by clip name. One mp3 per line lives next to this file.

To use your own voice, record over any mp3 here (same name), then run Tools/pack_voice.py.
"""
WANT = {
    "apple": "an apple", "donut": "a donut", "broccoli": "some broccoli", "pepper": "a hot pepper",
    "icecream": "an ice cream", "lemon": "a lemon", "sock": "a stinky sock", "beans": "some beans",
    "gum": "some candy", "popcorn": "some popcorn", "duck": "a rubber duck", "disco": "a disco ball",
    "watermelon": "some watermelon", "cheese": "some cheese", "jelly": "some jello", "magnet": "a magnet",
    "clock": "a clock", "flower": "a flower", "egg": "an egg", "lollipop": "a lollipop", "milk": "some milk",
    "peas": "some peas", "rocket": "a rocket", "banana": "a banana", "carrot": "a carrot", "grapes": "some grapes",
    "burger": "a cheeseburger", "hotdog": "a hot dog", "corn": "some corn", "cupcake": "a cupcake", "spaghetti": "some spaghetti",
}
COLORS = ["red", "orange", "yellow", "green", "blue", "purple", "pink"]
# Things that make sense to count, as he'd say them.
MANY = {"apple": "apples", "banana": "bananas", "egg": "eggs", "donut": "donuts", "lemon": "lemons",
        "rocket": "rockets", "duck": "ducks", "sock": "socks", "carrot": "carrots", "flower": "flowers",
        "burger": "cheeseburgers", "hotdog": "hot dogs", "cupcake": "cupcakes"}
# Just the thing itself, for patterns and letters. Cheese and the cheeseburger stay out of the letter game: their C sounds like "ch".
NAME = {"icecream": "Ice cream", "gum": "Candy", "disco": "Disco ball", "jelly": "Jello", "burger": "Cheeseburger", "hotdog": "Hot dog",
        **{k: k.capitalize() for k in WANT if k not in ("icecream", "gum", "disco", "jelly", "burger", "hotdog")}}
PLURAL = ("beans", "peas", "grapes")
NUMBERS = ["one", "two", "three", "four", "five"]
# "The big one", and with three sizes "the biggest one".
SIZES = ["big", "little", "biggest", "littlest"]


def that_is(k):
    thing = WANT[k].removeprefix("some ")
    return f"Oh, those are {thing}!" if k in PLURAL else f"Oh, that's {thing}!"


LINES = {
    "order": "Order up!", "free": "Free play!", "oops": "Whoops!",
    "full": "Ahh. I'm so full!", "hat": "Wow! A new hat!",
    "breakfast": "Breakfast time!", "lunch": "Lunch time!", "dinner": "Dinner time!",
    "hooray": "Hooray! You fed me all day!", "prize": "Wow! You won a prize!", "night": "Good night!",
    "next": "What comes next?",
    "yes1": "Yes! Yummy!", "yes2": "You got it!", "yes3": "Mmm, thank you!", "yes4": "That's the one!",
    "yes5": "Yay! Delicious!", "yes6": "Good job!",
    **{f"want_{k}": f"I want {v}!" for k, v in WANT.items()},
    **{f"no_{k}": that_is(k) for k in WANT},
    **{f"color_{c}": f"I want something {c}!" for c in COLORS},
    **{f"yes_{c}": f"Yes! {c.capitalize()}!" for c in COLORS},
    **{f"not_{c}": f"Oh, that's {c}!" for c in COLORS},
    **{f"n{i + 1}": f"{n.capitalize()}!" for i, n in enumerate(NUMBERS)},
    "n4": "Four!", "yes_pink": "Yes! It's pink!", "yes_green": "Yes! It's green!",
    "want_carrot": "I want a crunchy carrot!", "want_lemon": "I want a sour lemon!",
    **{f"name_{k}": f"{NAME[k]}!" for k in WANT},
    **{f"letter_{c}": f"I want something that starts with the letter {c}!" for c in sorted({NAME[k][0] for k in WANT} - {"C"}) + ["C"]},
    **{f"starts_{k}": f"{NAME[k]} start{'' if k in PLURAL else 's'} with {NAME[k][0]}!" for k in WANT if k not in ("cheese", "burger")},
    **{f"count_{k}_{i}": f"I want {NUMBERS[i - 1]} {v}!" for k, v in MANY.items() for i in range(2, 6)},
    **{f"size_{w}": f"I want the {w} one!" for w in SIZES},
    **{f"yes_{w}": f"Yes! The {w} one!" for w in SIZES},
    "is_big": "Oh, that's a big one!", "is_little": "Oh, that's a little one!", "is_middle": "Oh, that's the middle one!",
    "shape_round": "I want something round!", "shape_long": "I want something long!",
    "is_round": "Oh, that one's round!", "is_long": "Oh, that one's long!",
    "yes_round": "Yes! It's round!", "yes_long": "Yes! It's long!",
    **{f"but_{k}": f"I want anything but {v.removeprefix('some ')}!" for k, v in WANT.items()},
}
