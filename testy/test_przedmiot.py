import sys,os;sys.path.insert(0,os.path.join(os.path.dirname(__file__),'..'));sys.stdout.reconfigure(encoding='utf8')
from przedmiot import wycen;from ceny import ceny
c=ceny()
T={'axe':"Item Class: Charms\nRarity: Unique\nThe Fall of the Axe\nSilver Charm\n--------\nLasts 3 Seconds\n",
'scrap':"Item Class: Stackable Currency\nRarity: Currency\nArmourer's Scrap\n--------\nStack Size: 6/20\n--------\n",
'gem':"Item Class: Uncut Skill Gems\nRarity: Currency\nUncut Skill Gem (Level 18)\n--------\n",
'ring':"Item Class: Rings\nRarity: Rare\nDire Knuckle\nSapphire Ring\n--------\nRequires: Level 56\n--------\nItem Level: 76\n--------\n{ Implicit Modifier — Elemental, Cold, Resistance }\n+26(20-30)% to Cold Resistance\n--------\n{ Suffix Modifier \"of the Lightning\" (Tier: 2) — Elemental, Lightning, Resistance }\n+37(36-40)% to Lightning Resistance\n{ Suffix Modifier \"of Nimbleness\" (Tier: 4) — Caster, Speed }\n14(13-14)% increased Cast Speed\n{ Crafted Suffix Modifier \"of Expulsion\" (Tier: 3) — Chaos, Resistance }\n+18(16-19)% to Chaos Resistance\n",
'tab':"Item Class: Tablet\nRarity: Magic\nElevated Irradiated Tablet of Spirits\n--------\nAdds Irradiated to a Map\n10 uses remaining\n",
'way':"Item Class: Waystones\nRarity: Rare\nGhost Navigation\nWaystone (Tier 10)\n--------\nRevives Available: 2\nWaystone Drop Chance: +60%\n--------\nMonsters deal 13% of Damage as Extra Chaos\n",'zle':'jakis tekst z innego programu'}
for k,t in T.items(): print(k,wycen(t,c))
print({(u[0],u[2]) for u in c['unikaty'] if 'Tablet' in u[5]})
