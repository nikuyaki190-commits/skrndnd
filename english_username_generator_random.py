#!/usr/bin/env python3
import random, string
from pathlib import Path

FIRST = '''Aiden Adrian Alex Alexander Andrew Archer Asher Austin Axel Blake Brandon Brooks Caleb Cameron Carter Chase Cole Connor Damian Daniel Dante David Declan Dominic Dylan Eli Elijah Elliot Ethan Evan Ezra Felix Finn Gabriel Gavin Grayson Harrison Hudson Hunter Ian Isaac Jack Jackson Jacob James Jasper Jaxon Jayden Jonah Jordan Julian Kai Kayden Knox Landon Leo Levi Liam Logan Luca Lucas Maddox Mason Mateo Miles Nathan Noah Nolan Oliver Owen Parker Phoenix Reid Riley River Rowan Ryan Samuel Sebastian Silas Theo Tristan Tyler Vincent Wesley Wyatt Xavier Zane Ava Amelia Aria Aubrey Aurora Bella Brielle Brooke Camila Charlotte Chloe Claire Daisy Delilah Eleanor Elena Eliana Ella Ellie Emilia Emily Evelyn Freya Gianna Grace Harper Hazel Isla Ivy Jade Jasmine Julia Layla Leah Lily Luna Lydia Madison Maya Mia Naomi Natalie Nora Nova Olivia Paisley Penelope Piper Quinn Rose Ruby Sadie Scarlett Sienna Skylar Sophia Stella Violet Willow Zoe'''.split()
WORDS = '''Aero Aether Alpha Apex Arc Arctic Arrow Astral Atlas Aurora Avalon Azure Banshee Bastion Blaze Bloom Bolt Breeze Briar Bronze Cinder Cipher Cobra Comet Cosmic Crimson Crown Crystal Cyber Dagger Dawn Delta Diamond Drift Echo Eclipse Ember Emerald Enigma Eternal Falcon Feral Fierce Flash Flint Flux Frost Fury Galaxy Gambit Ghost Glimmer Glitch Glory Gravity Griffin Halo Haven Haze Helix Hero Horizon Hyper Ignite Inferno Infinity Iron Ivory Jade Javelin Jet Karma Knight Legacy Legend Lightning Lion Lunar Lynx Matrix Mayhem Meteor Midnight Mirage Monarch Moon Mystic Neon Neptune Night Noble Nova Obsidian Ocean Odyssey Onyx Orbit Orion Outlaw Panther Paradox Phantom Phoenix Pixel Plasma Polaris Prism Pulse Quantum Quest Radiant Raider Raven Rebel Reign Rift Rogue Royal Rune Saber Sage Scarlet Shadow Shimmer Silver Skyline Solar Sonic Spark Specter Spirit Starlight Stellar Storm Striker Summit Tempest Thunder Titan Twilight Typhoon Umbra Valiant Valor Velocity Velvet Venom Vesper Viper Vision Void Voltage Vortex Voyager Warrior Wander Wraith Zenith Zephyr Zodiac'''.split()
SOURCE, OUT = Path("username_only.txt"), Path("english_usernames_random.txt")
MAX_LEN = 20

def build():
    first = random.choice(FIRST)
    a, b = random.sample(WORDS, 2)
    n = str(random.randint(1, 9999))
    choices = [first+a, first+n+a, first+a+n,
               first+a+random.choice(["X","XO","HQ","GG","FX"]),
               a+first, first+a+b]
    return ''.join(c for c in random.choice(choices)
                   if c in string.ascii_letters+string.digits)[:MAX_LEN]

def main():
    old = set()
    if SOURCE.exists():
        old = {s.strip().casefold() for s in SOURCE.read_text(
            encoding="utf-8", errors="ignore").splitlines() if s.strip()}
    try:
        count = int(input("How many usernames? ").strip())
        if count < 1: raise ValueError
    except ValueError:
        print("Enter a positive whole number."); return
    results = set()
    while len(results) < count:
        name = build()
        if len(name) >= 4 and name.casefold() not in old:
            results.add(name)
    rows = list(results)
    random.shuffle(rows)
    OUT.write_text("\n".join(rows)+"\n", encoding="utf-8")
    print(f"Generated {len(rows)} shuffled usernames: {OUT}")

if __name__ == "__main__":
    main()
