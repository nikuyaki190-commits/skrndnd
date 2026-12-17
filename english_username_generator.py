#!/usr/bin/env python3
# English Username Generator
# Put username_only.txt in the same folder (optional but recommended).
import random
import string
from pathlib import Path

FIRST_NAMES = """
Aiden Adrian Alex Alexander Andrew Angel Archer Asher Austin Axel
Beckett Blake Brandon Brayden Brooks Caleb Cameron Carter Chase Christian
Christopher Cole Connor Damian Daniel Dante David Declan Dominic Dylan
Easton Eli Elijah Elliot Ethan Evan Ezra Felix Finn Gabriel Gavin Grayson
Harrison Hudson Hunter Ian Isaac Jack Jackson Jacob James Jasper Jaxon
Jayden Jeremiah John Jonah Jordan Joseph Joshua Julian Kai Kayden Knox
Landon Leo Levi Liam Logan Luca Lucas Maddox Mason Mateo Matthew Maverick
Micah Miles Nathan Nathaniel Nicholas Noah Nolan Oliver Owen Parker Phoenix
Quentin Reid Riley River Rowan Ryan Samuel Sebastian Silas Theo Theodore
Thomas Tristan Tyler Vincent Wesley Wyatt Xavier Zane
Ava Amelia Aria Aubrey Aurora Autumn Bella Brielle Brooke Camila Charlotte
Chloe Claire Daisy Delilah Eleanor Elena Eliana Ella Ellie Emilia Emily
Eva Evelyn Everly Freya Genesis Gianna Grace Harper Hazel Isla Ivy Jade
Jasmine Josephine Julia Layla Leah Lily Luna Lydia Madison Maya Mia Naomi
Natalie Nora Nova Olivia Paisley Penelope Piper Quinn Riley Rose Ruby Sadie
Samantha Scarlett Sienna Skylar Sophia Stella Summer Violet Willow Zoe
""".split()

WORDS = """
Aero Afterglow Aether Alchemy Alpha Amber Angel Apex Arc Arctic Arrow
Astral Atlas Aurora Avalon Azure Banshee Baron Bastion Blaze Bloom Bolt
Brave Breeze Briar Bright Brisk Bronze Cinder Cipher Clarity Cloud Cobra
Comet Cosmic Crave Crimson Crown Crystal Cyber Dagger Daring Dark Dazzle
Dawn Daze Deep Delta Demon Destiny Diamond Digital Dire Divine Drift
Echo Eclipse Eden Electric Ember Emerald Enigma Eternal Ever Evermore
Fable Falcon Feral Fever Fierce Fiery Flash Flint Flux Frost Frozen Fury
Galaxy Gambit Ghost Glimmer Glitch Glory Gold Golden Gravity Griffin Halo
Haven Haze Helix Hero Hidden Highland Horizon Howl Hyper Ice Icon Ignite
Illusion Impact Inferno Infinity Ink Iron Ivory Jade Javelin Jet Jolt
Jubilee Karma Keen King Knight Krypton Labyrinth Laser Legacy Legend
Lemonade Lightning Lion Lively Lone Lotus Lunar Lynx Magic Majestic
Mammoth Marble Matrix Maverick Mayhem Melody Meteor Midnight Mirage
Miracle Mischief Mist Monarch Moon Mystic Myth Neon Neptune Nerve Night
Noble Nova Obsidian Ocean Odyssey Onyx Opal Orbit Orion Origin Outlaw
Overdrive Panther Paradox Phantom Phoenix Pilot Pinnacle Pixel Plasma
Polar Polaris Power Prestige Prime Prism Pulse Quantum Quest Quill
Radiant Raider Rain Raven Rebel Reign Relic Remedy Renegade Retro
Reverie Rift Rising River Rogue Royal Ruby Rune Saber Sage Saint Scarlet
Shadow Shatter Shimmer Shiver Shogun Silent Silver Skyline Sliver Solar
Solstice Sonic Soul Spark Sparrow Specter Spell Spider Spirit Splendid
Starlight Starry Steel Stellar Storm Striker Striking Subzero Summit
Sunset Supernova Surge Swift Sylvan Tempest Thunder Tidal Titan Topaz
Tranquil Trigger Trinity Triumph Turbo Twilight Typhoon Ultra Umbra
Unbroken Undying Unique Unknown Unleashed Valiant Valor Vapor Vascular
Velocity Velvet Venom Vesper Vex Vibe Vicious Victory Vigilant Viper
Virtue Vision Void Voltage Vortex Voyager Wander Warrior Wild Wisp
Wizard Wolf Wonder Wraith Zenith Zephyr Zero Zodiac
""".split()

SUFFIXES = ["X", "XO", "HQ", "TV", "GG", "FX", "EX", "Prime", "Core",
            "Mode", "Wave", "Verse", "Storm", "Knight", "Rider", "Nova"]

MAX_LENGTH = 20
SOURCE_FILE = Path("username_only.txt")


def load_existing():
    existing = set()
    if SOURCE_FILE.exists():
        existing = {
            line.strip().lower()
            for line in SOURCE_FILE.read_text(encoding="utf-8", errors="ignore").splitlines()
            if line.strip()
        }
    return existing


def make_username():
    first = random.choice(FIRST_NAMES)
    word1 = random.choice(WORDS)
    word2 = random.choice(WORDS)
    suffix = random.choice(SUFFIXES)

    styles = [
        first + word1,
        first + word1 + suffix,
        first + word1 + word2,
        word1 + first,
        first + str(random.randint(1, 9999)) + word1,
        first + word1 + str(random.randint(1, 9999)),
        first + str(random.randint(1, 9999)) + suffix,
        first + suffix + word1,
    ]
    candidate = random.choice(styles)
    # Keep only letters/numbers and enforce max length.
    candidate = "".join(ch for ch in candidate if ch in string.ascii_letters + string.digits)
    return candidate[:MAX_LENGTH]


def main():
    existing = load_existing()
    generated = set()
    print("ENGLISH USERNAME GENERATOR")
    print("Max 20 characters | no leading numbers | no exact source-list duplicates")
    try:
        amount = int(input("How many usernames? ").strip())
        if amount < 1:
            raise ValueError
    except ValueError:
        print("Enter a positive whole number.")
        return

    while len(generated) < amount:
        name = make_username()
        key = name.lower()
        if len(name) >= 4 and key not in existing and key not in generated:
            generated.add(key)
        if len(generated) >= amount:
            break

    output = Path("english_usernames.txt")
    output.write_text("\n".join(sorted(generated)) + "\n", encoding="utf-8")
    print(f"Done: {len(generated)} usernames saved to {output}")


if __name__ == "__main__":
    main()
